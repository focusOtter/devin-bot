import { useEffect, useReducer } from "react";
import { faceStreamSource, subscribeToFaces } from "./face-stream";
import { faceFreshnessRemaining, gazeForFace, idleTracking, nearestFace, trackingReducer } from "./face-tracking";

export function useFaceTracking() {
  const [tracking, dispatch] = useReducer(trackingReducer, idleTracking);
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
    });
    return () => {
      unsubscribe();
      window.clearTimeout(staleTimer);
    };
  }, [active]);

  function startTracking(now: number) {
    if (faceStreamSource(window.location.search) !== "off") dispatch({ type: "poke", now });
  }

  return { active, gaze, startTracking };
}
