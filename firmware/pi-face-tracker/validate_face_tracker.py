#!/usr/bin/env python3
"""Validate the Devin bot face-tracker WebSocket without recording video."""

from __future__ import annotations

import argparse
import asyncio
import json
import statistics
import time


def validate_message(message: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(message, dict):
        return ["message is not an object"]
    if message.get("v") != 1:
        errors.append("v is not 1")
    if not isinstance(message.get("t"), int):
        errors.append("t is not an integer epoch-ms timestamp")
    frame = message.get("frame")
    if not isinstance(frame, dict) or not isinstance(frame.get("w"), int) or not isinstance(frame.get("h"), int):
        errors.append("frame is not {w:int,h:int}")
    faces = message.get("faces")
    if not isinstance(faces, list):
        errors.append("faces is not a list")
    elif faces:
        for index, face in enumerate(faces):
            if not isinstance(face, dict):
                errors.append(f"faces[{index}] is not an object")
                continue
            for key in ("x", "y", "w", "h", "score"):
                value = face.get(key)
                if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= value <= 1:
                    errors.append(f"faces[{index}].{key} is not normalized 0..1")
    return errors


async def validate(url: str, seconds: float) -> int:
    import websockets

    print(f"connecting to {url}")
    messages = []
    errors = []
    started = time.monotonic()
    async with websockets.connect(url, open_timeout=3) as websocket:
        while time.monotonic() - started < seconds:
            raw = await asyncio.wait_for(websocket.recv(), timeout=max(2.0, seconds))
            try:
                message = json.loads(raw)
            except json.JSONDecodeError as exc:
                errors.append(f"invalid JSON: {exc}")
                continue
            message_errors = validate_message(message)
            errors.extend(message_errors)
            messages.append(message)

    elapsed = time.monotonic() - started
    if not messages:
        print("FAIL: no valid messages received")
        return 1
    if errors:
        print("FAIL: schema errors:")
        for error in errors[:10]:
            print(f"  - {error}")
        return 1

    timestamps = [message["t"] for message in messages]
    intervals = [later - earlier for earlier, later in zip(timestamps, timestamps[1:])]
    frame = messages[-1]["frame"]
    face_counts = [len(message["faces"]) for message in messages]
    mean_interval = statistics.mean(intervals) if intervals else 0
    rate = 1000 / mean_interval if mean_interval else 0

    print("PASS: stream schema valid")
    print(f"  messages: {len(messages)} in {elapsed:.1f}s")
    print(f"  frame: {frame['w']}x{frame['h']}")
    print(f"  rate: {rate:.1f} messages/s")
    print(f"  faces per message: min={min(face_counts)} max={max(face_counts)} latest={face_counts[-1]}")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="ws://localhost:8765/faces")
    parser.add_argument("--seconds", type=float, default=3.0)
    args = parser.parse_args()
    raise SystemExit(asyncio.run(validate(args.url, args.seconds)))


if __name__ == "__main__":
    main()
