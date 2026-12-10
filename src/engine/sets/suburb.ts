// SET "suburb" — a modern American coastal suburb (2026-12-03). Fixed layout, units are studs, ground y = 0.
//   Main Street runs along X (road z -8..8, sidewalks to |z| 13).
//   North side (z < -13), shopfronts facing +Z:  park x -160..-70 · bakery x -50..-26 · bank x -18..18 ·
//     convenience store x 26..54 · school x 75..160 (set back to z -48).
//   South side (z > 13), houses facing -Z every 34 studs from x -250 to 150: lawn, driveway, garage, fence, mailbox.
//   East end: harbour plaza x 175..200, seawall at x = 200, water beyond, pier along z -20 from x 200 to 290
//     (deck top y = 0.6), lighthouse on rocks at (330, -95).
// Useful camera spots (pos -> target): wide town [-40, 70, 120] -> [40, 0, -30]; bakery [-38, 6, 14] -> [-38, 6, -20];
//   bank [0, 6, 16] -> [0, 8, -20]; store [40, 6, 14] -> [40, 5, -20]; school [118, 8, 2] -> [118, 8, -50];
//   houses [-60, 7, -4] -> [-60, 6, 30]; pier [205, 6, -6] -> [270, 3, -20]; lighthouse [240, 10, 20] -> [330, 20, -95].
import * as THREE from "three";
import { rng } from "../core/rng";
import { makeCanvas, noiseCanvas, toTexture } from "../tex/textures";
import { vfx, type Vfx } from "../vfx";

// anchor/rot place a chosen spot of the town at the shot's origin: world point (anchor x, z) goes to (0, 0), then the
// town turns by rot degrees about Y (rot 90 = looking down -Z means looking east, -90 = west). lamp lights the lighthouse.
// sign = text lines for the town's welcome sign on the harbour plaza (at x 196, z 10.5).
export type SuburbParams = { night?: boolean; seed?: number; water?: boolean; anchor?: [number, number]; rot?: number; lamp?: boolean; sign?: string[]; lunch?: boolean };

const V2 = (x: number, y: number) => new THREE.Vector2(x, y);
const BOX = new THREE.BoxGeometry(1, 1, 1);
export const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial({ roughness: 0.85, metalness: 0, ...o });
export const shade = (c: string, k: number) => { const col = new THREE.Color(c); col.offsetHSL(0, 0, k); return "#" + col.getHexString(); };

// ------------------------------------------------------------------ canvas textures
const memo = new Map<string, THREE.Texture>();
const once = (k: string, f: () => THREE.Texture) => { let t = memo.get(k); if (!t) { t = f(); memo.set(k, t); } return t; };
export const canvasTex = (k: string, w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rep: [number, number] = [1, 1]) =>
  once(k + rep.join(","), () => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); return toTexture(canvas, rep); });

export const siding = (c: string, rep: [number, number]) => canvasTex("sid" + c, 256, 256, (g) => {
  g.fillStyle = c; g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 16) { g.fillStyle = "rgba(0,0,0,0.18)"; g.fillRect(0, y + 13, 256, 3); g.fillStyle = "rgba(255,255,255,0.12)"; g.fillRect(0, y, 256, 2); }
}, rep);
export const brick = (c: string, rep: [number, number]) => canvasTex("brk" + c, 256, 256, (g) => {
  g.fillStyle = "#cfc6bc"; g.fillRect(0, 0, 256, 256); const r = rng(7);
  for (let row = 0; row < 16; row++) for (let i = -1; i < 5; i++) {
    g.fillStyle = shade(c, (r() - 0.5) * 0.08); g.fillRect(i * 64 + (row % 2) * 32 + 2, row * 16 + 2, 60, 13);
  }
}, rep);
const panels = (c: string, rep: [number, number]) => canvasTex("pnl" + c, 256, 256, (g) => {
  g.fillStyle = c; g.fillRect(0, 0, 256, 256); g.strokeStyle = "rgba(0,0,0,0.16)"; g.lineWidth = 3;
  for (let i = 0; i <= 2; i++) { g.beginPath(); g.moveTo(0, i * 128); g.lineTo(256, i * 128); g.stroke(); g.beginPath(); g.moveTo(i * 128, 0); g.lineTo(i * 128, 256); g.stroke(); }
}, rep);
export const shingles = (c: string, rep: [number, number]) => canvasTex("shg" + c, 256, 256, (g) => {
  g.fillStyle = c; g.fillRect(0, 0, 256, 256); const r = rng(3);
  for (let row = 0; row < 16; row++) for (let i = -1; i < 9; i++) { g.fillStyle = shade(c, (r() - 0.5) * 0.1); g.fillRect(i * 32 + (row % 2) * 16, row * 16, 30, 14); }
  g.fillStyle = "rgba(0,0,0,0.25)"; for (let row = 0; row < 16; row++) g.fillRect(0, row * 16 + 14, 256, 2);
}, rep);
export const noiseTex = (k: string, dark: string, light: string, rep: [number, number], extra?: (g: CanvasRenderingContext2D) => void) => once(k + rep.join(","), () => {
  const c = noiseCanvas({ size: 512, seed: k.length * 13, dark, light, baseCells: 6, octaves: 5, contrast: 1.1, grain: 0.25 });
  if (extra) extra(c.getContext("2d")!);
  return toTexture(c, rep);
});
export const windowTex = (lit: boolean, kind: "house" | "shop" | "office" | "bakery" | "store" | "school" = "house") =>
  canvasTex("win" + lit + kind, 256, 256, (g) => {
    const gr = g.createLinearGradient(0, 0, 256, 256);
    if (lit) { gr.addColorStop(0, "#ffe2a8"); gr.addColorStop(1, "#f0a860"); } else { gr.addColorStop(0, "#5a7a98"); gr.addColorStop(0.55, "#22344a"); gr.addColorStop(1, "#30465e"); }
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
    if (kind === "bakery") { // shelves of bread, cakes on stands
      g.fillStyle = lit ? "#a8703c" : "#6a4a32"; for (const y of [110, 190]) g.fillRect(10, y, 236, 8);
      for (let i = 0; i < 6; i++) { g.fillStyle = ["#d89a50", "#c07a38", "#e8c080"][i % 3]; g.beginPath(); g.ellipse(30 + i * 38, 100, 16, 9, 0, 0, Math.PI * 2); g.fill(); }
      for (let i = 0; i < 4; i++) { g.fillStyle = ["#f4d6e0", "#fff4e8", "#e8b0c0", "#f8e8c8"][i]; g.fillRect(28 + i * 56, 158, 34, 32); g.fillStyle = "#e05a7a"; g.fillRect(28 + i * 56, 158, 34, 6); }
    }
    if (kind === "store") { // shelves and two posters
      g.fillStyle = "rgba(255,255,255,0.25)"; for (const y of [90, 150, 210]) g.fillRect(0, y, 256, 6);
      for (let i = 0; i < 24; i++) { g.fillStyle = ["#e04a3a", "#3a8ae0", "#f0c030", "#40b060"][i % 4]; g.fillRect((i % 8) * 32 + 6, 60 + Math.floor(i / 8) * 60, 18, 28); }
      g.fillStyle = "#f4f0e8"; g.fillRect(16, 16, 70, 40); g.fillStyle = "#e0402c"; g.font = "bold 22px Arial"; g.fillText("SALE", 22, 45);
    }
    if (kind === "school" || kind === "house") { g.fillStyle = lit ? "rgba(255,240,220,0.5)" : "rgba(240,240,236,0.55)"; g.fillRect(8, 8, 50, 240); g.fillRect(198, 8, 50, 240); } // curtains / blinds
    if (!lit) { g.fillStyle = "rgba(255,255,255,0.22)"; g.beginPath(); g.moveTo(40, 256); g.lineTo(150, 0); g.lineTo(190, 0); g.lineTo(80, 256); g.fill(); }
    const frame = kind === "office" ? "#2a2e34" : kind === "shop" || kind === "store" || kind === "bakery" ? "#2c2c30" : "#f4f2ee";
    g.strokeStyle = frame; g.lineWidth = 16; g.strokeRect(0, 0, 256, 256); g.lineWidth = 8;
    if (kind === "house" || kind === "school") { g.beginPath(); g.moveTo(128, 0); g.lineTo(128, 256); g.moveTo(0, 128); g.lineTo(256, 128); g.stroke(); }
    if (kind === "office") { g.beginPath(); for (const x of [64, 128, 192]) { g.moveTo(x, 0); g.lineTo(x, 256); } g.stroke(); }
  });
const signTex = (text: string, bg: string, fg: string, sub?: string, icon?: "bread" | "bank" | "school" | "anchor") =>
  canvasTex("sign" + text + bg, 1024, 256, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, 1024, 256);
    g.strokeStyle = fg; g.globalAlpha = 0.5; g.lineWidth = 8; g.strokeRect(14, 14, 996, 228); g.globalAlpha = 1;
    g.fillStyle = fg; g.textAlign = "center"; g.textBaseline = "middle";
    const x = icon ? 560 : 512;
    g.font = `bold ${sub ? 112 : 132}px "Helvetica Neue", Arial, sans-serif`; g.fillText(text, x, sub ? 108 : 132, icon ? 780 : 960);
    if (sub) { g.font = `600 52px "Helvetica Neue", Arial, sans-serif`; g.fillText(sub, x, 196, 760); }
    if (icon === "bread") { g.beginPath(); g.ellipse(110, 128, 70, 46, -0.2, 0, Math.PI * 2); g.fill(); g.strokeStyle = bg; g.lineWidth = 10; for (const dx of [-30, 0, 30]) { g.beginPath(); g.moveTo(90 + dx, 100); g.lineTo(120 + dx, 150); g.stroke(); } }
    if (icon === "bank") { g.beginPath(); g.moveTo(40, 100); g.lineTo(110, 50); g.lineTo(180, 100); g.fill(); for (const dx of [55, 95, 135]) g.fillRect(dx - 10, 110, 20, 70); g.fillRect(40, 186, 140, 18); }
    if (icon === "school") { g.fillRect(60, 120, 100, 80); g.beginPath(); g.moveTo(50, 124); g.lineTo(110, 70); g.lineTo(170, 124); g.fill(); g.fillStyle = bg; g.fillRect(98, 160, 24, 40); }
    if (icon === "anchor") { g.lineWidth = 14; g.strokeStyle = fg; g.beginPath(); g.moveTo(110, 60); g.lineTo(110, 200); g.stroke(); g.beginPath(); g.arc(110, 140, 60, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); }
  });

// ------------------------------------------------------------------ builders
export function buildSuburb(scene: THREE.Scene, p: SuburbParams): Vfx[] {
  const night = !!p.night, R = rng(p.seed ?? 21), root = new THREE.Group();
  scene.add(root);
  if (p.anchor || p.rot) {
    const th = ((p.rot ?? 0) * Math.PI) / 180, [ax, az] = p.anchor ?? [0, 0];
    root.rotation.y = th;
    root.position.set(-(ax * Math.cos(th) + az * Math.sin(th)), 0, -(-ax * Math.sin(th) + az * Math.cos(th)));
  }
  const put = (geo: THREE.BufferGeometry, m: THREE.Material | THREE.Material[], pos: [number, number, number], s: [number, number, number] = [1, 1, 1], rot: [number, number, number] = [0, 0, 0], parent: THREE.Object3D = root) => {
    const o = new THREE.Mesh(geo, m); o.position.set(...pos); o.scale.set(...s); o.rotation.set(...rot); o.castShadow = true; o.receiveShadow = true; parent.add(o); return o;
  };
  const box = (pos: [number, number, number], s: [number, number, number], m: THREE.Material | THREE.Material[], rotY = 0, parent?: THREE.Object3D) => put(BOX, m, pos, s, [0, rotY, 0], parent);
  const plane = (pos: [number, number, number], w: number, h: number, m: THREE.Material, rotY = 0, parent?: THREE.Object3D) => { const o = put(new THREE.PlaneGeometry(w, h), m, pos, [1, 1, 1], [0, rotY, 0], parent); o.castShadow = false; return o; };
  const glow = (c: string, k: number) => std({ color: c, emissive: c, emissiveIntensity: night ? k : 0, roughness: 0.4 });
  const winMat = (kind: Parameters<typeof windowTex>[1], litChance = 0.6) => {
    const lit = night && R() < litChance;
    return std({ map: windowTex(lit, kind), roughness: 0.15, metalness: 0.1, emissive: lit ? "#ffffff" : "#000000", emissiveMap: lit ? windowTex(true, kind) : null, emissiveIntensity: lit ? 0.9 : 0 });
  };

  // ground, road, sidewalks
  const grass = std({ map: noiseTex("grass", "#4f7a34", "#86ad52", [90, 90]), roughness: 1 });
  const g0 = put(new THREE.PlaneGeometry(700, 700), grass, [-150, 0, 0], [1, 1, 1], [-Math.PI / 2, 0, 0]); g0.castShadow = false;
  const asphalt = std({ map: noiseTex("asph", "#34363a", "#55585c", [40, 3]), roughness: 0.95 });
  const road = put(new THREE.PlaneGeometry(460, 16), asphalt, [-30, 0.03, 0], [1, 1, 1], [-Math.PI / 2, 0, 0]); road.castShadow = false;
  const yellow = std({ color: "#f0c030", roughness: 0.6 }), white = std({ color: "#f2f2ee", roughness: 0.6 });
  for (const z of [-0.3, 0.3]) box([-30, 0.05, z], [460, 0.02, 0.22], yellow);
  for (const z of [-7.2, 7.2]) box([-30, 0.05, z], [460, 0.02, 0.25], white);
  for (const cx of [0, -64]) for (let i = 0; i < 7; i++) box([cx, 0.06, -6 + i * 2], [6, 0.02, 1.1], white); // crosswalks
  const concrete = std({ map: noiseTex("conc", "#b4b0a8", "#d2cec6", [60, 2], (g) => { g.fillStyle = "rgba(60,60,60,0.45)"; for (let x = 0; x < 512; x += 64) g.fillRect(x, 0, 3, 512); }), roughness: 0.9 });
  for (const sz of [-1, 1]) {
    box([-30, 0.15, sz * 10.5], [460, 0.3, 5], concrete);
    box([-30, 0.17, sz * 8.1], [460, 0.34, 0.3], std({ color: "#c8c4bc" })); // curb
  }
  box([-10, 0.12, -16.5], [140, 0.24, 7], concrete); // wide plaza paving in front of the shops

  // street furniture
  const darkMetal = std({ color: "#2e3236", roughness: 0.5, metalness: 0.4 });
  const lampHead = glow("#fff0d0", 1.6);
  for (let x = -250; x <= 170; x += 34) for (const sz of [-1, 1]) {
    const z = sz * 12.4, xx = x + (sz > 0 ? 17 : 0);
    box([xx, 7, z], [0.4, 14, 0.4], darkMetal); box([xx, 13.8, z - sz * 1.6], [0.25, 0.25, 3.4], darkMetal);
    box([xx, 13.6, z - sz * 3.1], [1.0, 0.3, 1.6], lampHead);
  }
  if (night) for (const x of [-34, 0, 34, -68]) { const l = new THREE.PointLight("#ffd8a0", 60, 30, 1.6); l.position.set(x, 12, -9); root.add(l); }

  // trees
  const trunk = std({ color: "#6a4a34" });
  const leaves = ["#3f7a34", "#4e8a3a", "#5a9440", "#3a6e30"].map((c) => std({ color: c, flatShading: true, roughness: 0.9 }));
  const tree = (x: number, z: number, s = 1) => {
    put(new THREE.CylinderGeometry(0.4 * s, 0.55 * s, 6 * s, 7), trunk, [x, 3 * s, z]);
    for (let i = 0; i < 3; i++) put(new THREE.IcosahedronGeometry((2.8 - i * 0.4) * s, 0), leaves[Math.floor(R() * 4)], [x + (R() - 0.5) * 2 * s, (7 + i * 1.6) * s, z + (R() - 0.5) * 2 * s]);
  };
  const bush = (x: number, z: number, s = 1) => put(new THREE.IcosahedronGeometry(1.1 * s, 0), leaves[Math.floor(R() * 4)], [x, 0.8 * s, z], [1.3, 0.8, 1]);

  // cars
  const carColors = ["#c8ccd2", "#2a3a5a", "#b02a2a", "#f2f2f0", "#3a3c40", "#4a6a8a", "#8a9a6a"];
  const tyre = std({ color: "#18181a" }), glass = std({ color: "#1c2834", roughness: 0.15, metalness: 0.3 });
  const car = (x: number, z: number, rotY: number, c = carColors[Math.floor(R() * carColors.length)]) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = rotY; root.add(g);
    const body = std({ color: c, roughness: 0.35, metalness: 0.3 });
    box([0, 1.5, 0], [4.4, 1.6, 9.4], body, 0, g); box([0, 2.9, -0.4], [4.0, 1.4, 5.0], glass, 0, g); box([0, 3.65, -0.4], [3.9, 0.12, 4.6], body, 0, g);
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) put(new THREE.CylinderGeometry(0.9, 0.9, 0.6, 14), tyre, [sx * 2.0, 0.9, sz * 3.0], [1, 1, 1], [0, 0, Math.PI / 2], g);
    for (const sx of [-1, 1]) { box([sx * 1.5, 1.7, 4.72], [0.9, 0.4, 0.1], glow("#fff6e0", 2), 0, g); box([sx * 1.5, 1.8, -4.72], [0.9, 0.35, 0.1], std({ color: "#c02020", emissive: "#c02020", emissiveIntensity: night ? 1.5 : 0.2 }), 0, g); }
  };

  // ---------------------------------------------------------------- houses (south side, facing -Z)
  const sidings = ["#a9b8a0", "#3e4f66", "#c9c6bd", "#f2efe8", "#6f8aa6", "#d9c9a8", "#8a9aa0", "#b8746a"];
  const roofs = ["#3a3c42", "#4a4038", "#5a5e66", "#2e3a44"];
  const doors = ["#b03a2e", "#1e3550", "#2f5a3e", "#e0a030", "#3a3a3e"];
  const picket = once("picket", () => { const { canvas, ctx: g } = makeCanvas(256, 64); for (let i = 0; i < 8; i++) { g.fillStyle = "#f6f4ee"; g.fillRect(i * 32 + 6, 8, 18, 56); g.beginPath(); g.moveTo(i * 32 + 6, 8); g.lineTo(i * 32 + 15, 0); g.lineTo(i * 32 + 24, 8); g.fill(); } g.fillRect(0, 22, 256, 6); g.fillRect(0, 48, 256, 6); return toTexture(canvas, [1, 1]); });
  const privacy = std({ map: canvasTex("wood", 256, 64, (g) => { g.fillStyle = "#9a7450"; g.fillRect(0, 0, 256, 64); for (let i = 0; i < 16; i++) { g.fillStyle = `rgba(0,0,0,${0.1 + (i % 3) * 0.05})`; g.fillRect(i * 16, 0, 2, 64); } }, [4, 1]) });
  let hi = 0;
  for (let x = -250; x <= 116; x += 34, hi++) {
    const W = 18 + (hi % 3) * 2, D = 16, H = 10 + (hi % 2) * 9, zf = 28, sid = sidings[hi % sidings.length], trim = std({ color: "#f6f4ee" });
    const wall = std({ map: siding(sid, [W / 8, H / 8]) });
    const g = new THREE.Group(); g.position.set(x, 0, 0); root.add(g);
    // body and gable
    box([0, H / 2, zf + D / 2], [W, H, D], wall, 0, g);
    const rh = 6 + (hi % 2), prism = new THREE.ExtrudeGeometry(new THREE.Shape([V2(-D / 2, 0), V2(D / 2, 0), V2(0, rh)]), { depth: W, bevelEnabled: false });
    prism.translate(0, 0, -W / 2); prism.rotateY(Math.PI / 2);
    put(prism, wall, [0, H, zf + D / 2], [1, 1, 1], [0, 0, 0], g);
    const roofM = std({ map: shingles(roofs[hi % roofs.length], [W / 6, 3]) }), th = Math.atan(rh / (D / 2)), L = Math.hypot(D / 2 + 1, rh * (D / 2 + 1) / (D / 2));
    for (const s of [-1, 1]) put(BOX, roofM, [0, H + rh / 2 - 0.4 * 0 - (rh * 1) / (D) , zf + D / 2 + s * ((D / 2 + 1) / 2)], [W + 1.6, 0.35, L], [s * th, 0, 0], g);
    box([0, H + 0.1, zf - 0.4], [W + 0.4, 0.4, 0.8], trim, 0, g); // fascia
    put(new THREE.BoxGeometry(1.6, 4, 1.6), std({ map: brick("#8a4a3a", [0.5, 1]) }), [W / 2 - 3, H + rh, zf + D / 2 + 2], [1, 1, 1], [0, 0, 0], g); // chimney
    // front: door with porch, windows with shutters, upper windows on two-storey houses
    const doorC = doors[hi % doors.length], dx = -W / 2 + 4;
    box([dx, 3.8, zf - 0.08], [3.4, 7.6, 0.2], std({ color: doorC, roughness: 0.5 }), 0, g);
    box([dx + 1.1, 3.8, zf - 0.25], [0.25, 0.25, 0.25], std({ color: "#d8b040", metalness: 0.7, roughness: 0.3 }), 0, g);
    box([dx, 7.9, zf - 0.1], [4.2, 0.4, 0.3], trim, 0, g);
    box([dx, 0.35, zf - 2], [6, 0.7, 4], concrete, 0, g); box([dx, 9, zf - 2], [6.4, 0.3, 4.4], trim, 0, g); // porch slab and roof
    for (const sx of [-1, 1]) box([dx + sx * 2.8, 4.6, zf - 3.8], [0.4, 8.6, 0.4], trim, 0, g);
    box([dx + 3, 9.6, zf - 1.5], [0.5, 0.5, 0.5], glow("#ffe0a0", 3), 0, g); // porch light
    const wins: [number, number][] = [[dx + 7, 4.8]];
    if (H > 15) wins.push([dx, 14.5], [dx + 7, 14.5]);
    for (const [wx, wy] of wins) {
      plane([wx, wy, zf - 0.06], 4.2, 4.4, winMat("house"), Math.PI, g);
      box([wx, wy - 2.5, zf - 0.3], [5, 0.3, 0.6], trim, 0, g);
      for (const sx of [-1, 1]) box([wx + sx * 2.8, wy, zf - 0.15], [1.1, 4.6, 0.15], std({ color: shade(sid, -0.25) }), 0, g);
    }
    // attached garage, driveway, car
    const gx = W / 2 + 6, gD = 14;
    box([gx, 5, zf + gD / 2 + 1], [12, 10, gD], wall, 0, g);
    box([gx, 10.4, zf + gD / 2 + 1], [13, 0.8, gD + 1], roofM, 0, g);
    plane([gx, 4.2, zf + 0.96], 10, 8, std({ map: canvasTex("garage", 256, 256, (q) => { q.fillStyle = "#f2f0ea"; q.fillRect(0, 0, 256, 256); q.strokeStyle = "rgba(0,0,0,0.2)"; q.lineWidth = 4; for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) q.strokeRect(c * 64 + 8, r * 64 + 8, 48, 48); q.fillStyle = "#2a3a4a"; for (let c = 0; c < 4; c++) q.fillRect(c * 64 + 10, 10, 44, 20); }) }), Math.PI, g);
    box([gx, 0.06, (13 + zf + 1) / 2], [10, 0.12, zf + 1 - 13], concrete, 0, g); // driveway
    if (hi % 3 !== 1) car(x + gx, 20.5, Math.PI + (R() - 0.5) * 0.1);
    // walk, lawn edge, bushes, tree, mailbox, fence
    box([dx, 0.05, (13 + zf - 4) / 2], [2.6, 0.1, zf - 4 - 13], concrete, 0, g);
    for (let i = 0; i < 4; i++) bush(x + dx + 4 + i * 2.6, zf - 1.4, 0.9);
    tree(x - W / 2 + 1 + (hi % 2) * 3, 17.5 + (hi % 2) * 2, 0.9 + R() * 0.3);
    box([dx - 3.5, 2, 14.2], [0.25, 4, 0.25], darkMetal, 0, g); box([dx - 3.5, 4.3, 14.2], [1, 1, 1.8], std({ color: hi % 2 ? "#2a2a2e" : "#f2f0ea" }), 0, g); // mailbox
    const fenceL = gD + 10, fx = -W / 2 - 2.5;
    if (hi % 2 === 0) plane([x + fx, 1.7, zf + fenceL / 2 - 4], fenceL, 3.4, std({ map: picket, transparent: true, alphaTest: 0.5, side: THREE.DoubleSide }), Math.PI / 2);
    else box([fx, 2.6, zf + fenceL / 2], [0.3, 5.2, fenceL], privacy, 0, g);
    box([0, 2.6, zf + 2 * D], [34, 5.2, 0.3], privacy, 0, g); // back fence
  }

  // ---------------------------------------------------------------- shops (north side, facing +Z)
  const storefront = (x0: number, x1: number, h: number, upper: THREE.Material, lower: THREE.Material, kind: "bakery" | "store" | "office") => {
    const w = x1 - x0, cx = (x0 + x1) / 2, zf = -20, d = 22;
    box([cx, h / 2, zf - d / 2], [w, h, d], upper);
    box([cx, 2.2, zf + 0.15], [w + 0.2, 4.4, 0.3], lower);
    box([cx, h + 0.5, zf - d / 2], [w + 0.6, 1, d + 0.6], std({ color: "#3a3c40" })); // parapet
    const n = Math.floor(w / 7);
    for (let i = 0; i < n; i++) { const wx = x0 + (i + 0.5) * (w / n); if (Math.abs(wx - cx) < 3) continue; plane([wx, 5.5, zf + 0.32], w / n - 1, 6.2, winMat(kind, 0.95)); }
    return { cx, zf };
  };
  // bakery
  {
    const { cx, zf } = storefront(-50, -26, 15, std({ map: brick("#a85a40", [3, 2]) }), std({ color: "#2f4f4a" }), "bakery");
    box([cx, 4.2, zf + 0.25], [3.6, 7.8, 0.2], std({ map: windowTex(night, "shop"), roughness: 0.2 })); // glass door
    const aw = canvasTex("awn", 256, 64, (g) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#f4ecd8" : "#2f7a70"; g.fillRect(i * 32, 0, 32, 64); } }, [3, 1]);
    put(BOX, std({ map: aw }), [cx, 9.6, zf + 2.2], [23, 0.3, 4.6], [0.35, 0, 0]);
    box([cx, 12, zf + 0.4], [18, 3.2, 0.3], std({ map: signTex("SUNRISE BAKERY", "#2f4f4a", "#f6e6c4", "fresh bread · cakes · coffee", "bread"), roughness: 0.5, emissive: "#ffffff", emissiveMap: signTex("SUNRISE BAKERY", "#2f4f4a", "#f6e6c4", "fresh bread · cakes · coffee", "bread"), emissiveIntensity: night ? 0.3 : 0 }));
    for (const tx of [cx - 7, cx + 6]) { // café tables with umbrellas
      put(new THREE.CylinderGeometry(1.4, 1.4, 0.15, 16), std({ color: "#f2f0ea" }), [tx, 2.6, -14.8]); put(new THREE.CylinderGeometry(0.12, 0.12, 2.6, 8), darkMetal, [tx, 1.3, -14.8]);
      put(new THREE.CylinderGeometry(0.08, 0.08, 7, 6), darkMetal, [tx, 3.5, -14.8]); put(new THREE.ConeGeometry(3.6, 1.4, 8), std({ color: "#2f7a70" }), [tx, 7.4, -14.8]);
      for (const sx of [-1, 1]) box([tx + sx * 2.2, 1.2, -14.8], [1.2, 2.4, 1.2], std({ color: "#2f7a70" }));
    }
    put(new THREE.BoxGeometry(2.4, 3.6, 0.2), std({ map: canvasTex("chalk", 128, 192, (g) => { g.fillStyle = "#26302c"; g.fillRect(0, 0, 128, 192); g.strokeStyle = "#8a6a4a"; g.lineWidth = 10; g.strokeRect(0, 0, 128, 192); g.fillStyle = "#f4f0e8"; g.font = "bold 22px Arial"; g.textAlign = "center"; g.fillText("TODAY", 64, 50); g.font = "18px Arial"; g.fillText("sourdough", 64, 90); g.fillText("cinnamon", 64, 118); g.fillText("rolls  $3", 64, 142); }) }), [cx + 1.5, 1.8, -12.8], [1, 1, 1], [-0.2, 0.3, 0]);
  }
  // bank
  {
    const zf = -20, cx = 0, h = 20;
    const stone = std({ map: panels("#d8d4cc", [4, 3]) }), glassM = std({ map: windowTex(night, "office"), roughness: 0.1, metalness: 0.3, emissive: night ? "#ffe0b0" : "#000", emissiveIntensity: night ? 0.12 : 0 });
    box([cx, h / 2, zf - 12], [36, h, 24], stone);
    plane([cx, 10, zf + 0.02], 24, 15, glassM);
    for (const x of [-12, -6, 0, 6, 12]) box([x, 10, zf + 0.3], [0.5, 15, 0.5], darkMetal);
    for (const sx of [-1, 1]) box([sx * 15, h / 2, zf + 0.4], [6, h, 1], stone);
    box([cx, h + 0.4, zf - 12], [37, 0.8, 25], std({ color: "#2a2e34" }));
    box([cx, 8.4, zf + 3], [14, 0.5, 6], darkMetal); // entrance canopy
    for (const sx of [-1, 1]) box([sx * 6.5, 4.2, zf + 5.6], [0.4, 8.4, 0.4], darkMetal);
    box([cx, 4, zf + 0.35], [5, 8, 0.2], std({ map: windowTex(night, "shop"), roughness: 0.1 }));
    const st = signTex("HARBOR TRUST BANK", "#173a5e", "#f2f2ee", undefined, "bank");
    box([cx, 17.5, zf + 0.5], [24, 3.6, 0.3], std({ map: st, emissive: "#fff", emissiveMap: st, emissiveIntensity: night ? 0.22 : 0 }));
    box([15, 3, zf + 1.1], [3, 6, 1.2], std({ color: "#3a4048" })); box([15, 4, zf + 1.72], [2.2, 1.6, 0.05], glow("#60b0ff", 1.5)); // ATM
    for (const sx of [-1, 1]) { box([sx * 10, 1, -14.5], [3, 2, 3], std({ color: "#8a8a86" })); bush(sx * 10, -14.5, 1.1); }
  }
  // convenience store
  {
    const { cx, zf } = storefront(26, 54, 12, std({ color: "#e8e4dc" }), std({ color: "#c8c4bc" }), "store");
    const st = signTex("CORNER MART", "#c42a26", "#ffffff", "OPEN 24/7 · SNACKS · ICE · COFFEE");
    box([cx, 10, zf + 0.5], [28.4, 3.4, 0.6], std({ map: st, emissive: "#fff", emissiveMap: st, emissiveIntensity: night ? 0.35 : 0.05 }));
    box([cx, 4, zf + 0.35], [4.4, 8, 0.2], std({ map: windowTex(night, "shop"), roughness: 0.1 }));
    box([cx + 9, 2, -17.6], [5, 4, 2.4], std({ color: "#f2f6fa" })); box([cx + 9, 2.8, -16.38], [4.4, 1.2, 0.05], std({ map: signTex("ICE", "#2a7ad0", "#ffffff") }));
    box([cx - 9, 1.6, -15], [1.6, 3.2, 1.6], std({ color: "#2a5a9a" })); box([cx - 11.5, 1.5, -15], [1.4, 3, 1.4], std({ color: "#3a4a3a" })); // news box, bin
  }
  // ---------------------------------------------------------------- school (set back, lawn, flagpole, bus)
  {
    const zf = -48, x0 = 75, x1 = 160, cx = (x0 + x1) / 2, h = 22;
    const br = std({ map: brick("#b0604a", [10, 3]) });
    box([cx, h / 2, zf - 14], [x1 - x0, h, 28], br);
    box([cx, h + 0.5, zf - 14], [x1 - x0 + 1, 1, 29], std({ color: "#e8e4dc" }));
    for (let i = 0; i < 11; i++) for (const wy of [6, 15]) { const wx = x0 + 5 + i * 7.6; if (Math.abs(wx - cx) < 6) continue; plane([wx, wy, zf + 0.03], 5.4, 5.6, winMat("school", 0.3)); box([wx, wy - 3, zf + 0.3], [6, 0.4, 0.6], std({ color: "#e8e4dc" })); }
    box([cx, 6, zf + 4], [14, 0.6, 8], std({ color: "#e8e4dc" })); for (const sx of [-1, 1]) box([cx + sx * 6.4, 3, zf + 7.6], [0.6, 6, 0.6], std({ color: "#e8e4dc" }));
    box([cx, 3.5, zf + 0.3], [8, 7, 0.2], std({ map: windowTex(night, "shop"), roughness: 0.1 }));
    const st = signTex("BAYVIEW ELEMENTARY", "#f6f2e8", "#1e3a6a", "Home of the Gulls", "school");
    box([cx + 28, 0.6, -22], [16, 1.2, 1.4], std({ color: "#8a7a6a" })); box([cx + 28, 2.6, -22], [15, 3.4, 0.5], std({ map: st }));
    box([cx, 0.06, (zf + -13) / 2], [5, 0.12, -13 - zf], concrete);
    // flagpole and flag (stars and stripes pattern)
    put(new THREE.CylinderGeometry(0.15, 0.2, 24, 8), std({ color: "#d8d8dc", metalness: 0.6, roughness: 0.3 }), [cx - 14, 12, -30]);
    const flag = canvasTex("flag", 256, 160, (g) => { for (let i = 0; i < 13; i++) { g.fillStyle = i % 2 ? "#f4f4f4" : "#b22234"; g.fillRect(0, (i * 160) / 13, 256, 160 / 13 + 1); } g.fillStyle = "#3c3b6e"; g.fillRect(0, 0, 104, 86); g.fillStyle = "#fff"; for (let r = 0; r < 5; r++) for (let c = 0; c < 6; c++) g.fillRect(8 + c * 16, 8 + r * 16, 4, 4); });
    plane([cx - 11.6, 21.5, -30], 4.8, 3, std({ map: flag, side: THREE.DoubleSide }));
    for (let i = 0; i < 4; i++) tree(x0 + 4 + i * 26, -36 + (i % 2) * 4, 1.1);
    // lunch outside (2026-12-04, "Left Behind", setParams lunch): picnic tables on the lawn, a serving table with steel pans
    if (p.lunch) {
      const wood = std({ color: "#8a6a4a" }), green = std({ color: "#3a7a5a" });
      for (const [tx, tz] of [[92, -24], [106, -20], [129, -20], [143, -24], [92, -36], [143, -36]]) {
        box([tx, 2.3, tz], [8, 0.3, 3.2], green); for (const sz of [-1, 1]) box([tx, 1.3, tz + sz * 2.6], [8, 0.25, 1.1], wood);
        for (const sx of [-1, 1]) box([tx + sx * 3.2, 1.1, tz], [0.3, 2.2, 5.6], wood);
      }
      box([cx + 13, 1.8, -33], [10, 0.3, 3], std({ color: "#d8dce0", metalness: 0.5, roughness: 0.3 })); for (const sx of [-1, 1]) box([cx + 13 + sx * 4.6, 0.9, -33], [0.3, 1.8, 2.6], std({ color: "#9aa0a8" }));
      for (let k = 0; k < 4; k++) { box([cx + 9.6 + k * 2.3, 2.1, -33], [2, 0.35, 1.6], std({ color: "#c8ccd2", metalness: 0.7, roughness: 0.3 })); box([cx + 9.6 + k * 2.3, 2.25, -33], [1.7, 0.06, 1.3], std({ color: ["#e8b04a", "#c8502a", "#7aa84a", "#f2e8c8"][k] })); }
    }
    // school bus at the kerb
    const bus = new THREE.Group(); bus.position.set(cx + 18, 0, -4.2); bus.rotation.y = Math.PI / 2; root.add(bus);
    const yb = std({ color: "#f2b81c", roughness: 0.5 });
    box([0, 3.6, 0], [5, 5.4, 22], yb, 0, bus); box([0, 2.6, 12], [4.8, 3.2, 3], yb, 0, bus); box([0, 1.2, 0], [5.1, 0.4, 22.2], std({ color: "#202020" }), 0, bus);
    for (const sx of [-1, 1]) { for (let i = 0; i < 7; i++) box([sx * 2.52, 4.6, -8 + i * 2.7], [0.05, 1.8, 2.2], glass, 0, bus); for (const z of [-7, 8]) put(new THREE.CylinderGeometry(1.1, 1.1, 0.7, 14), tyre, [sx * 2.2, 1.1, z], [1, 1, 1], [0, 0, Math.PI / 2], bus); }
    box([2.53, 2.9, 0], [0.05, 0.6, 18], std({ map: signTex("SCHOOL BUS", "#f2b81c", "#101010") }), 0, bus);
  }
  // ---------------------------------------------------------------- community park
  {
    const pth = std({ map: noiseTex("path", "#b8a890", "#d4c6ae", [4, 20]) });
    box([-115, 0.05, -45], [5, 0.1, 64], pth); box([-115, 0.05, -45], [80, 0.1, 5], pth);
    // pavilion: white posts, dark hip roof
    const wh = std({ color: "#f4f2ee" });
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) box([-115 + sx * 8, 4.5, -45 + sz * 6], [0.8, 9, 0.8], wh);
    box([-115, 9.2, -45], [18, 0.6, 14], wh);
    put(new THREE.ConeGeometry(13, 5, 4), std({ map: shingles("#3a4a5a", [4, 2]) }), [-115, 12, -45], [1, 1, 0.78], [0, Math.PI / 4, 0]);
    for (const sx of [-1, 1]) { box([-115 + sx * 3, 2.4, -45], [5, 0.3, 3], std({ color: "#8a6a4a" })); for (const sz of [-1, 1]) box([-115 + sx * 3, 1.2, -45 + sz * 2.2], [5, 0.25, 1], std({ color: "#8a6a4a" })); }
    // playground: slide, swings
    const red = std({ color: "#d8402c" }), blue = std({ color: "#2a6ad0" });
    // play tower (2026-12-04): deck at y 5 on four posts, peaked roof, rails, a climbing wall, and a wavy yellow slide
    // running down toward +Z (bottom near (-140, 0.6, -21)); the gap under the deck is open (a cat can sleep there)
    const bark = std({ map: noiseTex("bark", "#6a4a30", "#9a7450", [6, 6]), roughness: 1 });
    put(new THREE.CylinderGeometry(11, 11, 0.12, 40), bark, [-136, 0.06, -28]);
    box([-140, 5, -30], [6, 0.4, 6], blue);
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) put(new THREE.CylinderGeometry(0.28, 0.28, 11, 12), red, [-140 + sx * 2.8, 5.5, -30 + sz * 2.8]);
    put(new THREE.ConeGeometry(4.6, 2.8, 4), std({ color: "#2a9a8a", roughness: 0.6 }), [-140, 12.2, -30], [1, 1, 1], [0, Math.PI / 4, 0]);
    for (const [x, z, w, d] of [[-140, -32.8, 6, 0.2], [-142.8, -30, 0.2, 6], [-137.2, -30, 0.2, 6]] as const) { box([x, 6.6, z], [w, 0.2, d], red); for (let k = -2; k <= 2; k++) box([x + (w > 1 ? k * 1.2 : 0), 5.9, z + (d > 1 ? k * 1.2 : 0)], [0.12, 1.4, 0.12], red); }
    box([-137.1, 2.5, -30], [0.3, 5, 5], std({ color: "#f0c030" })); for (let k = 0; k < 6; k++) put(new THREE.SphereGeometry(0.22, 8, 6), std({ color: ["#e05a4a", "#3a8ae0", "#40b060"][k % 3] }), [-136.9, 0.8 + k * 0.75, -31.5 + (k % 3) * 1.3]);
    { const pts: THREE.Vector3[] = []; for (let k = 0; k <= 12; k++) { const t = k / 12; pts.push(new THREE.Vector3(-140, 5.1 - t * 4.5 + Math.sin(t * Math.PI * 2) * 0.35 * (1 - t), -27 + t * 7.5)); }
      const sl = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 1.1, 14, false);
      const idx = sl.getIndex()!, keep: number[] = []; for (let i = 0; i < idx.count; i += 3) { const v = idx.getX(i) % 15; if (v >= 0 && v <= 7) keep.push(idx.getX(i), idx.getX(i + 1), idx.getX(i + 2)); }
      sl.setIndex(keep); sl.computeVertexNormals();
      const slide = put(sl, std({ color: "#f0c030", roughness: 0.35, side: THREE.DoubleSide }), [0, 0, 0]); slide.rotation.set(0, 0, 0); slide.scale.set(1, 1, 1); }
    for (const sx of [-1, 1]) put(BOX, red, [-128 + sx * 5, 3.5, -30], [0.35, 7.6, 0.35], [0, 0, sx * 0.15]);
    box([-128, 7.2, -30], [10.6, 0.35, 0.35], red);
    for (const sx of [-1, 1]) { box([-128 + sx * 2, 4.2, -30], [0.06, 5.6, 0.06], darkMetal); box([-128 + sx * 2, 1.4, -30], [1.6, 0.2, 0.9], std({ color: "#202020" })); }
    for (const bx of [-100, -90]) { box([bx, 1.2, -16], [5, 0.3, 1.4], std({ color: "#7a5a3a" })); box([bx, 2.2, -16.8], [5, 1.4, 0.25], std({ color: "#7a5a3a" })); }
    const st = signTex("BAYVIEW COMMUNITY PARK", "#2f5a3e", "#f4f0e0");
    box([-88, 0.6, -15], [12, 1.2, 1.2], std({ color: "#8a7a6a" })); box([-88, 2.6, -15], [11, 3, 0.4], std({ map: st }));
    for (let i = 0; i < 9; i++) tree(-158 + (i % 3) * 30 + R() * 6, -25 - Math.floor(i / 3) * 22 + R() * 6, 1 + R() * 0.4);
  }
  // shopfront trees in pits, hydrant
  for (const x of [-56, -22, 22, 60]) tree(x, -11, 0.8);
  box([20, 1, -9.6], [0.9, 2, 0.9], std({ color: "#d02a20" }));

  // ---------------------------------------------------------------- harbour, pier, lighthouse
  const fx: Vfx[] = [];
  {
    const boards = std({ map: canvasTex("deck", 256, 256, (g) => { g.fillStyle = "#a07a56"; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 16; i++) { g.fillStyle = `rgba(0,0,0,${0.08 + (i % 3) * 0.05})`; g.fillRect(0, i * 16, 256, 2); g.fillStyle = `rgba(255,240,220,${0.05 * (i % 2)})`; g.fillRect(0, i * 16 + 2, 256, 6); } }, [12, 1]) });
    box([187, 0.12, 20], [26, 0.24, 200], concrete); // harbour plaza
    box([201, -2.5, 0], [2, 5.4, 300], std({ map: panels("#a8a49c", [30, 1]) })); // seawall
    box([200.3, 0.9, 20], [0.15, 1.6, 200], std({ color: "#2e3236", metalness: 0.4 })); box([200.3, 1.7, 20], [0.3, 0.2, 200], darkMetal); // rail
    // pier deck, pilings, rails, lamps, benches, wide end
    const deckY = 0.6, z0 = -20;
    box([245, deckY - 0.3, z0], [90, 0.6, 9], boards);
    box([295, deckY - 0.3, z0], [16, 0.6, 20], boards);
    for (let x = 202; x <= 300; x += 6) for (const sz of [-1, 1]) put(new THREE.CylinderGeometry(0.4, 0.45, 9, 8), std({ color: "#5a4634" }), [x, -4, z0 + sz * (x > 285 ? 9.5 : 4.2)]);
    for (const sz of [-1, 1]) { box([243.5, deckY + 1.9, z0 + sz * 4.3], [87, 0.25, 0.25], std({ color: "#f2f0ea" })); for (let x = 202; x <= 286; x += 3) box([x, deckY + 1, z0 + sz * 4.3], [0.2, 2, 0.2], std({ color: "#f2f0ea" })); }
    for (let x = 212; x <= 280; x += 22) { box([x, deckY + 5, z0 + 3.8], [0.3, 10, 0.3], darkMetal); box([x, deckY + 10, z0 + 3.4], [0.8, 0.6, 1.2], lampHead); box([x + 11, deckY + 1, z0 - 3.4], [4, 0.3, 1.2], std({ color: "#7a5a3a" })); }
    box([192, 2.2, -50], [10, 4.4, 8], std({ color: "#f2f0ea" })); box([192, 5.2, -50], [11, 1.6, 9], std({ color: "#2f7a70" })); // harbour kiosk
    box([192, 3, -54.1], [7, 1.4, 0.2], std({ map: signTex("HARBOR SNACKS", "#2f7a70", "#ffffff", undefined, "anchor") }));
    // boats
    for (const [bx, bz, c] of [[230, -2, "#f4f2ee"], [262, -38, "#2a4a7a"], [222, -40, "#c84030"]] as [number, number, string][]) {
      const hull = std({ color: c, roughness: 0.5 });
      put(new THREE.CylinderGeometry(2.4, 1.4, 12, 6, 1), hull, [bx, -0.4, bz], [1, 1, 0.6], [Math.PI / 2, 0, Math.PI / 2]);
      box([bx - 1, 1.8, bz], [4, 2.4, 3], std({ color: "#f4f2ee" })); box([bx - 1, 2.4, bz + 1.51], [3.2, 0.9, 0.05], glass);
      box([bx + 1, 6, bz], [0.2, 8, 0.2], std({ color: "#d8d8dc" }));
    }
    // lighthouse on a rocky islet
    const lx = 282, lz = 20, rock = std({ color: "#7a7a78", flatShading: true, roughness: 1 });
    for (let i = 0; i < 9; i++) put(new THREE.IcosahedronGeometry(4 + R() * 4, 0), rock, [lx + (R() - 0.5) * 16, -1, lz + (R() - 0.5) * 16]);
    const bandTex = canvasTex("lhb", 64, 256, (g) => { for (let i = 0; i < 4; i++) { g.fillStyle = i % 2 ? "#c8302a" : "#f6f4ee"; g.fillRect(0, i * 64, 64, 64); } }, [6, 1]);
    put(new THREE.CylinderGeometry(3.2, 4.6, 34, 24), std({ map: bandTex }), [lx, 18, lz]);
    put(new THREE.CylinderGeometry(4.4, 4.4, 0.6, 24), darkMetal, [lx, 35.2, lz]);
    put(new THREE.CylinderGeometry(2.6, 2.6, 4, 16), std({ color: "#fff6d0", emissive: "#fff2c0", emissiveIntensity: (p.lamp ?? night) ? 4 : 0.2, roughness: 0.1, transparent: true, opacity: 0.85 }), [lx, 37.5, lz]);
    put(new THREE.ConeGeometry(3.2, 3, 16), std({ color: "#c8302a" }), [lx, 41, lz]);
    for (let i = 0; i < 16; i++) { const a = (i / 16) * Math.PI * 2; box([lx + Math.cos(a) * 4.2, 36.2, lz + Math.sin(a) * 4.2], [0.12, 1.6, 0.12], darkMetal); }
    box([lx - 6, 3, lz + 2], [8, 6, 7], std({ color: "#f6f4ee" })); box([lx - 6, 6.6, lz + 2], [9, 1.2, 8], std({ color: "#c8302a" }));
    if (p.lamp ?? night) { const l = new THREE.PointLight("#fff0c0", 300, 120, 1.4); l.position.set(lx, 38, lz); root.add(l); }
    // Ash Lane: weathered fishermen's cottages facing the harbour plaza, nets drying, lobster traps
    const shingleSide = ["#8a9aa8", "#7a9a8a", "#a8a49a", "#6a7a8a"];
    for (let i = 0; i < 5; i++) {
      const z = 26 + i * 17, c = shingleSide[i % 4], g = new THREE.Group(); g.position.set(166, 0, z); root.add(g);
      const wall = std({ map: shingles(c, [2, 2]) }), wt = std({ color: "#f4f2ee" });
      box([0, 5, 0], [12, 10, 13], wall, 0, g);
      for (const s2 of [-1, 1]) put(BOX, std({ map: shingles("#4a4a50", [3, 2]) }), [0, 12.1, s2 * 3.75], [13, 0.35, 9.5], [s2 * 0.656, 0, 0], g);
      const pr = new THREE.ExtrudeGeometry(new THREE.Shape([V2(-6.5, 0), V2(6.5, 0), V2(0, 5)]), { depth: 12, bevelEnabled: false }); pr.translate(0, 0, -6); pr.rotateY(Math.PI / 2);
      put(pr, wall, [0, 10, 0], [1, 1, 1], [0, 0, 0], g);
      box([6.05, 3.7, -2.5], [0.2, 7.4, 3], std({ color: doors[(i + 2) % doors.length] }), 0, g);
      plane([6.08, 5, 2.8], 3.6, 3.8, winMat("house", 0.8), Math.PI / 2, g); box([6.2, 2.9, 2.8], [0.5, 0.3, 4.2], wt, 0, g);
      box([8, 0.4, 0], [4, 0.8, 12], boards, 0, g); box([9.8, 2.2, 0], [0.2, 0.15, 12], wt, 0, g);
      for (const dz of [-5.8, 5.8]) box([9.8, 1.4, dz], [0.25, 2.8, 0.25], wt, 0, g);
      box([7.6, 9.4, -2.5], [0.4, 0.4, 0.4], glow("#ffe0a0", 3), 0, g);
      // nets on a rack, a stack of traps
      const net = std({ color: "#5a7a6a", transparent: true, opacity: 0.85 }), post = std({ color: "#5e4630" });
      for (const dz of [8.2, 12.2]) box([13, 1.8, dz - 17 / 2 + 2], [0.2, 3.6, 0.2], post, 0, g);
      box([13, 2.2, 2.2 - 17 / 2 + 2 + 6.2], [0.06, 2.6, 3.8], net, 0, g);
      for (let k = 0; k < 3; k++) box([10.5 + (k % 2) * 1.3, 0.5 + Math.floor(k / 2) * 1, -6.6], [1.2, 0.9, 1.6], std({ color: k % 2 ? "#c89a5a" : "#3a6a5a" }), 0, g);
    }
    box([172, 3, 20], [0.25, 6, 0.25], darkMetal); box([172, 6.2, 20], [5, 1.1, 0.15], std({ map: signTex("ASH LANE", "#1e5a3a", "#ffffff") }));
    if (p.sign) { // the town's welcome sign
      const sg = new THREE.Group(); sg.position.set(196, 0, 10.5); sg.rotation.y = -1.27; root.add(sg);
      const t = once("welcome" + p.sign.join("|"), () => { const { canvas, ctx: g } = makeCanvas(1024, 600); g.fillStyle = "#f4f0e4"; g.fillRect(0, 0, 1024, 600); g.strokeStyle = "#1e3a5a"; g.lineWidth = 24; g.strokeRect(20, 20, 984, 560);
        g.fillStyle = "#1e3a5a"; g.textAlign = "center"; g.textBaseline = "middle"; const n = p.sign!.length; p.sign!.forEach((l, i) => { g.font = `bold ${i === 0 ? 96 : 76}px "Helvetica Neue", Arial, sans-serif`; g.fillText(l, 512, 300 + (i - (n - 1) / 2) * 120, 920); }); return toTexture(canvas, [1, 1]); });
      for (const sx of [-1, 1]) box([sx * 5.4, 4, 0], [0.7, 8, 0.7], std({ color: "#5e4630" }), 0, sg);
      box([0, 7.2, 0], [11.2, 6.6, 0.4], std({ color: "#1e3a5a" }), 0, sg);
      plane([0, 7.2, 0.21], 10.6, 6.2, std({ map: t, roughness: 0.6 }), 0, sg);
      for (let k = 0; k < 5; k++) bush(196 + Math.cos(-1.27) * (k - 2) * 2.2, 10.5 - Math.sin(-1.27) * (k - 2) * 2.2 + 1.2, 0.8);
    }
    if (p.water !== false) {
      const w = vfx.get("water")({ pos: [480, -1.1, 0], size: [560, 700], deep: night ? "#0e2a3e" : "#2a7590", light: night ? "#1c4660" : "#4fa2b8", line: night ? "#6a9ab8" : "#d8f2ff", lineAmount: 0.45, foamAmount: 0.06, scale: 0.18 }, p.seed ?? 21);
      root.add(w.object); fx.push(w);
    }
  }
  // distant green hills to the north so the skyline is not empty
  const hill = std({ color: "#5a7a44", flatShading: true, roughness: 1 });
  for (let i = 0; i < 8; i++) put(new THREE.SphereGeometry(60 + R() * 40, 10, 6), hill, [-320 + i * 80, -30, -230 - R() * 60], [1.4, 0.7, 1]);
  return fx;
}
