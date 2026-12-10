// The finished video: 3D reel + captions + audio. Layer order as measured: render (with shake and motion blur) →
// captions on top → encode. The audio is one pre-mixed file (voice + music bed), which stops dead where the mix ends.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { CanvasHost } from "./CanvasHost";
import { Captions, type Caption } from "./Captions";

/** screen overlays over a frame range (2026-12-04): "cam" = a porch security-camera HUD (REC light, ticking timestamp, scanlines) */
export type Overlay = { f0: number; f1: number; kind: "cam"; label?: string; start?: string };
export type FinalProps = { shots: Record<string, unknown>; captions: Caption[]; audio?: string; scale?: number; overlays?: Overlay[] };

const CamHud: React.FC<{ o: Overlay }> = ({ o }) => {
  const f = useCurrentFrame(), { width, fps } = useVideoConfig(), u = width / 1080;
  const [h, m, s0] = (o.start ?? "03:12:04").split(":").map(Number), t = s0 + Math.floor((f - o.f0) / fps);
  const ts = `${String(h).padStart(2, "0")}:${String(m + Math.floor(t / 60)).padStart(2, "0")}:${String(t % 60).padStart(2, "0")} AM`;
  const txt: React.CSSProperties = { position: "absolute", fontFamily: "Menlo, Courier New, monospace", fontWeight: 700, fontSize: 44 * u, color: "#f2f2f2", textShadow: `0 0 ${6 * u}px rgba(0,0,0,0.9)`, letterSpacing: 2 * u };
  const corner = (l: boolean, t2: boolean): React.CSSProperties => ({ position: "absolute", width: 80 * u, height: 80 * u, [l ? "left" : "right"]: 50 * u, [t2 ? "top" : "bottom"]: 140 * u, borderColor: "rgba(255,255,255,0.8)", borderStyle: "solid", borderWidth: 0, [t2 ? "borderTopWidth" : "borderBottomWidth"]: 5 * u, [l ? "borderLeftWidth" : "borderRightWidth"]: 5 * u });
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: "repeating-linear-gradient(0deg, rgba(0,0,0,0.16) 0px, rgba(0,0,0,0.16) 2px, rgba(255,255,255,0.03) 3px, rgba(0,0,0,0) 5px)", opacity: 0.9 }} />
      <AbsoluteFill style={{ background: `rgba(255,255,255,${0.02 + ((f * 7919) % 13) / 400})` }} />
      {[corner(true, true), corner(false, true), corner(true, false), corner(false, false)].map((c, i) => <div key={i} style={c} />)}
      <div style={{ ...txt, left: 80 * u, top: 170 * u, display: "flex", alignItems: "center", gap: 16 * u }}>
        <div style={{ width: 30 * u, height: 30 * u, borderRadius: "50%", background: "#ff2a2a", opacity: Math.floor(f / 15) % 2 ? 0.15 : 1, boxShadow: `0 0 ${12 * u}px #ff2a2a` }} />REC
      </div>
      <div style={{ ...txt, right: 80 * u, top: 170 * u, fontSize: 34 * u }}>{o.label ?? "FRONT PORCH"}</div>
      <div style={{ ...txt, left: 80 * u, bottom: 170 * u }}>{ts}</div>
    </AbsoluteFill>
  );
};
const Overlays: React.FC<{ list: Overlay[] }> = ({ list }) => {
  const f = useCurrentFrame();
  return <>{list.filter((o) => f >= o.f0 && f < o.f1).map((o, i) => <CamHud key={i} o={o} />)}</>;
};

export const Final: React.FC<FinalProps> = ({ shots, captions, audio, scale, overlays }) => (
  <AbsoluteFill style={{ background: "#000" }}>
    <CanvasHost program="reel" props={shots} scale={scale} />
    {overlays?.length ? <Overlays list={overlays} /> : null}
    <Captions captions={captions} />
    {audio ? <Audio src={staticFile(audio)} /> : null}
  </AbsoluteFill>
);

/** a single caption over a plain frame or a still: used to check the caption style against the reference */
export const CaptionTest: React.FC<{ word: string; background?: string }> = ({ word, background }) => (
  <AbsoluteFill style={{ background: "#5a5560" }}>
    {background ? <img src={staticFile(background)} style={{ position: "absolute", width: "100%", height: "100%" }} /> : null}
    <Captions captions={[{ w: word, f: 0 }]} />
  </AbsoluteFill>
);
