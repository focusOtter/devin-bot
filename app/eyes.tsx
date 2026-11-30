"use client";

import { useEffect, useReducer, useSyncExternalStore } from "react";
import { faceReducer, neutralFace, RESET_AFTER_MS, UPSET_HOLD_MS } from "./expression";
import { Faceplate } from "./faceplate";
import { showsHousing } from "./housing";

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
  const housing = useSyncExternalStore(
    subscribeToLocation,
    () => showsHousing(window.location.search),
    () => true,
  );

  function poke() {
    dispatch({ type: "poke", now: performance.now() });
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

  return (
    <button
      className="screen"
      type="button"
      aria-label="Poke Devin"
      data-expression={face.expression}
      onPointerDown={(event) => {
        if (event.isPrimary && event.button === 0) {
          squashPressedEye(event.target);
          poke();
        }
      }}
      onContextMenu={(event) => event.preventDefault()}
      onKeyDown={(event) => {
        if (event.repeat && (event.key === "Enter" || event.key === " ")) event.preventDefault();
      }}
      onClick={(event) => {
        if (event.detail === 0) poke();
      }}
    >
      <span className="stage" aria-hidden="true">
        {housing && <Faceplate />}
        <span className="face">
          <span className="status-bar" />
          <span className="visor">
            <span className="eye-motion">
              <span className="eye-pair">
                <span className="eye-press"><span className="eye eye-left" /></span>
                <span className="eye-press"><span className="eye eye-right" /></span>
              </span>
            </span>
          </span>
        </span>
      </span>
    </button>
  );
}
