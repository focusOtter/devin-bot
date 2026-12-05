"use client";

import { useEffect, useReducer, useRef, useSyncExternalStore } from "react";
import type { CSSProperties } from "react";
import { faceReducer, neutralFace, RESET_AFTER_MS, UPSET_HOLD_MS } from "./expression";
import { FaceDebug } from "./face-debug";
import { faceStreamSource, showsFaceDebug } from "./face-stream";
import { Faceplate } from "./faceplate";
import { showsHousing } from "./housing";
import { isKioskPoke, kioskGeometryStyle } from "./kiosk-geometry";
import { useFaceTracking } from "./use-face-tracking";

function subscribeToLocation(onChange: () => void) {
  window.addEventListener("popstate", onChange);
  return () => window.removeEventListener("popstate", onChange);
}

function squashPressedEye(target: EventTarget) {
  if (!(target instanceof Element) || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  const eye = target.closest(".eye-press");
  if (!eye) return;

  for (const animation of eye.getAnimations()) animation.cancel();
  eye.animate([
    { transform: "scale(1.06, 0.72)", offset: 0.2 },
    { transform: "scale(1)" },
  ], { duration: 185, easing: "ease-out" });
}

export function Eyes() {
  const [face, dispatch] = useReducer(faceReducer, neutralFace);
  const stage = useRef<HTMLSpanElement>(null);
  const search = useSyncExternalStore(
    subscribeToLocation,
    () => window.location.search,
    () => "",
  );
  const housing = showsHousing(search);
  const debug = showsFaceDebug(search);
  const { active, gaze, startTracking, readDiagnostics } = useFaceTracking(debug, housing);

  function poke() {
    const now = performance.now();
    dispatch({ type: "poke", now });
    startTracking(now);
  }

  useEffect(() => {
    if (face.lastPoke === null) return;

    const delay = face.expression === "upset" ? UPSET_HOLD_MS : RESET_AFTER_MS;
    const remaining = face.lastPoke + delay - performance.now();
    const timer = window.setTimeout(() => {
      dispatch({ type: "cooldown", now: performance.now() });
    }, Math.max(0, Math.ceil(remaining)));

    return () => window.clearTimeout(timer);
  }, [face.expression, face.lastPoke]);

  const screen = (
    <button
      className={housing ? "screen" : "screen kiosk"}
      style={housing ? undefined : kioskGeometryStyle as CSSProperties}
      type="button"
      aria-label="Poke Devin"
      data-expression={face.expression}
      data-tracking={active ? "" : undefined}
      onPointerDown={(event) => {
        if (!event.isPrimary || event.button !== 0) return;
        if (!housing) {
          const bounds = stage.current?.getBoundingClientRect();
          if (!bounds || !isKioskPoke(event.clientX, event.clientY, bounds)) return;
        }
        squashPressedEye(event.target);
        poke();
      }}
      onContextMenu={(event) => event.preventDefault()}
      onKeyDown={(event) => {
        if (event.repeat && (event.key === "Enter" || event.key === " ")) event.preventDefault();
      }}
      onClick={(event) => {
        if (event.detail === 0) poke();
      }}
    >
      <span className="stage" aria-hidden="true" ref={stage}>
        {housing && <Faceplate />}
        <span className="face">
          <span className="status-slot"><span className="status-bar" /></span>
          <span className="visor">
            <span className="eye-motion">
              <span className="eye-gaze" style={{ "--gaze-x": gaze.x, "--gaze-y": gaze.y } as CSSProperties}>
                <span className="eye-pair">
                  <span className="eye-press"><span className="eye eye-left" /></span>
                  <span className="eye-press"><span className="eye eye-right" /></span>
                </span>
              </span>
            </span>
          </span>
        </span>
      </span>
    </button>
  );

  const readout = debug ? <FaceDebug source={faceStreamSource(search)} read={readDiagnostics} /> : null;

  return (
    <>
      {screen}
      {readout && (housing ? readout : (
        <div className="stage face-debug-stage" style={kioskGeometryStyle as CSSProperties}>
          {readout}
        </div>
      ))}
    </>
  );
}
