#!/usr/bin/env python3
"""Local webcam face tracker for the Devin bot eyes kiosk.

Streams normalized face boxes over a loopback WebSocket. The camera is open only
while at least one client is connected.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any

LOG = logging.getLogger("devin-face-tracker")


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def normalized_box(x: float, y: float, width: float, height: float, frame_width: int, frame_height: int, score: float) -> dict[str, float]:
    return {
        "x": round(clamp((x + width / 2) / frame_width), 4),
        "y": round(clamp((y + height / 2) / frame_height), 4),
        "w": round(clamp(width / frame_width), 4),
        "h": round(clamp(height / frame_height), 4),
        "score": round(clamp(score), 3),
    }


def face_payload(frame_width: int, frame_height: int, faces: list[dict[str, float]], now_ms: int | None = None) -> str:
    payload = {
        "v": 1,
        "t": int(time.time() * 1000) if now_ms is None else now_ms,
        "frame": {"w": frame_width, "h": frame_height},
        "faces": faces,
    }
    return json.dumps(payload, separators=(",", ":"))


def face_cascade_path(cv2: Any) -> str:
    candidates = []
    data = getattr(cv2, "data", None)
    if data is not None and getattr(data, "haarcascades", None):
        candidates.append(data.haarcascades + "haarcascade_frontalface_default.xml")
    candidates.extend([
        "/usr/share/opencv4/haarcascades/haarcascade_frontalface_default.xml",
        "/usr/share/opencv/haarcascades/haarcascade_frontalface_default.xml",
        "/usr/local/share/opencv4/haarcascades/haarcascade_frontalface_default.xml",
    ])
    for candidate in candidates:
        if os.path.exists(candidate):
            return candidate
    raise RuntimeError("OpenCV frontal-face cascade not found; install the opencv-data package")


def haar_score(weight: Any) -> float:
    """Map OpenCV's uncalibrated Haar level weight into a stable 0..1 hint.

    These weights are not calibrated probabilities. The eyes app only needs a
    rough relative value, so keep weak positive detections near the middle and
    avoid surprising negative or over-1 values. Return zero when OpenCV does
    not provide a usable weight so downstream code can treat the detection as
    unscored instead of mistaking a placeholder for confidence.
    """
    try:
        value = float(weight)
    except (TypeError, ValueError):
        try:
            value = float(weight[0])
        except (TypeError, ValueError, IndexError):
            return 0.0
    if value <= 0.0:
        return 0.0
    return clamp(0.5 + value / 10.0, 0.05, 0.99)


TRACK_ACQUIRE_SCORE = 0.78
TRACK_CONTINUATION_SCORE = 0.45
TRACK_MAX_AGE_FRAMES = 24
TRACK_MAX_TRACKS = 4


def box_iou(first: dict[str, float], second: dict[str, float]) -> float:
    left = max(first["x"], second["x"])
    top = max(first["y"], second["y"])
    right = min(first["x"] + first["w"], second["x"] + second["w"])
    bottom = min(first["y"] + first["h"], second["y"] + second["h"])
    overlap = max(0.0, right - left) * max(0.0, bottom - top)
    union = first["w"] * first["h"] + second["w"] * second["h"] - overlap
    return overlap / union if union > 0.0 else 0.0


def same_face(detection: dict[str, float], track: dict[str, float]) -> bool:
    if box_iou(detection, track) >= 0.12:
        return True
    first_x = detection["x"] + detection["w"] / 2.0
    first_y = detection["y"] + detection["h"] / 2.0
    second_x = track["x"] + track["w"] / 2.0
    second_y = track["y"] + track["h"] / 2.0
    distance = ((first_x - second_x) ** 2 + (first_y - second_y) ** 2) ** 0.5
    gate = 0.55 * max(min(detection["w"], detection["h"]), min(track["w"], track["h"]))
    return distance <= gate


def match_cost(detection: dict[str, float], track: dict[str, float]) -> float:
    first_x = detection["x"] + detection["w"] / 2.0
    first_y = detection["y"] + detection["h"] / 2.0
    second_x = track["x"] + track["w"] / 2.0
    second_y = track["y"] + track["h"] / 2.0
    scale = max(1.0, (detection["w"] + track["w"] + detection["h"] + track["h"]) / 4.0)
    distance = ((first_x - second_x) ** 2 + (first_y - second_y) ** 2) ** 0.5 / scale
    return distance - box_iou(detection, track)


def update_face_tracks(
    tracks: list[dict[str, float]],
    detections: list[dict[str, float]],
    acquire_score: float = TRACK_ACQUIRE_SCORE,
    continuation_score: float = TRACK_CONTINUATION_SCORE,
    max_age_frames: int = TRACK_MAX_AGE_FRAMES,
    max_tracks: int = TRACK_MAX_TRACKS,
) -> list[dict[str, float]]:
    """Return current-frame detections that are either confident or continue a track.

    Low-confidence unmatched detections are suppressed. No track is emitted on a
    missed frame: every returned box is a detection from the current frame.
    """
    candidates = [detection for detection in detections if detection["score"] >= continuation_score]
    pairs: list[tuple[float, int, int]] = []
    for track_index, track in enumerate(tracks):
        for detection_index, detection in enumerate(candidates):
            if same_face(detection, track):
                pairs.append((match_cost(detection, track), track_index, detection_index))
    adjacency: list[list[tuple[float, int]]] = [[] for _ in tracks]
    for cost, track_index, detection_index in pairs:
        adjacency[track_index].append((cost, detection_index))
    for track_pairs in adjacency:
        track_pairs.sort()

    detection_to_track: dict[int, int] = {}

    def augment(track_index: int, seen: set[int]) -> bool:
        for _, detection_index in adjacency[track_index]:
            if detection_index in seen:
                continue
            seen.add(detection_index)
            other_track = detection_to_track.get(detection_index)
            if other_track is None or augment(other_track, seen):
                detection_to_track[detection_index] = track_index
                return True
        return False

    for track_index in sorted(range(len(tracks)), key=lambda index: len(adjacency[index])):
        augment(track_index, set())

    matched_tracks: set[int] = set()
    matched_detections: set[int] = set()
    output: list[dict[str, float]] = []
    for detection_index, track_index in detection_to_track.items():
        matched_tracks.add(track_index)
        matched_detections.add(detection_index)
        detection = candidates[detection_index]
        track = tracks[track_index]
        track.update(detection)
        track["hits"] = track.get("hits", 0) + 1
        track["misses"] = 0
        output.append(detection)

    new_tracks: set[int] = set()
    for detection_index, detection in enumerate(candidates):
        if detection_index in matched_detections or detection["score"] < acquire_score:
            continue
        if len(tracks) < max_tracks:
            track = dict(detection)
            track["hits"] = 1
            track["misses"] = 0
            new_tracks.add(len(tracks))
            tracks.append(track)
        output.append(detection)

    for index in range(len(tracks) - 1, -1, -1):
        if index not in matched_tracks and index not in new_tracks:
            tracks[index]["misses"] = tracks[index].get("misses", 0) + 1
        if tracks[index]["misses"] > max_age_frames:
            del tracks[index]

    output.sort(key=lambda face: face["score"], reverse=True)
    return output


class CameraProcessor:
    def __init__(self, device: str, width: int, height: int, fps: float) -> None:
        self.device = device
        self.width = width
        self.height = height
        self.fps = fps
        self.cap: Any = None
        self.cascade: Any = None
        self.cv2: Any = None
        self.detector_model_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "face_detection_yunet_2023mar.onnx")
        self.use_yunet = False
        self.face_detector: Any = None
        self.detector_input_size: tuple[int, int] | None = None
        self.face_tracks: list[dict[str, float]] = []
        self.capture_thread: threading.Thread | None = None
        self.capture_stop = threading.Event()
        self.frame_condition = threading.Condition()
        self.latest_frame: Any = None
        self.frame_sequence = 0
        self.last_processed_sequence = 0
        self.capture_error: Exception | None = None

    def open(self) -> None:
        import cv2  # Imported here so schema/unit tests do not require OpenCV.

        cap = cv2.VideoCapture(self.device, cv2.CAP_V4L2)
        if not cap.isOpened():
            cap.release()
            raise RuntimeError(f"could not open camera {self.device}")

        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        cap.set(cv2.CAP_PROP_FPS, max(self.fps, 15.0))

        cascade = None
        try:
            cascade = cv2.CascadeClassifier(face_cascade_path(cv2))
            if cascade.empty():
                cascade = None
        except (RuntimeError, cv2.error):
            cascade = None

        self.use_yunet = False
        self.face_detector = None
        self.detector_input_size = None
        if os.path.exists(self.detector_model_path) and hasattr(cv2, "FaceDetectorYN_create"):
            try:
                import numpy as np

                input_size = (320, 240)
                detector = cv2.FaceDetectorYN_create(
                    self.detector_model_path,
                    "",
                    input_size,
                    score_threshold=TRACK_CONTINUATION_SCORE,
                )
                detector.setInputSize(input_size)
                detector.detect(np.zeros((input_size[1], input_size[0], 3), dtype=np.uint8))
                self.face_detector = detector
                self.detector_input_size = input_size
                self.use_yunet = True
            except Exception:
                LOG.warning("YuNet detector is unavailable in this OpenCV build; falling back to Haar", exc_info=True)

        if not self.use_yunet and cascade is None:
            cap.release()
            raise RuntimeError("could not load YuNet or OpenCV frontal-face cascade")

        self.cv2 = cv2
        self.cap = cap
        self.cascade = cascade
        actual_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        actual_fps = cap.get(cv2.CAP_PROP_FPS)
        self.capture_stop.clear()
        self.capture_error = None
        self.latest_frame = None
        self.frame_sequence = 0
        self.last_processed_sequence = 0
        self.face_tracks = []
        self.capture_thread = threading.Thread(target=self.capture_frames, args=(cap,), name="face-frame-capture", daemon=True)
        self.capture_thread.start()
        LOG.info("camera opened: %sx%s at %.2f fps requested mode %sx%s detector=%s", actual_width, actual_height, actual_fps, self.width, self.height, "yunet" if self.use_yunet else "haar")

    def capture_frames(self, cap: Any) -> None:
        read_failures = 0
        while not self.capture_stop.is_set():
            ok, frame = cap.read()
            if not ok or frame is None:
                read_failures += 1
                if read_failures >= 5:
                    with self.frame_condition:
                        self.capture_error = RuntimeError("camera frame reads keep failing")
                        self.frame_condition.notify_all()
                    return
                time.sleep(0.05)
                continue
            read_failures = 0
            with self.frame_condition:
                self.latest_frame = frame
                self.frame_sequence += 1
                self.capture_error = None
                self.frame_condition.notify_all()

    def close(self) -> None:
        self.capture_stop.set()
        capture_stopped = True
        if self.capture_thread is not None:
            self.capture_thread.join(timeout=1.0)
            capture_stopped = not self.capture_thread.is_alive()
            self.capture_thread = None
        if self.cap is not None:
            if capture_stopped:
                self.cap.release()
            else:
                LOG.warning("camera capture thread did not stop; leaving capture handle open")
            self.cap = None
            self.cascade = None
            self.face_detector = None
            self.detector_input_size = None
            with self.frame_condition:
                self.latest_frame = None
                self.frame_sequence = 0
                self.last_processed_sequence = 0
            self.face_tracks = []
            LOG.info("camera closed")

    def process_frame(self) -> str | None:
        if self.cap is None or self.cv2 is None or (not self.use_yunet and self.cascade is None):
            raise RuntimeError("camera is not open")

        with self.frame_condition:
            if self.frame_sequence <= self.last_processed_sequence:
                self.frame_condition.wait(timeout=1.0)
            if self.capture_error is not None:
                raise self.capture_error
            if self.frame_sequence <= self.last_processed_sequence or self.latest_frame is None:
                LOG.warning("no new camera frame")
                return None
            frame = self.latest_frame
            self.last_processed_sequence = self.frame_sequence

        cv2 = self.cv2
        frame_height, frame_width = frame.shape[:2]
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        detection_width = min(320, frame_width)
        scale = detection_width / frame_width
        if scale < 1.0:
            detection_height = max(1, round(frame_height * scale))
            detect_color = cv2.resize(frame, (detection_width, detection_height), interpolation=cv2.INTER_AREA)
            detect_image = cv2.cvtColor(detect_color, cv2.COLOR_BGR2GRAY)
        else:
            detect_color = frame
            detect_image = gray

        weights = None
        detections = None
        if self.use_yunet:
            input_size = (int(detect_color.shape[1]), int(detect_color.shape[0]))
            try:
                if self.face_detector is None or self.detector_input_size != input_size:
                    self.face_detector = cv2.FaceDetectorYN_create(
                        self.detector_model_path,
                        "",
                        input_size,
                        score_threshold=TRACK_CONTINUATION_SCORE,
                    )
                    self.face_detector.setInputSize(input_size)
                    self.detector_input_size = input_size
                _, detections = self.face_detector.detect(detect_color)
            except Exception:
                if self.cascade is None:
                    raise
                LOG.warning("YuNet detection failed; falling back to Haar", exc_info=True)
                self.use_yunet = False
                self.face_detector = None
                self.detector_input_size = None

        if self.use_yunet:
            if detections is None:
                detections = []
        else:
            try:
                detections, _, weights = self.cascade.detectMultiScale3(
                    detect_image,
                    scaleFactor=1.1,
                    minNeighbors=4,
                    minSize=(24, 24),
                    outputRejectLevels=True,
                )
            except Exception:
                detections = self.cascade.detectMultiScale(
                    detect_image,
                    scaleFactor=1.1,
                    minNeighbors=4,
                    minSize=(24, 24),
                )

        raw_faces: list[dict[str, float]] = []
        inverse = 1.0 / scale
        for index, detection in enumerate(detections):
            x, y, width, height = [float(value) * inverse for value in detection[:4]]
            if self.use_yunet:
                score = clamp(float(detection[-1]))
            else:
                score = haar_score(weights[index]) if weights is not None and len(weights) > index else 0.0
            raw_faces.append({"x": x, "y": y, "w": width, "h": height, "score": score})

        if self.use_yunet:
            tracked_faces = update_face_tracks(self.face_tracks, raw_faces)
        else:
            tracked_faces = raw_faces

        faces = [
            normalized_box(face["x"], face["y"], face["w"], face["h"], frame_width, frame_height, face["score"])
            for face in tracked_faces
        ]
        faces.sort(key=lambda face: face["w"] * face["h"], reverse=True)
        return face_payload(frame_width, frame_height, faces)


class FaceTrackerServer:
    def __init__(self, camera: CameraProcessor) -> None:
        self.camera = camera
        self.clients: set[Any] = set()
        self.capture_task: asyncio.Task[None] | None = None
        self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="face-camera")

    @staticmethod
    def request_path(websocket: Any, fallback: str | None) -> str:
        request = getattr(websocket, "request", None)
        if request is not None and getattr(request, "path", None):
            return request.path
        return fallback or getattr(websocket, "path", "")

    async def handler(self, websocket: Any, path: str | None = None) -> None:
        request_path = self.request_path(websocket, path)
        if request_path != "/faces":
            LOG.info("rejecting client for unexpected path %r", request_path)
            await websocket.close(code=1008, reason="use /faces")
            return

        self.clients.add(websocket)
        LOG.info("client connected; clients=%d", len(self.clients))
        if self.capture_task is None or self.capture_task.done():
            self.capture_task = asyncio.create_task(self.capture_loop())

        try:
            await websocket.wait_closed()
        finally:
            self.clients.discard(websocket)
            LOG.info("client disconnected; clients=%d", len(self.clients))

    async def broadcast(self, message: str) -> None:
        clients = list(self.clients)
        if not clients:
            return

        async def send(client: Any) -> None:
            await asyncio.wait_for(client.send(message), timeout=0.5)

        results = await asyncio.gather(*(send(client) for client in clients), return_exceptions=True)
        for client, result in zip(clients, results):
            if isinstance(result, Exception):
                LOG.info("dropping slow or closed client: %s", result)
                self.clients.discard(client)

    async def capture_once(self) -> None:
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(self.executor, self.camera.open)
        try:
            frame_interval = 1.0 / self.camera.fps
            read_failures = 0
            while self.clients:
                frame_started = loop.time()
                payload = await loop.run_in_executor(self.executor, self.camera.process_frame)
                if payload is None:
                    read_failures += 1
                    if read_failures >= 5:
                        raise RuntimeError("camera frame reads keep failing")
                else:
                    read_failures = 0
                    await self.broadcast(payload)
                elapsed = loop.time() - frame_started
                await asyncio.sleep(max(0.001, frame_interval - elapsed))
        finally:
            try:
                await loop.run_in_executor(self.executor, self.camera.close)
            except Exception:
                LOG.exception("camera close failed")

    async def capture_loop(self) -> None:
        retry_delay = 2.0
        while self.clients:
            try:
                await self.capture_once()
            except asyncio.CancelledError:
                raise
            except Exception:
                LOG.exception("capture failed")
                if not self.clients:
                    return
                LOG.info("retrying capture in %.1f seconds", retry_delay)
                await asyncio.sleep(retry_delay)
                retry_delay = min(30.0, retry_delay * 2)


async def run(args: argparse.Namespace) -> None:
    import websockets

    camera = CameraProcessor(args.device, args.width, args.height, args.fps)
    tracker = FaceTrackerServer(camera)
    servers = []

    hosts = ["127.0.0.1", "::1"] if args.host == "localhost" else [args.host]
    errors = []
    for host in hosts:
        try:
            servers.append(await websockets.serve(
                tracker.handler,
                host,
                args.port,
                ping_interval=20,
                ping_timeout=20,
                max_queue=16,
            ))
            LOG.info("listening on ws://%s:%d/faces", host, args.port)
        except OSError as exc:
            errors.append(exc)
            LOG.warning("could not bind %s:%d: %s", host, args.port, exc)

    if not servers:
        raise RuntimeError(f"could not bind any loopback address: {errors}")

    try:
        await asyncio.Event().wait()
    finally:
        for server in servers:
            server.close()
        await asyncio.gather(*(server.wait_closed() for server in servers), return_exceptions=True)
        tracker.executor.shutdown(wait=False, cancel_futures=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Stream normalized webcam face boxes over loopback WebSocket.")
    parser.add_argument("--device", default="/dev/video0")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--width", type=int, default=640)
    parser.add_argument("--height", type=int, default=480)
    parser.add_argument("--fps", type=float, default=12.0)
    parser.add_argument("--log-level", default="INFO")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    logging.basicConfig(level=getattr(logging, args.log_level.upper(), logging.INFO), format="%(asctime)s %(levelname)s %(message)s")
    try:
        asyncio.run(run(args))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
