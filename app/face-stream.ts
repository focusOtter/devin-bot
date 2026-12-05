import { parseFaceFrame } from "./face-tracking";
import type { FaceFrame } from "./face-tracking";

const DEFAULT_FACE_URL = "ws://localhost:8765/faces";
const MOCK_FRAME_MS = 1000 / 15;
const MAX_RETRY_MS = 10_000;

export type FaceStreamEvent =
  | { type: "state"; state: "connecting" | "open" | "retrying" | "mock" | "unavailable" }
  | { type: "close"; code: number }
  | { type: "message"; frame: FaceFrame | null };

export function showsFaceDebug(search: string) {
  return new URLSearchParams(search).get("faces-debug") === "1";
}

export function faceStreamSource(search: string) {
  const source = new URLSearchParams(search).get("faces") ?? DEFAULT_FACE_URL;
  if (source === "mock" || source === "off") return source;
  try {
    const url = new URL(source);
    if (url.protocol === "ws:" || url.protocol === "wss:") return url.href;
  } catch {
    return "off";
  }
  return "off";
}

export function mockFaceFrame(elapsed: number, now: number): FaceFrame {
  const phase = elapsed / 1000;
  return {
    v: 1,
    t: now,
    frame: { w: 640, h: 480 },
    faces: phase % 8 < 7.2 ? [{
      x: 0.5 + 0.42 * Math.sin(phase * Math.PI / 2.8),
      y: 0.55 + 0.35 * Math.sin(phase * Math.PI / 3.7),
      w: 0.22,
      h: 0.3,
      score: 0.98,
    }] : [],
  };
}

export function subscribeToFaces(
  source: string,
  onFrame: (frame: FaceFrame | null) => void,
  observe?: (event: FaceStreamEvent) => void,
) {
  function receive(data: unknown) {
    const frame = parseFaceFrame(data);
    observe?.({ type: "message", frame });
    if (!frame) return;
    onFrame(frame);
    return true;
  }

  if (source === "off") return () => {};

  if (source === "mock") {
    observe?.({ type: "state", state: "mock" });
    const start = performance.now();
    function emit() {
      receive(JSON.stringify(mockFaceFrame(performance.now() - start, Date.now())));
    }
    emit();
    const timer = window.setInterval(emit, MOCK_FRAME_MS);
    return () => window.clearInterval(timer);
  }

  let socket: WebSocket | undefined;
  let reconnectTimer: number | undefined;
  let retryDelay = 1000;
  let stopped = false;

  function connect() {
    observe?.({ type: "state", state: "connecting" });
    let connection: WebSocket;
    try {
      connection = new WebSocket(source);
    } catch {
      observe?.({ type: "state", state: "unavailable" });
      return;
    }
    socket = connection;
    if (observe) connection.onopen = () => {
      if (!stopped) observe({ type: "state", state: "open" });
    };
    connection.onmessage = ({ data }) => {
      if (!stopped && receive(data)) retryDelay = 1000;
    };
    connection.onclose = ({ code }) => {
      observe?.({ type: "close", code });
      if (stopped) return;
      observe?.({ type: "state", state: "retrying" });
      onFrame(null);
      reconnectTimer = window.setTimeout(connect, retryDelay);
      retryDelay = Math.min(retryDelay * 2, MAX_RETRY_MS);
    };
  }

  connect();
  return () => {
    stopped = true;
    window.clearTimeout(reconnectTimer);
    socket?.close();
  };
}
