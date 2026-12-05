export const TRACKING_DURATION_MS = 20_000;
export const FACE_MAX_AGE_MS = 500;

export const gazeCalibration = {
  horizontalFovDegrees: 55,
  verticalFovDegrees: 42,
  cameraRightCm: 3,
  cameraAboveCm: 9.5,
  viewerDistanceCm: 46,
  horizontalGain: 0.55,
  verticalGain: 0.1,
  housedLimits: { maxX: 7, maxUpAtEdge: 0.5 },
  kioskLimits: { maxX: 9, maxUpAtEdge: 1.4 },
  maxY: 1.75,
  smoothingMs: 150,
  deadband: 0.07,
  faceHoldMs: 1_000,
  minFaceScore: 0.45,
  matchingRadius: 0.16,
  switchAreaRatio: 1.25,
};

type Detection = { x: number; y: number; w: number; h: number; score: number };
export type FaceFrame = { v: 1; t: number; frame: { w: number; h: number }; faces: Detection[] };
type Gaze = { x: number; y: number };

function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function isNormalized(value: unknown): value is number {
  return typeof value === "number" && value >= 0 && value <= 1;
}

function isPixelSize(value: unknown): value is number {
  return typeof value === "number" && Number.isSafeInteger(value) && value > 0;
}

function isDetection(value: unknown): value is Detection {
  return isObject(value)
    && isNormalized(value.x) && isNormalized(value.y)
    && isNormalized(value.w) && isNormalized(value.h)
    && isNormalized(value.score);
}

export function parseFaceFrame(data: unknown): FaceFrame | null {
  if (typeof data !== "string") return null;
  let value: unknown;
  try {
    value = JSON.parse(data);
  } catch {
    return null;
  }
  if (!isObject(value) || value.v !== 1
    || typeof value.t !== "number" || !Number.isFinite(value.t) || value.t < 0
    || !isObject(value.frame) || !isPixelSize(value.frame.w) || !isPixelSize(value.frame.h)
    || !Array.isArray(value.faces) || !value.faces.every(isDetection)) return null;
  return { v: 1, t: value.t, frame: { w: value.frame.w, h: value.frame.h }, faces: value.faces };
}

export function nearestFace(faces: readonly Detection[]): Detection | null {
  let nearest = null;
  let maxArea = 0;
  for (const face of faces) {
    const area = face.w * face.h;
    if (area > maxArea) {
      nearest = face;
      maxArea = area;
    }
  }
  return nearest;
}

function selectFace(faces: readonly Detection[], previous: Detection | null): Detection | null {
  const largest = nearestFace(faces);
  if (!previous || !largest) return largest;

  let match = null;
  let distance = gazeCalibration.matchingRadius ** 2;
  for (const face of faces) {
    if (face.w <= 0 || face.h <= 0) continue;
    const squared = (face.x - previous.x) ** 2 + (face.y - previous.y) ** 2;
    if (squared <= distance) {
      match = face;
      distance = squared;
    }
  }
  if (!match) return null;
  return largest.w * largest.h > match.w * match.h * gazeCalibration.switchAreaRatio ? largest : match;
}

const centerGaze: Gaze = { x: 0, y: 0 };

function cameraSlope(coordinate: number, fov: number) {
  return (2 * coordinate - 1) * Math.tan(fov * Math.PI / 360);
}

function gazeOffset(slope: number, gain: number, limit: number) {
  const offset = Math.atan(slope) * 180 / Math.PI * gain;
  return Math.max(-limit, Math.min(limit, offset));
}

export function gazeForFace(face: Pick<Detection, "x" | "y"> | null, limits = gazeCalibration.housedLimits): Gaze {
  if (!face) return centerGaze;
  const c = gazeCalibration;
  const x = c.cameraRightCm / c.viewerDistanceCm - cameraSlope(face.x, c.horizontalFovDegrees);
  const y = cameraSlope(face.y, c.verticalFovDegrees) - c.cameraAboveCm / c.viewerDistanceCm;
  const offsetX = gazeOffset(x, c.horizontalGain, limits.maxX);
  const maxUp = c.maxY - (c.maxY - limits.maxUpAtEdge) * Math.abs(offsetX) / limits.maxX;
  return { x: offsetX, y: Math.max(-maxUp, gazeOffset(y, c.verticalGain, c.maxY)) };
}

export function faceFreshnessRemaining(frame: FaceFrame, now: number) {
  return Math.max(0, Math.min(FACE_MAX_AGE_MS, frame.t + FACE_MAX_AGE_MS - now));
}

type FaceFollow = { face: Detection | null; gaze: Gaze; lastSeen: number; holdUntil: number };

function smoothGaze(previous: Gaze, target: Gaze, elapsed: number, reducedMotion: boolean): Gaze {
  const { deadband, smoothingMs } = gazeCalibration;
  const alpha = reducedMotion ? 1 : -Math.expm1(-elapsed / smoothingMs);
  function step(current: number, next: number) {
    const delta = next - current;
    return current + Math.sign(delta) * Math.max(0, Math.abs(delta) - deadband) * alpha;
  }
  return { x: step(previous.x, target.x), y: step(previous.y, target.y) };
}

export function followFace(
  previous: FaceFollow | null,
  faces: readonly Detection[],
  now: number,
  reducedMotion = false,
  limits = gazeCalibration.housedLimits,
): FaceFollow | null {
  const retained = previous && now < previous.holdUntil ? previous : null;
  const eligibleFaces = faces.filter((face) => face.score >= gazeCalibration.minFaceScore);
  const face = selectFace(eligibleFaces, retained?.face ?? null);
  if (!face) return retained?.face ? { ...retained, face: null } : retained;
  const { smoothingMs } = gazeCalibration;
  const elapsed = retained ? Math.min(now - retained.lastSeen, smoothingMs) : smoothingMs / 2;
  return {
    face,
    gaze: smoothGaze(retained?.gaze ?? centerGaze, gazeForFace(face, limits), elapsed, reducedMotion),
    lastSeen: now,
    holdUntil: now + gazeCalibration.faceHoldMs,
  };
}

type Tracking = { until: number | null; gaze: Gaze };
type TrackingAction =
  | { type: "poke" | "expire"; now: number }
  | { type: "gaze"; now: number; gaze: Gaze };

export const idleTracking: Tracking = { until: null, gaze: centerGaze };

export function trackingReducer(state: Tracking, action: TrackingAction): Tracking {
  const active = state.until !== null && action.now < state.until;
  switch (action.type) {
    case "poke":
      return {
        until: action.now + TRACKING_DURATION_MS,
        gaze: active ? state.gaze : centerGaze,
      };
    case "expire":
      return active ? state : idleTracking;
    case "gaze":
      if (!active || (state.gaze.x === action.gaze.x && state.gaze.y === action.gaze.y)) return state;
      return { ...state, gaze: action.gaze };
  }
}
