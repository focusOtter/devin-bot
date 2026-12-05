import { useEffect, useReducer, useRef } from "react";
import { faceStreamSource, subscribeToFaces } from "./face-stream";
import type { FaceStreamEvent } from "./face-stream";
import { faceFreshnessRemaining, followFace, gazeCalibration, gazeForFace, idleTracking, trackingReducer } from "./face-tracking";

export function useFaceTracking(debug: boolean, housing: boolean) {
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
    let holdTimer: number | undefined;
    let followed: ReturnType<typeof followFace> = null;
    const limits = housing ? gazeCalibration.housedLimits : gazeCalibration.kioskLimits;
    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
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
      const now = performance.now();
      const faces = frame && faceFreshnessRemaining(frame, Date.now()) > 0 ? frame.faces : [];
      const next = followFace(followed, faces, now, reducedMotion.matches, limits);
      if (next === followed) return;
      followed = next;
      window.clearTimeout(holdTimer);
      dispatch({ type: "gaze", now, gaze: next?.gaze ?? gazeForFace(null) });
      if (next) {
        holdTimer = window.setTimeout(() => {
          followed = null;
          dispatch({ type: "gaze", now: performance.now(), gaze: gazeForFace(null) });
        }, Math.ceil(next.holdUntil - now));
      }
    }, debug ? observe : undefined);
    return () => {
      unsubscribe();
      window.clearTimeout(holdTimer);
      if (debug) info.socket = "idle";
    };
  }, [active, debug, housing]);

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
