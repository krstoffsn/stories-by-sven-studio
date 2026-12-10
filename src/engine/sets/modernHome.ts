// SET "modernHome" — Wren's house inside (2026-12-04). room "kitchen" = open kitchen + living room, room "bedroom" =
// Wren's bedroom. Floor y = 0, the room is open toward +Z (camera side); back wall z = -D/2, side walls x = +-W/2.
//   kitchen (W 40, D 26, H 12): counter run on the back wall x -19..1 (counter top y 3.7), island centre (-8, -3.5)
//     (top y 3.8, stools on its +Z side), sofa against the right wall facing -X at x 16, coffee table (10, -2),
//     doorway in the left wall at z 2 (to the hall / front door).
//   bedroom (W 28, D 22, H 11): bed head against the back wall, mattress top y 2.3, bed x -9.5..-3.5, z -11..-2.5;
//     window over the bed's right side (x 2); desk on the right wall z -6; sneakers spot (-2, 0, -1.5).
// Params: room, night (window shows night sky, lamps glow), sneakers ("muddy" | "clean" | "none"), crutches (bool).
import * as THREE from "three";
import { std, shade, canvasTex, noiseTex } from "./suburb";

export type BedroomTheme = { duvet: string; print: string; pillow: string; rug: [string, string]; poster: "planet" | "sun"; lights: boolean };
// the bedroom's colours, so another story's kid does not sleep in Wren's room (2026-12-06, Paper Birds)
const WREN: BedroomTheme = { duvet: "#4aa8a0", print: "#f2c84a", pillow: "#f2c84a", rug: ["#f2c84a", "#f4efe6"], poster: "planet", lights: true };
export type HomeParams = { room?: "kitchen" | "bedroom"; night?: boolean; sneakers?: "muddy" | "clean" | "none"; crutches?: boolean; theme?: Partial<BedroomTheme> };
const BOX = new THREE.BoxGeometry(1, 1, 1);

const planks = (c: string, rep: [number, number]) => canvasTex("plk" + c, 512, 512, (g) => {
  g.fillStyle = c; g.fillRect(0, 0, 512, 512);
  for (let r = 0; r < 8; r++) { const off = (r * 173) % 512; for (let k = -1; k < 2; k++) { g.fillStyle = shade(c, ((r * 37 + k * 11) % 7) * 0.012 - 0.04); g.fillRect(off + k * 512 * 0.62, r * 64 + 2, 512 * 0.6, 61); }
    g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(0, r * 64, 512, 2);
    for (let i = 0; i < 6; i++) { g.strokeStyle = "rgba(90,60,30,0.12)"; g.lineWidth = 1.5; g.beginPath(); const y = r * 64 + 10 + i * 9; g.moveTo(0, y); g.bezierCurveTo(150, y + 4, 300, y - 4, 512, y + 2); g.stroke(); } }
}, rep);
const subway = (rep: [number, number]) => canvasTex("subway", 256, 256, (g) => {
  g.fillStyle = "#c8c6c0"; g.fillRect(0, 0, 256, 256);
  for (let r = 0; r < 16; r++) for (let i = -1; i < 5; i++) { g.fillStyle = r % 3 ? "#f6f5f1" : "#efeee9"; g.fillRect(i * 64 + (r % 2) * 32 + 1.5, r * 16 + 1.5, 61, 13); }
}, rep);
const shaker = (c: string) => canvasTex("shk" + c, 256, 256, (g) => { // a shaker cabinet door with a recessed panel
  g.fillStyle = shade(c, -0.08); g.fillRect(0, 0, 256, 256); g.fillStyle = c; g.fillRect(6, 6, 244, 244);
  g.fillStyle = shade(c, -0.05); g.fillRect(40, 40, 176, 176); g.fillStyle = shade(c, 0.03); g.fillRect(44, 44, 168, 168);
});
const windowView = (night: boolean) => canvasTex("view" + night, 512, 512, (g) => {
  const gr = g.createLinearGradient(0, 0, 0, 512);
  if (night) { gr.addColorStop(0, "#0c1430"); gr.addColorStop(1, "#2a3260"); } else { gr.addColorStop(0, "#8ec2ee"); gr.addColorStop(1, "#d8ecfa"); }
  g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
  if (night) { g.fillStyle = "#fff"; for (let i = 0; i < 60; i++) g.fillRect((i * 97) % 512, (i * 61) % 300, 2, 2); g.fillStyle = "#f4ecd0"; g.beginPath(); g.arc(380, 110, 34, 0, Math.PI * 2); g.fill(); }
  g.fillStyle = night ? "#141a2c" : "#5a8a4a"; for (let i = 0; i < 7; i++) { g.beginPath(); g.arc(i * 90, 420, 70, 0, Math.PI * 2); g.fill(); }
  g.fillStyle = night ? "#1c2238" : "#c9c6bd"; g.fillRect(300, 330, 160, 130); g.fillStyle = night ? "#f0b060" : "#3a4a5a"; g.fillRect(330, 360, 34, 30); g.fillRect(400, 360, 34, 30);
});

export function buildModernHome(scene: THREE.Scene, p: HomeParams) {
  const night = !!p.night, root = new THREE.Group(); scene.add(root);
  const put = (geo: THREE.BufferGeometry, m: THREE.Material | THREE.Material[], pos: [number, number, number], s: [number, number, number] = [1, 1, 1], rot: [number, number, number] = [0, 0, 0], parent: THREE.Object3D = root) => {
    const o = new THREE.Mesh(geo, m); o.position.set(...pos); o.scale.set(...s); o.rotation.set(...rot); o.castShadow = true; o.receiveShadow = true; parent.add(o); return o;
  };
  const box = (pos: [number, number, number], s: [number, number, number], m: THREE.Material | THREE.Material[], rotY = 0) => put(BOX, m, pos, s, [0, rotY, 0]);
  const glow = (c: string, k: number) => std({ color: c, emissive: c, emissiveIntensity: k, roughness: 0.4 });
  const bed = p.room === "bedroom";
  const W = bed ? 28 : 40, D = bed ? 22 : 26, H = bed ? 11 : 12;
  const wallC = bed ? "#e9eef0" : "#f1ede6";
  const wall = std({ map: noiseTex("iwall" + wallC, shade(wallC, -0.03), shade(wallC, 0.01), [3, 2]), roughness: 0.95 });
  const floor = put(new THREE.PlaneGeometry(W + 30, D + 30), std({ map: planks(bed ? "#c89c6c" : "#d2ad7e", [(W + 30) / 14, (D + 30) / 14]), roughness: 0.6 }), [0, 0, 0], [1, 1, 1], [-Math.PI / 2, 0, 0]); floor.castShadow = false;
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(W * 3, D * 3), std({ color: "#f4f2ee", emissive: "#f4f2ee", emissiveIntensity: 0.25 })); ceil.rotation.x = Math.PI / 2; ceil.position.set(0, H, 0); root.add(ceil);
  // back wall with a window cut, side walls; baseboards
  const winX = bed ? 2 : -9, winW = bed ? 6 : 8, wy0 = bed ? 4 : 5.6, wy1 = bed ? 9 : 10;
  const bz = -D / 2;
  box([(-W / 2 + winX - winW / 2) / 2 - 0.5, H / 2, bz - 0.25], [winX - winW / 2 + W / 2 + 1, H, 0.5], wall);
  box([(W / 2 + winX + winW / 2) / 2 + 0.5, H / 2, bz - 0.25], [W / 2 - winX - winW / 2 + 1, H, 0.5], wall);
  box([winX, wy0 / 2, bz - 0.25], [winW, wy0, 0.5], wall); box([winX, (wy1 + H) / 2, bz - 0.25], [winW, H - wy1, 0.5], wall);
  const view = new THREE.Mesh(new THREE.PlaneGeometry(winW * 2.4, (wy1 - wy0) * 2.4), new THREE.MeshBasicMaterial({ map: windowView(night), toneMapped: false, color: night ? "#9aa4c8" : "#ffffff" }));
  view.position.set(winX, (wy0 + wy1) / 2, bz - 6); root.add(view);
  const frameM = std({ color: "#f8f8f6", roughness: 0.5 });
  box([winX, wy0 - 0.15, bz + 0.1], [winW + 1, 0.3, 0.8], frameM); box([winX, wy1 + 0.1, bz - 0.2], [winW + 0.6, 0.25, 0.4], frameM);
  for (const sx of [-1, 0, 1]) box([winX + sx * winW / 2, (wy0 + wy1) / 2, bz - 0.2], [0.22, wy1 - wy0, 0.4], frameM);
  const doorZ = 2;
  for (const sx of [-1, 1]) {
    if (!bed && sx < 0) { box([-W / 2 - 0.25, H / 2, (bz + doorZ - 2.4) / 2], [0.5, H, doorZ - 2.4 - bz], wall); box([-W / 2 - 0.25, H / 2, (doorZ + 2.4 + D) / 2 + 2], [0.5, H, D / 2 + 4 - doorZ - 2.4], wall); box([-W / 2 - 0.25, 9.6, doorZ], [0.5, H - 7.2 + 0.1, 4.8], wall); box([-W / 2 - 5, 4, doorZ], [0.5, 8, 6], std({ color: "#d8d2c8" })); }
    else box([sx * (W / 2 + 0.25), H / 2, 2], [0.5, H, D + 4], wall);
  }
  const base = std({ color: "#fbfaf7" });
  box([0, 0.35, bz + 0.05], [W, 0.7, 0.12], base); for (const sx of [-1, 1]) box([sx * (W / 2 - 0.05), 0.35, 2], [0.12, 0.7, D + 4], base);
  const art = (x: number, y: number, z: number, w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, key: string, rotY = 0) => { // a framed print
    box([x, y, z], [w + 0.3, h + 0.3, 0.12], std({ color: "#2a2826" }), rotY);
    const o = put(new THREE.PlaneGeometry(w, h), std({ map: canvasTex(key, 256, 256, draw), roughness: 0.6 }), [x + Math.sin(rotY) * 0.07, y, z + Math.cos(rotY) * 0.07], [1, 1, 1], [0, rotY, 0]); o.castShadow = false;
  };

  if (!bed) {
    // counter run: base cabinets, quartz top, backsplash, uppers, range + hood, sink under the window, fridge
    const cab = std({ map: shaker("#5a7a72"), roughness: 0.6 }), white = std({ map: shaker("#f4f2ee"), roughness: 0.6 }), quartz = std({ color: "#f2f0ec", roughness: 0.25 });
    const steel = std({ color: "#c8ccd0", roughness: 0.3, metalness: 0.7 }), brass = std({ color: "#c8a050", roughness: 0.3, metalness: 0.8 });
    for (let x = -17.5; x <= 0; x += 2.5) { box([x, 1.75, bz + 1.3], [2.45, 3.3, 2.4], cab); box([x, 2.9, bz + 2.52], [0.9, 0.1, 0.1], brass); }
    box([-8.75, 3.55, bz + 1.4], [21.5, 0.3, 2.8], quartz); box([-8.75, 0.12, bz + 1.4], [21.5, 0.24, 2.2], std({ color: "#202224" }));
    put(new THREE.PlaneGeometry(21.5, 2.3), std({ map: subway([5, 1]), roughness: 0.3 }), [-8.75, 4.85, bz + 0.02]).castShadow = false;
    for (let x = -17.5; x <= 0; x += 2.5) if (Math.abs(x - winX) > winW / 2 + 0.8) { box([x, 8.2, bz + 0.85], [2.45, 3.6, 1.5], white); box([x, 6.9, bz + 1.62], [0.9, 0.1, 0.1], brass); }
    box([winX, 3.62, bz + 1.4], [3, 0.1, 1.8], std({ color: "#9aa0a6", roughness: 0.2, metalness: 0.8 })); // sink
    put(new THREE.TorusGeometry(0.7, 0.08, 8, 16, Math.PI), steel, [winX, 4.4, bz + 0.6], [1, 1, 1], [0, 0, 0]); // faucet arc
    box([-3, 3.72, bz + 1.4], [3.4, 0.08, 2.2], std({ color: "#1a1a1c", roughness: 0.2 })); // cooktop
    put(new THREE.CylinderGeometry(0.7, 1.9, 2.2, 4, 1, false, Math.PI / 4), steel, [-3, 8.0, bz + 1.1], [1, 1, 0.6]); box([-3, 10.5, bz + 0.6], [1.2, 3, 0.9], steel);
    box([-17.9, 6, bz + 1.5], [4.2, 12, 3], steel); box([-17.9 + 0.1, 6.4, bz + 3.05], [0.12, 9.5, 0.1], std({ color: "#2a2a2c" })); box([-16.4, 6.5, bz + 3.1], [0.15, 4, 0.15], steel); // fridge
    for (let i = 0; i < 3; i++) put(new THREE.CylinderGeometry(0.3, 0.3, 0.8, 12), std({ color: ["#e8c070", "#7aa86a", "#e0704a"][i], roughness: 0.5 }), [-14 + i * 0.8, 4.1, bz + 0.6]); // canisters
    put(new THREE.CylinderGeometry(0.6, 0.45, 0.9, 12), std({ color: "#f2f2ee" }), [1, 4.15, bz + 1]); for (let i = 0; i < 5; i++) put(new THREE.IcosahedronGeometry(0.4, 1), std({ color: "#4e8a3a" }), [1 + Math.cos(i) * 0.3, 4.9 + (i % 2) * 0.3, bz + 1 + Math.sin(i) * 0.3]); // herb pot
    // island with waterfall top, pendants, stools
    const ix = -8, iz = -3.5;
    box([ix, 1.8, iz], [10, 3.4, 3.6], white); box([ix, 3.65, iz], [10.4, 0.3, 4.2], quartz); for (const sx of [-1, 1]) box([ix + sx * 5.05, 1.8, iz], [0.3, 3.6, 4.2], quartz);
    put(new THREE.CylinderGeometry(1.1, 0.9, 0.5, 18), std({ color: "#c08a54", roughness: 0.7 }), [ix + 2.5, 4.05, iz]); for (let i = 0; i < 3; i++) put(new THREE.SphereGeometry(0.38, 12, 10), std({ color: ["#e0402c", "#f0c030", "#7ab040"][i] }), [ix + 2.2 + i * 0.35, 4.45, iz - 0.2 + (i % 2) * 0.3]); // fruit bowl
    for (const k of [-1, 0, 1]) {
      const x = ix + k * 3.4;
      box([x, (H + 8) / 2, iz], [0.05, H - 8, 0.05], std({ color: "#1a1a1a" }));
      put(new THREE.SphereGeometry(0.75, 18, 12, 0, Math.PI * 2, 0, Math.PI / 2), std({ color: "#1e1e20", roughness: 0.4, metalness: 0.5, side: THREE.DoubleSide }), [x, 7.6, iz]);
      put(new THREE.SphereGeometry(0.3, 12, 8), glow("#ffe2b0", night ? 2.2 : 0.6), [x, 7.65, iz]);
      // stools on the camera side
      put(new THREE.CylinderGeometry(0.85, 0.85, 0.3, 18), std({ color: "#c49a6c", roughness: 0.6 }), [x, 3.1, iz + 3.2]);
      for (const a of [0.8, 2.4, 3.9, 5.5]) box([x + Math.cos(a) * 0.55, 1.5, iz + 3.2 + Math.sin(a) * 0.55], [0.12, 3, 0.12], std({ color: "#1e1e20" }));
    }
    if (night) for (const k of [-1, 1]) { const l = new THREE.PointLight("#ffd8a8", 26, 18, 1.8); l.position.set(ix + k * 3.4, 7, iz); root.add(l); }
    // living area: rug, sofa against the right wall, coffee table, floor lamp, shelf, TV, plant, art
    put(new THREE.PlaneGeometry(13, 10), std({ map: canvasTex("rug", 256, 256, (g) => { g.fillStyle = "#e8e0d2"; g.fillRect(0, 0, 256, 256); g.strokeStyle = "#b8a88e"; g.lineWidth = 6; g.strokeRect(14, 14, 228, 228); for (let i = 0; i < 9; i++) { g.fillStyle = "rgba(160,120,80,0.25)"; g.beginPath(); g.arc(40 + (i % 3) * 88, 40 + Math.floor(i / 3) * 88, 16, 0, Math.PI * 2); g.fill(); } }), roughness: 1 }), [11, 0.03, -2], [1, 1, 1], [-Math.PI / 2, 0, 0]).castShadow = false;
    const sofa = std({ color: "#7d9a86", roughness: 0.95 }), sofaD = std({ color: "#6a8673", roughness: 0.95 });
    box([17.4, 1.2, -2], [3.6, 2.0, 11], sofaD); box([18.8, 3.0, -2], [1.4, 4.0, 11], sofa);
    for (const k of [-1, 0, 1]) box([16.9, 2.45, -2 + k * 3.55], [3, 0.7, 3.45], sofa);
    for (const sz of [-1, 1]) box([17.4, 2.4, -2 + sz * 5.8], [3.8, 2.4, 1.0], sofa);
    for (const k of [-1, 1]) box([18.0, 3.5, -2 + k * 2.5], [0.8, 1.8, 1.8], std({ color: k > 0 ? "#e8b860" : "#f2ece2" }), 0.15);
    box([10.5, 1.4, -2], [3.4, 0.25, 5.5], std({ color: "#b08058", roughness: 0.6 })); for (const sx of [-1, 1]) for (const sz of [-1, 1]) box([10.5 + sx * 1.4, 0.65, -2 + sz * 2.4], [0.2, 1.3, 0.2], std({ color: "#1e1e20" }));
    box([10.5, 1.6, -1], [1.2, 0.15, 1.6], std({ color: "#d84a3a" })); // a book
    box([12, 6.4, bz + 0.2], [9, 5.2, 0.3], std({ color: "#121316", roughness: 0.2, metalness: 0.3 })); box([12, 6.4, bz + 0.36], [8.6, 4.8, 0.02], glow("#3a5a7a", night ? 0.5 : 0.08));
    box([12, 1.2, bz + 1], [11, 2.4, 2], std({ color: "#c49a6c", roughness: 0.6 })); for (const k of [-1, 0, 1]) box([12 + k * 3.6, 1.2, bz + 2.02], [3.3, 2.0, 0.05], std({ color: "#b08a60" }));
    box([18.5, 4, -9.5], [0.2, 8, 0.2], std({ color: "#1e1e20" })); put(new THREE.CylinderGeometry(0.7, 1.2, 1.4, 16, 1, true), std({ color: "#f2ece0", emissive: "#ffe0b0", emissiveIntensity: night ? 1.1 : 0.05, side: THREE.DoubleSide }), [18.5, 8.4, -9.5]);
    put(new THREE.CylinderGeometry(1.0, 0.8, 1.8, 14), std({ color: "#d8d0c4" }), [6, 0.9, bz + 1.5]); for (let i = 0; i < 9; i++) put(new THREE.SphereGeometry(0.9, 10, 8), std({ color: ["#3f7a34", "#4e8a3a", "#5a9440"][i % 3] }), [6 + Math.cos(i * 2.4) * 0.8, 2.6 + i * 0.45, bz + 1.5 + Math.sin(i * 2.4) * 0.8], [1, 1.3, 0.5]);
    art(12, 10.2, bz + 0.1, 5, 1.6, (g) => { g.fillStyle = "#f4efe6"; g.fillRect(0, 0, 256, 256); g.fillStyle = "#d8945a"; g.beginPath(); g.arc(90, 140, 60, 0, Math.PI * 2); g.fill(); g.fillStyle = "#5a7a72"; g.fillRect(140, 60, 70, 140); }, "artA");
    for (let i = 0; i < 3; i++) art(-W / 2 + 0.12, 6.4 + (i % 2) * 1.4, -8 + i * 2.3 - (i > 1 ? 0 : 0), 1.6, 2, (g) => { g.fillStyle = ["#e8d4b8", "#b8d0e0", "#e0c0c8"][i]; g.fillRect(0, 0, 256, 256); g.fillStyle = "rgba(60,40,30,0.5)"; g.beginPath(); g.arc(128, 110, 50, 0, Math.PI * 2); g.fill(); g.fillRect(70, 160, 116, 96); }, "photo" + i, Math.PI / 2); // family photos
    box([-W / 2 + 0.6, 4.2, 6], [0.3, 0.6, 0.3], std({ color: "#c8a050", metalness: 0.7 })); // key hook by the hall
  } else {
    // Wren's bedroom: bed with duvet and pillows, string lights, nightstand + lamp, desk + chair, shelves, pinboard, rug
    const bx = -6.5, bzc = -6.75, th = { ...WREN, ...(p.theme ?? {}) }, tk = JSON.stringify(th);
    box([bx, 0.9, bzc], [6.4, 1.2, 8.6], std({ color: "#e8dcc8", roughness: 0.7 })); // frame
    box([bx, 3.4, bz + 0.3], [6.6, 6, 0.5], std({ color: "#d8c4a4", roughness: 0.7 })); // headboard
    box([bx, 1.9, bzc], [6, 0.8, 8.2], std({ color: "#fbfaf6" }));
    const duvet = std({ map: canvasTex("duvet" + tk, 256, 256, (g) => { g.fillStyle = th.duvet; g.fillRect(0, 0, 256, 256); g.fillStyle = th.print; for (let i = 0; i < 24; i++) { const x = (i * 71) % 256, y = (i * 113) % 256; g.beginPath(); for (let k = 0; k < 10; k++) { const r = k % 2 ? 6 : 14, a = (k / 10) * Math.PI * 2; g.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); } g.fill(); } }, [2, 2]), roughness: 0.95 });
    put(new THREE.BoxGeometry(6.6, 0.7, 5.8, 1, 1, 1), duvet, [bx, 2.55, bzc + 1.3]); box([bx, 2.3, bzc + 4.0], [6.7, 0.5, 0.6], duvet);
    box([bx, 2.95, bzc + 1.35], [6.5, 0.3, 0.5], std({ color: "#f2ecde" })); // folded-back sheet
    for (const sx of [-1, 1]) put(new THREE.CapsuleGeometry(0.55, 1.5, 4, 12), std({ color: sx > 0 ? "#f8f4ec" : th.pillow }), [bx + sx * 1.5, 2.9, bz + 1.6], [1, 0.7, 1], [0, 0, Math.PI / 2]);
    if (th.lights) for (let i = 0; i < 18; i++) { const t = i / 17, x = bx - 4.5 + t * 9, y = 8.8 - Math.sin(t * Math.PI) * 1.0 - Math.abs(Math.sin(t * Math.PI * 4)) * 0.3; put(new THREE.SphereGeometry(0.13, 8, 6), glow(["#ffd890", "#ffb0a0", "#a0d8ff"][i % 3], night ? 3 : 0.5), [x, y, bz + 0.15]); }
    box([bx - 4.6, 1.3, bz + 1.4], [2.4, 2.6, 2.2], std({ color: "#f4f0e8" })); put(new THREE.CylinderGeometry(0.25, 0.4, 1.1, 12), std({ color: "#d8945a" }), [bx - 4.6, 3.15, bz + 1.4]); put(new THREE.CylinderGeometry(0.55, 0.85, 0.9, 16, 1, true), std({ color: "#f8f2e0", emissive: "#ffd8a0", emissiveIntensity: night ? 0.45 : 0.05, side: THREE.DoubleSide }), [bx - 4.6, 4.1, bz + 1.4]);
    box([bx - 4.6, 2.7, bz + 2.1], [0.9, 0.12, 0.5], std({ color: "#1a1a1e" })); // a phone on the nightstand
    if (night) { const l = new THREE.PointLight("#ffd0a0", 10, 16, 1.8); l.position.set(bx - 3, 5.5, bz + 3); root.add(l); }
    // desk on the right wall
    const deskM = std({ color: "#f2f0ea", roughness: 0.5 });
    box([W / 2 - 2, 3.0, -6], [3.4, 0.25, 7.5], deskM); for (const sz of [-1, 1]) box([W / 2 - 2, 1.45, -6 + sz * 3.5], [3.2, 2.9, 0.25], deskM);
    box([W / 2 - 2.2, 3.18, -6.5], [2.2, 0.1, 3], std({ color: "#3a3c42", metalness: 0.4, roughness: 0.3 })); // laptop
    box([W / 2 - 3.2, 4.1, -6.5], [0.1, 1.8, 3], std({ color: "#3a3c42", metalness: 0.4, roughness: 0.3 }), 0); 
    for (let i = 0; i < 5; i++) box([W / 2 - 1.6, 3.5 + i * 0.22, -3.2], [1.6, 0.2, 1.1], std({ color: ["#e05a4a", "#3a8ae0", "#f0c030", "#40b060", "#b87ae0"][i] }), i * 0.1);
    put(new THREE.CylinderGeometry(1, 1, 0.3, 16), std({ color: "#3a8a8a" }), [W / 2 - 5.2, 2.2, -6]); box([W / 2 - 5.2, 1.0, -6], [0.25, 2, 0.25], std({ color: "#1e1e20" })); box([W / 2 - 6.0, 3.6, -6], [0.3, 2.6, 2.2], std({ color: "#3a8a8a" })); // chair
    art(W / 2 - 0.12, 6.6, -6, 5, 3, (g) => { g.fillStyle = "#c8a070"; g.fillRect(0, 0, 256, 256); const cs = ["#f4f2ea", "#f2c84a", "#a0d8ff", "#ffb0a0"]; for (let i = 0; i < 9; i++) { g.save(); g.translate(30 + (i % 3) * 80, 30 + Math.floor(i / 3) * 80); g.rotate((i % 3 - 1) * 0.12); g.fillStyle = cs[i % 4]; g.fillRect(0, 0, 60, 60); g.strokeStyle = "#3a3a4a"; g.lineWidth = 3; g.beginPath(); g.arc(30, 30, 14 + (i % 3) * 4, 0, 5); g.stroke(); g.restore(); } g.fillStyle = "#e04a3a"; for (let i = 0; i < 9; i++) g.fillRect(55 + (i % 3) * 80, 28 + Math.floor(i / 3) * 80, 8, 8); }, "pinboard", -Math.PI / 2);
    for (const y of [7.2, 9.2]) box([-W / 2 + 1, y, 3], [1.6, 0.15, 6], std({ color: "#f2f0ea" }));
    for (let i = 0; i < 6; i++) box([-W / 2 + 1, 7.75, 0.6 + i * 0.6], [1.2, 1.0 + (i % 3) * 0.15, 0.45], std({ color: ["#e05a4a", "#f0c030", "#3a8ae0", "#40b060", "#f4f0e8", "#b87ae0"][i] }));
    put(new THREE.SphereGeometry(0.8, 20, 14), std({ map: canvasTex("globe", 128, 64, (g) => { g.fillStyle = "#3a7ac0"; g.fillRect(0, 0, 128, 64); g.fillStyle = "#6ab04a"; for (let i = 0; i < 8; i++) { g.beginPath(); g.ellipse((i * 37) % 128, 14 + (i * 23) % 40, 12, 7, i, 0, Math.PI * 2); g.fill(); } }) }), [-W / 2 + 1, 10.1, 4.6]);
    if (th.poster === "sun") art(-W / 2 + 0.12, 5.2, -5, 3, 4, (g) => { g.fillStyle = "#a8d8f0"; g.fillRect(0, 0, 256, 256); g.fillStyle = "#f2a040"; g.beginPath(); g.arc(150, 96, 46, 0, Math.PI * 2); g.fill(); g.fillStyle = "#6ab07a"; g.beginPath(); g.ellipse(70, 256, 150, 90, 0, 0, Math.PI * 2); g.fill(); g.fillStyle = "#4a9060"; g.beginPath(); g.ellipse(220, 260, 130, 70, 0, 0, Math.PI * 2); g.fill(); }, "posterSun", Math.PI / 2);
    else art(-W / 2 + 0.12, 5.2, -5, 3, 4, (g) => { g.fillStyle = "#1c2a4a"; g.fillRect(0, 0, 256, 256); g.fillStyle = "#f2c84a"; g.beginPath(); g.arc(128, 100, 50, 0, Math.PI * 2); g.fill(); g.strokeStyle = "#ffb0a0"; g.lineWidth = 10; g.beginPath(); g.ellipse(128, 100, 90, 24, -0.3, 0, Math.PI * 2); g.stroke(); g.fillStyle = "#fff"; for (let i = 0; i < 30; i++) g.fillRect((i * 83) % 256, (i * 47) % 256, 3, 3); }, "poster", Math.PI / 2);
    put(new THREE.CircleGeometry(4.5, 40), std({ map: canvasTex("rrug" + tk, 256, 256, (g) => { for (let r = 128; r > 0; r -= 16) { g.fillStyle = r % 32 ? th.rug[0] : th.rug[1]; g.beginPath(); g.arc(128, 128, r, 0, Math.PI * 2); g.fill(); } }), roughness: 1 }), [1, 0.03, -2], [1, 1, 1], [-Math.PI / 2, 0, 0]).castShadow = false;
    // sneakers at the foot of the bed: white high-tops, muddy or clean
    if ((p.sneakers ?? "muddy") !== "none") {
      const mud = p.sneakers !== "clean";
      for (const k of [0, 1]) {
        const g = new THREE.Group(); g.position.set(-2.2 + k * 1.25, 0, -1.2 + k * 0.5); g.rotation.y = 0.3 + k * 0.5; root.add(g);
        put(new THREE.CapsuleGeometry(0.42, 1.2, 4, 12), std({ color: "#f6f6f2", roughness: 0.6 }), [0, 0.5, 0], [1, 1, 1], [Math.PI / 2, 0, 0], g);
        put(new THREE.CylinderGeometry(0.42, 0.45, 0.9, 14), std({ color: "#f6f6f2", roughness: 0.6 }), [0, 0.85, -0.55], [1, 1, 1], [0, 0, 0], g);
        put(new THREE.CylinderGeometry(0.46, 0.46, 0.2, 14), std({ color: "#f2c84a" }), [0, 1.2, -0.55], [1, 1, 1], [0, 0, 0], g);
        put(BOX, std({ color: mud ? "#6a4a2c" : "#e8e4dc", roughness: 1 }), [0, 0.12, 0], [0.92, 0.24, 2.12], [0, 0, 0], g);
        if (mud) for (let i = 0; i < 7; i++) put(new THREE.SphereGeometry(0.16 + (i % 3) * 0.05, 8, 6), std({ color: i % 2 ? "#5a3e24" : "#7a5a38", roughness: 1 }), [((i * 37) % 9) / 10 - 0.4, 0.3 + (i % 3) * 0.2, ((i * 53) % 18) / 10 - 0.9], [1.2, 0.5, 1.2], [0, 0, 0], g);
        if (mud) for (let i = 0; i < 4; i++) put(new THREE.CircleGeometry(0.25 + (i % 2) * 0.1, 10), std({ color: "#6a4a2c", roughness: 1 }), [0.3 - i * 0.4, 0.035, 1.4 + i * 0.5], [1, 1.4, 1], [-Math.PI / 2, 0, 0], g).castShadow = false;
      }
    }
    if (p.crutches) for (const k of [0, 1]) { const c = std({ color: "#b8bcc2", metalness: 0.6, roughness: 0.3 }); put(new THREE.CylinderGeometry(0.1, 0.1, 8, 8), c, [W / 2 - 1 - k * 0.5, 4, 1], [1, 1, 1], [0.12, 0, 0.05], root); box([W / 2 - 1 - k * 0.5, 7.9, 0.5], [0.3, 0.3, 1.3], std({ color: "#2a2a2e" })); }
    box([W / 2 - 0.3, 4.2, 4], [0.2, 8.4, 4.2], std({ color: "#f4f2ee" })); box([W / 2 - 0.45, 4.2, 5.4], [0.15, 0.6, 0.15], std({ color: "#c8a050", metalness: 0.7 })); // closet door
  }
}
