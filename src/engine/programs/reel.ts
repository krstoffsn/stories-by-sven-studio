// The reel program: renders a list of shots (shots.json) back to back. Each shot gets its own stage (scene, camera,
// post chain), built the first time one of its frames is requested. Everything is a pure function of the frame.
import * as THREE from "three";
import { textTexture } from "../vfx";
import cast from "../../../data/cast.json";
import { castFile } from "../../schema/cast";
import { shotsFile, type ShotSpec } from "../../schema/shots";
import { evalClip, clips, type Pose } from "../anim/clips";
import { Avatar } from "../avatar/build";
import { EXPRESSIONS } from "../avatar/faces";
import { cameraSpeed, evalCamera } from "../camera/eval";
import { evalStep } from "../core/ease";
import { programs, type Engine, type Stage } from "../Engine";
import { applyLook, contactShadow, looks } from "../looks";
import { lightPracticals } from "../assets/models";
import { sets } from "../sets";
import { buildCrowd } from "../avatar/crowd";
import { vfx } from "../vfx";
import { hash01 } from "../core/rng";
import type { Mouth } from "../avatar/faces";

const STRIDE: Record<string, number> = { walk: 4.6, runLeaning: 6.5 }; // studs covered by one loop of the clip
// 2026-12-06 (user: "never stiff, never standing still"): life added on top of every actor's clips.
const BIG_ARMS: Record<string, ("L" | "R")[]> = { wave: ["R"], handUpQuick: ["R"], pointUp: ["R"], castForward: ["R"], reachForward: ["R"], holdUp: ["R"], presentPlate: ["R"],
  armsUp: ["L", "R"], castUpBoth: ["L", "R"], pushBoth: ["L", "R"], shrugOut: ["L", "R"], cheerLoop: ["L", "R"] };
const backOut = (u: number) => 1 + 2.70158 * (u - 1) ** 3 + 1.70158 * (u - 1) ** 2;
const smooth = (u: number) => u * u * (3 - 2 * u);
const addTo = (p: Pose, k: string, v: number) => { p[k] = (p[k] ?? 0) + v; };
/** breathing, a slow weight shift, arms that hang off the body, hands that move on the words, a wind-up before big moves */
const lifePose = (pose: Pose, a: { clips?: { clip: string; at: number }[]; talk?: [number, number][]; faces?: { f: number; v: string }[]; idle?: boolean; gesture?: boolean }, local: number, moving: boolean, ph: number, rnd: (i: number) => number) => {
  const free = (s: "L" | "R") => Math.abs(pose[s + ".shoulderPitch"] ?? 0) < 1 && Math.abs(pose[s + ".shoulderRoll"] ?? 0) < 1;
  const freeL = free("L"), freeR = free("R");
  if (a.idle !== false) {
    const amp = moving ? 0.35 : 1, br = Math.sin((local / 96) * Math.PI * 2 + ph);
    addTo(pose, "torsoPitch", 0.9 * br * amp); addTo(pose, "headPitch", -0.8 * br * amp); addTo(pose, "rootY", 0.015 * br * amp);
    addTo(pose, "torsoRoll", 1.4 * Math.sin((local / 170) * Math.PI * 2 + ph * 1.3) * amp);
    addTo(pose, "headRoll", 2.0 * Math.sin((local / 140) * Math.PI * 2 + ph * 0.7) * amp);
    addTo(pose, "headYaw", 4.0 * Math.sin((local / 230) * Math.PI * 2 + ph * 2) * amp);
    for (const s of ["L", "R"] as const) if (s === "L" ? freeL : freeR) addTo(pose, s + ".shoulderRoll", (3 + 1.2 * br) * amp);
  }
  if (a.gesture !== false && a.talk) {   // every third word lifts a hand (every other one kept the arm up for good): a small wind-up, a rise that overshoots, a hold, a fall
    const g = { L: 0, R: 0 };
    a.talk.forEach(([f0], i) => {
      const d = local - f0; if (i % 3 || d < -3 || d > 20) return;
      const s = rnd(i * 7) < 0.55 ? "R" : "L", A = 22 + 22 * rnd(i * 3 + 1);
      const v = d < 0 ? -0.18 * A * (1 + d / 3) : d < 5 ? A * backOut(d / 5) : d < 9 ? A : A * (1 - smooth((d - 9) / 11));
      if (Math.abs(v) > Math.abs(g[s])) g[s] = v;
    });
    for (const s of ["L", "R"] as const) if (g[s] && (s === "L" ? freeL : freeR)) { addTo(pose, s + ".shoulderPitch", g[s]); addTo(pose, s + ".shoulderRoll", Math.max(0, g[s]) * 0.35); addTo(pose, "torsoPitch", g[s] * 0.05); }
  }
  for (const c of a.clips ?? []) {   // anticipation: pull back and dip a little in the 4 frames before a big move
    const arms = BIG_ARMS[c.clip], lead = c.at - local; if (!arms || lead <= 0 || lead > 4) continue;
    const w = smooth(1 - lead / 4);
    for (const s of arms) addTo(pose, s + ".shoulderPitch", -10 * w);
    addTo(pose, "rootY", -0.07 * w); addTo(pose, "torsoPitch", 3 * w); addTo(pose, "headPitch", 3 * w);
  }
  const keys = (a.faces ?? []).filter((x) => x.f > 0 && x.f <= local), last = keys.length ? keys[keys.length - 1].f : -99, t = local - last;
  const pop = t >= 0 && t < 8 ? Math.sin((Math.PI * t) / 8) * (1 - t / 10) : 0;   // the head pops on a change of expression
  addTo(pose, "headPitch", -3 * pop);
  return 1 + 0.07 * pop;
};
const TALK: Mouth[] = ["bigD", "smallD", "o", "smallD"];                 // mouth shapes cycled while a word is spoken, 3 frames each

const SAMPLES = 8; // the reference smears into about 8 discrete ghost copies
const BLUR_DEG = 0.45, BLUR_MOVE = 0.35; // per-frame camera turn (deg) / travel (studs) above which a frame is blurred

type Built = { stage: Stage; spec: ShotSpec; start: number; update: (local: number) => void; seed: number };

const buildShot = (e: Engine, spec: ShotSpec, start: number, index: number, CAST: ReturnType<typeof castFile.parse>): Built => {
  const scene = new THREE.Scene();
  const camera = e.makeCamera(spec.camera.fov ?? 47);
  const look = { ...looks.get(spec.look), ...(spec.lookOverrides as object | undefined) } as ReturnType<typeof looks.get>;
  const post = { ...look.post, grade: { ...look.post.grade } };   // own copy: cvd is animated per shot
  const focus = spec.actors[0] ? new THREE.Vector3(spec.actors[0].pos[0], 2, spec.actors[0].pos[1]) : new THREE.Vector3(0, 2, 0);
  applyLook(scene, look, spec.shadow ? new THREE.Vector3(...spec.shadow.focus) : focus, spec.shadow?.extent ?? 14);
  const setFx = sets.get(spec.set)(scene, spec.setParams ?? {}, index * 7919 + 13) ?? [];
  lightPracticals(scene, look.practicals ?? 0); // night: lit windows and lamp lights in Blender sets
  const actors = spec.actors.map((a) => {
    const def = CAST[a.character];
    if (!def) throw new Error(`shot ${spec.id}: unknown character "${a.character}". Known: ${Object.keys(CAST).join(", ")}`);
    for (const c of a.clips ?? []) clips.get(c.clip); // fail early on unknown clips
    for (const f of a.faces ?? []) if (!EXPRESSIONS[f.v]) throw new Error(`shot ${spec.id}: unknown expression "${f.v}"`);
    const av = new Avatar(def, a.faces?.[0]?.v ?? "neutralTalk");
    av.root.position.set(a.pos[0], a.y ?? 0, a.pos[1]);
    av.root.rotation.y = THREE.MathUtils.degToRad(a.yaw ?? 0);
    scene.add(av.root);
    if (a.prop === "spear") {
      // a pole standing on the ground beside the hand, with a small square flag (the arm stays down in the reference)
      const hand = av.handAnchor("R"), g = new THREE.Group();
      const wood = new THREE.MeshStandardMaterial({ color: "#6a4a32", roughness: 0.8 });
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 9, 8), wood);
      pole.position.y = 2.5;
      const tip = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.9, 6), new THREE.MeshStandardMaterial({ color: "#2a2422", roughness: 0.5 }));
      tip.position.y = 7.45;
      const flag = new THREE.Mesh(new THREE.BoxGeometry(0.45, 1.2, 0.05), new THREE.MeshStandardMaterial({ color: a.propColor ?? "#c8201c", roughness: 0.8 }));
      flag.position.set(-0.38, 5.4, 0); // small narrow flag below the tip, as on f01779
      g.add(pole, tip, flag);
      g.position.set(-0.05, 0, 0.66); // measured on f01779: the pole stands 1.55 studs from the body centre, in front of the arm
      g.traverse((o) => { o.castShadow = true; });
      hand.add(g);
    }
    if (a.prop && a.prop !== "spear") attachProp(av, a.prop, a.propColor, a.propText, a.propGlow);
    const counter = a.counter ? makeCounter(av, a.counter.dim) : null;
    const glow = a.glow ? makeGlow(av, index * 31 + 7) : null;
    // wipe: clip this actor at a moving level plane (own material copies, so other shots' cached models stay whole)
    const wipe = a.wipe ? new THREE.Plane(new THREE.Vector3(0, a.wipe.keep === "below" ? -1 : 1, 0), 0) : null;
    if (wipe) av.root.traverse((o) => {
      const m = o as THREE.Mesh; if (!m.isMesh) return;
      const one = (x: THREE.Material) => { const k = x === (av as any).headMat ? x : x.clone(); k.clippingPlanes = [wipe]; return k; };
      m.material = Array.isArray(m.material) ? m.material.map(one) : one(m.material);
    });
    const blob = contactShadow(3.4, a.contactShadow ?? 0.7);
    blob.position.set(a.pos[0], (a.y ?? 0) + 0.02, a.pos[1]);
    scene.add(blob);
    // where the actor is at local frame f, and how far they have travelled by then
    const path = a.path && a.path.length > 1 ? a.path : null;
    const at = (f: number): [number, number, number, number] => {   // x, z, distance so far, heading (radians)
      if (!path) return [a.pos[0], a.pos[1], 0, THREE.MathUtils.degToRad(a.yaw ?? 0)];
      let dist = 0, x = path[0].pos[0], z = path[0].pos[1], head = THREE.MathUtils.degToRad(a.yaw ?? 0);
      for (let i = 1; i < path.length; i++) {
        const p = path[i - 1], q = path[i], dx = q.pos[0] - p.pos[0], dz = q.pos[1] - p.pos[1], len = Math.hypot(dx, dz);
        const u = q.f === p.f ? 1 : Math.min(1, Math.max(0, (f - p.f) / (q.f - p.f)));
        if (len > 0.001 && (u > 0 || i === 1)) head = Math.atan2(dx, dz);
        x = p.pos[0] + dx * u; z = p.pos[1] + dz * u; dist += len * u;
        if (u < 1) break;
        if (q.yaw !== undefined) {   // arrived: turn on the spot to face q.yaw over 8 frames (shortest way round)
          const target = THREE.MathUtils.degToRad(q.yaw), k = Math.min(1, Math.max(0, (f - q.f) / 8)), e = k * k * (3 - 2 * k);
          const d = Math.atan2(Math.sin(target - head), Math.cos(target - head)); head = head + d * e;
        }
      }
      return [x, z, dist, a.yaw !== undefined ? THREE.MathUtils.degToRad(a.yaw) : head];
    };
    return { av, a, at, blob, path, counter, glow, wipe };
  });
  const seed = index * 7919 + 13;
  const fx = (spec.vfx ?? []).map((v, k) => {
    const built = vfx.get(v.type)(v as Record<string, any>, seed + k * 101);
    scene.add(built.object);
    const q = v as Record<string, any>;   // "follow": index of the actor this effect travels with, "lag": frames it trails behind
    return { ...built, follow: typeof q.follow === "number" ? (q.follow as number) : -1, lag: (q.lag as number) ?? 0, base: built.object.position.clone() };
  });
  const crowds = (spec.crowds ?? []).map((c, k) => {
    const built = buildCrowd({ ...c, seed: c.seed ?? seed + k });
    built.object.position.y = c.y ?? 0; // a crowd standing on a raised deck
    scene.add(built.object);
    return built;
  });
  const update = (local: number) => {
    if (spec.cvd) post.grade.cvd = rampKeys(spec.cvd, local, 4);
    actors.forEach(({ av, a, at, blob, path, counter, glow, wipe }, ai) => {
      if (counter && a.counter) counter(a.counter.keys, local);
      if (glow && a.glow) glow(rampKeys(a.glow.keys, local, 5), local);
      if (wipe && a.wipe) {
        const { f0, f1, h0 = -0.3, h1 = 6.2 } = a.wipe, u = Math.min(1, Math.max(0, (local - f0) / Math.max(1, f1 - f0)));
        const h = (a.y ?? 0) + h0 + (h1 - h0) * u * u * (3 - 2 * u);
        wipe.constant = a.wipe.keep === "below" ? h : -h;
      }
      const [x, z, dist, heading] = at(local);
      av.root.position.set(x, a.y ?? 0, z); av.root.rotation.y = heading; blob.position.set(x, (a.y ?? 0) + 0.02, z);
      const pose: Pose = {};
      for (const c of [...(a.clips ?? [])].sort((p, q) => p.at - q.at)) if (local >= c.at) {
        // a walker's steps follow the ground: the loop advances with the distance covered, not with time
        const t = path && STRIDE[c.clip] ? (dist / STRIDE[c.clip]) * (clips.get(c.clip).period ?? 20) : local - c.at;
        Object.assign(pose, evalClip(c.clip, t));
      }
      const k = Math.ceil(local);                                   // faces change on whole frames
      const word = (a.talk ?? []).find(([f0, f1]) => k >= f0 && k < f1);
      const mouth = word ? TALK[(Math.floor((k - word[0]) / 3) + (word[1] - word[0] > 9 ? 0 : 1)) % TALK.length] : undefined;
      if (word && k - word[0] < 3) pose.headPitch = (pose.headPitch ?? 0) + 4;   // a small nod on each word
      const period = 78 + Math.floor(hash01(ai * 17 + 3, seed) * 44), off = Math.floor(hash01(ai * 29 + 11, seed) * period);
      const blink = a.blink !== false && ((k + off) % period) < 3;
      const moving = !!path && at(local + 1)[2] - dist > 0.01;
      const headScale = lifePose(pose, a, local, moving, hash01(ai * 13 + 5, seed) * 6.28, (i) => hash01(i + ai * 101, seed));
      av.head.scale.setScalar(headScale);
      av.setPose(pose);
      av.setExpression(a.faces?.length ? evalStep(a.faces, k) : "neutralTalk", mouth || blink || a.look ? { mouth, blink, look: a.look } : undefined);
    });
    evalCamera(camera, spec.camera, local, seed);
    for (const c of crowds) c.update(local);
    for (const v of fx) {
      if (v.follow >= 0 && actors[v.follow]) {
        const who = actors[v.follow], [x, z] = who.at(local - v.lag);
        v.object.position.set(v.base.x + x - who.a.pos[0], v.base.y, v.base.z + z - who.a.pos[1]);   // keeps an effect's own pos (fear creatures set theirs on the root)
      }
      v.update(local, camera);
    }
    for (const v of setFx) v.update(local, camera);
  };
  return { stage: { scene, camera, post }, spec, start, update, seed };
};

// "The Love Counter" (2026-12-04): a number floating over the head. Zero is a dull grey-blue; one and up glow warm gold
// with a soft halo (the bloom pass picks it up). On a change it pops (scale 1.7 -> 1) and throws out a ring of light.
const counterTex = new Map<string, THREE.Texture>();
function counterTexture(v: number) {
  const key = String(v); let t = counterTex.get(key);
  if (t) return t;
  const cv = document.createElement("canvas"); cv.width = cv.height = 256; const q = cv.getContext("2d")!;
  const txt = String(v), size = txt.length > 1 ? 150 : 190;
  q.font = `900 ${size}px "Arial Rounded MT Bold", "Arial Black", Arial, sans-serif`; q.textAlign = "center"; q.textBaseline = "middle";
  q.lineJoin = "round"; q.lineWidth = 22; q.strokeStyle = v > 0 ? "#7a3a08" : "#1e2432"; q.strokeText(txt, 128, 136);
  const g = q.createLinearGradient(0, 40, 0, 220);
  if (v > 0) { g.addColorStop(0, "#fff6c8"); g.addColorStop(0.5, "#ffd24a"); g.addColorStop(1, "#ff9a2a"); } else { g.addColorStop(0, "#c8d0dc"); g.addColorStop(1, "#7a869a"); }
  q.fillStyle = g; q.fillText(txt, 128, 136);
  t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; counterTex.set(key, t); return t;
}
let haloTex: THREE.Texture | null = null;
function halo() {
  if (haloTex) return haloTex;
  const cv = document.createElement("canvas"); cv.width = cv.height = 128; const q = cv.getContext("2d")!;
  const g = q.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, "rgba(255,220,120,0.9)"); g.addColorStop(0.35, "rgba(255,190,80,0.35)"); g.addColorStop(1, "rgba(255,160,40,0)");
  q.fillStyle = g; q.fillRect(0, 0, 128, 128); haloTex = new THREE.CanvasTexture(cv); haloTex.colorSpace = THREE.SRGBColorSpace; return haloTex;
}
function makeCounter(av: Avatar, dim?: boolean) {
  const g = new THREE.Group(); g.position.set(0, 6.9, 0); av.root.add(g);
  const num = new THREE.Sprite(new THREE.SpriteMaterial({ transparent: true, depthWrite: false, toneMapped: false, opacity: dim ? 0.7 : 1 }));
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: halo(), transparent: true, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending }));
  const rc = document.createElement("canvas"); rc.width = rc.height = 128; const rq = rc.getContext("2d")!; rq.strokeStyle = "#fff"; rq.lineWidth = 7; rq.beginPath(); rq.arc(64, 64, 56, 0, Math.PI * 2); rq.stroke();
  const ringMap = new THREE.CanvasTexture(rc);
  const ring = new THREE.Sprite(new THREE.SpriteMaterial({ map: ringMap, color: "#ffe08a", transparent: true, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending }));
  num.renderOrder = glow.renderOrder = ring.renderOrder = 20; g.add(glow, num, ring);
  return (keys: { f: number; v: number }[], local: number) => {
    const k = Math.ceil(local); let i = 0;
    for (let j = 0; j < keys.length; j++) if (keys[j].f <= k) i = j;
    const v = keys[i].v, since = local - keys[i].f, changed = i > 0 && keys[i].v !== keys[i - 1].v;
    if (num.material.map !== counterTexture(v)) { num.material.map = counterTexture(v); num.material.needsUpdate = true; }
    const pop = changed && since < 12 ? 1 + 0.7 * Math.pow(1 - since / 12, 2) : 1;
    num.scale.setScalar(1.7 * pop);
    glow.visible = v > 0; glow.scale.setScalar((v > 0 ? 3.2 : 0) * pop); (glow.material as THREE.SpriteMaterial).opacity = dim ? 0.35 : 0.75;
    ring.visible = changed && since >= 0 && since < 18;
    if (ring.visible) { const u = since / 18; ring.scale.setScalar(1.2 + u * 6); ring.material.opacity = (1 - u) * 0.9; ring.material.color.set(v > keys[i - 1].v ? "#ffe08a" : "#8a9ab8"); }
  };
}

// "The Lie Glow" (2026-12-05): a red aura around the head, drawn behind and around it (depth-tested sprites, so the head
// itself hides the centre). Strength 1 = a lie, 2 = blazing. It breathes slowly and flickers a little when blazing.
function rampKeys(keys: { f: number; v: number }[], local: number, fade: number) {
  let i = -1;
  for (let j = 0; j < keys.length; j++) if (keys[j].f <= local) i = j;
  if (i < 0) return keys[0]?.f <= 0 ? keys[0].v : 0;
  const prev = i > 0 ? keys[i - 1].v : keys[i].v, u = Math.min(1, (local - keys[i].f) / fade);
  return prev + (keys[i].v - prev) * u;
}
let glowTex: THREE.Texture | null = null;
function glowMap() {
  if (glowTex) return glowTex;
  const cv = document.createElement("canvas"); cv.width = cv.height = 128; const q = cv.getContext("2d")!;
  const g = q.createRadialGradient(64, 64, 10, 64, 64, 64); g.addColorStop(0, "rgba(255,60,40,1)"); g.addColorStop(0.5, "rgba(255,30,20,0.85)"); g.addColorStop(0.75, "rgba(255,10,10,0.3)"); g.addColorStop(1, "rgba(255,0,0,0)");
  q.fillStyle = g; q.fillRect(0, 0, 128, 128); glowTex = new THREE.CanvasTexture(cv); glowTex.colorSpace = THREE.SRGBColorSpace; return glowTex;
}
let rimTex: THREE.Texture | null = null;
function rimMap() {   // a soft ring: clear in the middle (the face stays readable), brightest just outside the head
  if (rimTex) return rimTex;
  const cv = document.createElement("canvas"); cv.width = cv.height = 128; const q = cv.getContext("2d")!;
  const g = q.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, "rgba(255,30,20,0)"); g.addColorStop(0.3, "rgba(255,30,20,0)"); g.addColorStop(0.44, "rgba(255,50,30,0.95)"); g.addColorStop(0.62, "rgba(255,20,10,0.45)"); g.addColorStop(1, "rgba(255,0,0,0)");
  q.fillStyle = g; q.fillRect(0, 0, 128, 128); rimTex = new THREE.CanvasTexture(cv); rimTex.colorSpace = THREE.SRGBColorSpace; return rimTex;
}
function makeGlow(av: Avatar, seed: number) {
  const g = new THREE.Group(); g.position.set(0, 0.7, 0); av.head.add(g);
  const outer = new THREE.Sprite(new THREE.SpriteMaterial({ map: rimMap(), color: "#ff3a2a", transparent: true, depthWrite: false, depthTest: false, toneMapped: false, blending: THREE.AdditiveBlending }));
  // a wide soft aura (same ring map, so the face stays clear) - not depth-tested, or a wall right behind the actor cuts it square
  const inner = new THREE.Sprite(new THREE.SpriteMaterial({ map: rimMap(), color: "#ff4a30", transparent: true, depthWrite: false, depthTest: false, toneMapped: false, blending: THREE.AdditiveBlending }));
  inner.renderOrder = 20; outer.renderOrder = 21; g.add(outer, inner);
  // the head itself flushes red (emissive), so the glow reads even where the halo is behind it
  const mats: THREE.MeshStandardMaterial[] = [];
  av.head.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined; if (m && (m as any).isMeshStandardMaterial) { const c = m.clone(); (o as THREE.Mesh).material = c; mats.push(c); } });
  return (v: number, local: number) => {
    const on = v > 0.01; g.visible = on;
    const breathe = 1 + 0.05 * Math.sin(local * 0.21 + seed), flick = v > 1.2 ? 1 + 0.06 * Math.sin(local * 1.7 + seed) * Math.sin(local * 0.9) : 1;
    for (const m of mats) { m.emissive.set("#ff0a0a"); m.emissiveIntensity = on ? Math.min(0.3, 0.14 * v) * breathe : 0; }
    if (!on) return;
    outer.scale.setScalar((2.4 + 0.3 * Math.min(v, 2.5)) * breathe * flick); outer.material.opacity = Math.min(1, 0.55 * v);
    inner.scale.setScalar((3.4 + 0.7 * Math.min(v, 2.5)) * breathe); inner.material.opacity = Math.min(0.6, 0.25 * v);
  };
}

// held and worn props (2026-12-04): a burlap sack slung over the right shoulder, a brown-paper parcel or a phone in the
// right hand, a pair of crutches under both arms
const pm = (color: string, rough = 0.9, metal = 0) => new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal });
function attachProp(av: Avatar, kind: string, color?: string, text?: string, glow?: number) {
  const g = new THREE.Group();
  // "Golden Mic" (2026-12-08): the glowing microphone, cards with handwriting, two ice creams, a gold banana
  const mic = () => { const m = new THREE.Group(), gl = glow ?? 1, c = color ?? "#f4c43a";
    const gold = new THREE.MeshStandardMaterial({ color: c, roughness: 0.25, metalness: 0.8, emissive: c, emissiveIntensity: 0.35 * gl });
    const h = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.09, 1.1, 14), gold); h.position.y = 0.1; m.add(h);
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.32, 20, 14), new THREE.MeshStandardMaterial({ color: c, roughness: 0.45, metalness: 0.6, emissive: c, emissiveIntensity: 0.4 * gl }));
    head.position.y = 0.82; m.add(head);
    const band = new THREE.Mesh(new THREE.TorusGeometry(0.31, 0.05, 8, 20), gold); band.rotation.x = Math.PI / 2; band.position.y = 0.7; m.add(band);
    if (gl > 0) { const halo = new THREE.Mesh(new THREE.SphereGeometry(0.46, 16, 12), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.1 * Math.min(gl, 2), depthWrite: false, blending: THREE.AdditiveBlending })); halo.position.y = 0.82; m.add(halo); }
    return m; };
  const cardMesh = (w: number, h: number) => { const c = new THREE.Group();
    c.add(new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.05), pm(color ?? "#f8f6ee", 0.95)));
    const face = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.96, h * 0.96), new THREE.MeshStandardMaterial({ map: textTexture((text ?? "").split("|"), { w: 512, h: Math.round(512 * h / w), font: "marker", ink: "#2a3a8a", bg: color ?? "#f8f6ee" }), roughness: 0.95 }));
    face.position.z = 0.03; c.add(face); return c; };
  if (kind === "card" || kind === "bigCard" || kind === "iceCreams" || kind === "micCard") {   // held in front of the chest (body-attached, so it faces forward in any arm pose)
    if (kind === "card") { const c = cardMesh(1.9, 1.35); c.position.set(0, 3.55, 1.45); c.rotation.x = -0.12; g.add(c); }
    else if (kind === "bigCard") { const c = cardMesh(3.6, 2.5); c.position.set(0, 6.9, 0.9); c.rotation.x = 0.1; g.add(c); }
    else if (kind === "micCard") { const c = cardMesh(1.9, 1.35); c.position.set(-0.55, 3.2, 1.45); c.rotation.set(-0.35, 0.25, 0); g.add(c); }
    else for (const [x, col] of [[-1.55, "#f4a8c0"], [1.55, "#8ad0a0"]] as const) {
      const cone = new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.9, 12), pm("#d8a05a")); cone.rotation.x = Math.PI; cone.position.set(x, 2.55, 0.95); g.add(cone);
      const sc = new THREE.Mesh(new THREE.SphereGeometry(0.34, 14, 10), pm(col, 0.6)); sc.position.set(x, 3.1, 0.95); g.add(sc);
    }
    g.traverse((o) => { o.castShadow = kind !== "bigCard"; }); av.attachBody(g);   // an overhead card would shade the face
    if (kind === "micCard") { const m = mic(); m.position.set(-0.1, -0.15, 0.25); m.rotation.x = 1.4; m.traverse((o) => { o.castShadow = true; }); av.handAnchor("R").add(m); }
    return;
  }
  if (kind === "microphone" || kind === "banana") {
    const hand = av.handAnchor("R");
    if (kind === "microphone") { const m = mic(); m.position.set(-0.1, -0.15, 0.25); m.rotation.x = 1.4; g.add(m); }   // a forward arm sits in front of the shoulder (order ZXY: roll cannot swing it in); keep the mic outward so it never covers the face
    else { const b = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.16, 10, 20, Math.PI * 0.8), new THREE.MeshStandardMaterial({ color: color ?? "#f4c43a", roughness: 0.25, metalness: 0.8, emissive: color ?? "#f4c43a", emissiveIntensity: 0.25 }));
      b.position.set(0, 0.5, 0.5); b.rotation.set(0, Math.PI / 2, 0.6); g.add(b); }
    g.traverse((o) => { o.castShadow = true; }); hand.add(g); return;
  }
  if (kind === "sack") {
    const geo = new THREE.SphereGeometry(1, 28, 20), pos = geo.getAttribute("position");
    for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i), k = 1 + 0.09 * Math.sin(x * 5 + y * 3) * Math.cos(z * 4) + (y < -0.3 ? 0.08 : 0); pos.setXYZ(i, x * k, y * k * (y > 0.6 ? 0.8 : 1), z * k); }
    geo.computeVertexNormals();
    const cloth = pm(color ?? "#a07c54", 1);
    // sits behind and outside the right shoulder so it reads from the front too; gathered neck pulled over the shoulder
    const body = new THREE.Mesh(geo, cloth); body.scale.set(1.2, 1.4, 1.05); body.position.set(-1.75, 4.1, -1.0); body.rotation.z = -0.35; g.add(body);
    const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.36, 0.8, 10), cloth); neck.position.set(-1.55, 5.45, -0.25); neck.rotation.set(1.1, 0, 0.3); g.add(neck);
    const tie = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.07, 6, 14), pm("#6a4a2c")); tie.position.set(-1.5, 5.3, -0.05); tie.rotation.set(1.1 + Math.PI / 2, 0, 0.3); g.add(tie);
    const strap = new THREE.Mesh(new THREE.BoxGeometry(0.22, 2.3, 0.08), pm("#8a6a44")); strap.position.set(-1.2, 4.6, 0.55); strap.rotation.z = 0.15; g.add(strap);
    av.attachBody(g);
  } else if (kind === "crutches") {
    for (const sx of [-1, 1]) {
      const c = new THREE.Group(), metal = pm("#b8bcc2", 0.3, 0.6);
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 4.6, 8), metal); pole.position.y = 2.05; c.add(pole);
      const pad = new THREE.Mesh(new THREE.CapsuleGeometry(0.16, 0.6, 4, 8), pm("#2a2a2e")); pad.rotation.x = Math.PI / 2; pad.position.y = 4.3; c.add(pad);
      const grip = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.5, 8), pm("#2a2a2e")); grip.rotation.x = Math.PI / 2; grip.position.set(0, 2.3, 0.1); c.add(grip);
      c.position.set(sx * 1.85, -0.3, 0.25); c.rotation.z = sx * 0.06; av.attachBody(c);
    }
    return;
  } else {
    const hand = av.handAnchor("R");
    if (kind === "parcel") {
      const b = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.9, 1.0), pm("#b58a5a")); b.position.set(0, -0.2, 0.75); g.add(b);
      for (const sz of [[1.32, 0.92, 0.1], [0.1, 0.92, 1.02]] as const) { const t = new THREE.Mesh(new THREE.BoxGeometry(...sz), pm("#e8dcc0")); t.position.copy(b.position); g.add(t); }
    } else if (kind === "clipboard") { // a petition: clipboard with a sheet of signatures
      const b = new THREE.Mesh(new THREE.BoxGeometry(1.0, 1.35, 0.06), pm("#a87a4a")); b.position.set(0, 0.2, 0.62); b.rotation.x = -0.35; g.add(b);
      const cv = document.createElement("canvas"); cv.width = 128; cv.height = 160; const q = cv.getContext("2d")!;
      q.fillStyle = "#f8f6f0"; q.fillRect(0, 0, 128, 160); q.strokeStyle = "#2a3a8a"; q.lineWidth = 3;
      for (let k = 0; k < 9; k++) { q.beginPath(); const y = 24 + k * 15; q.moveTo(14, y); for (let x = 14; x < 110; x += 8) q.lineTo(x, y - ((x * (k + 3)) % 7)); q.stroke(); }
      const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
      const sh = new THREE.Mesh(new THREE.PlaneGeometry(0.85, 1.1), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9 })); sh.position.set(0, 0.17, 0.665); sh.rotation.x = -0.35; g.add(sh);
      const clip = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.14, 0.1), pm("#c8ccd0", 0.3, 0.7)); clip.position.set(0, 0.84, 0.84); clip.rotation.x = -0.35; g.add(clip);
    } else if (kind === "pizza") { // a slice held up, point outward
      const sh = new THREE.Shape([new THREE.Vector2(-0.45, 0), new THREE.Vector2(0.45, 0), new THREE.Vector2(0, 1.1)]);
      const sl = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.08, bevelEnabled: false }), pm("#f2c04a", 0.8)); sl.position.set(0, 0.1, 0.55); sl.rotation.x = -0.4; g.add(sl);
      const crust = new THREE.Mesh(new THREE.CapsuleGeometry(0.09, 0.8, 4, 8), pm("#c8843a")); crust.rotation.z = Math.PI / 2; crust.position.set(0, 0.1, 0.58); crust.rotation.x = -0.4; g.add(crust);
      for (const [x, y] of [[-0.15, 0.3], [0.17, 0.35], [0, 0.62]]) { const pp = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.03, 12), pm("#c83a2a", 0.7)); pp.rotation.x = Math.PI / 2 - 0.4; pp.position.set(x, 0.1 + y * Math.cos(0.4), 0.64 + y * Math.sin(0.4)); g.add(pp); }
    } else if (kind === "paperLantern") { // "Say It Small": a round paper lantern hanging from a short stick, glowing warm
      const stick = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1.4, 6), pm("#6a4a2c")); stick.position.set(0, 0.1, 0.55); stick.rotation.x = 1.2; g.add(stick);
      const lc = new THREE.Color(color ?? "#ff8a3a");
      const paper = new THREE.Mesh(new THREE.SphereGeometry(0.42, 18, 12), new THREE.MeshStandardMaterial({ color: lc, emissive: lc, emissiveIntensity: 0.9, roughness: 0.8 }));
      paper.scale.y = 0.85; paper.position.set(0, -0.35, 1.25); g.add(paper);
      for (const y of [0.0, -0.7]) { const rim = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.06, 12), pm("#2a1a10")); rim.position.set(0, y, 1.25); g.add(rim); }
      const str = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.35, 4), pm("#2a1a10")); str.position.set(0, 0.17, 1.25); g.add(str);
    } else if (kind === "lunchbox") { // a small hard lunchbox with a handle
      const b = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.8, 0.5), pm(color ?? "#e0503a", 0.5)); b.position.set(0, -0.55, 0.45); g.add(b);
      const lid = new THREE.Mesh(new THREE.BoxGeometry(1.14, 0.12, 0.54), pm("#f4f0e4", 0.5)); lid.position.set(0, -0.2, 0.45); g.add(lid);
      const h = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.05, 6, 14, Math.PI), pm("#2a2a2e")); h.position.set(0, -0.12, 0.45); g.add(h);
    } else if (kind === "ladle") { // a steel serving ladle
      const metal = pm("#c8ccd2", 0.25, 0.8);
      const st = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.6, 8), metal); st.position.set(0, 0.55, 0.5); g.add(st);
      const cup = new THREE.Mesh(new THREE.SphereGeometry(0.3, 14, 8, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), metal); cup.position.set(0, 1.35, 0.5); cup.rotation.x = Math.PI; g.add(cup);
    } else if (kind === "wateringCan") { // a green garden watering can, spout forward
      const can = pm(color ?? "#3a8a5a", 0.5, 0.2);
      const b = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.5, 0.9, 16), can); b.position.set(0, -0.75, 0.55); g.add(b);
      const sp = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.1, 1.2, 8), can); sp.position.set(0, -0.45, 1.15); sp.rotation.x = 1.0; g.add(sp);
      const rose = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.08, 0.12, 10), can); rose.position.set(0, -0.12, 1.62); rose.rotation.x = 1.0; g.add(rose);
      const h = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.05, 6, 14, Math.PI), can); h.position.set(0, -0.3, 0.55); h.rotation.y = Math.PI / 2; g.add(h);
    } else if (kind === "tray" || kind === "groceryBag" || kind === "shoebox") { // carried in front with both hands
      if (kind === "tray") {
        const t = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.12, 1.5), pm("#e8a03a", 0.5)); g.add(t);
        const foods = [["#f0d060", -0.6, 0.2], ["#c8502a", 0.1, -0.3], ["#7aa84a", 0.6, 0.25]] as const;
        for (const [c, x, z] of foods) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.26, 12, 8), pm(c, 0.7)); f.scale.y = 0.5; f.position.set(x, 0.12, z); g.add(f); }
        const milk = new THREE.Mesh(new THREE.BoxGeometry(0.35, 0.55, 0.35), pm("#f4f2ee", 0.5)); milk.position.set(0.85, 0.33, -0.4); g.add(milk);
        g.position.set(0, 2.55, 1.35);
      } else if (kind === "groceryBag") {
        const b = new THREE.Mesh(new THREE.BoxGeometry(1.5, 1.7, 1.1), pm("#b89068", 0.95)); g.add(b);
        for (const [c, x, z] of [["#f08a2a", -0.35, 0.1], ["#9ac03a", 0.3, -0.15]] as const) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.3, 12, 8), pm(c, 0.5)); f.position.set(x, 0.95, z); g.add(f); }
        const loaf = new THREE.Mesh(new THREE.CapsuleGeometry(0.28, 0.9, 4, 10), pm("#d8a060")); loaf.position.set(0.2, 1.1, 0.25); loaf.rotation.z = 0.4; g.add(loaf);
        g.position.set(0.9, 2.6, 1.0);
      } else {
        const card = pm("#d8604a", 0.8), w = 2.0, d = 1.3, h = 0.8;
        const bottom = new THREE.Mesh(new THREE.BoxGeometry(w, 0.06, d), card); bottom.position.y = -h / 2; g.add(bottom);
        for (const [x, z, sx, sz] of [[0, d / 2, w, 0.06], [0, -d / 2, w, 0.06], [w / 2, 0, 0.06, d], [-w / 2, 0, 0.06, d]] as const) { const s2 = new THREE.Mesh(new THREE.BoxGeometry(sx, h, sz), card); s2.position.set(x, 0, z); g.add(s2); }
        const env = pm("#f6f0e2", 0.9);
        for (let k = 0; k < 9; k++) { const e = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.62, 0.95), env); e.position.set(-0.8 + k * 0.2, 0.12, 0); e.rotation.z = 0.15 * Math.sin(k * 1.7); g.add(e); }
        g.position.set(0, 2.7, 1.25);
      }
      g.traverse((o) => { o.castShadow = true; }); av.attachBody(g); return;
    } else if (kind === "letter") { // one envelope held up in the right hand
      const e = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.65, 0.03), pm("#f6f0e2", 0.9)); e.position.set(0, 0.25, 0.6); e.rotation.x = -0.3; g.add(e);
      const seal = new THREE.Mesh(new THREE.CircleGeometry(0.09, 14), pm("#e05a7a", 0.6)); seal.position.set(0, 0.25, 0.62); seal.rotation.x = -0.3; g.add(seal);
    } else if (kind === "movingBox") { // a big cardboard moving box hugged against the chest, marker label facing out
      const b = new THREE.Mesh(new THREE.BoxGeometry(2.0, 1.4, 1.4), pm("#c49a64", 0.95)); b.position.set(0, -0.3, 1.0); g.add(b);
      const tape = new THREE.Mesh(new THREE.BoxGeometry(0.35, 1.42, 1.42), pm("#d8c8a0", 0.6)); tape.position.copy(b.position); g.add(tape);
      const cv = document.createElement("canvas"); cv.width = 256; cv.height = 128; const q = cv.getContext("2d")!;
      q.fillStyle = "#c49a64"; q.fillRect(0, 0, 256, 128); q.fillStyle = "#1a1a1e"; q.font = "bold 54px 'Comic Sans MS', 'Marker Felt', sans-serif"; q.textAlign = "center";
      q.save(); q.translate(128, 64); q.rotate(-0.05); q.fillText("AVA'S", 0, -6); q.fillText("ROOM", 0, 48); q.restore();
      const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
      const lab = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 0.75), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.95 })); lab.position.set(0, -0.3, 1.71); g.add(lab);
      g.position.set(0, 3.2, 0.25); g.traverse((o) => { o.castShadow = true; }); av.attachBody(g); return;
    } else if (kind === "phone") {
      const ph = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.9, 0.08), pm("#1a1a1e", 0.2, 0.3)); ph.position.set(0, 0.1, 0.55); ph.rotation.x = -0.5; g.add(ph);
      const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.78), new THREE.MeshStandardMaterial({ color: "#9ac8f0", emissive: "#9ac8f0", emissiveIntensity: 0.9 })); scr.position.set(0, 0.12, 0.6); scr.rotation.x = -0.5; g.add(scr);
    }
    hand.add(g);
  }
  g.traverse((o) => { o.castShadow = true; });
}

programs.add("reel", (e, props) => {
  const file = shotsFile.parse(props);
  const CAST = castFile.parse(file.cast ?? cast); // a video brings its own characters; data/cast.json is only the fallback
  const starts: number[] = [];
  let total = 0;
  for (const s of file.shots) { starts.push(total); total += s.frames; }
  const built = new Map<number, Built>();
  // a time t in (n-1, n] belongs to whole frame n, so sub-frame samples never cross a cut
  const at = (t: number) => {
    const n = Math.min(total - 1, Math.max(0, Math.ceil(t)));
    let i = starts.length - 1;
    while (i > 0 && starts[i] > n) i--;
    let b = built.get(i);
    if (!b) {
      // keep at most two shots alive (the one being drawn and its neighbour); a 100-shot video would otherwise exhaust the GPU
      for (const [k, old] of built) if (built.size >= 2 && k !== i) { e.release(old.stage); built.delete(k); }
      built.set(i, (b = buildShot(e, file.shots[i], starts[i], i, CAST)));
    }
    return b;
  };
  return {
    update: (t) => {
      const b = at(t);
      b.update(t - b.start + (b.spec.startAt ?? 0));
      e.setStage(b.stage);
    },
    samples: (frame) => {
      const b = at(frame), mb = b.spec.motionBlur ?? "auto", local = frame - b.start + (b.spec.startAt ?? 0);
      if (mb === "off") return 1;
      if (Array.isArray(mb)) return mb.some(([a, z]) => local >= a && local <= z) ? SAMPLES : 1;
      const sp = cameraSpeed(b.stage.camera, b.spec.camera, local, b.seed);
      return sp.deg > BLUR_DEG || sp.move > BLUR_MOVE ? SAMPLES : 1;
    },
  };
});
