// Clothing is flat print on the boxes: canvas textures for the torso front, torso sides/back, sleeves and legs.
import * as THREE from "three";
import { drawFace, EXPRESSIONS, faceKey, type FaceOpts, type FaceStyle } from "./faces";

export type TorsoPrint =
  | { kind: "plain"; color: string }
  | { kind: "varsity"; color: string; strip: string; trim?: string } // open jacket over a tee: strip = tee colour
  | { kind: "stripes"; color: string; color2: string; bands?: number }
  | { kind: "plaid"; color: string; color2: string }
  | { kind: "coat"; color: string; trim: string } // buttoned, belted coat with a collar and pockets: trim = buttons, belt, seams
  // modern wear (2026-12-03): every kind keeps "color" as its main cloth colour
  | { kind: "hoodie"; color: string; trim?: string } // kangaroo pocket, drawstrings, ribbed hem; a hood mesh sits behind the neck
  | { kind: "zipJacket"; color: string; inner: string; trim?: string } // open zip jacket over a tee
  | { kind: "blazer"; color: string; shirt: string; tie?: string; pin?: string }
  | { kind: "buttonShirt"; color: string; check?: string; collar?: string }
  | { kind: "graphicTee"; color: string; ink: string; motif: "wave" | "sun" | "star" | "anchor" | "bolt" | "heart" }
  | { kind: "cardigan"; color: string; inner: string; trim?: string }
  | { kind: "puffer"; color: string; inner?: string }
  | { kind: "windbreaker"; color: string; color2: string; inner?: string; innerStripe?: string }
  | { kind: "tracksuit"; color: string; stripe: string; inner?: string }
  | { kind: "scrubs"; color: string }
  // 2026-12-06: dungarees over a tee (inner = tee, also the sleeves), a quilted vest over a top (inner = top and
  // sleeves), a numbered sports jersey (color2 = trim and number), an open flannel over a tee (color2 = check, inner = tee)
  | { kind: "overalls"; color: string; inner: string; button?: string }
  | { kind: "vest"; color: string; inner: string }
  | { kind: "jersey"; color: string; color2: string; number: number }
  | { kind: "flannel"; color: string; color2: string; inner: string };

export type Outfit = {
  torso: TorsoPrint;
  sleeves?: { color: string; length?: number; cuff?: string }; // length 0..1 of the arm covered (default 1); cuff = varsity-style striped cuff colour
  legs: {
    color: string; length?: number; shoes?: string; // length < 1 = shorts (rest is skin)
    style?: "jeans" | "chinos" | "joggers" | "slacks" | "skirt" | "pajama" | "cargo"; tights?: string;
    shoeStyle?: "sneaker" | "boot" | "loafer" | "flat" | "slides" | "hightop"; sole?: string; accent?: string; // a 3D shoe instead of the painted band
    mud?: boolean; // dried mud on shoes and hems (the story clue)
  };
};

const cache = new Map<string, THREE.Texture>();
const tex = (key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  let t = cache.get(key);
  if (!t) {
    const c = document.createElement("canvas");
    c.width = w; c.height = h;
    draw(c.getContext("2d")!);
    t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    cache.set(key, t);
  }
  return t;
};

const hem = (g: CanvasRenderingContext2D, S: number, trim: string, u0 = 0, u1 = 1) => {
  g.fillStyle = trim;
  g.fillRect(u0 * S, 0.935 * S, (u1 - u0) * S, 0.012 * S);
  g.fillRect(u0 * S, 0.968 * S, (u1 - u0) * S, 0.012 * S);
};

const body = (g: CanvasRenderingContext2D, S: number, p: TorsoPrint) => {
  g.fillStyle = p.color; g.fillRect(0, 0, S, S);
  if (p.kind === "stripes") {
    const n = p.bands ?? 7; g.fillStyle = p.color2;
    for (let i = 0; i < n; i++) g.fillRect(0, ((i * 2 + 1) / (n * 2)) * S, S, S / (n * 2));
  }
  if (p.kind === "buttonShirt" && p.check) {
    g.fillStyle = p.check; g.globalAlpha = 0.45;
    for (let i = 0; i < 8; i++) { g.fillRect(((i * 2 + 1) / 16) * S, 0, S / 24, S); g.fillRect(0, ((i * 2 + 1) / 16) * S, S, S / 24); }
    g.globalAlpha = 1;
  }
  if (p.kind === "puffer") { g.fillStyle = "rgba(0,0,0,0.25)"; for (let i = 1; i < 6; i++) g.fillRect(0, (i / 6) * S - 0.008 * S, S, 0.016 * S); }
  if (p.kind === "flannel") {
    g.fillStyle = p.color2; g.globalAlpha = 0.5;
    for (let i = 0; i < 6; i++) { g.fillRect(((i * 2 + 1) / 12) * S, 0, S / 16, S); g.fillRect(0, ((i * 2 + 1) / 12) * S, S, S / 16); }
    g.globalAlpha = 0.3; for (let i = 0; i < 12; i++) { g.fillRect(((i + 0.5) / 12) * S, 0, S / 90, S); g.fillRect(0, ((i + 0.5) / 12) * S, S, S / 90); }
    g.globalAlpha = 1;
  }
  if (p.kind === "jersey") { g.fillStyle = p.color2; g.fillRect(0, 0.06 * S, 0.06 * S, 0.94 * S); g.fillRect(0.94 * S, 0.06 * S, 0.06 * S, 0.94 * S); }
  if (p.kind === "plaid") {
    g.fillStyle = p.color2; g.globalAlpha = 0.55;
    for (let i = 0; i < 4; i++) { g.fillRect(((i * 2 + 1) / 8) * S, 0, S / 8, S); g.fillRect(0, ((i * 2 + 1) / 8) * S, S, S / 8); }
    g.globalAlpha = 1;
  }
};

const R = (g: CanvasRenderingContext2D, c: string, x: number, y: number, w: number, h: number, S: number) => { g.fillStyle = c; g.fillRect(x * S, y * S, w * S, h * S); };
const stitch = (g: CanvasRenderingContext2D, S: number, pts: [number, number][], c = "rgba(255,255,255,0.35)") => {
  g.save(); g.strokeStyle = c; g.lineWidth = 0.007 * S; g.setLineDash([0.018 * S, 0.014 * S]); g.beginPath();
  pts.forEach(([x, y], i) => (i ? g.lineTo(x * S, y * S) : g.moveTo(x * S, y * S))); g.stroke(); g.restore();
};
/** soft cloth folds: drag lines from the armpits and a crease above the hem, so tops read as fabric */
const folds = (g: CanvasRenderingContext2D, S: number) => {
  g.save(); g.lineCap = "round";
  for (const [x0, x1] of [[0.02, 0.3], [0.98, 0.7]]) {
    for (const [dy, a] of [[0.12, 0.13], [0.22, 0.09]]) {
      g.strokeStyle = `rgba(0,0,0,${a})`; g.lineWidth = 0.022 * S; g.beginPath(); g.moveTo(x0 * S, dy * S); g.quadraticCurveTo(((x0 + x1) / 2) * S, (dy + 0.12) * S, x1 * S, (dy + 0.2) * S); g.stroke();
      g.strokeStyle = `rgba(255,255,255,${a * 0.7})`; g.lineWidth = 0.01 * S; g.beginPath(); g.moveTo(x0 * S, (dy - 0.02) * S); g.quadraticCurveTo(((x0 + x1) / 2) * S, (dy + 0.1) * S, x1 * S, (dy + 0.18) * S); g.stroke();
    }
  }
  const sh = g.createLinearGradient(0, 0, S, 0); sh.addColorStop(0, "rgba(0,0,0,0.12)"); sh.addColorStop(0.2, "rgba(0,0,0,0)"); sh.addColorStop(0.8, "rgba(0,0,0,0)"); sh.addColorStop(1, "rgba(0,0,0,0.12)");
  g.fillStyle = sh; g.fillRect(0, 0, S, S);
  g.restore();
};
const rib = (g: CanvasRenderingContext2D, S: number, c: string, y0: number, h: number) => {
  R(g, c, 0, y0, 1, h, S); g.fillStyle = "rgba(0,0,0,0.18)"; for (let x = 0; x < 1; x += 0.03) g.fillRect(x * S, y0 * S, 0.012 * S, h * S);
};
const shade = (c: string, k: number) => { const col = new THREE.Color(c); col.offsetHSL(0, 0, k); return "#" + col.getHexString(); };
const motif = (g: CanvasRenderingContext2D, S: number, m: string, ink: string) => {
  g.save(); g.translate(0.5 * S, 0.45 * S); g.fillStyle = ink; g.strokeStyle = ink; g.lineWidth = 0.035 * S; g.lineCap = "round"; g.lineJoin = "round";
  const P = (u: number) => u * S;
  if (m === "wave") { for (let k = 0; k < 3; k++) { g.beginPath(); for (let i = 0; i <= 20; i++) { const x = -0.2 + i * 0.02, y = -0.08 + k * 0.08 + Math.sin(i * 0.7) * 0.025; i ? g.lineTo(P(x), P(y)) : g.moveTo(P(x), P(y)); } g.stroke(); } }
  if (m === "sun") { g.beginPath(); g.arc(0, P(0.02), P(0.09), Math.PI, 0); g.fill(); for (let i = 0; i < 7; i++) { const a = Math.PI + (i * Math.PI) / 6; g.beginPath(); g.moveTo(Math.cos(a) * P(0.12), P(0.02) + Math.sin(a) * P(0.12)); g.lineTo(Math.cos(a) * P(0.19), P(0.02) + Math.sin(a) * P(0.19)); g.stroke(); } g.fillRect(P(-0.22), P(0.05), P(0.44), P(0.03)); }
  if (m === "star") { g.beginPath(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 0.07 : 0.17, a = -Math.PI / 2 + (i * Math.PI) / 5; g.lineTo(Math.cos(a) * P(r), Math.sin(a) * P(r)); } g.closePath(); g.fill(); }
  if (m === "anchor") { g.beginPath(); g.moveTo(0, P(-0.14)); g.lineTo(0, P(0.14)); g.stroke(); g.beginPath(); g.arc(0, P(0.02), P(0.12), 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); g.beginPath(); g.moveTo(P(-0.08), P(-0.07)); g.lineTo(P(0.08), P(-0.07)); g.stroke(); g.beginPath(); g.arc(0, P(-0.17), P(0.035), 0, Math.PI * 2); g.stroke(); }
  if (m === "bolt") { g.beginPath(); [[0.04, -0.18], [-0.08, 0.02], [0, 0.02], [-0.04, 0.18], [0.09, -0.03], [0.01, -0.03]].forEach(([x, y], i) => (i ? g.lineTo(P(x), P(y)) : g.moveTo(P(x), P(y)))); g.closePath(); g.fill(); }
  if (m === "heart") { g.beginPath(); g.moveTo(0, P(0.13)); g.bezierCurveTo(P(-0.22), P(-0.02), P(-0.1), P(-0.18), 0, P(-0.06)); g.bezierCurveTo(P(0.1), P(-0.18), P(0.22), P(-0.02), 0, P(0.13)); g.fill(); }
  g.restore();
};

const modernFront = (g: CanvasRenderingContext2D, S: number, p: TorsoPrint) => {
  const dark = "rgba(0,0,0,0.3)", light = "rgba(255,255,255,0.2)";
  switch (p.kind) {
    case "hoodie": {
      const t = p.trim ?? shade(p.color, -0.1);
      g.fillStyle = shade(p.color, -0.12); g.beginPath(); g.ellipse(0.5 * S, 0, 0.3 * S, 0.12 * S, 0, 0, Math.PI); g.fill(); // hood opening
      g.strokeStyle = t; g.lineWidth = 0.022 * S; for (const x of [0.43, 0.57]) { g.beginPath(); g.moveTo(x * S, 0.1 * S); g.quadraticCurveTo((x + (x < 0.5 ? -0.02 : 0.02)) * S, 0.25 * S, x * S, 0.36 * S); g.stroke(); }
      g.fillStyle = "#e8e4dc"; for (const x of [0.43, 0.57]) g.fillRect((x - 0.012) * S, 0.36 * S, 0.024 * S, 0.04 * S);
      g.fillStyle = shade(p.color, -0.05); g.beginPath(); g.moveTo(0.22 * S, 0.88 * S); g.lineTo(0.3 * S, 0.6 * S); g.lineTo(0.7 * S, 0.6 * S); g.lineTo(0.78 * S, 0.88 * S); g.closePath(); g.fill(); // kangaroo pocket
      stitch(g, S, [[0.22, 0.88], [0.3, 0.6], [0.7, 0.6], [0.78, 0.88]]);
      g.strokeStyle = dark; g.lineWidth = 0.012 * S; g.beginPath(); g.moveTo(0.3 * S, 0.6 * S); g.lineTo(0.22 * S, 0.88 * S); g.moveTo(0.7 * S, 0.6 * S); g.lineTo(0.78 * S, 0.88 * S); g.stroke();
      rib(g, S, shade(p.color, -0.08), 0.9, 0.1); break;
    }
    case "zipJacket": case "cardigan": {
      const t = p.trim ?? shade(p.color, -0.15);
      R(g, p.inner, 0.36, 0, 0.28, 1, S); g.fillStyle = "rgba(0,0,0,0.25)"; g.beginPath(); g.ellipse(0.5 * S, 0, 0.12 * S, 0.06 * S, 0, 0, Math.PI); g.fill();
      for (const x of [0.36, 0.64]) { g.fillStyle = dark; g.fillRect((x - 0.01) * S, 0, 0.02 * S, S); }
      if (p.kind === "zipJacket") {
        R(g, "#c8c8cc", 0.345, 0, 0.012, 0.9, S); R(g, "#c8c8cc", 0.643, 0, 0.012, 0.9, S); R(g, "#d8d8dc", 0.33, 0.42, 0.03, 0.06, S); // zipper teeth and pull
        g.fillStyle = light; g.beginPath(); g.moveTo(0.36 * S, 0); g.lineTo(0.24 * S, 0); g.lineTo(0.36 * S, 0.14 * S); g.fill(); g.beginPath(); g.moveTo(0.64 * S, 0); g.lineTo(0.76 * S, 0); g.lineTo(0.64 * S, 0.14 * S); g.fill(); // collar
        stitch(g, S, [[0.08, 0.52], [0.22, 0.52], [0.26, 0.82]]); stitch(g, S, [[0.92, 0.52], [0.78, 0.52], [0.74, 0.82]]); // welt pockets
        R(g, t, 0, 0.92, 0.36, 0.08, S); R(g, t, 0.64, 0.92, 0.36, 0.08, S);
        stitch(g, S, [[0.0, 0.3], [0.33, 0.3]]); stitch(g, S, [[0.67, 0.3], [1, 0.3]]);
      } else {
        g.fillStyle = t; for (const v of [0.3, 0.45, 0.6, 0.75]) { g.beginPath(); g.arc(0.38 * S, v * S, 0.018 * S, 0, Math.PI * 2); g.fill(); }
        g.fillStyle = "rgba(0,0,0,0.12)"; for (let x = 0; x < 1; x += 0.045) { if (x > 0.34 && x < 0.66) continue; g.fillRect(x * S, 0, 0.012 * S, S); } // knit ribs
        rib(g, S, t, 0.9, 0.1); R(g, p.inner, 0.36, 0.9, 0.28, 0.1, S);
        for (const u of [0.1, 0.7]) { R(g, "rgba(0,0,0,0.15)", u, 0.62, 0.2, 0.18, S); stitch(g, S, [[u, 0.62], [u + 0.2, 0.62]]); }
      }
      break;
    }
    case "blazer": {
      R(g, p.shirt, 0.34, 0, 0.32, 0.62, S);
      if (p.tie) { g.fillStyle = p.tie; g.beginPath(); g.moveTo(0.47 * S, 0.06 * S); g.lineTo(0.53 * S, 0.06 * S); g.lineTo(0.55 * S, 0.5 * S); g.lineTo(0.5 * S, 0.58 * S); g.lineTo(0.45 * S, 0.5 * S); g.closePath(); g.fill(); g.fillStyle = shade(p.tie, -0.1); g.fillRect(0.465 * S, 0.0, 0.07 * S, 0.07 * S); }
      g.fillStyle = shade(p.shirt, -0.08); g.beginPath(); g.moveTo(0.38 * S, 0); g.lineTo(0.47 * S, 0.1 * S); g.lineTo(0.44 * S, 0); g.fill(); g.beginPath(); g.moveTo(0.62 * S, 0); g.lineTo(0.53 * S, 0.1 * S); g.lineTo(0.56 * S, 0); g.fill();
      const lap = shade(p.color, -0.06);
      for (const sx of [-1, 1]) { g.fillStyle = lap; g.beginPath(); g.moveTo((0.5 + sx * 0.16) * S, 0); g.lineTo((0.5 + sx * 0.3) * S, 0); g.lineTo((0.5 + sx * 0.2) * S, 0.22 * S); g.lineTo((0.5 + sx * 0.03) * S, 0.62 * S); g.closePath(); g.fill(); }
      g.strokeStyle = dark; g.lineWidth = 0.012 * S; for (const sx of [-1, 1]) { g.beginPath(); g.moveTo((0.5 + sx * 0.3) * S, 0); g.lineTo((0.5 + sx * 0.2) * S, 0.22 * S); g.lineTo((0.5 + sx * 0.03) * S, 0.62 * S); g.lineTo((0.5 + sx * 0.03) * S, S); g.stroke(); }
      g.fillStyle = "#1a1a1e"; for (const v of [0.68, 0.8]) { g.beginPath(); g.arc(0.5 * S, v * S, 0.02 * S, 0, Math.PI * 2); g.fill(); }
      R(g, dark, 0.08, 0.76, 0.22, 0.02, S); R(g, dark, 0.7, 0.76, 0.22, 0.02, S); R(g, dark, 0.72, 0.28, 0.16, 0.015, S); // flap pockets, breast pocket
      R(g, "#f4f2ee", 0.75, 0.255, 0.07, 0.03, S);
      if (p.pin) { g.fillStyle = p.pin; g.beginPath(); g.arc(0.25 * S, 0.2 * S, 0.025 * S, 0, Math.PI * 2); g.fill(); }
      break;
    }
    case "buttonShirt": {
      const c = p.collar ?? shade(p.color, 0.05);
      g.fillStyle = c; for (const sx of [-1, 1]) { g.beginPath(); g.moveTo(0.5 * S, 0.08 * S); g.lineTo((0.5 + sx * 0.2) * S, 0); g.lineTo((0.5 + sx * 0.14) * S, 0.17 * S); g.closePath(); g.fill(); }
      g.strokeStyle = dark; g.lineWidth = 0.01 * S; for (const sx of [-1, 1]) { g.beginPath(); g.moveTo(0.5 * S, 0.08 * S); g.lineTo((0.5 + sx * 0.14) * S, 0.17 * S); g.lineTo((0.5 + sx * 0.2) * S, 0); g.stroke(); }
      R(g, shade(p.color, -0.04), 0.47, 0.08, 0.06, 0.92, S); g.strokeStyle = dark; g.beginPath(); g.moveTo(0.47 * S, 0.08 * S); g.lineTo(0.47 * S, S); g.stroke();
      g.fillStyle = "#f2efe8"; for (const v of [0.16, 0.32, 0.48, 0.64, 0.8]) { g.beginPath(); g.arc(0.5 * S, v * S, 0.014 * S, 0, Math.PI * 2); g.fill(); }
      g.strokeStyle = dark; g.strokeRect(0.66 * S, 0.24 * S, 0.17 * S, 0.17 * S); R(g, "rgba(0,0,0,0.12)", 0.66, 0.24, 0.17, 0.035, S);
      break;
    }
    case "graphicTee":
      g.fillStyle = "rgba(0,0,0,0.22)"; g.beginPath(); g.ellipse(0.5 * S, 0, 0.17 * S, 0.075 * S, 0, 0, Math.PI); g.fill();
      rib(g, S, shade(p.color, -0.06), 0, 0.0); motif(g, S, p.motif, p.ink); R(g, "rgba(0,0,0,0.14)", 0, 0.93, 1, 0.07, S); break;
    case "windbreaker": {
      g.fillStyle = p.color2; g.beginPath(); g.moveTo(0, 0); g.lineTo(S, 0); g.lineTo(S, 0.3 * S); g.lineTo(0, 0.42 * S); g.closePath(); g.fill(); // colour-blocked yoke
      g.strokeStyle = "rgba(255,255,255,0.5)"; g.lineWidth = 0.012 * S; g.beginPath(); g.moveTo(0, 0.42 * S); g.lineTo(S, 0.3 * S); g.stroke();
      if (p.inner) { R(g, p.inner, 0.42, 0, 0.16, 0.07, S); if (p.innerStripe) { g.fillStyle = p.innerStripe; for (const y of [0.012, 0.042]) g.fillRect(0.42 * S, y * S, 0.16 * S, 0.014 * S); } }
      R(g, shade(p.color2, -0.08), 0.36, 0, 0.28, 0.07, S); g.fillStyle = "#f2f2f2"; for (const x of [0.43, 0.57]) g.fillRect((x - 0.008) * S, 0.07 * S, 0.016 * S, 0.06 * S); // collar and drawcords
      R(g, "#d8d8dc", 0.492, 0.07, 0.016, 0.85, S); R(g, "#ececf0", 0.48, 0.2, 0.04, 0.05, S); // zip
      R(g, "#d8d8dc", 0.62, 0.2, 0.2, 0.012, S); stitch(g, S, [[0.1, 0.6], [0.3, 0.75]]); stitch(g, S, [[0.9, 0.6], [0.7, 0.75]]);
      rib(g, S, shade(p.color, -0.12), 0.91, 0.09);
      break;
    }
    case "tracksuit": {
      if (p.inner) R(g, p.inner, 0.4, 0, 0.2, 0.12, S);
      R(g, shade(p.color, -0.08), 0.36, 0, 0.28, 0.06, S);
      R(g, "#d8d8dc", 0.492, 0.06, 0.016, 0.86, S);
      for (const x of [0.02, 0.9]) { R(g, p.stripe, x, 0, 0.035, 1, S); R(g, p.stripe, x + 0.05, 0, 0.035, 1, S); }
      stitch(g, S, [[0.12, 0.62], [0.3, 0.78]]); stitch(g, S, [[0.88, 0.62], [0.7, 0.78]]);
      rib(g, S, shade(p.color, -0.1), 0.92, 0.08);
      break;
    }
    case "scrubs": {
      g.fillStyle = shade(p.color, -0.15); g.beginPath(); g.moveTo(0.32 * S, 0); g.lineTo(0.5 * S, 0.3 * S); g.lineTo(0.68 * S, 0); g.fill(); // V-neck
      g.strokeStyle = shade(p.color, -0.25); g.lineWidth = 0.02 * S; g.beginPath(); g.moveTo(0.32 * S, 0); g.lineTo(0.5 * S, 0.3 * S); g.lineTo(0.68 * S, 0); g.stroke();
      g.strokeStyle = "rgba(0,0,0,0.25)"; g.lineWidth = 0.01 * S; g.strokeRect(0.12 * S, 0.3 * S, 0.2 * S, 0.18 * S); R(g, "#2a4ab0", 0.15, 0.24, 0.02, 0.1, S); R(g, "#e8e8e8", 0.19, 0.25, 0.02, 0.09, S); // pocket, pens
      for (const u of [0.1, 0.68]) g.strokeRect(u * S, 0.72 * S, 0.22 * S, 0.17 * S);
      break;
    }
    case "overalls": {   // the tee shows above the bib; straps run from the shoulders to two buttons
      const b = p.button ?? "#e8c050"; R(g, p.inner, 0, 0, 1, 0.3, S);
      g.fillStyle = "rgba(0,0,0,0.2)"; g.beginPath(); g.ellipse(0.5 * S, 0, 0.17 * S, 0.075 * S, 0, 0, Math.PI); g.fill();
      for (const [x0, x1] of [[0.12, 0.26], [0.88, 0.74]]) { g.fillStyle = p.color; g.beginPath(); g.moveTo(x0 * S, 0); g.lineTo((x0 + (x1 > x0 ? 0.1 : -0.1)) * S, 0); g.lineTo((x1 + (x1 > x0 ? 0.06 : -0.06)) * S, 0.34 * S); g.lineTo(x1 * S, 0.34 * S); g.closePath(); g.fill(); }
      R(g, p.color, 0.24, 0.3, 0.52, 0.7, S); stitch(g, S, [[0.24, 1], [0.24, 0.3], [0.76, 0.3], [0.76, 1]]);
      g.fillStyle = shade(p.color, -0.06); g.fillRect(0.36 * S, 0.42 * S, 0.28 * S, 0.2 * S); stitch(g, S, [[0.36, 0.42], [0.64, 0.42], [0.64, 0.62], [0.36, 0.62], [0.36, 0.42]]);
      g.fillStyle = b; for (const x of [0.3, 0.7]) { g.beginPath(); g.arc(x * S, 0.36 * S, 0.03 * S, 0, Math.PI * 2); g.fill(); }
      break;
    }
    case "vest": {   // quilted panels over the top, the top showing down the middle, a zip
      R(g, p.inner, 0, 0, 1, 1, S);
      for (const [x, w] of [[0, 0.44], [0.56, 0.44]]) { R(g, p.color, x, 0, w, 1, S); for (let i = 0; i < 5; i++) { const y = i / 5, gr = g.createLinearGradient(0, y * S, 0, (y + 0.2) * S); gr.addColorStop(0, "rgba(255,255,255,0.2)"); gr.addColorStop(1, "rgba(0,0,0,0.25)"); g.fillStyle = gr; g.fillRect(x * S, y * S, w * S, 0.2 * S); } }
      g.fillStyle = shade(p.color, -0.18); g.fillRect(0.43 * S, 0, 0.02 * S, S); g.fillRect(0.55 * S, 0, 0.02 * S, S);
      break;
    }
    case "jersey": {   // a V-neck in the trim colour and a big number
      g.fillStyle = p.color2; g.beginPath(); g.moveTo(0.34 * S, 0); g.lineTo(0.5 * S, 0.2 * S); g.lineTo(0.66 * S, 0); g.closePath(); g.fill();
      g.fillStyle = p.color; g.beginPath(); g.moveTo(0.39 * S, 0); g.lineTo(0.5 * S, 0.14 * S); g.lineTo(0.61 * S, 0); g.closePath(); g.fill();
      g.fillStyle = p.color2; g.font = `bold ${0.46 * S}px Arial, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(String(p.number), 0.5 * S, 0.6 * S);
      g.strokeStyle = "rgba(255,255,255,0.35)"; g.lineWidth = 0.012 * S; g.strokeText(String(p.number), 0.5 * S, 0.6 * S);
      break;
    }
    case "flannel": {   // open check shirt over a tee
      R(g, p.inner, 0.36, 0, 0.28, 1, S); g.fillStyle = "rgba(0,0,0,0.2)"; g.beginPath(); g.ellipse(0.5 * S, 0, 0.12 * S, 0.06 * S, 0, 0, Math.PI); g.fill();
      for (const x of [0.36, 0.64]) { g.fillStyle = "rgba(0,0,0,0.3)"; g.fillRect((x - 0.01) * S, 0, 0.02 * S, S); }
      g.fillStyle = "rgba(255,255,255,0.18)"; for (const sx of [-1, 1]) { g.beginPath(); g.moveTo((0.5 + sx * 0.14) * S, 0); g.lineTo((0.5 + sx * 0.3) * S, 0); g.lineTo((0.5 + sx * 0.16) * S, 0.2 * S); g.closePath(); g.fill(); }
      g.fillStyle = "rgba(0,0,0,0.22)"; for (const u of [0.1, 0.7]) g.fillRect(u * S, 0.3 * S, 0.18 * S, 0.14 * S);
      break;
    }
    case "puffer": {
      if (p.inner) { R(g, p.inner, 0.42, 0, 0.16, 0.1, S); }
      for (let i = 0; i < 6; i++) { const y = i / 6; const gr = g.createLinearGradient(0, y * S, 0, (y + 1 / 6) * S); gr.addColorStop(0, "rgba(255,255,255,0.22)"); gr.addColorStop(0.5, "rgba(255,255,255,0)"); gr.addColorStop(1, "rgba(0,0,0,0.3)"); g.fillStyle = gr; g.fillRect(0, y * S, S, S / 6); }
      R(g, "#2a2a2e", 0.49, 0.08, 0.02, 0.92, S); R(g, shade(p.color, -0.12), 0.3, 0, 0.4, 0.08, S);
      break;
    }
  }
};
const MODERN = ["hoodie", "zipJacket", "blazer", "buttonShirt", "graphicTee", "cardigan", "puffer", "windbreaker", "tracksuit", "scrubs", "overalls", "vest", "jersey", "flannel"];

/** torso front (2x2 studs). Varsity layout measured on the reference hero (report B 1.6). */
export const torsoFront = (p: TorsoPrint) =>
  tex("tf" + JSON.stringify(p), 512, 512, (g) => {
    const S = 512;
    body(g, S, p);
    if (p.kind === "varsity") {
      const trim = p.trim ?? "#f2efec";
      g.fillStyle = p.strip; g.fillRect(0.38 * S, 0, 0.205 * S, S);
      g.fillStyle = trim;
      for (const v of [0.09, 0.27, 0.45, 0.62, 0.79, 0.96]) { g.beginPath(); g.arc(0.36 * S, v * S, 0.015 * S, 0, Math.PI * 2); g.fill(); }
      for (const [u, lean] of [[0.17, 1], [0.87, -1]] as const) {
        g.save(); g.translate(u * S, 0.72 * S); g.rotate((lean * 6 * Math.PI) / 180); g.fillRect(-0.01 * S, -0.15 * S, 0.02 * S, 0.3 * S); g.restore();
      }
      hem(g, S, trim, 0, 0.33); hem(g, S, trim, 0.64, 1);
    }
    if (p.kind === "plain" || p.kind === "stripes" || p.kind === "plaid") {
      // a crew neckline and a stitched hem, so plain tops read as clothing and not as a painted block
      g.fillStyle = "rgba(0,0,0,0.22)"; g.beginPath(); g.ellipse(0.5 * S, 0, 0.17 * S, 0.075 * S, 0, 0, Math.PI); g.fill();
      g.strokeStyle = "rgba(255,255,255,0.18)"; g.lineWidth = 0.012 * S; g.beginPath(); g.ellipse(0.5 * S, 0, 0.2 * S, 0.095 * S, 0, 0, Math.PI); g.stroke();
      g.fillStyle = "rgba(0,0,0,0.16)"; g.fillRect(0, 0.92 * S, S, 0.08 * S);
      g.fillStyle = "rgba(255,255,255,0.14)"; g.fillRect(0, 0.915 * S, S, 0.008 * S);
    }
    if (MODERN.includes(p.kind)) { folds(g, S); modernFront(g, S, p); }
    if (p.kind === "coat") {
      const dark = "rgba(0,0,0,0.28)", light = "rgba(255,255,255,0.16)";
      g.fillStyle = light; g.beginPath(); g.moveTo(0.5 * S, 0.3 * S); g.lineTo(0.2 * S, 0); g.lineTo(0.5 * S, 0); g.closePath(); g.fill();        // collar, two lapels
      g.beginPath(); g.moveTo(0.5 * S, 0.3 * S); g.lineTo(0.8 * S, 0); g.lineTo(0.5 * S, 0); g.closePath(); g.fill();
      g.strokeStyle = dark; g.lineWidth = 0.014 * S; g.beginPath(); g.moveTo(0.2 * S, 0); g.lineTo(0.5 * S, 0.3 * S); g.lineTo(0.8 * S, 0); g.stroke();
      g.beginPath(); g.moveTo(0.5 * S, 0.3 * S); g.lineTo(0.5 * S, S); g.stroke();                                                                   // front seam
      g.fillStyle = p.trim; for (const v of [0.4, 0.52, 0.76, 0.88]) { g.beginPath(); g.arc(0.56 * S, v * S, 0.024 * S, 0, Math.PI * 2); g.fill(); } // buttons
      g.fillStyle = dark; g.fillRect(0, 0.6 * S, S, 0.085 * S);                                                                                       // belt
      g.fillStyle = p.trim; g.fillRect(0.44 * S, 0.59 * S, 0.12 * S, 0.105 * S); g.fillStyle = p.color; g.fillRect(0.465 * S, 0.615 * S, 0.07 * S, 0.055 * S);
      g.strokeStyle = dark; for (const u of [0.1, 0.68]) g.strokeRect(u * S, 0.76 * S, 0.22 * S, 0.16 * S);                                           // pockets
      g.fillStyle = light; for (const u of [0.1, 0.68]) g.fillRect(u * S, 0.76 * S, 0.22 * S, 0.045 * S);
    }
  });

export const torsoSide = (p: TorsoPrint) =>
  tex("ts" + JSON.stringify(p), 256, 256, (g) => {
    body(g, 256, p);
    if (p.kind === "varsity") hem(g, 256, p.trim ?? "#f2efec");
    if (p.kind === "coat") { g.fillStyle = "rgba(0,0,0,0.28)"; g.fillRect(0, 0.6 * 256, 256, 0.085 * 256); }
    if (p.kind === "hoodie" || p.kind === "cardigan") rib(g, 256, shade(p.color, -0.08), 0.9, 0.1);
    if (p.kind === "zipJacket") rib(g, 256, p.trim ?? shade(p.color, -0.15), 0.92, 0.08);
    if (p.kind === "tracksuit") { g.fillStyle = p.stripe; g.fillRect(0.38 * 256, 0, 0.1 * 256, 256); g.fillRect(0.52 * 256, 0, 0.1 * 256, 256); }
    if (p.kind === "windbreaker") { g.fillStyle = p.color2; g.fillRect(0, 0, 256, 0.36 * 256); }
    if (MODERN.includes(p.kind)) { stitch(g, 256, [[0.5, 0], [0.5, 1]], "rgba(0,0,0,0.25)"); const sh = g.createLinearGradient(0, 0, 0, 256); sh.addColorStop(0, "rgba(255,255,255,0.08)"); sh.addColorStop(1, "rgba(0,0,0,0.12)"); g.fillStyle = sh; g.fillRect(0, 0, 256, 256); }
  });

/** one arm side face (1x2 studs, v = 0 at the shoulder) */
export const armSide = (o: Outfit, skin: string) => {
  const s = o.sleeves ?? { color: o.torso.kind === "overalls" || o.torso.kind === "vest" ? o.torso.inner : o.torso.color };
  return tex("as" + JSON.stringify(s) + skin, 128, 256, (g) => {
    const len = s.length ?? 1;
    g.fillStyle = skin; g.fillRect(0, 0, 128, 256);
    g.fillStyle = s.color; g.fillRect(0, 0, 128, 256 * len);
    if (MODERN.includes(o.torso.kind) && !s.cuff) {
      if (len > 0.95) { g.fillStyle = "rgba(0,0,0,0.2)"; for (let x = 0; x < 128; x += 6) g.fillRect(x, 256 * 0.88, 3, 256 * 0.1); g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(0, 256 * 0.875, 128, 3); }
      else { g.fillStyle = "rgba(0,0,0,0.22)"; g.fillRect(0, 256 * len - 6, 128, 6); }
      g.strokeStyle = "rgba(0,0,0,0.16)"; g.lineWidth = 3; g.beginPath(); g.moveTo(10, 256 * 0.45 * len); g.quadraticCurveTo(64, 256 * 0.5 * len, 118, 256 * 0.43 * len); g.stroke(); // elbow fold
    }
    if (s.cuff) {
      g.fillStyle = s.cuff; g.fillRect(0, 256 * 0.87, 128, 256 * 0.13);
      g.fillStyle = s.color; g.fillRect(0, 256 * 0.905, 128, 4); g.fillRect(0, 256 * 0.95, 128, 4);
    }
  });
};

const legDetail = (g: CanvasRenderingContext2D, L: Outfit["legs"], front: boolean) => {
  const W = 128, H = 256, len = L.length ?? 1, st = L.style;
  if (!st || st === "skirt") return;
  const P = (u: number, v: number): [number, number] => [u * W, v * H];
  if (st === "jeans") {
    const gr = g.createLinearGradient(0, 0, W, 0); gr.addColorStop(0, "rgba(0,0,0,0.15)"); gr.addColorStop(0.5, "rgba(255,255,255,0.16)"); gr.addColorStop(1, "rgba(0,0,0,0.15)"); g.fillStyle = gr; g.fillRect(0, 0, W, H * len);
    g.fillStyle = "rgba(255,255,255,0.05)"; for (let y = 0; y < H * len; y += 3) g.fillRect(0, y, W, 1); // twill
    if (front) {
      g.strokeStyle = "#c98a3a"; g.lineWidth = 2; g.setLineDash([5, 4]); g.beginPath(); g.moveTo(...P(0.05, 0.03)); g.quadraticCurveTo(...P(0.45, 0.06), ...P(0.6, 0.2)); g.stroke(); g.setLineDash([]);
      g.fillStyle = "#c8a050"; g.beginPath(); g.arc(...P(0.55, 0.1), 3, 0, Math.PI * 2); g.fill();
      g.strokeStyle = "rgba(255,255,255,0.18)"; g.lineWidth = 3; for (const v of [0.42, 0.46, 0.5]) { g.beginPath(); g.moveTo(...P(0.25, v)); g.lineTo(...P(0.6, v + 0.02)); g.stroke(); } // knee whiskers
    } else { g.strokeStyle = "#c98a3a"; g.lineWidth = 2; g.setLineDash([5, 4]); g.beginPath(); g.moveTo(...P(0.5, 0)); g.lineTo(...P(0.5, len)); g.stroke(); g.setLineDash([]); }
    if (len > 0.9) { g.fillStyle = "rgba(255,255,255,0.22)"; g.fillRect(0, H * 0.8, W, H * 0.05); g.fillStyle = "rgba(0,0,0,0.2)"; g.fillRect(0, H * 0.85, W, 2); }
  }
  if (st === "chinos" || st === "slacks") {
    g.strokeStyle = st === "slacks" ? "rgba(255,255,255,0.22)" : "rgba(0,0,0,0.18)"; g.lineWidth = 2;
    g.beginPath(); g.moveTo(...P(0.5, front ? 0.12 : 0)); g.lineTo(...P(0.5, len)); g.stroke();
    if (front) { g.strokeStyle = "rgba(0,0,0,0.3)"; g.beginPath(); g.moveTo(...P(0.1, 0.03)); g.lineTo(...P(0.35, 0.16)); g.stroke(); }
    const gr = g.createLinearGradient(0, 0, W, 0); gr.addColorStop(0, "rgba(0,0,0,0.12)"); gr.addColorStop(0.5, "rgba(255,255,255,0.06)"); gr.addColorStop(1, "rgba(0,0,0,0.12)"); g.fillStyle = gr; g.fillRect(0, 0, W, H * len);
    if (st === "chinos") { g.fillStyle = "rgba(0,0,0,0.15)"; g.fillRect(0, H * 0.82, W, 3); }
  }
  if (st === "pajama") {
    g.fillStyle = L.accent ?? "#f4e8a0";
    for (let i = 0; i < 14; i++) { const x = ((i * 37) % 100) / 100 * W, y = ((i * 61) % 100) / 100 * H * len; if (i % 2) { g.beginPath(); g.arc(x, y, 6, 0, Math.PI * 2); g.fill(); g.fillStyle = L.color; g.beginPath(); g.arc(x + 3, y - 2, 5, 0, Math.PI * 2); g.fill(); g.fillStyle = L.accent ?? "#f4e8a0"; } else g.fillRect(x - 2, y - 2, 4, 4); }
    g.fillStyle = "rgba(0,0,0,0.18)"; g.fillRect(0, H * 0.84, W, 4);
  }
  if (st === "cargo") {
    const gr = g.createLinearGradient(0, 0, W, 0); gr.addColorStop(0, "rgba(0,0,0,0.12)"); gr.addColorStop(0.5, "rgba(255,255,255,0.05)"); gr.addColorStop(1, "rgba(0,0,0,0.12)"); g.fillStyle = gr; g.fillRect(0, 0, W, H * len);
    if (!front) { g.fillStyle = "rgba(0,0,0,0.16)"; g.fillRect(W * 0.18, H * 0.34, W * 0.64, H * 0.2); g.fillStyle = "rgba(0,0,0,0.3)"; g.fillRect(W * 0.18, H * 0.34, W * 0.64, 4); g.fillRect(W * 0.46, H * 0.38, W * 0.08, 5); }
    g.fillStyle = "rgba(0,0,0,0.22)"; for (let x = 0; x < W; x += 6) g.fillRect(x, H * 0.82, 3, H * 0.06);
  }
  if (L.mud) { g.fillStyle = "rgba(92,64,38,0.55)"; for (let i = 0; i < 26; i++) { const x = ((i * 53) % 100) / 100 * W, y = H * (0.78 + ((i * 29) % 12) / 100); g.beginPath(); g.ellipse(x, y, 5 + (i % 3) * 2, 3, 0, 0, Math.PI * 2); g.fill(); } }
  if (st === "joggers") {
    if (!front) { g.fillStyle = L.accent ?? "#f2f2f2"; g.fillRect(W * 0.42, 0, W * 0.16, H * 0.82); }
    g.fillStyle = "rgba(0,0,0,0.22)"; for (let x = 0; x < W; x += 6) g.fillRect(x, H * 0.8, 3, H * 0.08); // elastic cuff
    g.strokeStyle = "rgba(0,0,0,0.12)"; g.lineWidth = 3; for (const v of [0.55, 0.65, 0.73]) { g.beginPath(); g.moveTo(0, H * v); g.quadraticCurveTo(W / 2, H * (v + 0.03), W, H * v); g.stroke(); }
  }
  g.fillStyle = "rgba(0,0,0,0.3)"; g.fillRect(0, 0, W, H * 0.045); // waistband / belt
  if (front && st !== "joggers") { g.fillStyle = "rgba(0,0,0,0.35)"; g.fillRect(W * 0.2, 0, W * 0.06, H * 0.05); }
};

/** one leg side face (1x2 studs, v = 0 at the hip) */
export const legSide = (o: Outfit, skin: string, front = false) =>
  tex("ls" + (front ? "f" : "") + JSON.stringify(o.legs) + skin, 128, 256, (g) => {
    const L = o.legs, len = L.style === "skirt" ? 0 : L.length ?? 1;
    g.fillStyle = L.tights ?? skin; g.fillRect(0, 0, 128, 256);
    g.fillStyle = L.color; g.fillRect(0, 0, 128, 256 * len);
    legDetail(g, L, front);
    if (!L.shoeStyle) { g.fillStyle = L.shoes ?? "#0c0a0e"; g.fillRect(0, 256 * 0.9, 128, 256 * 0.1); }
  });

/** 3D shoe faces: [side, top, front] */
export const shoeTextures = (L: Outfit["legs"]) => {
  const k = JSON.stringify(L), up = L.shoes ?? "#2a2a2e", sole = L.sole ?? (L.shoeStyle === "sneaker" || L.shoeStyle === "hightop" ? "#f4f2ee" : "#2a201a"), acc = L.accent ?? "#f4f2ee";
  const mud = (g: CanvasRenderingContext2D, w: number, h: number) => { if (!L.mud) return; g.fillStyle = "rgba(92,64,38,0.7)"; for (let i = 0; i < 18; i++) { g.beginPath(); g.ellipse(((i * 41) % 100) / 100 * w, h * (0.55 + ((i * 17) % 40) / 100), 6 + (i % 4) * 2, 4, 0, 0, Math.PI * 2); g.fill(); } };
  const side = tex("shs" + k, 128, 64, (g) => {
    g.fillStyle = up; g.fillRect(0, 0, 128, 64);
    const sh = g.createLinearGradient(0, 0, 0, 64); sh.addColorStop(0, "rgba(255,255,255,0.15)"); sh.addColorStop(1, "rgba(0,0,0,0.15)"); g.fillStyle = sh; g.fillRect(0, 0, 128, 64);
    const sh2 = L.shoeStyle === "sneaker" ? 0.62 : L.shoeStyle === "boot" ? 0.78 : 0.75;
    g.fillStyle = sole; g.fillRect(0, 64 * sh2, 128, 64); g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(0, 64 * sh2, 128, 2); g.fillRect(0, 60, 128, 4);
    if (L.shoeStyle === "sneaker") {
      g.strokeStyle = acc; g.lineWidth = 7; g.lineCap = "round"; g.beginPath(); g.moveTo(22, 30); g.quadraticCurveTo(60, 42, 104, 16); g.stroke();
      g.fillStyle = "rgba(0,0,0,0.25)"; for (let x = 8; x < 128; x += 10) g.fillRect(x, 64 * sh2 + 6, 5, 2); // sole stitching
    }
    if (L.shoeStyle === "boot") { g.fillStyle = "rgba(0,0,0,0.2)"; g.fillRect(0, 10, 128, 3); }
    if (L.shoeStyle === "hightop") { g.fillStyle = acc; g.beginPath(); g.arc(96, 22, 9, 0, Math.PI * 2); g.fill(); g.strokeStyle = acc; g.lineWidth = 6; g.beginPath(); g.moveTo(14, 38); g.lineTo(110, 34); g.stroke(); }
    if (L.shoeStyle === "slides") { g.fillStyle = L.tights ?? "#f2f2f2"; g.fillRect(0, 0, 128, 64 * 0.62); g.fillStyle = up; g.fillRect(30, 6, 68, 18); }
    mud(g, 128, 64);
  });
  const top = tex("sht" + k, 128, 128, (g) => {
    g.fillStyle = up; g.fillRect(0, 0, 128, 128);
    if (L.shoeStyle === "sneaker" || L.shoeStyle === "boot") {
      g.fillStyle = shade(up, -0.08); g.fillRect(36, 0, 56, 96); g.strokeStyle = L.shoeStyle === "boot" ? "#c8a070" : "#fafafa"; g.lineWidth = 5;
      for (let y = 12; y < 90; y += 15) { g.beginPath(); g.moveTo(38, y); g.lineTo(90, y + 6); g.stroke(); }
    } else { g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(40, 70, 48, 6); }
  });
  const front = tex("shf" + k, 128, 64, (g) => {
    g.fillStyle = L.shoeStyle === "sneaker" || L.shoeStyle === "hightop" ? acc : shade(up, 0.06); g.fillRect(0, 0, 128, 64);
    if (L.shoeStyle === "slides") { g.fillStyle = L.tights ?? "#f2f2f2"; g.fillRect(0, 0, 128, 64 * 0.62); }
    g.fillStyle = sole; g.fillRect(0, 64 * 0.62, 128, 64); mud(g, 128, 64);
  });
  return { side, top, front, sole };
};

/**
 * Head texture: wraps the full 360 degrees (u = 0.5 is the front), skin colour with the face decal projected onto the
 * front half so that it looks like the flat drawing when seen from the front (x_projected = sin(angle)).
 */
export type FaceLook = { features?: string[]; featureColor?: string; face?: Omit<FaceStyle, "skin">; hair?: { style: string; color: string } };
const drawFeatures = (g: CanvasRenderingContext2D, S: number, f: FaceLook) => {
  const c = f.featureColor ?? "#3a2418", P = (u: number) => u * S, has = (n: string) => f.features?.includes(n);
  if (has("stubble") || has("beard")) {
    // 2026-12-04: the beard follows the jaw and leaves bare skin around the mouth (a solid band read as a mask)
    const jaw = () => { g.moveTo(P(0.0), P(0.6)); g.quadraticCurveTo(P(0.1), P(0.76), P(0.3), P(0.8)); g.quadraticCurveTo(P(0.5), P(0.78), P(0.7), P(0.8)); g.quadraticCurveTo(P(0.9), P(0.76), P(1), P(0.6)); g.lineTo(P(1), P(1)); g.lineTo(0, P(1)); g.closePath(); };
    g.save(); g.beginPath(); jaw(); if (has("beard")) g.ellipse(P(0.5), P(0.845), P(0.15), P(0.06), 0, 0, Math.PI * 2); g.clip("evenodd");
    if (has("beard")) {
      g.fillStyle = c; g.fillRect(0, 0, S, S);
      const dk = shade(c, -0.22), lt = shade(c, 0.12); g.lineWidth = 2;
      for (let i = 0; i < 420; i++) { const x = ((i * 97) % 512) / 512, y = 0.6 + ((i * 53) % 100) / 250; g.strokeStyle = i % 3 ? dk : lt; g.globalAlpha = 0.5; g.beginPath(); g.moveTo(x * S, y * S); g.lineTo((x + (x - 0.5) * 0.02) * S, (y + 0.025) * S); g.stroke(); }
      g.globalAlpha = 1;
    }
    else { g.fillStyle = c; g.globalAlpha = 0.16; g.fillRect(0, 0, S, S); g.globalAlpha = 0.35; for (let i = 0; i < 900; i++) { const x = ((i * 7919) % 1000) / 1000, y = 0.6 + ((i * 104729) % 1000) / 2500; g.fillRect(P(x), P(y), 2, 2); } }
    g.restore();
  }
  if (has("beard")) { // a darker edge so a light beard on light skin still reads as hair, not a mask
    g.strokeStyle = shade(c, -0.3); g.lineWidth = P(0.014); g.globalAlpha = 0.6; g.beginPath(); g.moveTo(P(0.0), P(0.6)); g.quadraticCurveTo(P(0.1), P(0.76), P(0.3), P(0.8)); g.stroke(); g.beginPath(); g.moveTo(P(0.7), P(0.8)); g.quadraticCurveTo(P(0.9), P(0.76), P(1), P(0.6)); g.stroke(); g.globalAlpha = 1;
  }
  if (has("tired")) { g.strokeStyle = "rgba(110,70,110,0.35)"; g.lineWidth = P(0.018); g.lineCap = "round"; for (const cx of [0.33, 0.67]) { g.beginPath(); g.arc(P(cx), P(0.47), P(0.13), 0.25 * Math.PI, 0.75 * Math.PI); g.stroke(); } }
  if (has("mustache") || has("beard")) { g.fillStyle = c; g.beginPath(); g.moveTo(P(0.3), P(0.79)); g.quadraticCurveTo(P(0.4), P(0.69), P(0.5), P(0.74)); g.quadraticCurveTo(P(0.6), P(0.69), P(0.7), P(0.79)); g.quadraticCurveTo(P(0.6), P(0.75), P(0.5), P(0.77)); g.quadraticCurveTo(P(0.4), P(0.75), P(0.3), P(0.79)); g.fill(); }
  if (has("freckles")) { g.fillStyle = "rgba(150,78,48,0.6)"; for (const cx of [0.24, 0.76]) for (let i = 0; i < 7; i++) { g.beginPath(); g.arc(P(cx + ((i * 37) % 11 - 5) * 0.011), P(0.6 + ((i * 23) % 7 - 3) * 0.012), P(0.008), 0, Math.PI * 2); g.fill(); } }
  if (has("mole")) { g.fillStyle = "rgba(70,36,26,0.85)"; g.beginPath(); g.arc(P(0.7), P(0.72), P(0.012), 0, Math.PI * 2); g.fill(); }
  if (has("wrinkles")) { g.strokeStyle = "rgba(90,50,40,0.45)"; g.lineWidth = P(0.008); g.lineCap = "round"; for (const [x, s] of [[0.14, -1], [0.86, 1]] as const) for (const dy of [-0.03, 0, 0.03]) { g.beginPath(); g.moveTo(P(x), P(0.44 + dy)); g.lineTo(P(x + s * 0.05), P(0.44 + dy * 1.6)); g.stroke(); } for (const y of [0.16, 0.2]) { g.beginPath(); g.moveTo(P(0.36), P(y)); g.quadraticCurveTo(P(0.5), P(y - 0.015), P(0.64), P(y)); g.stroke(); } }
  if (has("lashes")) { g.strokeStyle = "#0b0b0b"; g.lineWidth = P(0.016); g.lineCap = "round"; for (const [cx, s] of [[0.33, -1], [0.67, 1]] as const) for (const k of [0, 1]) { const a = -Math.PI / 2 + s * (0.9 + k * 0.35); g.beginPath(); g.moveTo(P(cx + Math.cos(a) * 0.13), P(0.44 + Math.sin(a) * 0.13)); g.lineTo(P(cx + Math.cos(a) * 0.19), P(0.44 + Math.sin(a) * 0.19)); g.stroke(); } }
  if (has("rosy")) for (const cx of [0.2, 0.8]) { const bl = g.createRadialGradient(P(cx), P(0.66), 0, P(cx), P(0.66), P(0.1)); bl.addColorStop(0, "rgba(232,96,110,0.4)"); bl.addColorStop(1, "rgba(232,96,110,0)"); g.fillStyle = bl; g.fillRect(P(cx - 0.12), P(0.54), P(0.24), P(0.24)); }
};

export const headTexture = (skin: string, expression: string, opts?: FaceOpts, look?: FaceLook) =>
  tex("hd" + skin + faceKey(expression, opts) + (look?.features?.join("") ?? "") + (look?.featureColor ?? "") + JSON.stringify(look?.face ?? "") + (look?.hair ? look.hair.style + look.hair.color : ""), 1024, 512, (g) => {
    const spec = EXPRESSIONS[expression];
    if (!spec) throw new Error(`unknown expression "${expression}". Known: ${Object.keys(EXPRESSIONS).join(", ")}`);
    g.fillStyle = skin; g.fillRect(0, 0, 1024, 512);
    // depth painted into the skin: darker toward the sides and back, a shadow under the hairline and under the chin
    for (let x = 0; x < 1024; x += 4) { const ang = Math.abs((x / 1024 - 0.5) * Math.PI * 2), k = Math.min(1, Math.max(0, (ang - 0.75) / 1.3)); g.fillStyle = `rgba(70,30,22,${(0.3 * k * k).toFixed(3)})`; g.fillRect(x, 0, 4, 512); }
    const top = g.createLinearGradient(0, 0, 0, 150); top.addColorStop(0, "rgba(60,25,18,0.34)"); top.addColorStop(1, "rgba(60,25,18,0)"); g.fillStyle = top; g.fillRect(0, 0, 1024, 150);
    const chin = g.createLinearGradient(0, 430, 0, 512); chin.addColorStop(0, "rgba(60,25,18,0)"); chin.addColorStop(1, "rgba(60,25,18,0.36)"); g.fillStyle = chin; g.fillRect(0, 430, 1024, 82);
    // painted hairline under the hair mesh: no skin gaps at the nape and temples (2026-12-04)
    const hs = look?.hair?.style ?? "bald";
    if (look?.face && !/^(bald|topHat)/.test(hs)) {
      const short = /buzz|crop|mohawk/.test(hs);
      g.fillStyle = look.hair!.color; g.globalAlpha = short ? 0.75 : 1;
      for (let x = 0; x < 1024; x += 2) {
        const f = Math.cos((x / 1024 - 0.5) * Math.PI * 2), d = 512 * (0.6 - 0.46 * (f + 1) / 2) * (short ? 0.85 : 1);
        g.fillRect(x, 0, 2, d);
      }
      g.globalAlpha = 1;
    }
    const F = 512, face = document.createElement("canvas");
    face.width = face.height = F;
    if (look?.features?.length) drawFeatures(face.getContext("2d")!, F, look);
    drawFace(face.getContext("2d")!, F, spec, opts, { ...look?.face, skin });
    // columns covering angles -80..80 degrees around the front
    for (let x = 0; x < 1024; x++) {
      const ang = (x / 1024 - 0.5) * Math.PI * 2;
      if (Math.abs(ang) > 1.4) continue;
      const sx = (0.5 + Math.sin(ang) / 2) * F;
      g.drawImage(face, sx, 0, 1, F, x, 0, 1, 512);
    }
  });
