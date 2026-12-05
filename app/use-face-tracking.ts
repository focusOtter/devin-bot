import { useEffect, useReducer, useRef } from "react";
import { faceStreamSource, subscribeToFaces } from "./face-stream";
import type { FaceStreamEvent } from "./face-stream";
import { faceFreshnessRemaining, gazeForFace, idleTracking, nearestFace, trackingReducer } from "./face-tracking";

export function useFaceTracking(debug: boolean) {
  const [tracking, dispatch] = useReducer(trackingReducer, idleTracking);
  const diagnostics = useRef({
    socket: "idle",
    closeCode: null as number | null,
    received: 0,
    faceCount: null as number | null,
    frameTime: null as number | null,
  });
  const { until, gaze } = tracking;
  const active = until !== null;

  useEffect(() => {
    if (until === null) return;
    let timer: number;
    function expireAt(deadline: number) {
      const now = performance.now();
      if (now >= deadline) {
        dispatch({ type: "expire", now });
      } else {
        timer = window.setTimeout(() => expireAt(deadline), Math.ceil(deadline - now));
      }
    }
    expireAt(until);
    return () => window.clearTimeout(timer);
  }, [until]);

  useEffect(() => {
    if (!active) return;
    let staleTimer: number | undefined;
    const info = diagnostics.current;
    function observe(event: FaceStreamEvent) {
      switch (event.type) {
        case "state":
          info.socket = event.state;
          break;
        case "close":
          info.closeCode = event.code;
          break;
        case "message":
          info.received += 1;
          info.faceCount = event.frame?.faces.length ?? null;
          info.frameTime = event.frame?.t ?? null;
          break;
      }
    }
    const unsubscribe = subscribeToFaces(faceStreamSource(window.location.search), (frame) => {
      window.clearTimeout(staleTimer);
      const remaining = frame ? faceFreshnessRemaining(frame, Date.now()) : 0;
      const face = frame && remaining > 0 ? nearestFace(frame.faces) : null;
      dispatch({ type: "gaze", now: performance.now(), gaze: gazeForFace(face) });
      if (face) {
        staleTimer = window.setTimeout(() => {
          dispatch({ type: "gaze", now: performance.now(), gaze: gazeForFace(null) });
        }, Math.ceil(remaining));
      }
    }, debug ? observe : undefined);
    return () => {
      unsubscribe();
      window.clearTimeout(staleTimer);
      if (debug) info.socket = "idle";
    };
  }, [active, debug]);

  function startTracking(now: number) {
    if (faceStreamSource(window.location.search) !== "off") dispatch({ type: "poke", now });
  }

  function readDiagnostics() {
    const { socket, closeCode, received, faceCount, frameTime } = diagnostics.current;
    return {
      socket,
      closeCode,
      received,
      faceCount,
      frameAge: frameTime === null ? null : Date.now() - frameTime,
      seconds: until === null ? 0 : Math.max(0, (until - performance.now()) / 1000),
      active,
      gaze,
    };
  }

  return { active, gaze, startTracking, readDiagnostics };
}
