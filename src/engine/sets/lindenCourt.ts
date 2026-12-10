// SET "lindenCourt" — a modern suburban cul-de-sac (2026-12-04, "Everything Comes Back"). Units are studs, ground y = 0.
//   Turning circle: asphalt radius 28 around (0, 0), tree island radius 8, sidewalk ring 28.4..33 (top y 0.12).
//   Entry road leaves the circle toward -Z (x -8..8), sidewalks to |x| 13, lined with background houses.
//   Six houses face the centre, front walls 46 from it, at angles A = [-135, -80, -25, 30, 85, 140] degrees
//   (angle 0 = +Z, 90 = +X). House i local frame: origin = middle of the front wall, local +Z points at the centre,
//   local +X = world (-cos A, sin A). world = (46 sin A, 0, 46 cos A) + lx * (-cos A, 0, sin A) + lz * (-sin A, 0, -cos A).
//   Front door at local x -4 (porch top y 0.7, doorstep spot local (-4, 0.7, 1.5)); garage at local x 15.
//   Story houses: 3 = Wren (30 deg), 4 = Felix (85 deg, next door), 2 = Mrs. Pruitt (-25 deg, across the circle).
// Params: night, seed, packages ("all" or house indices: a brown-paper parcel on that doorstep), moving (a moving
//   truck and boxes at house 4), porchCam (a phone taped above house 3's porch light), litWindows (0..1).
import * as THREE from "three";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import { std, shade, canvasTex, siding, brick, shingles, noiseTex } from "./suburb";

// 2026-12-04 ("Left Behind"): movingAt (house index for the truck, default 4), leafCar (house index: a car that has not moved
//   in months - flat tyres, leaves on the glass), townLine (z on the entry road: a painted line, a "NOW LEAVING BAYVIEW"
//   sign facing the court, and open fields beyond instead of more houses)
export type LindenParams = { night?: boolean; seed?: number; packages?: "all" | number[]; moving?: boolean; porchCam?: boolean; litWindows?: number; movingAt?: number; leafCar?: number; townLine?: number };
export const LINDEN_ANGLES = [-135, -80, -25, 30, 85, 140];
export const LINDEN_R = 46;
const BOX = new THREE.BoxGeometry(1, 1, 1);
const V2 = (x: number, y: number) => new THREE.Vector2(x, y);

// ------------------------------------------------------------------ textures
const batten = (c: string, rep: [number, number]) => canvasTex("bat" + c, 256, 256, (g) => {
  g.fillStyle = c; g.fillRect(0, 0, 256, 256);
  for (let x = 0; x < 256; x += 32) { g.fillStyle = "rgba(0,0,0,0.16)"; g.fillRect(x + 27, 0, 3, 256); g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(x + 22, 0, 4, 256); }
}, rep);
const slats = (c: string, rep: [number, number]) => canvasTex("slt" + c, 256, 256, (g) => {
  g.fillStyle = shade(c, -0.25); g.fillRect(0, 0, 256, 256);
  for (let x = 0; x < 256; x += 16) { g.fillStyle = shade(c, ((x * 7) % 5) * 0.02 - 0.04); g.fillRect(x + 2, 0, 11, 256); }
}, rep);
const stucco = (c: string, rep: [number, number]) => noiseTex("stu" + c, shade(c, -0.05), shade(c, 0.03), rep);
const seam = (c: string, rep: [number, number]) => canvasTex("seam" + c, 256, 256, (g) => {
  g.fillStyle = c; g.fillRect(0, 0, 256, 256);
  for (let x = 0; x < 256; x += 32) { g.fillStyle = "rgba(255,255,255,0.12)"; g.fillRect(x, 0, 3, 256); g.fillStyle = "rgba(0,0,0,0.3)"; g.fillRect(x + 3, 0, 2, 256); }
}, rep);
const modernWin = (lit: boolean, frame: string, wide = false) => canvasTex("mw" + lit + frame + wide, 256, 256, (g) => {
  const gr = g.createLinearGradient(0, 0, 0, 256);
  if (lit) { gr.addColorStop(0, "#ffe6b4"); gr.addColorStop(1, "#f2b070"); } else { gr.addColorStop(0, "#6c8aa6"); gr.addColorStop(0.5, "#25374c"); gr.addColorStop(1, "#33495f"); }
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  if (lit) { g.fillStyle = "rgba(120,70,40,0.35)"; g.fillRect(150, 150, 70, 90); g.beginPath(); g.arc(70, 120, 26, 0, Math.PI * 2); g.fill(); } // a lamp shade and a shelf inside
  else { g.fillStyle = "rgba(255,255,255,0.2)"; g.beginPath(); g.moveTo(30, 256); g.lineTo(140, 0); g.lineTo(175, 0); g.lineTo(65, 256); g.fill(); }
  g.fillStyle = lit ? "rgba(255,248,236,0.55)" : "rgba(236,236,232,0.5)"; g.fillRect(10, 10, 236, 30); // blind
  g.strokeStyle = frame; g.lineWidth = 18; g.strokeRect(0, 0, 256, 256); g.lineWidth = 9;
  g.beginPath(); g.moveTo(128, 0); g.lineTo(128, 256); if (!wide) { g.moveTo(0, 150); g.lineTo(256, 150); } g.stroke();
});
const parcelTex = () => canvasTex("parcel", 256, 256, (g) => {
  g.fillStyle = "#b58a5a"; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(${i % 2 ? 90 : 210},${i % 2 ? 60 : 170},${i % 2 ? 30 : 120},0.12)`; g.fillRect((i * 53) % 256, (i * 97) % 256, 60, 2); } // paper creases
  g.fillStyle = "#e8dcc0"; g.fillRect(120, 0, 16, 256); g.fillRect(0, 120, 256, 16); // twine
  g.fillStyle = "#f6f2e8"; g.save(); g.translate(64, 64); g.rotate(-0.08); g.fillRect(-46, -26, 92, 52); // name label, handwritten
  g.strokeStyle = "#2a2a3a"; g.lineWidth = 4; g.beginPath(); g.moveTo(-34, -4); for (let k = 0; k < 9; k++) g.quadraticCurveTo(-30 + k * 8, -16 + (k % 2) * 18, -26 + k * 8, 2); g.stroke();
  g.lineWidth = 2; g.beginPath(); g.moveTo(-34, 14); g.lineTo(30, 14); g.stroke(); g.restore();
});
const garageTex = (c: string) => canvasTex("gar" + c, 256, 256, (q) => {
  q.fillStyle = c; q.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 32) { q.fillStyle = "rgba(0,0,0,0.18)"; q.fillRect(0, y + 29, 256, 3); }
  q.fillStyle = "rgba(30,40,54,0.85)"; for (let c2 = 0; c2 < 4; c2++) q.fillRect(c2 * 64 + 8, 40, 48, 22);
});

export function buildLindenCourt(scene: THREE.Scene, p: LindenParams) {
  const night = !!p.night, R = rng(p.seed ?? 5), root = new THREE.Group(); scene.add(root);
  const lit = p.litWindows ?? (night ? 0.55 : 0);
  const put = (geo: THREE.BufferGeometry, m: THREE.Material, pos: [number, number, number], s: [number, number, number] = [1, 1, 1], rot: [number, number, number] = [0, 0, 0], parent: THREE.Object3D = root) => {
    const o = new THREE.Mesh(geo, m); o.position.set(...pos); o.scale.set(...s); o.rotation.set(...rot); o.castShadow = true; o.receiveShadow = true; parent.add(o); return o;
  };
  const box = (parent: THREE.Object3D, pos: [number, number, number], s: [number, number, number], m: THREE.Material, rotY = 0) => put(BOX, m, pos, s, [0, rotY, 0], parent);
  const plane = (parent: THREE.Object3D, pos: [number, number, number], w: number, h: number, m: THREE.Material, rotY = 0) => { const o = put(new THREE.PlaneGeometry(w, h), m, pos, [1, 1, 1], [0, rotY, 0], parent); o.castShadow = false; return o; };
  const glow = (c: string, k: number) => std({ color: c, emissive: c, emissiveIntensity: night ? k : 0, roughness: 0.4 });
  const flat = (geo: THREE.BufferGeometry, m: THREE.Material, y: number, x = 0, z = 0) => { const o = put(geo, m, [x, y, z], [1, 1, 1], [-Math.PI / 2, 0, 0]); o.castShadow = false; return o; };

  // ground, circle, island, sidewalk ring, entry road
  const grass = std({ map: noiseTex("lgrass", "#4f7c34", "#8ab454", [110, 110]), roughness: 1 });
  flat(new THREE.PlaneGeometry(900, 900), grass, 0, 0, -150);
  const asphalt = std({ map: noiseTex("asph", "#34363a", "#55585c", [12, 12]), roughness: 0.95 });
  flat(new THREE.CircleGeometry(28.4, 72), asphalt, 0.03);
  const concrete = std({ map: noiseTex("lconc", "#b8b4ac", "#d6d2ca", [14, 14], (g) => { g.fillStyle = "rgba(60,60,60,0.35)"; for (let x = 0; x < 512; x += 48) g.fillRect(x, 0, 3, 512); }), roughness: 0.9 });
  const ring = (r0: number, r1: number, h: number, m: THREE.Material, y0 = 0) => { const sh = new THREE.Shape(); sh.absarc(0, 0, r1, 0, Math.PI * 2, false); const hole = new THREE.Path(); hole.absarc(0, 0, r0, 0, Math.PI * 2, true); sh.holes.push(hole); const g = new THREE.ExtrudeGeometry(sh, { depth: h, bevelEnabled: false, curveSegments: 72 }); const o = put(g, m, [0, y0 + h, 0], [1, 1, 1], [Math.PI / 2, 0, 0]); o.castShadow = false; return o; };
  ring(28.4, 33, 0.12, concrete);
  const curbM = std({ color: "#cac6be" });
  ring(28.1, 28.5, 0.2, curbM);
  ring(7.6, 8.1, 0.3, curbM);
  put(new THREE.CylinderGeometry(7.7, 7.7, 0.28, 48), std({ map: noiseTex("lgrass2", "#4a7a30", "#7aa84a", [4, 4]) }), [0, 0.14, 0]);
  // entry road toward -Z
  const roadM = std({ map: noiseTex("asphR", "#34363a", "#55585c", [3, 40]), roughness: 0.95 });
  flat(new THREE.PlaneGeometry(16.8, 400), roadM, 0.031, 0, -225);
  for (const sx of [-1, 1]) {
    put(BOX, concrete, [sx * 10.8, 0.06, -230], [4.6, 0.12, 400]);
    put(BOX, curbM, [sx * 8.4, 0.1, -230], [0.3, 0.2, 400]);
  }
  // island: a big linden tree, round shrubs, flowers, the street sign
  const trunk = std({ color: "#6a4c36" });
  const leafM = ["#3f7a34", "#4e8a3a", "#5a9440", "#3a6e30", "#689c48"].map((c) => std({ color: c, roughness: 0.9 }));
  const blob = new THREE.IcosahedronGeometry(1, 2);
  const tree = (x: number, z: number, s = 1, parent: THREE.Object3D = root) => {
    put(new THREE.CylinderGeometry(0.45 * s, 0.7 * s, 7 * s, 10), trunk, [x, 3.5 * s, z], [1, 1, 1], [0, 0, 0], parent);
    for (let i = 0; i < 7; i++) { const a = i * 2.4, rr = i === 0 ? 0 : 2.4 * s; put(blob, leafM[Math.floor(R() * 5)], [x + Math.cos(a) * rr, (8.6 + (i % 3) * 1.3) * s, z + Math.sin(a) * rr], [3.3 * s, 2.8 * s, 3.3 * s], [0, 0, 0], parent); }
  };
  const bush = (x: number, z: number, s = 1, parent: THREE.Object3D = root, y = 0) => put(blob, leafM[Math.floor(R() * 5)], [x, y + 0.85 * s, z], [1.35 * s, 0.95 * s, 1.2 * s], [0, 0, 0], parent);
  tree(0, 0, 1.35);
  for (let i = 0; i < 9; i++) { const a = (i / 9) * Math.PI * 2; bush(Math.cos(a) * 5.6, Math.sin(a) * 5.6, 0.8, root, 0.28); }
  const flowers = ["#f2c84a", "#e86a8a", "#f4f0ea", "#b87ae0"].map((c) => std({ color: c, roughness: 0.7 }));
  for (let i = 0; i < 40; i++) { const a = R() * Math.PI * 2, r = 6.6 + R() * 0.8; put(new THREE.SphereGeometry(0.22, 8, 6), flowers[i % 4], [Math.cos(a) * r, 0.5, Math.sin(a) * r]); }
  const signM = std({ color: "#2f6a3e", roughness: 0.5 }), post = std({ color: "#2e3236", roughness: 0.5, metalness: 0.4 });
  box(root, [0, 3, -7.4], [0.25, 6, 0.25], post);
  plane(root, [0, 6.2, -7.48], 6, 1.2, std({ map: canvasTex("lindenSign", 512, 128, (g) => { g.fillStyle = "#2f6a3e"; g.fillRect(0, 0, 512, 128); g.strokeStyle = "#f2f2ea"; g.lineWidth = 6; g.strokeRect(8, 8, 496, 112); g.fillStyle = "#f2f2ea"; g.font = "bold 72px Arial"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("LINDEN CT", 256, 68); }), roughness: 0.5 }), Math.PI);
  box(root, [0, 6.2, -7.4], [6.1, 1.25, 0.12], signM);

  // street lamps around the ring (soft: the last video's lamps bloomed too hot)
  const lampHead = glow("#ffe8c4", 0.9);
  for (const a of [-107, -52, 2, 57, 112, 165, -165]) {
    const t = (a * Math.PI) / 180, x = Math.sin(t) * 31.6, z = Math.cos(t) * 31.6;
    box(root, [x, 6, z], [0.35, 12, 0.35], post);
    put(new THREE.CylinderGeometry(0.5, 0.9, 0.9, 12), post, [x, 12.2, z]);
    put(new THREE.SphereGeometry(0.62, 14, 10), lampHead, [x, 11.6, z]);
    if (night) { const l = new THREE.PointLight("#ffd6a0", 28, 24, 1.8); l.position.set(x, 11, z); root.add(l); }
  }

  // ------------------------------------------------------------ houses
  const STYLES = [
    { kind: "farm", wall: "#f2f0ea", roof: "#26282c", trim: "#1e1f22", door: "#8a5a34", H: 19, frame: "#1e1f22" },
    { kind: "lap", wall: "#6f8aa6", roof: "#3a3c42", trim: "#f6f4ee", door: "#e0a030", H: 19, frame: "#f6f4ee" },
    { kind: "box", wall: "#e8e4dc", roof: "#3a3c40", trim: "#2a2c30", door: "#2a2c30", H: 20, frame: "#2a2c30" },
    { kind: "lap", wall: "#a9b8a0", roof: "#4a4038", trim: "#f6f4ee", door: "#b03a2e", H: 11, frame: "#f6f4ee" },
    { kind: "farm", wall: "#3e4a56", roof: "#1e2024", trim: "#f2f0ea", door: "#c88a4a", H: 19, frame: "#1e1f22" },
    { kind: "box", wall: "#c9c2b4", roof: "#2e3034", trim: "#2a2c30", door: "#3a6a5a", H: 11, frame: "#2a2c30" },
  ] as const;
  const winMat = (frame: string, wide = false) => { const l = R() < lit; return std({ map: modernWin(l, frame, wide), roughness: 0.15, metalness: 0.1, emissive: l ? "#ffffff" : "#000000", emissiveMap: l ? modernWin(true, frame, wide) : null, emissiveIntensity: l ? 0.75 : 0 }); };
  const carColors = ["#c8ccd2", "#2a3a5a", "#9a2a2a", "#f2f2f0", "#3a3c40", "#4a6a8a", "#7a8a6a"];
  const tyre = std({ color: "#18181a" }), glass = std({ color: "#1c2834", roughness: 0.12, metalness: 0.35 });
  const car = (parent: THREE.Object3D, x: number, z: number, rotY: number, c: string) => { // a rounded modern hatchback / SUV
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = rotY; parent.add(g);
    const body = std({ color: c, roughness: 0.3, metalness: 0.35 });
    put(new THREE.CapsuleGeometry(1.0, 7.2, 6, 16), body, [0, 1.65, 0], [2.15, 0.85, 1.05], [Math.PI / 2, 0, 0], g);
    put(new THREE.CapsuleGeometry(1.0, 3.4, 6, 16), glass, [0, 2.85, -0.4], [1.85, 0.75, 1.05], [Math.PI / 2, 0, 0], g);
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) put(new THREE.CylinderGeometry(0.85, 0.85, 0.6, 18), tyre, [sx * 1.95, 0.85, sz * 2.9], [1, 1, 1], [0, 0, Math.PI / 2], g);
    for (const sx of [-1, 1]) { box(g, [sx * 1.35, 1.75, 4.55], [0.9, 0.3, 0.1], glow("#fff6e0", 1.2)); box(g, [sx * 1.4, 1.85, -4.55], [0.9, 0.3, 0.1], std({ color: "#c02020", emissive: "#c02020", emissiveIntensity: night ? 1 : 0.2 })); }
    return g;
  };
  const parcel = (parent: THREE.Object3D, x: number, y: number, z: number, s: number, ry: number) => {
    const pm = std({ map: parcelTex(), roughness: 0.95 }), side = std({ color: "#a87e50", roughness: 0.95 });
    put(BOX, [side, side, pm, side, side, side] as unknown as THREE.Material, [x, y + s * 0.35, z], [s * 1.1, s * 0.7, s * 0.85], [0, ry, 0], parent);
  };

  const house = (g: THREE.Group, st: (typeof STYLES)[number], seed: number, detail: boolean) => {
    const W = 20, D = 16, H = st.H, two = H > 15, trim = std({ color: st.trim, roughness: 0.6 });
    const wall = std({ map: st.kind === "farm" ? batten(st.wall, [W / 8, H / 8]) : st.kind === "lap" ? siding(st.wall, [W / 8, H / 8]) : stucco(st.wall, [W / 16, H / 16]) });
    box(g, [0, H / 2, -D / 2], [W, H, D], wall);
    if (st.kind === "lap") box(g, [0, 1.6, -D / 2], [W + 0.3, 3.2, D + 0.3], std({ map: brick("#8a7a6a", [W / 6, 0.6]) })); // stone skirt
    if (st.kind === "box") { // flat roof with parapet, a warm wood-slat feature panel and a wide window
      box(g, [0, H + 0.4, -D / 2], [W + 0.6, 0.8, D + 0.6], trim);
      box(g, [W / 2 - 4.5, H / 2, 0.12], [7, H - 1, 0.3], std({ map: slats("#c08a54", [3, H / 6]) }));
    } else {
      const rh = st.kind === "farm" ? 8 : 6.5, prism = new THREE.ExtrudeGeometry(new THREE.Shape([V2(-D / 2, 0), V2(D / 2, 0), V2(0, rh)]), { depth: W, bevelEnabled: false });
      prism.translate(0, 0, -W / 2); prism.rotateY(Math.PI / 2);
      put(prism, wall, [0, H, -D / 2], [1, 1, 1], [0, 0, 0], g);
      const roofM = std({ map: st.kind === "farm" ? seam(st.roof, [W / 4, 2]) : shingles(st.roof, [W / 6, 3]), roughness: st.kind === "farm" ? 0.45 : 0.85, metalness: st.kind === "farm" ? 0.3 : 0 });
      const th = Math.atan(rh / (D / 2)), run = D / 2 + 1, L = Math.hypot(run, (rh * run) / (D / 2));
      for (const s of [-1, 1]) put(BOX, roofM, [0, H + rh * (1 - run / 2 / (D / 2)) + 0.2, -D / 2 + s * (run / 2)], [W + 1.4, 0.35, L], [s * th, 0, 0], g);
      if (detail) put(new THREE.BoxGeometry(1.6, 4, 1.6), std({ map: brick("#6a5a52", [0.5, 1]) }), [-W / 2 + 3, H + rh - 1, -D / 2 - 2], [1, 1, 1], [0, 0, 0], g);
    }
    // porch, door, porch light, doormat
    const dx = -4;
    box(g, [dx, 3.8, 0.08], [3.4, 7.6, 0.2], std({ color: st.door, roughness: 0.5 }));
    box(g, [dx, 3.8, 0.12], [0.5, 6, 0.06], std({ color: "#cfe0ea", roughness: 0.1, metalness: 0.2 })); // narrow glass strip
    box(g, [dx + 1.2, 3.8, 0.28], [0.18, 1.4, 0.18], std({ color: "#1e1e20", metalness: 0.6, roughness: 0.3 }));
    box(g, [dx, 7.9, 0.12], [4.4, 0.4, 0.3], trim);
    box(g, [dx, 0.35, 2.2], [7.5, 0.7, 4.4], concrete); box(g, [dx, 0.18, 4.9], [5, 0.36, 1.2], concrete); // slab and step
    box(g, [dx, 0.72, 1.4], [2.6, 0.04, 1.6], std({ color: "#5a4a3a", roughness: 1 }));
    if (st.kind !== "box") { box(g, [dx, 9.0, 2.4], [8, 0.4, 4.8], trim); for (const sx of [-1, 1]) box(g, [dx + sx * 3.5, 4.8, 4.2], [0.45, 8.4, 0.45], trim); }
    else box(g, [dx, 9.0, 1.6], [6.5, 0.5, 3.2], trim);
    box(g, [dx + 2.6, 6.2, 0.3], [0.5, 0.8, 0.4], std({ color: "#1e1e20", metalness: 0.5 }));
    box(g, [dx + 2.6, 6.1, 0.52], [0.36, 0.5, 0.06], glow("#ffe2a8", 1.8)); // porch light
    // windows on every side: front, both sides and the back
    const fw = (x: number, y: number, w: number, h: number) => { plane(g, [x, y, 0.06], w, h, winMat(st.frame, w > 5)); box(g, [x, y - h / 2 - 0.15, 0.25], [w + 0.6, 0.3, 0.5], trim); };
    fw(dx + 7, 4.8, st.kind === "box" ? 7 : 4.4, 4.6);
    if (two) { fw(dx, 14.2, 4.2, 4.2); fw(dx + 7.5, 14.2, 4.2, 4.2); }
    for (const sx of [-1, 1]) for (const zz of [-4, -12]) { const o = plane(g, [sx * (W / 2 + 0.06), 4.8, zz], 3.6, 4, winMat(st.frame)); o.rotation.y = sx * Math.PI / 2; if (two) { const u = plane(g, [sx * (W / 2 + 0.06), 14.2, zz], 3.6, 4, winMat(st.frame)); u.rotation.y = sx * Math.PI / 2; } }
    for (const xx of [-6, 0, 6]) { plane(g, [xx, 4.8, -D - 0.06], 4, 4.4, winMat(st.frame), Math.PI); if (two) plane(g, [xx, 14.2, -D - 0.06], 4, 4.2, winMat(st.frame), Math.PI); }
    box(g, [5, 0.6, -D - 2.5], [8, 1.2, 5], std({ color: "#8a6a4a" })); // back deck
    // attached garage, driveway, lawn, path, beds, mailbox
    const gx = W / 2 + 5.5, gD = 14;
    box(g, [gx, 5, -gD / 2], [11, 10, gD], wall);
    box(g, [gx, 10.3, -gD / 2], [11.8, 0.6, gD + 0.8], trim);
    plane(g, [gx, 4.1, 0.06], 9, 7.8, std({ map: garageTex(st.kind === "farm" ? "#2a2c30" : "#f2f0ea") }));
    box(g, [gx, 0.06, 8.5], [9.5, 0.12, 17], concrete);
    box(g, [dx, 0.06, 10], [2.6, 0.12, 10.4], concrete);
    for (let i = 0; i < 4; i++) bush(dx + 5 + i * 2.4, 0.9, 0.85, g);
    for (let i = 0; i < 2; i++) bush(dx - 4 - i * 2.4, 0.9, 0.85, g);
    if (detail) {
      box(g, [dx - 3.5, 2, 13], [0.25, 4, 0.25], post); box(g, [dx - 3.5, 4.2, 13], [1, 1, 1.8], std({ color: seed % 2 ? "#2a2a2e" : "#f2f0ea" }));
      tree(-W / 2 - 5, 6 + (seed % 2) * 2, 0.85 + (seed % 3) * 0.1, g);
      box(g, [0, 2.6, -D - 12], [W + 26, 5.2, 0.3], std({ map: canvasTex("lwood", 256, 64, (q) => { q.fillStyle = "#9a7450"; q.fillRect(0, 0, 256, 64); for (let i = 0; i < 16; i++) { q.fillStyle = `rgba(0,0,0,${0.1 + (i % 3) * 0.05})`; q.fillRect(i * 16, 0, 2, 64); } }, [6, 1]) })); // back fence
      for (const sx of [-1, 1]) box(g, [sx * (W / 2 + 13), 2.6, -D - 2], [0.3, 5.2, 20], std({ color: "#9a7450" }));
    }
    return { gx, dx };
  };

  const pk = p.packages === "all" ? [0, 1, 2, 3, 4, 5] : p.packages ?? [];
  LINDEN_ANGLES.forEach((deg, i) => {
    const a = (deg * Math.PI) / 180, g = new THREE.Group();
    g.position.set(Math.sin(a) * LINDEN_R, 0, Math.cos(a) * LINDEN_R); g.rotation.y = a + Math.PI; root.add(g);
    const { gx, dx } = house(g, STYLES[i], i, true);
    const movingHere = p.moving && i === (p.movingAt ?? 4);
    if (i === p.leafCar && !movingHere) { // Dad's car: hasn't moved since summer
      const c = car(g, gx, 7, 0.04, "#5a6a7a"); c.position.y = -0.25;
      const leafC = ["#c86a2a", "#d8a030", "#a8502a", "#8a6a3a", "#e0b040"].map((x) => std({ color: x, roughness: 0.9, side: THREE.DoubleSide }));
      const leaf = new THREE.CircleGeometry(0.28, 6);
      for (let k = 0; k < 70; k++) { const lx = (R() - 0.5) * 3.8, lz = -2.6 + R() * 6.2, ly = lz > 1.8 ? 2.55 : lz > -2.4 ? 3.75 : 2.6; const o = put(leaf, leafC[k % 5], [lx, ly + 0.05, lz], [1, 1.4, 1], [-Math.PI / 2 + (R() - 0.5) * 0.5, 0, R() * 6], c); o.castShadow = false; }
      for (let k = 0; k < 30; k++) { const o = put(leaf, leafC[k % 5], [gx + (R() - 0.5) * 9, 0.14, 7 + (R() - 0.5) * 12], [1, 1.4, 1], [-Math.PI / 2, 0, R() * 6], g); o.castShadow = false; }
    } else if (i !== 4 && i % 2 === 0 && !movingHere) car(g, gx, 7, 0.04, carColors[(i * 3) % carColors.length]);
    if (pk.includes(i)) { parcel(g, dx + 0.4, 0.7, 1.6, 1.2, 0.2); if (i === 3) parcel(g, dx - 0.9, 0.7, 2.6, 0.8, -0.4); }
    if (movingHere) { // a plain white box truck backed up the drive, moving boxes on the lawn
      const t = new THREE.Group(); t.position.set(gx, 0, 13); g.add(t);
      box(t, [0, 5.2, 2], [7.4, 8, 13], std({ color: "#f2f2ee", roughness: 0.5 }));
      box(t, [0, 5.2, -4.6], [7.4, 0.5, 0.3], std({ color: "#3a7ab8" }));
      box(t, [0, 3.2, 10.2], [7, 5, 4], std({ color: "#f2f2ee", roughness: 0.4 })); box(t, [0, 4.4, 12.25], [6.2, 2.2, 0.1], glass);
      for (const sx of [-1, 1]) for (const zz of [-1, 8.5]) put(new THREE.CylinderGeometry(1.1, 1.1, 0.8, 18), tyre, [sx * 3.3, 1.1, zz], [1, 1, 1], [0, 0, Math.PI / 2], t);
      const cb = std({ color: "#c49a64", roughness: 0.95 });
      for (const [x, z, s] of [[2, 7, 1.6], [3.5, 6, 1.2], [2.6, 6.4, 1.0], [6, 9, 1.4]] as const) box(g, [x, s / 2 + (s === 1.0 ? 1.6 : 0), z], [s * 1.2, s, s], cb);
    }
    if (i === 3 && p.porchCam) { // a phone taped above Wren's porch light, lens toward the doorstep
      box(g, [dx + 2.6, 7.3, 0.35], [0.5, 0.9, 0.1], std({ color: "#1a1a1e", roughness: 0.3 }));
      box(g, [dx + 2.6, 7.3, 0.36], [0.7, 0.18, 0.12], std({ color: "#c8c0a8", roughness: 0.9 }));
      box(g, [dx + 2.6, 7.6, 0.42], [0.12, 0.12, 0.04], glow("#ff3030", 2));
    }
  });

  // background: houses along the entry road, a ring of trees behind the court, rooftops further out
  for (let k = 0; k < 6; k++) for (const sx of [-1, 1]) {
    const g = new THREE.Group(), z = -70 - k * 36 + (sx > 0 ? 18 : 0);
    if (p.townLine !== undefined && z - 20 < p.townLine) continue; g.position.set(sx * 30, 0, z); g.rotation.y = -sx * Math.PI / 2; root.add(g);
    house(g, STYLES[(k * 2 + (sx > 0 ? 1 : 0)) % 6], k + 10, false);
    if (k % 2 === 0) tree(sx * 17, z - 14, 1);
  }
  for (let i = 0; i < 26; i++) { const a = (i / 26) * Math.PI * 2 + 0.1; if (Math.abs(Math.sin(a)) < 0.3 && Math.cos(a) < 0) continue; tree(Math.sin(a) * (88 + (i % 3) * 8), Math.cos(a) * (88 + (i % 3) * 8), 1.1 + (i % 2) * 0.3); }
  const farRoof = ["#3a3c42", "#4a4038", "#2e3a44", "#5a5e66"].map((c) => std({ color: c })), farWall = ["#e8e4dc", "#a9b8a0", "#6f8aa6", "#d9c9a8"].map((c) => std({ color: c }));
  for (let i = 0; i < 34; i++) {
    const a = (i / 34) * Math.PI * 2, r = 125 + (i % 2) * 22; if (Math.abs(Math.sin(a)) * r < 40 && Math.cos(a) < 0) continue;
    const g = new THREE.Group(); g.position.set(Math.sin(a) * r, 0, Math.cos(a) * r); g.rotation.y = a; root.add(g);
    box(g, [0, 6, 0], [20, 12, 14], farWall[i % 4]);
    const pr = new THREE.ExtrudeGeometry(new THREE.Shape([V2(-8, 0), V2(8, 0), V2(0, 6)]), { depth: 21, bevelEnabled: false }); pr.translate(0, 0, -10.5); pr.rotateY(Math.PI / 2);
    put(pr, farRoof[i % 4], [0, 12, 0], [1, 1, 1], [0, 0, 0], g);
  }
  for (let i = 0; i < 40; i++) { const a = R() * Math.PI * 2, r = 165 + R() * 60; if (p.townLine !== undefined && Math.abs(Math.sin(a) * r) < 18 && Math.cos(a) < 0) continue; tree(Math.sin(a) * r, Math.cos(a) * r, 1.4 + R() * 0.6); }
  if (p.townLine !== undefined) { // the town line: painted stripe, the sign, a farm fence and fields beyond
    const zl = p.townLine, white = std({ color: "#f4f2ea", roughness: 0.6 });
    put(BOX, white, [0, 0.07, zl], [27, 0.04, 0.9]);
    const sg = new THREE.Group(); sg.position.set(-11.8, 0, zl + 1.5); root.add(sg);
    for (const sx of [-1, 1]) box(sg, [sx * 3.6, 4, 0], [0.35, 8, 0.35], post);
    box(sg, [0, 6.4, -0.1], [8.6, 3.4, 0.15], std({ color: "#1f6a3a", roughness: 0.5 }));
    plane(sg, [0, 6.4, 0.0], 8.4, 3.2, std({ map: canvasTex("leaving", 512, 192, (q) => { q.fillStyle = "#1f6a3a"; q.fillRect(0, 0, 512, 192); q.strokeStyle = "#f4f2ea"; q.lineWidth = 6; q.strokeRect(8, 8, 496, 176); q.fillStyle = "#f4f2ea"; q.textAlign = "center"; q.font = "bold 46px Arial"; q.fillText("NOW LEAVING", 256, 76); q.font = "bold 74px Arial"; q.fillText("BAYVIEW", 256, 156); }), roughness: 0.5 }));
    const farm = std({ map: noiseTex("field", "#7a8a3a", "#b8b45a", [40, 20]), roughness: 1 });
    flat(new THREE.PlaneGeometry(600, 300), farm, 0.02, 0, zl - 160);
    flat(new THREE.PlaneGeometry(16.8, 300), roadM, 0.04, 0, zl - 150);
    const rail = std({ color: "#8a6a4a" });
    for (const sx of [-1, 1]) { for (let k = 0; k < 14; k++) box(root, [sx * (14 + k * 6), 1.6, zl - 3], [0.3, 3.2, 0.3], rail); for (const yy of [1.2, 2.4]) box(root, [sx * 53, yy, zl - 3], [78, 0.2, 0.15], rail); }
    for (let k = 0; k < 10; k++) tree((k % 2 ? 1 : -1) * (30 + k * 12), zl - 60 - k * 18, 1.2 + (k % 3) * 0.2);
  }
  void makeCanvas; void toTexture;
}

/** world position of a point given in house i's local frame (see the header) */
export const lindenWorld = (i: number, lx: number, ly: number, lz: number): [number, number, number] => {
  const a = (LINDEN_ANGLES[i] * Math.PI) / 180;
  return [LINDEN_R * Math.sin(a) - lx * Math.cos(a) - lz * Math.sin(a), ly, LINDEN_R * Math.cos(a) + lx * Math.sin(a) - lz * Math.cos(a)];
};
