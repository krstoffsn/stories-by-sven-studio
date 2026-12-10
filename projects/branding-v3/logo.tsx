// Branding v3 (2026-12-06): a new original mascot (projects/branding-v3/make_char.py, cut out of a green wall) and a glossy blocky "S" cube logo over the empty neon night town, in the
// over-polished, glowy "AI art" style the user asked for. Separate Remotion entry, so src/ is untouched:
//   npx remotion still projects/branding-v3/logo.tsx Banner out/branding-v3/banner.png   (see README.md here)
import React, { createContext, useContext, useEffect, useState } from "react";
import { AbsoluteFill, Composition, Img, continueRender, delayRender, registerRoot, staticFile } from "remotion";

const FONT = "PoppinsV3";
const NEON = { bg: "#12062e", bokeh: ["#ff4fd8", "#4fb8ff", "#a070ff", "#ffffff"], depth: "#2a0f6a", depthEnd: "#12052e", glow2: "rgba(190,70,255,.6)",
  edge: "drop-shadow(0 0 10px #ffffff) drop-shadow(0 0 28px #4fc8ff) drop-shadow(0 0 60px #ff5ad8)", glowA: "rgba(120,90,255,.55)", glowB: "rgba(255,90,216,.45)",
  glowP: "rgba(110,120,255,.7)", shade: "rgba(30,8,80,.15), rgba(10,2,30,.75)", electricEnd: "#8a3cff", town: "saturate(1.3) brightness(.8)" };
type Pal = typeof NEON;
const BLUE: Pal = { bg: "#030a1e", bokeh: ["#2f8cff", "#4fd0ff", "#9ad8ff", "#ffffff"], depth: "#0a2a6a", depthEnd: "#04102e", glow2: "rgba(47,140,255,.65)",
  edge: "drop-shadow(0 0 10px #ffffff) drop-shadow(0 0 28px #4fc8ff) drop-shadow(0 0 60px #2f8cff)", glowA: "rgba(47,120,255,.5)", glowB: "rgba(60,170,255,.45)",
  glowP: "rgba(47,140,255,.6)", shade: "rgba(4,16,60,.15), rgba(2,6,24,.78)", electricEnd: "#1e5cff",
  town: "grayscale(1) sepia(1) hue-rotate(180deg) saturate(2.6) brightness(.75)" };   // tints the purple town one blue
const Th = createContext<Pal>(NEON);
const useFont = () => {
  const [h] = useState(() => delayRender("font"));
  useEffect(() => {
    const f = new FontFace(FONT, `url(${staticFile("fonts/Poppins-Bold.ttf")})`);
    f.load().then((x) => { document.fonts.add(x); continueRender(h); });
  }, [h]);
};

// deterministic scatter so every render is the same
const rand = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const Sparkle: React.FC<{ x: number; y: number; s: number; c?: string }> = ({ x, y, s, c = "#ffffff" }) => (
  <svg style={{ position: "absolute", left: x - s / 2, top: y - s / 2, width: s, height: s, overflow: "visible", filter: `drop-shadow(0 0 ${s * 0.18}px ${c}) drop-shadow(0 0 ${s * 0.4}px #7ab8ff)` }} viewBox="-50 -50 100 100">
    <path d="M0,-50 C6,-8 8,-6 50,0 C8,6 6,8 0,50 C-6,8 -8,6 -50,0 C-8,-6 -6,-8 0,-50Z" fill={c} />
  </svg>
);

// the logo: a glossy isometric block with a chrome "S" on its face
const Cube: React.FC<{ size: number }> = ({ size }) => {
  const s = size, face: React.CSSProperties = { position: "absolute", width: s, height: s, borderRadius: s * 0.1, backfaceVisibility: "hidden" };
  return (
    <div style={{ width: s * 1.7, height: s * 1.7, perspective: s * 6, display: "flex", alignItems: "center", justifyContent: "center", filter: `drop-shadow(0 0 ${s * 0.12}px #3aa0ff) drop-shadow(0 0 ${s * 0.35}px #a040ff)` }}>
      <div style={{ position: "relative", width: s, height: s, transformStyle: "preserve-3d", transform: "rotateX(-24deg) rotateY(-36deg)" }}>
        <div style={{ ...face, transform: `translateZ(${s / 2}px)`, background: "linear-gradient(150deg,#7fe7ff 0%,#2f8cff 42%,#5a2cff 78%,#c040ff 100%)", boxShadow: `inset 0 0 ${s * 0.08}px rgba(255,255,255,.9)`, display: "flex", alignItems: "center", justifyContent: "center", overflow: "hidden" }}>
          <div style={{ position: "absolute", left: "-20%", top: "-60%", width: "140%", height: "90%", background: "linear-gradient(180deg,rgba(255,255,255,.75),rgba(255,255,255,0))", transform: "rotate(-14deg)", borderRadius: "50%" }} />
          <span style={{ position: "relative", fontFamily: FONT, fontSize: s * 0.82, lineHeight: 1, marginTop: s * 0.08, color: "#ffffff", WebkitTextStroke: `${s * 0.025}px #1a0a4a`, textShadow: `0 ${s * 0.03}px 0 #1a0a4a, 0 0 ${s * 0.1}px #b8f0ff` }}>S</span>
        </div>
        <div style={{ ...face, transform: `rotateY(90deg) translateZ(${s / 2}px)`, background: "linear-gradient(160deg,#3a5cff,#3a1a9a 70%,#24105e)" }} />
        <div style={{ ...face, transform: `rotateX(90deg) translateZ(${s / 2}px)`, background: "linear-gradient(135deg,#ffffff,#bfe8ff 45%,#7ab0ff)" }} />
      </div>
    </div>
  );
};

const Rays: React.FC<{ cx: number; cy: number; r: number; o?: number }> = ({ cx, cy, r, o = 0.5 }) => (
  <div style={{ position: "absolute", left: cx - r, top: cy - r, width: r * 2, height: r * 2, borderRadius: "50%", opacity: o, mixBlendMode: "screen",
    background: "repeating-conic-gradient(from 0deg, rgba(160,200,255,.55) 0deg 4deg, rgba(0,0,0,0) 4deg 15deg)",
    WebkitMaskImage: "radial-gradient(circle, #000 0%, rgba(0,0,0,.6) 35%, transparent 70%)" }} />
);
const Glow: React.FC<{ cx: number; cy: number; r: number; c: string }> = ({ cx, cy, r, c }) => (
  <div style={{ position: "absolute", left: cx - r, top: cy - r, width: r * 2, height: r * 2, borderRadius: "50%", background: `radial-gradient(circle, ${c} 0%, transparent 70%)`, mixBlendMode: "screen" }} />
);
const Bokeh: React.FC<{ n: number; w: number; h: number; seed: number }> = ({ n, w, h, seed }) => { const t = useContext(Th); return (
  <>{Array.from({ length: n }, (_, i) => { const r = 20 + rand(seed + i * 3) * 70; const c = t.bokeh[i % 4];
    return <div key={i} style={{ position: "absolute", left: rand(seed + i) * w - r, top: rand(seed + i * 7) * h - r, width: r * 2, height: r * 2, borderRadius: "50%", background: `radial-gradient(circle, ${c} 0%, ${c}55 45%, transparent 70%)`, opacity: 0.35, filter: "blur(4px)", mixBlendMode: "screen" }} />; })}</>
); };

// title: an extruded dark back layer plus a gradient-filled front layer (a clipped gradient cannot carry its own shadow)
const Title: React.FC<{ text: string; size: number; grad: string }> = ({ text, size, grad }) => {
  const t = useContext(Th);
  const base: React.CSSProperties = { fontFamily: FONT, fontSize: size, lineHeight: 1, letterSpacing: size * 0.01, whiteSpace: "nowrap" };
  const depth = Array.from({ length: 10 }, (_, i) => `0 ${(i + 1) * size * 0.012}px 0 ${i < 9 ? t.depth : t.depthEnd}`).join(",");
  return (
    <div style={{ position: "relative", filter: `drop-shadow(0 0 ${size * 0.12}px rgba(90,170,255,.85)) drop-shadow(0 0 ${size * 0.3}px ${t.glow2})` }}>
      <div style={{ ...base, color: t.depth, WebkitTextStroke: `${size * 0.07}px #ffffff`, textShadow: depth }}>{text}</div>
      <div style={{ ...base, position: "absolute", inset: 0, background: grad, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }}>{text}</div>
      <div style={{ ...base, position: "absolute", inset: 0, background: "linear-gradient(180deg,rgba(255,255,255,.85) 0%,rgba(255,255,255,0) 45%)", WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }}>{text}</div>
    </div>
  );
};
const CHROME = "linear-gradient(180deg,#ffffff 0%,#dfe9ff 45%,#8aa4d8 55%,#ffffff 100%)";
const electric = (t: Pal) => `linear-gradient(180deg,#e8fbff 0%,#5fd6ff 35%,#2f8cff 60%,${t.electricEnd} 100%)`;

const Town: React.FC<{ blur: number }> = ({ blur }) => { const t = useContext(Th); return (
  <Img src={staticFile("branding-v3/town.png")} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", filter: `blur(${blur}px) ${t.town}` }} />
); };
const sparkles = (n: number, w: number, h: number, seed: number, min: number, max: number) =>
  Array.from({ length: n }, (_, i) => <Sparkle key={i} x={rand(seed + i * 5) * w} y={rand(seed + i * 11) * h} s={min + rand(seed + i * 13) * (max - min)} c={i % 3 ? "#ffffff" : "#bfe6ff"} />);

// 2560 x 1440. Everything that matters sits in the 1546 x 423 band every device shows (x 507-2053, y 508-931)
const Banner: React.FC<P> = ({ dir, blue }) => { useFont(); const t = blue ? BLUE : NEON; return (
  <Th.Provider value={t}><AbsoluteFill style={{ background: t.bg, overflow: "hidden" }}>
    <Town blur={5} />
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 55% 40% at 50% 50%, ${t.shade})` }} />
    <Bokeh n={36} w={2560} h={1440} seed={3} />
    <Rays cx={1600} cy={680} r={1150} o={0.45} />
    <Glow cx={970} cy={720} r={620} c={t.glowA} />
    <Glow cx={1830} cy={660} r={600} c={t.glowB} />
    <Img src={staticFile(`${dir}/char_banner.png`)} style={{ position: "absolute", left: 1090, top: 360, width: 1100, height: 1100, filter: t.edge }} />
    <div style={{ position: "absolute", left: 560, top: 508, width: 820, height: 423, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 4 }}>
      <Title text="STORIES BY" size={104} grad={CHROME} />
      <Title text="SVEN" size={208} grad={electric(t)} />
    </div>
    {sparkles(26, 2560, 1440, 9, 18, 60)}
    <Sparkle x={1265} y={575} s={110} /><Sparkle x={2010} y={560} s={90} c="#d8f0ff" /><Sparkle x={640} y={560} s={70} />
  </AbsoluteFill></Th.Provider>
); };

// v5 banner (2026-12-06, the user: "use the banner for v2 and improve it"): the approved v2 night-pier render, graded
// a little punchier, with the glossy blue title, a glow behind it and behind the lantern, a few sparkles in the sky
const BannerPier: React.FC = () => { useFont(); const t = BLUE; return (
  <Th.Provider value={t}><AbsoluteFill style={{ background: t.bg, overflow: "hidden" }}>
    <Img src={staticFile("branding-v5/pier.png")} style={{ position: "absolute", width: "100%", height: "100%" }} />   {/* graded by ffmpeg: a CSS filter here posterized it */}
    <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(2,6,24,.55) 0%, rgba(2,6,24,.25) 45%, rgba(2,6,24,0) 60%)" }} />
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 70% at 55% 50%, rgba(0,0,0,0) 55%, rgba(2,4,16,.55) 100%)" }} />
    <Rays cx={930} cy={720} r={900} o={0.22} />
    <Glow cx={930} cy={720} r={560} c="rgba(47,120,255,.45)" />
    <Glow cx={1465} cy={1010} r={260} c="rgba(70,180,255,.55)" />
    <Glow cx={1755} cy={715} r={300} c="rgba(140,190,255,.28)" />
    <div style={{ position: "absolute", left: 520, top: 508, width: 820, height: 423, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 4 }}>
      <Title text="STORIES BY" size={104} grad={CHROME} />
      <Title text="SVEN" size={208} grad={electric(t)} />
    </div>
    {sparkles(14, 2560, 560, 31, 16, 44)}
    <Sparkle x={1330} y={585} s={100} /><Sparkle x={600} y={575} s={70} c="#d8f0ff" /><Sparkle x={1505} y={930} s={70} />
  </AbsoluteFill></Th.Provider>
); };

// 800 x 800, shown as a circle: the cube alone, big, on the blurred town and a light burst
const Profile: React.FC<P> = ({ dir, blue }) => { useFont(); const t = blue ? BLUE : NEON; return (
  <Th.Provider value={t}><AbsoluteFill style={{ background: t.bg, overflow: "hidden" }}>
    <Img src={staticFile("branding-v3/town.png")} style={{ position: "absolute", left: -1100, top: -250, width: 2560, height: 1440, filter: blue ? `blur(10px) ${t.town}` : "blur(10px) saturate(1.4) brightness(.7)" }} />
    <Bokeh n={14} w={800} h={800} seed={21} />
    <Rays cx={400} cy={410} r={560} o={0.55} />
    <Glow cx={400} cy={410} r={380} c={t.glowP} />
    <Img src={staticFile(`${dir}/char_avatar.png`)} style={{ position: "absolute", left: -110, top: 30, width: 1020, height: 1020, filter: t.edge }} />
    <Sparkle x={640} y={150} s={110} /><Sparkle x={150} y={560} s={70} c="#d8f0ff" /><Sparkle x={170} y={190} s={50} />
  </AbsoluteFill></Th.Provider>
); };

// rendered at 600 x 600 on transparent, scaled to 150 by finish.sh
const Watermark: React.FC<P> = ({ dir, blue }) => { useFont(); const t = blue ? BLUE : NEON; return (
  <AbsoluteFill>
    <Img src={staticFile(`${dir}/char_avatar.png`)} style={{ position: "absolute", left: -195, top: -50, width: 990, height: 990, filter: t.edge,
      WebkitMaskImage: "linear-gradient(180deg,#000 78%,transparent 92%)" }} />
    <Sparkle x={520} y={90} s={80} />
  </AbsoluteFill>
); };


// Shorts covers (2026-12-07): a clean frame from the video (public/covers/<name>.png, rendered without captions) plus
// two short lines in the banner's glossy title style. top = y of the text block, so it never covers a face.
const GRADS: Record<string, string> = { chrome: CHROME, blue: electric(BLUE), red: "linear-gradient(180deg,#fff0ee 0%,#ff8a7a 35%,#ff3b30 60%,#b0102a 100%)" };
type CoverP = { img: string; lines: [string, string]; top: number; grad?: string; shift?: number };   // shift: push the frame down (px) to free the top for text
const Cover: React.FC<CoverP> = ({ img, lines, top, grad = "blue", shift = 0 }) => { useFont(); const fit = (t: string, max: number) => Math.min(max, 1000 / (t.length * 0.64));
  const band = top < 960 ? `linear-gradient(180deg, #02061a 0px, #02061a ${shift}px, rgba(2,6,24,.55) ${shift + 60}px, rgba(2,6,24,0) ${Math.max(860, shift + 520)}px)` : "linear-gradient(0deg, rgba(2,6,24,.6) 0%, rgba(2,6,24,0) 45%)";
  return (
  <Th.Provider value={BLUE}><AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    <Img src={staticFile(`covers/${img}.png`)} style={{ position: "absolute", left: 0, top: shift, width: 1080, height: 1920 }} />
    <AbsoluteFill style={{ background: band }} />
    <div style={{ position: "absolute", left: 0, right: 0, top, display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
      <Title text={lines[0]} size={fit(lines[0], 150)} grad={CHROME} />
      <Title text={lines[1]} size={fit(lines[1], 210)} grad={GRADS[grad]} />
    </div>
  </AbsoluteFill></Th.Provider>
); };

// dir: which mascot cut-outs to use (public/branding-v3 = new mascot, public/branding-v4 = v2 Sven); the town is shared
// blue: the v5 blue palette instead of the neon purple / pink
type P = { dir: string; blue?: boolean };
const Root: React.FC = () => (
  <>
    <Composition id="Banner" component={Banner} defaultProps={{ dir: "branding-v3" }} width={2560} height={1440} fps={30} durationInFrames={1} />
    <Composition id="Profile" component={Profile} defaultProps={{ dir: "branding-v3" }} width={800} height={800} fps={30} durationInFrames={1} />
    <Composition id="BannerPier" component={BannerPier} width={2560} height={1440} fps={30} durationInFrames={1} />
    <Composition id="Cover" component={Cover} defaultProps={{ img: "love-counter", lines: ["HE'S A", "ZERO"], top: 1250 } as CoverP} width={1080} height={1920} fps={30} durationInFrames={1} />
    <Composition id="Watermark" component={Watermark} defaultProps={{ dir: "branding-v3" }} width={600} height={600} fps={30} durationInFrames={1} />
  </>
);
registerRoot(Root);
