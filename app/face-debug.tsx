import { useEffect, useEffectEvent, useState } from "react";
import type { useFaceTracking } from "./use-face-tracking";

type ReadDiagnostics = ReturnType<typeof useFaceTracking>["readDiagnostics"];

export function FaceDebug({ source, read }: { source: string; read: ReadDiagnostics }) {
  const [info, setInfo] = useState<ReturnType<ReadDiagnostics> | null>(null);
  const update = useEffectEvent(() => setInfo(read()));

  useEffect(() => {
    const timer = window.setInterval(() => update(), 250);
    return () => window.clearInterval(timer);
  }, []);

  return (
    <aside className="face-debug" aria-label="Face tracking diagnostics">
      <div>Stream: {source}</div>
      {info && <>
        <div>Socket: {source === "off" ? "off" : info.socket} · Last close: {info.closeCode ?? "—"}</div>
        <div>Tracking: {info.active ? `active · ${info.seconds.toFixed(1)} s left` : "idle"}</div>
        <div>Frames: {info.received} · Last age: {info.frameAge === null ? "—" : `${info.frameAge} ms`} · Faces: {info.faceCount ?? "—"}</div>
        <div>Gaze X/Y: {info.gaze.x.toFixed(2)} / {info.gaze.y.toFixed(2)}</div>
      </>}
    </aside>
  );
}
