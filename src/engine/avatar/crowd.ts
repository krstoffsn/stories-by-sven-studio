// Instanced crowds: hundreds of simplified avatars (two legs, torso, two arms, head with a drawn face, hair) in a few
// draw calls. Members stand, cheer, walk or run. Every member has a face (grouped by skin and expression) and blinks.
// Everything is a function of (frame, seed).
//
// No overlaps (2026-12-02): members sit on a jittered grid of cells big enough for one avatar (3 x 2 studs), so nobody
// stands inside anybody else. Walkers move in LANES: a whole column of the grid walks together as one block
// on through the rectangle in one direction and wrap round at its far end (2026-12-06: walking to the end and back read as
// a crowd pacing back and forth; make the area run past the frame so the wrap is off-screen), so walkers never pass through each other or through people standing still. `keepOut`
// circles (main actors, stalls, barrels) are kept clear: members standing in them are left out, and a lane that would
// walk through one stands still instead. Standing members sway a little so nobody looks frozen.
import { lightDef } from "./build";
import * as THREE from "three";
import { hash01, rng } from "../core/rng";
import { headGeometry } from "./build";
import { buildHair } from "./hair";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { headTexture, torsoFront, torsoSide, armSide, legSide, shoeTextures, type Outfit, type TorsoPrint, type FaceLook } from "./outfits";

export const PALETTES: Record<string, { shirts: string[]; legs: string[]; flag: string }> = {
  fire: { shirts: ["#b3262a", "#f2d31c", "#1c1a1a", "#7a1218", "#8e1622", "#efe9e2", "#c0502a"], legs: ["#2b2726", "#5a3a22", "#3a3d44", "#7a3d22"], flag: "#c8201c" },
  modern: { shirts: ["#e0a43a", "#3a6a9a", "#e0705a", "#5a6a3a", "#f2f0ea", "#2a2a30", "#9ab08a", "#b8a0e0", "#c83a2e", "#6f8aa6"], legs: ["#4a6a9a", "#2e3a52", "#34363c", "#c8b088", "#7a9ac0", "#1e1e24"], flag: "#2a6ad0" },
  water: { shirts: ["#35b890", "#178a86", "#7ad0e0", "#f2f2f2", "#6a3f9c", "#a8c9a8", "#2a6aa8"], legs: ["#2b2726", "#0a359c", "#577586", "#6c6768"], flag: "#1f7a70" },
};
const SKINS = ["#f6d8bc", "#eec4a0", "#f0d2b4", "#e8c0a0", "#f4dcc4", "#eab894"];   // light tones only (user, 2026-12-06)
const HAIRS = lightDef(["#4a3022", "#6a4630", "#8a5a36", "#b8743a", "#d8b468", "#c8945a", "#9a6a44"]);   // natural colours only (no grey: it aged the kids)
const BELTS = lightDef(["#2a2420", "#4a3020", "#1c1a1a", "#6a4a2a"]);
// generic styles only: the leads' signature shapes (space buns, curly top, fauxhawk ...) stay theirs
const CROWD_HAIR = ["sidePart", "bob", "ponytail", "crop", "messyWave", "curtains", "shortCurls", "highBun", "longBangs", "shortCrop"] as const;
const HAIR_GEO = new Map<string, THREE.BufferGeometry>();
const crowdHairGeo = (style: (typeof CROWD_HAIR)[number]) => {
  const hit = HAIR_GEO.get(style); if (hit) return hit;
  const grp = buildHair(style, "#ffffff"); grp.updateMatrixWorld(true);
  const parts: THREE.BufferGeometry[] = [];
  grp.traverse((o) => {
    const m = o as THREE.Mesh; if (!m.isMesh) return;
    let gm = m.geometry.clone().applyMatrix4(m.matrixWorld); if (gm.index) gm = gm.toNonIndexed();
    for (const k of Object.keys(gm.attributes)) if (k !== "position" && k !== "normal") gm.deleteAttribute(k);
    if (!gm.getAttribute("normal")) gm.computeVertexNormals();
    parts.push(gm);
  });
  const geo = mergeGeometries(parts)!; HAIR_GEO.set(style, geo); return geo;
};
/** the faces a crowd wears, by mood */
export const MOODS: Record<string, string[]> = {
  calm: ["happyArcs", "neutralTalk", "dotSmile", "blank", "bigHappy"],
  worried: ["worried", "blank", "nervous", "neutralTalk"],
  panic: ["scream", "worried", "hollowShock", "nervous", "scream"],
  cheer: ["bigHappy", "laugh", "happyArcs", "bigHappy"],
  stunned: ["blank", "hollowShock", "blank", "worried"],
};

export type CrowdSpec = {
  palette: "fire" | "water" | "modern";
  count: number;
  /** ground rectangle [x0, z0, x1, z1] */
  area: [number, number, number, number];
  /** degrees; 0 faces +Z */
  facing?: number;
  /** fraction that cheer (arms-up loop), and fraction carrying spears */
  cheer?: number;
  spears?: number;
  seed?: number;
  /** which faces the members wear (default calm; cheer > 0.4 defaults to cheer) */
  mood?: string;
  /** fraction of LANES that walk (0..1); they travel along walkDir (degrees, default = facing), lanes alternate direction if bothWays */
  walk?: number;
  walkDir?: number;
  bothWays?: boolean;
  /** studs per frame (walk 0.2, run 0.42) and running pose */
  speed?: number;
  run?: boolean;
  /** circles [x, z, radius] on the ground that no member may stand in or walk through */
  keepOut?: [number, number, number][];
};

// clothes (2026-12-06): each crowd wears a handful of full outfit designs drawn by the cast's own texture code
// (seams, pockets, zips, checks, numbers, 3D shoes); members share a design's meshes, so draw calls stay low
const DESIGNS = 10, HAND = "#eec4a0";
const SHOES = ["#f4f2ee", "#f4f2ee", "#e0443a", "#3a6a9a", "#f4c43a", "#8a5a3a", "#5a5a64"];
const MOTIFS = ["wave", "sun", "star", "anchor", "bolt", "heart"] as const;
const makeDesign = (pal: { shirts: string[]; legs: string[] }, modern: boolean, r: () => number): Outfit => {
  const pick = <T,>(a: readonly T[]) => a[Math.floor(r() * a.length)];
  const c1 = pick(pal.shirts), c2 = pick(pal.shirts.filter((x) => x !== c1)), light = pick(["#f4f2ee", "#f2e8d2", "#e8eef4"]);
  if (!modern) return { torso: { kind: "plain", color: c1 }, legs: { color: pick(pal.legs) } };
  const torso: TorsoPrint = pick<TorsoPrint>([
    { kind: "hoodie", color: c1 }, { kind: "zipJacket", color: c1, inner: light }, { kind: "buttonShirt", color: c1, check: c2 },
    { kind: "graphicTee", color: c1, ink: light, motif: pick(MOTIFS) }, { kind: "cardigan", color: c1, inner: light }, { kind: "puffer", color: c1, inner: light },
    { kind: "windbreaker", color: c1, color2: c2 }, { kind: "tracksuit", color: c1, stripe: light }, { kind: "overalls", color: c1, inner: light },
    { kind: "vest", color: c1, inner: c2 }, { kind: "jersey", color: c1, color2: light, number: 1 + Math.floor(r() * 98) }, { kind: "flannel", color: c1, color2: c2, inner: light },
  ]);
  const style = pick(["jeans", "jeans", "chinos", "joggers", "cargo"] as const);
  return { torso, legs: { color: torso.kind === "overalls" ? torso.color : pick(pal.legs), style, shoes: pick(SHOES), shoeStyle: pick(["sneaker", "sneaker", "hightop", "boot"] as const) } };
};

const CELL_W = 3.0, CELL_D = 2.0; // one avatar is 4 wide with arms down at its sides (2 + 1 + 1) and 1 deep

export const buildCrowd = (spec: CrowdSpec) => {
  const seed = spec.seed ?? 1, r = rng(seed), pal = lightDef(PALETTES[spec.palette]);
  const [x0, z0, x1, z1] = spec.area, W = Math.max(0.01, x1 - x0), D = Math.max(0.01, z1 - z0);
  const baseYaw = ((spec.facing ?? 0) * Math.PI) / 180, walkYaw = ((spec.walkDir ?? spec.facing ?? 0) * Math.PI) / 180;
  const alongX = Math.abs(Math.sin(walkYaw)) > Math.abs(Math.cos(walkYaw));
  const fwdSign = (alongX ? Math.sin(walkYaw) : Math.cos(walkYaw)) >= 0 ? 1 : -1;
  // the grid: lanes run along the walking direction; walkers need a wider lane (4 studs) than people standing
  const laneW = (spec.walk ?? 0) > 0 ? 4.2 : CELL_W, stepD = CELL_D;
  const across = alongX ? D : W, along = alongX ? W : D;
  const nLanes = Math.max(1, Math.floor(across / (alongX ? stepD * 1.6 : laneW))), nSlots = Math.max(1, Math.floor(along / (alongX ? laneW : stepD)));
  const cells: [number, number][] = [];
  for (let l = 0; l < nLanes; l++) for (let k = 0; k < nSlots; k++) cells.push([l, k]);
  for (let i = cells.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [cells[i], cells[j]] = [cells[j], cells[i]]; }
  const n = Math.min(spec.count, cells.length);
  const laneSize = across / nLanes, slotSize = along / nSlots;
  // per lane: does it walk, which way, how fast
  const lanes = Array.from({ length: nLanes }, (_, l) => ({ walking: r() < (spec.walk ?? 0), sign: fwdSign * (spec.bothWays && l % 2 === 1 ? -1 : 1), rate: 0.85 + r() * 0.3, phase: r() * 40 }));
  const faces = MOODS[spec.mood ?? ((spec.cheer ?? 0) > 0.4 ? "cheer" : "calm")] ?? MOODS.calm;
  const speed = spec.speed ?? (spec.run ? 0.42 : 0.2), stride = spec.run ? 6.5 : 4.6;
  const who = cells.slice(0, n).map(([l, k], i) => {
    const jl = (r() - 0.5) * Math.max(0, laneSize - (alongX ? 1.4 : 2.4)) * ((spec.walk ?? 0) > 0 ? 0 : 1); // walkers keep to the lane centre
    const jk = (r() - 0.5) * Math.max(0, slotSize - (alongX ? 2.4 : 1.4));
    const a = x0 + (alongX ? (k + 0.5) * slotSize + jk : (l + 0.5) * laneSize + jl), b = z0 + (alongX ? (l + 0.5) * laneSize + jl : (k + 0.5) * slotSize + jk);
    return {
      x: a, z: b, lane: l, s0: alongX ? a - x0 : b - z0, yaw: baseYaw + (r() - 0.5) * 0.5, walking: lanes[l].walking, hidden: false,
      cheer: false, spear: r() < (spec.spears ?? 0), phase: r() * 12, rate: 0.8 + r() * 0.45, i,
      skin: Math.floor(r() * SKINS.length), face: Math.floor(r() * faces.length), slot: 0,
      hairStyle: Math.floor(r() * CROWD_HAIR.length), belt: r() < 0.4, design: 0, dslot: 0, swayAmp: 0.06 + r() * 0.1, swayRate: 0.018 + r() * 0.02,
    };
  });
  for (const w of who) w.cheer = !w.walking && r() < (spec.cheer ?? 0.15);
  // each walking lane moves as one block in one direction: everyone keeps their spacing and wraps round at the far end
  // keep-out circles: whole lanes that would walk through one stand still; members standing in one are left out
  const ko = spec.keepOut ?? [];
  const inKo = (x: number, z: number, pad: number) => ko.some(([cx, cz, rad]) => Math.hypot(x - cx, z - cz) < rad + pad);
  lanes.forEach((ln, l) => {
    if (!ln.walking) return;
    const ms = who.filter((w) => w.lane === l); if (!ms.length) return;
    const laneC = alongX ? ms[0].z : ms[0].x;
    const hit = ko.some(([cx, cz, rad]) => Math.abs((alongX ? cz : cx) - laneC) < rad + 2.2 && (alongX ? cx : cz) > (alongX ? x0 : z0) - rad && (alongX ? cx : cz) < (alongX ? x1 : z1) + rad);
    if (hit) { ln.walking = false; for (const w of ms) w.walking = false; }
  });
  for (const w of who) if (!w.walking && inKo(w.x, w.z, 1.8)) w.hidden = true;

  const g = new THREE.Group();
  const m = (roughness = 0.85) => new THREE.MeshStandardMaterial({ roughness });
  const mk = (geo: THREE.BufferGeometry, count = n) => {
    const im = new THREE.InstancedMesh(geo, m(), Math.max(1, count));
    im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false;
    g.add(im);
    return im;
  };
  const modern = spec.palette === "modern";
  const designs = Array.from({ length: DESIGNS }, () => lightDef(makeDesign(pal, modern, r)));
  who.forEach((w, i) => (w.design = i % DESIGNS));   // dealt in turn: random picks put matching outfits side by side
  const per = new Array(DESIGNS).fill(0);
  for (const w of who) w.dslot = per[w.design]++;
  const sm = (o: { map?: THREE.Texture; color?: string }) => new THREE.MeshStandardMaterial({ roughness: 0.85, ...o });
  const inst = (geo: THREE.BufferGeometry, mats: THREE.Material[], count: number) => {
    const im = new THREE.InstancedMesh(geo, mats, Math.max(1, count));
    im.count = count;   // an unused design draws nothing (one instance would sit at the origin)
    im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; g.add(im); return im;
  };
  const SH = { sneaker: 0.34, boot: 0.55, hightop: 0.5 } as Record<string, number>;
  const BODY = designs.map((o, d) => {
    const k = per[d], side = sm({ map: torsoSide(o.torso) }), top = sm({ color: o.torso.color });
    const armM = sm({ map: armSide(o, HAND) }), armTop = sm({ color: o.torso.kind === "overalls" || o.torso.kind === "vest" ? o.torso.inner : o.torso.color }), hand = sm({ color: HAND });
    const legM = sm({ map: legSide(o, HAND) }), legF = sm({ map: legSide(o, HAND, true) }), legTop = sm({ color: o.legs.color }), sole = sm({ color: o.legs.shoes ?? "#3a3a40" });
    const arm = (sx: number) => inst(new THREE.BoxGeometry(1, 2, 1).translate(sx * 0.5, -1, 0), [armM, armM, armTop, hand, armM, armM], k);
    const leg = () => inst(new THREE.BoxGeometry(0.975, 2, 1).translate(0, -1, 0), [legM, legM, legTop, sole, legF, legM], k);   // pivot at the hip
    const parts = { torso: inst(new THREE.BoxGeometry(2, 2, 1), [side, side, top, top, sm({ map: torsoFront(o.torso) }), side], k), armL: arm(1), armR: arm(-1), legL: leg(), legR: leg(), shoeL: null as THREE.InstancedMesh | null, shoeR: null as THREE.InstancedMesh | null };
    if (o.legs.shoeStyle) {
      const t = shoeTextures(o.legs), h = SH[o.legs.shoeStyle] ?? 0.34;
      const mats = [sm({ map: t.side }), sm({ map: t.side }), sm({ map: t.top }), sm({ color: t.sole }), sm({ map: t.front }), sm({ map: t.side })];
      const geo = new THREE.BoxGeometry(0.97, h, 1.22).translate(0, -2 + h / 2, 0.11);
      parts.shoeL = inst(geo, mats, k); parts.shoeR = inst(geo, mats, k);
    }
    return parts;
  });
  const bodyMeshes = BODY.flatMap((b) => [b.torso, b.armL, b.armR, b.legL, b.legR, ...(b.shoeL ? [b.shoeL, b.shoeR!] : [])]);
  const belt = mk(new THREE.BoxGeometry(2.04, 0.22, 1.04));
  // hair: the cast's own styles merged into one mesh each and instanced (2026-12-06: simple domes and boxes read as hats)
  const HAIR_MESHES = CROWD_HAIR.map((st) => mk(crowdHairGeo(st)));
  const hoff = Math.floor(hash01(3, seed) * HAIRS.length), hairOf = (s: number, f: number) => HAIRS[(s + 2 * f + hoff) % HAIRS.length];   // one hair colour per face group, so the painted scalp matches
  const c = new THREE.Color();
  who.forEach((w, i) => {
    const hc = hairOf(w.skin, w.face);
    belt.setColorAt(i, c.set(BELTS[i % BELTS.length]));
    for (const h of HAIR_MESHES) h.setColorAt(i, c.set(hc));
  });
  // heads: one instanced mesh per (skin, face), so every member has a drawn face and the group can blink
  const groups = new Map<string, { im: THREE.InstancedMesh; mat: THREE.MeshStandardMaterial; skin: string; face: string; look: FaceLook; k: number }>();
  const tally = new Map<string, number>();
  for (const w of who) { const key = w.skin + ":" + w.face; w.slot = tally.get(key) ?? 0; tally.set(key, w.slot + 1); }
  let gi = 0;
  for (const [key, count] of tally) {
    const [s, f] = key.split(":").map(Number), look: FaceLook = { face: {}, hair: { style: "sidePart", color: hairOf(s, f) } };   // scalp painted in the hair colour: no skin between the strands
    const mat = new THREE.MeshStandardMaterial({ roughness: 0.7, map: headTexture(SKINS[s], faces[f], undefined, look) });
    const im = new THREE.InstancedMesh(headGeometry(), mat, count);
    im.castShadow = true; im.frustumCulled = false; g.add(im);
    groups.set(key, { im, mat, skin: SKINS[s], face: faces[f], look, k: gi++ });
  }
  // spears: pole + square flag, standing beside the carrier
  const carriers = who.filter((w) => w.spear && !w.walking && !w.hidden);
  if (carriers.length) {
    const poles = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.09, 0.09, 8.5, 6).translate(0, 4.25, 0), new THREE.MeshStandardMaterial({ color: "#6a4a32", roughness: 0.8 }), carriers.length);
    const flags = new THREE.InstancedMesh(new THREE.BoxGeometry(1.3, 0.9, 0.05).translate(0.7, 7.7, 0), new THREE.MeshStandardMaterial({ color: pal.flag, roughness: 0.8 }), carriers.length);
    const tips = new THREE.InstancedMesh(new THREE.ConeGeometry(0.2, 0.8, 5).translate(0, 8.9, 0), new THREE.MeshStandardMaterial({ color: "#2a2422", roughness: 0.5 }), carriers.length);
    const M = new THREE.Matrix4();
    carriers.forEach((w, k) => {
      M.makeRotationY(w.yaw).setPosition(w.x + Math.cos(w.yaw) * 1.6, 0, w.z - Math.sin(w.yaw) * 1.6);
      poles.setMatrixAt(k, M); flags.setMatrixAt(k, M); tips.setMatrixAt(k, M);
    });
    for (const im of [poles, flags, tips]) { im.castShadow = true; im.frustumCulled = false; g.add(im); }
  }

  const base = new THREE.Matrix4(), local = new THREE.Matrix4(), rot = new THREE.Matrix4(), out = new THREE.Matrix4(), tilt = new THREE.Matrix4();
  const ZERO = new THREE.Matrix4().makeScale(0, 0, 0);
  const put = (im: THREE.InstancedMesh, i: number, x: number, y: number, z: number, rx = 0) => {
    local.makeTranslation(x, y, z);
    if (rx) local.multiply(rot.makeRotationX(rx));
    im.setMatrixAt(i, out.multiplyMatrices(base, local));
  };
  const hide = (im: THREE.InstancedMesh, i: number) => im.setMatrixAt(i, ZERO);
  const wrap = (v: number, lo: number, span: number) => lo + ((((v - lo) % span) + span) % span);
  const update = (f: number) => {
    for (const w of who) {
      const grp = groups.get(w.skin + ":" + w.face)!;
      if (w.hidden) {
        for (const im of [belt, ...HAIR_MESHES]) hide(im, w.i);
        const b = BODY[w.design]; for (const im of [b.torso, b.armL, b.armR, b.legL, b.legR, b.shoeL, b.shoeR]) if (im) hide(im, w.dslot);
        hide(grp.im, w.slot); continue;
      }
      let up = 0, upR = 0, bob = 0, swing = 0, x = w.x, z = w.z, yaw = w.yaw;
      if (w.walking) {
        const ln = lanes[w.lane];
        const dist = speed * ln.rate * f + ln.phase;
        const goingPlus = ln.sign > 0;
        const s = wrap(w.s0 + ln.sign * dist, 0, along);
        if (alongX) x = x0 + s; else z = z0 + s;
        yaw = alongX ? (goingPlus ? Math.PI / 2 : -Math.PI / 2) : goingPlus ? 0 : Math.PI;
        const ph = (dist / stride) * Math.PI * 2 + w.phase;
        swing = Math.sin(ph) * (spec.run ? 0.96 : 0.61); bob = 0.08 * Math.abs(Math.sin(ph));
        up = spec.run ? -0.7 : -swing * 0.85; upR = spec.run ? -0.7 : swing * 0.85;
      } else if (w.cheer) {
        const t = ((f * w.rate + w.phase) / 12) * Math.PI * 2;
        up = (162 + 12 * Math.sin(t)) * (Math.PI / 180); upR = up * 0.93;
        bob = 0.15 * Math.abs(Math.sin(t));
      } else {
        // idle: a slow sway of the body and a little arm movement, so nobody stands frozen
        const t = f * w.swayRate + w.phase;
        yaw += w.swayAmp * Math.sin(t);
        up = (hash01(w.i, seed) < 0.25 ? 0.1 : 0) + 0.05 * Math.sin(t * 1.7); upR = (hash01(w.i, seed) < 0.25 ? 0.1 : 0) + 0.05 * Math.sin(t * 1.3 + 1);
      }
      base.makeRotationY(yaw).setPosition(x, bob, z);
      if (w.walking && spec.run) base.multiply(tilt.makeRotationX(0.42)); // lean into the run
      const b = BODY[w.design], j = w.dslot;
      put(b.legL, j, 0.5, 2, 0, -swing); put(b.legR, j, -0.5, 2, 0, swing);
      if (b.shoeL) { put(b.shoeL, j, 0.5, 2, 0, -swing); put(b.shoeR!, j, -0.5, 2, 0, swing); }
      put(b.torso, j, 0, 3, 0);
      if (w.belt && !modern) put(belt, w.i, 0, 2.18, 0); else hide(belt, w.i);   // modern outfits draw their own hems
      HAIR_MESHES.forEach((im, k) => (k === w.hairStyle ? put(im, w.i, 0, 3.96, 0) : hide(im, w.i)));
      put(b.armL, j, 1, 4, 0, -up); put(b.armR, j, -1, 4, 0, -upR);
      put(grp.im, w.slot, 0, 3.96, 0);
    }
    for (const im of [belt, ...HAIR_MESHES, ...bodyMeshes]) im.instanceMatrix.needsUpdate = true;
    const k = Math.ceil(f);
    for (const grp of groups.values()) {
      grp.im.instanceMatrix.needsUpdate = true;
      // each face group blinks on its own schedule: 3 frames shut about every 2.5 to 4 seconds
      const period = 75 + Math.floor(hash01(grp.k * 13 + 5, seed) * 45), off = Math.floor(hash01(grp.k * 7 + 1, seed) * period);
      const blink = ((k + off) % period) < 3;
      const map = headTexture(grp.skin, grp.face, blink ? { blink: true } : undefined, grp.look);
      if (grp.mat.map !== map) { grp.mat.map = map; grp.mat.needsUpdate = true; }
    }
  };
  update(0);
  return { object: g, update };
};
