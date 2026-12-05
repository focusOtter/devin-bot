import { describe, expect, it, vi } from "vitest";
import { faceStreamSource, mockFaceFrame, showsFaceDebug, subscribeToFaces } from "./face-stream";
import {
  FACE_MAX_AGE_MS,
  TRACKING_DURATION_MS,
  faceFreshnessRemaining,
  gazeCalibration,
  gazeForFace,
  idleTracking,
  nearestFace,
  parseFaceFrame,
  trackingReducer,
} from "./face-tracking";

const detection = { x: 0.52, y: 0.41, w: 0.18, h: 0.24, score: 0.93 };
const frame = { v: 1 as const, t: 10_000, frame: { w: 640, h: 480 }, faces: [detection] };

describe("face stream", () => {
  it("enables diagnostics only on explicit opt-in", () => {
    expect(showsFaceDebug("?housing=0&faces=mock")).toBe(false);
    expect(showsFaceDebug("?faces-debug=0")).toBe(false);
    expect(showsFaceDebug("?housing=0&faces-debug=1")).toBe(true);
  });

  it("reports mock state and frame messages to diagnostics until unsubscribed", () => {
    vi.useFakeTimers();
    vi.stubGlobal("window", globalThis);
    const observe = vi.fn();
    try {
      const stop = subscribeToFaces("mock", () => {}, observe);
      expect(observe).toHaveBeenNthCalledWith(1, { type: "state", state: "mock" });
      expect(observe).toHaveBeenNthCalledWith(2, {
        type: "message",
        frame: expect.objectContaining({ v: 1, faces: expect.any(Array) }),
      });
      vi.advanceTimersByTime(70);
      expect(observe).toHaveBeenCalledTimes(3);
      stop();
      vi.advanceTimersByTime(70);
      expect(observe).toHaveBeenCalledTimes(3);
    } finally {
      vi.unstubAllGlobals();
      vi.useRealTimers();
    }
  });

  it("chooses the kiosk socket by default, with explicit override, mock, and off modes", () => {
    expect(faceStreamSource("?housing=0")).toBe("ws://localhost:8765/faces");
    expect(faceStreamSource("?faces=wss%3A%2F%2Fexample.com%2Ffaces")).toBe("wss://example.com/faces");
    expect(faceStreamSource("?faces=mock")).toBe("mock");
    expect(faceStreamSource("?faces=off")).toBe("off");
    expect(faceStreamSource("?faces=https://example.com")).toBe("off");
  });

  it("parses versioned position frames including an empty face list", () => {
    expect(parseFaceFrame(JSON.stringify(frame))).toEqual(frame);
    expect(parseFaceFrame(JSON.stringify({ ...frame, faces: [] }))?.faces).toEqual([]);
  });

  it("ignores invalid JSON, incompatible versions, and malformed detections", () => {
    expect(parseFaceFrame(frame)).toBeNull();
    expect(parseFaceFrame("{")).toBeNull();
    for (const invalid of [
      { ...frame, v: 2 },
      { ...frame, t: "10" },
      { ...frame, frame: { w: 640, h: 0 } },
      { ...frame, faces: [null] },
      { ...frame, faces: [{ ...detection, x: 1.1 }] },
      { ...frame, faces: [{ ...detection, w: -0.1 }] },
      { ...frame, faces: [{ ...detection, score: undefined }] },
    ]) {
      expect(parseFaceFrame(JSON.stringify(invalid))).toBeNull();
    }
  });

  it("keeps a frame only for the remainder of its freshness window", () => {
    expect(faceFreshnessRemaining(frame, frame.t + 200)).toBe(FACE_MAX_AGE_MS - 200);
    expect(faceFreshnessRemaining(frame, frame.t + FACE_MAX_AGE_MS)).toBe(0);
    expect(faceFreshnessRemaining(frame, frame.t - 1000)).toBe(FACE_MAX_AGE_MS);
  });

  it("produces valid deterministic mock positions with brief empty frames", () => {
    const mock = (elapsed: number) => parseFaceFrame(JSON.stringify(mockFaceFrame(elapsed, frame.t)));
    expect(mock(0)?.faces).toHaveLength(1);
    expect(mock(1000)?.faces[0]).not.toEqual(mock(0)?.faces[0]);
    expect(mock(7500)?.faces).toEqual([]);
    expect(mock(8200)?.faces).toHaveLength(1);
  });
});

describe("gaze", () => {
  it("picks the largest box area, not the center-most, widest, or highest-confidence box", () => {
    const large = { ...detection, x: 0.2, w: 0.3, h: 0.4, score: 0.8 };
    expect(nearestFace([detection, large, { ...detection, w: 0.6, h: 0.1 }])).toBe(large);
    expect(nearestFace([])).toBeNull();
    expect(nearestFace([{ ...detection, w: 0 }])).toBeNull();
  });

  it("mirrors x, keeps y downward, and accounts for the camera being above and right of the screen center", () => {
    const topRight = gazeForFace({ x: 0.75, y: 0.25 });
    const bottomLeft = gazeForFace({ x: 0.25, y: 0.75 });
    expect(topRight.x).toBeLessThan(0);
    expect(topRight.y).toBeLessThan(0);
    expect(bottomLeft.x).toBeGreaterThan(0);
    expect(bottomLeft.y).toBeGreaterThan(0);
    const lensCenter = gazeForFace({ x: 0.5, y: 0.5 });
    expect(lensCenter.x).toBeGreaterThan(0);
    expect(lensCenter.y).toBeLessThan(0);
  });

  it("clamps edge-of-frame travel and centers if there is no face", () => {
    expect(gazeForFace({ x: 0, y: 0 })).toEqual({ x: gazeCalibration.maxX, y: -gazeCalibration.maxY });
    expect(gazeForFace({ x: 1, y: 1 }).x).toBeGreaterThanOrEqual(-gazeCalibration.maxX);
    expect(Math.abs(gazeForFace({ x: 1, y: 1 }).y)).toBeLessThanOrEqual(gazeCalibration.maxY);
    expect(gazeForFace(null)).toEqual({ x: 0, y: 0 });
  });
});

describe("tracking lifetime", () => {
  it("tracks for twenty seconds from the most recent poke, preserving current gaze when extended", () => {
    const first = trackingReducer(idleTracking, { type: "poke", now: 100 });
    expect(first.until).toBe(100 + TRACKING_DURATION_MS);

    const gaze = { x: 2, y: -1 };
    const focused = trackingReducer(first, { type: "gaze", now: 200, gaze });
    const extended = trackingReducer(focused, { type: "poke", now: 1100 });
    expect(extended).toEqual({ until: 1100 + TRACKING_DURATION_MS, gaze });
    expect(trackingReducer(extended, { type: "expire", now: 100 + TRACKING_DURATION_MS })).toBe(extended);
    expect(trackingReducer(extended, { type: "expire", now: 1100 + TRACKING_DURATION_MS })).toBe(idleTracking);
  });

  it("re-centers for missing faces and ignores frames outside the tracking window", () => {
    const gaze = { x: 2, y: -1 };
    expect(trackingReducer(idleTracking, { type: "gaze", now: 100, gaze })).toBe(idleTracking);
    const started = trackingReducer(idleTracking, { type: "poke", now: 100 });
    const focused = trackingReducer(started, { type: "gaze", now: 200, gaze });
    expect(trackingReducer(focused, { type: "gaze", now: 500, gaze: gazeForFace(null) })).toEqual(started);
    const late = { type: "gaze", now: 100 + TRACKING_DURATION_MS, gaze } as const;
    expect(trackingReducer(started, late)).toBe(started);
    expect(trackingReducer(focused, { type: "poke", now: late.now }).gaze).toEqual({ x: 0, y: 0 });
  });
});
