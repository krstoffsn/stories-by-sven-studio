// Hair and hats: separate faceted low-poly meshes sitting on the head (head: radius 0.6, height 1.2, origin at the chin).
import * as THREE from "three";

export type HairStyle = "sidePart" | "bob" | "long" | "ponytail" | "tufts" | "bun" | "curly" | "spikyTop" | "bald" | "beanie" | "rainHat" | "afro" | "mohawk" | "pigtails" | "topHat" | "longStreak" | "bunStreak" | "sidePartStreak" | "crop" | "quiff" | "braids" | "wavy" | "buzz" | "curtains" | "highBun" | "cropStreak" | "wavyStreak" | "ponytailStreak" | "puffCurls" | "clawUpdo" | "messyWave" | "silverBob" | "shortCrop" | "longBangs" | "shortCurls" | "spaceBuns" | "sideBraid" | "fauxhawk" | "afroPuffs" | "boxBraids" | "curlyTop";

const cap = (r: number, h: number, seg = 9) => {
  // faceted dome covering the top of the head
  const g = new THREE.SphereGeometry(r, seg, 4, 0, Math.PI * 2, 0, Math.PI / 2);
  g.scale(1, h / r, 1);
  return g;
};
const add = (grp: THREE.Group, geo: THREE.BufferGeometry, mat: THREE.Material, p: [number, number, number], rot: [number, number, number] = [0, 0, 0], s: [number, number, number] = [1, 1, 1]) => {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(...p); m.rotation.set(...rot); m.scale.set(...s);
  m.castShadow = true;
  grp.add(m);
  return m;
};

// ---- 2026-12-04 hair system: smooth tapered locks and curl clusters with per-piece tone variation (no faceted rocks)
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
/** a tapered tube along a smooth curve: radius r0 at the root to r1 at the tip */
export const lockGeo = (pts: THREE.Vector3[], r0: number, r1: number, segs = 14, radial = 7) => {
  const curve = new THREE.CatmullRomCurve3(pts), g = new THREE.TubeGeometry(curve, segs, 1, radial, false), pos = g.getAttribute("position");
  for (let i = 0; i <= segs; i++) {
    const c = curve.getPointAt(i / segs), r = r0 + (r1 - r0) * Math.pow(i / segs, 0.8);
    for (let j = 0; j <= radial; j++) { const k = i * (radial + 1) + j; pos.setXYZ(k, c.x + (pos.getX(k) - c.x) * r, c.y + (pos.getY(k) - c.y) * r, c.z + (pos.getZ(k) - c.z) * r); }
  }
  g.computeVertexNormals();
  return g;
};
/** a point on a sphere of radius r around the head centre (0, 0.62, 0): a = angle from the front (+z) towards +x, e = elevation */
const surf = (a: number, e: number, r = 0.66) => V(Math.sin(a) * Math.cos(e) * r, 0.62 + Math.sin(e) * r, Math.cos(a) * Math.cos(e) * r);
const tone = (color: string, k: number) => { const c = new THREE.Color(color); c.offsetHSL(0, 0, k); return c; };
const hairMat = (color: string, k = 0, rough = 0.5) => new THREE.MeshStandardMaterial({ color: tone(color, k), roughness: rough, metalness: 0.05 });
const modernHair = (style: HairStyle, color: string, accent: string): THREE.Group | null => {
  const grp = new THREE.Group(), mats = [-0.06, -0.02, 0.02, 0.06].map((k) => hairMat(color, k));
  const pick = (i: number) => mats[((i * 7) % 4 + 4) % 4];
  const mesh = (geo: THREE.BufferGeometry, m: THREE.Material, p?: THREE.Vector3, s?: [number, number, number]) => { const o = new THREE.Mesh(geo, m); if (p) o.position.copy(p); if (s) o.scale.set(...s); o.castShadow = true; grp.add(o); return o; };
  const shell = (r: number, h: number, y: number, tilt = 0, z = 0) => { const o = mesh(new THREE.SphereGeometry(r, 28, 12, 0, Math.PI * 2, 0, Math.PI / 2), mats[1], V(0, y, z), [1, h / r, 1]); o.rotation.x = tilt; return o; };
  switch (style) {
    case "puffCurls": { // Wren: big high puff of curls, curly hairline, two corkscrew tendrils, a scrunchie
      shell(0.665, 0.44, 0.86, -0.12);
      const ball = new THREE.IcosahedronGeometry(1, 2);
      for (let i = 0; i < 26; i++) { const a = (i / 26) * Math.PI * 2, e = 0.32 + (i % 3) * 0.12; if (Math.abs(Math.sin(a)) < 0.25 && Math.cos(a) > 0 && e < 0.5) continue; mesh(ball, pick(i), surf(a, e, 0.66), [0.13, 0.12, 0.13]); }
      const n = 46, c = V(0, 1.52, -0.18);
      for (let i = 0; i < n; i++) { // fibonacci points on an ellipsoid: a bumpy, full puff
        const y = 1 - (i / (n - 1)) * 2, rr = Math.sqrt(1 - y * y), th = i * 2.39996;
        mesh(ball, pick(i), V(c.x + Math.cos(th) * rr * 0.5, c.y + y * 0.4, c.z + Math.sin(th) * rr * 0.48), [0.2 + (i % 3) * 0.03, 0.19, 0.2]);
      }
      mesh(ball, mats[1], c, [0.5, 0.42, 0.48]);
      const band = mesh(new THREE.TorusGeometry(0.28, 0.08, 8, 20), new THREE.MeshStandardMaterial({ color: accent, roughness: 0.7 }), V(0, 1.18, -0.16)); band.rotation.x = Math.PI / 2 + 0.25;
      for (const sx of [-1, 1]) { const pts: THREE.Vector3[] = []; for (let k = 0; k <= 10; k++) { const t = k / 10; pts.push(V(sx * (0.56 + Math.sin(t * 12) * 0.05), 1.0 - t * 0.52, 0.32 + Math.cos(t * 12) * 0.05)); } mesh(lockGeo(pts, 0.07, 0.035, 40), mats[2]); }
      break;
    }
    case "clawUpdo": { // Dana: combed-back hair twisted up at the back with a claw clip, two loose face-framing strands
      shell(0.665, 0.46, 0.86, -0.2);
      for (let i = 0; i < 12; i++) { const sx = i < 6 ? -1 : 1, k = i % 6; mesh(lockGeo([surf(sx * (0.15 + k * 0.17), 0.55 - k * 0.04, 0.665), surf(sx * (1.1 + k * 0.2), 0.5 - k * 0.03, 0.68), surf(sx * 2.6, 0.55, 0.66)], 0.09, 0.05), pick(i)); }
      const tw: THREE.Vector3[] = []; for (let k = 0; k <= 16; k++) { const t = k / 16; tw.push(V(Math.sin(t * 9) * 0.08, 0.88 + t * 0.55, -0.66 - Math.cos(t * 9) * 0.06)); }
      mesh(lockGeo(tw, 0.17, 0.11, 48, 10), mats[0]);
      mesh(new THREE.SphereGeometry(0.2, 14, 10), mats[2], V(0, 1.46, -0.6), [1.2, 0.8, 1]);
      const clip = new THREE.MeshStandardMaterial({ color: accent, roughness: 0.35 });
      mesh(new THREE.BoxGeometry(0.5, 0.14, 0.12), clip, V(0, 1.22, -0.84));
      for (let k = 0; k < 5; k++) mesh(new THREE.BoxGeometry(0.06, 0.24, 0.06), clip, V(-0.2 + k * 0.1, 1.1, -0.8));
      for (const sx of [-1, 1]) mesh(lockGeo([V(sx * 0.44, 1.12, 0.42), V(sx * 0.6, 0.85, 0.36), V(sx * 0.58, 0.55, 0.4), V(sx * 0.62, 0.38, 0.34)], 0.05, 0.025), mats[3]);
      break;
    }
    case "messyWave": { // Felix: dark wavy fringe falling over the brows, wavy sides and back
      shell(0.68, 0.48, 0.84, -0.1);
      for (let i = 0; i < 11; i++) { const x = -0.48 + i * 0.096, w = Math.sin(i * 1.7) * 0.05; mesh(lockGeo([V(x * 0.5, 1.32, -0.05), V(x * 0.85 + w, 1.24, 0.42), V(x + w, 1.02, 0.66), V(x + w * 2 + (x > 0 ? 0.04 : -0.04), 0.88, 0.66)], 0.12, 0.035), pick(i)); }
      for (let i = 0; i < 14; i++) { const a = 1.3 + (i / 13) * (Math.PI * 2 - 2.6), tip = surf(a, -0.2, 0.74); tip.y = 0.55 + (i % 3) * 0.06; mesh(lockGeo([surf(a, 0.75, 0.6), surf(a + 0.08, 0.2, 0.72), tip, V(tip.x * 1.08, tip.y - 0.08, tip.z * 1.08)], 0.13, 0.04), pick(i + 3)); }
      break;
    }
    case "silverBob": { // Mrs. Pruitt: sleek chin-length bob, ends turned under, side-swept bangs
      const shiny = new THREE.MeshStandardMaterial({ color, roughness: 0.32, metalness: 0.15 });
      shell(0.68, 0.5, 0.84, 0).material = shiny;
      const prof = [[0.69, 1.02], [0.73, 0.78], [0.74, 0.5], [0.7, 0.36], [0.6, 0.33]].map(([r, y]) => new THREE.Vector2(r, y));
      const side = new THREE.Mesh(new THREE.LatheGeometry(prof, 36, 0.95, Math.PI * 2 - 1.9), shiny); side.castShadow = true; grp.add(side);
      mesh(lockGeo([V(-0.62, 1.12, 0.3), V(-0.25, 1.2, 0.6), V(0.2, 1.08, 0.66), V(0.5, 0.92, 0.5)], 0.13, 0.07, 20, 9), shiny);
      for (let i = 0; i < 10; i++) { const a = 1.1 + (i / 9) * (Math.PI * 2 - 2.2); const o = mesh(lockGeo([surf(a, 0.7, 0.68), surf(a, 0.1, 0.735), surf(a, -0.35, 0.73)], 0.012, 0.012, 10, 4), new THREE.MeshStandardMaterial({ color: tone(color, -0.18), roughness: 0.5 })); o.castShadow = false; } // strand lines
      break;
    }
    case "longBangs": { // long straight hair past the shoulders with a blunt fringe (Ava)
      const sh = shell(0.67, 0.48, 0.86, -0.06); sh.material = mats[1];
      for (let i = 0; i < 13; i++) { const x = -0.48 + i * 0.08; mesh(lockGeo([V(x * 0.5, 1.33, 0.15), V(x * 0.9, 1.2, 0.55), V(x * 1.02, 1.0, 0.67)], 0.1, 0.07, 10), pick(i)); }
      for (const sx of [-1, 1]) for (let k = 0; k < 4; k++) { const a = sx * (1.0 + k * 0.16), top = surf(a, 0.45, 0.67); mesh(lockGeo([top, V(sx * (0.7 - k * 0.01), 0.5, 0.3 - k * 0.12), V(sx * (0.7 - k * 0.02), 0.0, 0.5 - k * 0.2), V(sx * (0.66 - k * 0.02), -0.6 + k * 0.05, 0.56 - k * 0.22)], 0.11, 0.06, 16), pick(k + (sx > 0 ? 2 : 0))); }
      for (let i = 0; i < 12; i++) { const a = 2.0 + (i / 11) * (Math.PI * 2 - 4.0), sa = Math.sin(a), ca = Math.cos(a); mesh(lockGeo([surf(a, 0.65, 0.66), surf(a, 0.0, 0.73), V(sa * 0.68, -0.45, Math.min(ca * 0.72, -0.56)), V(sa * 0.62, -1.05 - (i % 3) * 0.06, -0.6)], 0.15, 0.08, 16), pick(i)); }
      break;
    }
    case "shortCurls": { // short tight curls, rounded on top (Jonah)
      shell(0.665, 0.5, 0.86, -0.1);
      const ball = new THREE.IcosahedronGeometry(1, 2);
      let n = 0;
      for (let e = 0.28; e <= 1.5; e += 0.2) { const ring = Math.max(1, Math.round(22 * Math.cos(e))); for (let k = 0; k < ring; k++) { const a = (k / ring) * Math.PI * 2 + e * 1.7; if (Math.cos(a) > 0.55 && e < 0.5) continue; const r = 0.12 + ((n * 7) % 3) * 0.015; mesh(ball, pick(n++), surf(a, e, 0.69 + (e > 1.2 ? 0.02 : 0)), [r, r * 0.9, r]); } }
      break;
    }
    case "shortCrop": { // Mr. Okafor: close grey crop with a crisp hairline (the head texture paints the fade)
      const m = hairMat(color, 0, 0.8); m.transparent = false;
      const o = mesh(new THREE.SphereGeometry(0.625, 28, 12, 0, Math.PI * 2, 0, Math.PI / 2), m, V(0, 0.92, -0.02), [1, 0.62, 1]); o.rotation.x = -0.15;
      break;
    }
    // ---- 2026-12-06 (user: more hair variety): six new styles; `accent` colours the ties, beads and scrunchies
    case "spaceBuns": {   // two round buns high on the head, scrunchies at their base, a short side-swept fringe
      shell(0.665, 0.46, 0.86, -0.1);
      for (let i = 0; i < 8; i++) { const x = -0.42 + i * 0.1; mesh(lockGeo([V(x * 0.4, 1.32, 0.1), V(x * 0.8 + 0.08, 1.18, 0.52), V(x + 0.14, 1.0, 0.66)], 0.09, 0.05, 10), pick(i)); }
      const ball = new THREE.IcosahedronGeometry(1, 2), tie = new THREE.MeshStandardMaterial({ color: accent, roughness: 0.6 });
      for (const sx of [-1, 1]) {
        mesh(ball, mats[2], V(sx * 0.4, 1.46, -0.1), [0.3, 0.28, 0.3]);
        for (let k = 0; k < 9; k++) { const a = (k / 9) * Math.PI * 2; mesh(ball, pick(k), V(sx * 0.4 + Math.cos(a) * 0.2, 1.48 + Math.sin(a * 2) * 0.04, -0.1 + Math.sin(a) * 0.2), [0.12, 0.12, 0.12]); }
        const t = mesh(new THREE.TorusGeometry(0.2, 0.06, 8, 18), tie, V(sx * 0.38, 1.24, -0.1)); t.rotation.x = Math.PI / 2; t.rotation.z = sx * 0.3;
      }
      break;
    }
    case "sideBraid": {   // hair swept to one side into a thick braid over the right shoulder, tied with an accent band
      shell(0.67, 0.48, 0.86, -0.08);
      for (let i = 0; i < 10; i++) { const x = -0.5 + i * 0.1; mesh(lockGeo([V(x * 0.5 - 0.1, 1.34, 0.08), V(x * 0.85 + 0.12, 1.16, 0.55), V(x + 0.22, 0.96, 0.62)], 0.1, 0.06, 10), pick(i)); }
      const ball = new THREE.IcosahedronGeometry(1, 1);
      for (let k = 0; k < 11; k++) { const t = k / 10, o = (k % 2 ? 1 : -1) * 0.07; mesh(ball, pick(k), V(-0.58 + o * 0.6, 0.86 - t * 1.25, 0.05 + t * 0.42 + o * 0.3), [0.17 - t * 0.05, 0.15, 0.15 - t * 0.04]); }
      mesh(new THREE.TorusGeometry(0.1, 0.045, 8, 16), new THREE.MeshStandardMaterial({ color: accent, roughness: 0.6 }), V(-0.6, -0.42, 0.47)).rotation.x = Math.PI / 2 - 0.5;
      mesh(new THREE.ConeGeometry(0.11, 0.3, 10), mats[3], V(-0.6, -0.6, 0.52)).rotation.x = Math.PI + 0.5;
      break;
    }
    case "fauxhawk": {   // short faded sides and a ridge of swept-up spikes down the middle
      const m = hairMat(color, -0.04, 0.8); mesh(new THREE.SphereGeometry(0.63, 28, 12, 0, Math.PI * 2, 0, Math.PI / 2), m, V(0, 0.92, -0.02), [1, 0.6, 1]);
      for (let i = 0; i < 18; i++) {   // three rows of short spikes along the crown, swept up and back: a ridge, not one horn
        const row = i % 3, x = (row - 1) * 0.13, z = 0.48 - Math.floor(i / 3) * 0.17, h = 0.2 + (row === 1 ? 0.1 : 0) + (z > 0.2 ? 0.05 : 0);
        mesh(lockGeo([V(x, 1.18, z), V(x * 1.2, 1.24 + h * 0.6, z - 0.04), V(x * 1.3, 1.26 + h, z - 0.16)], 0.12, 0.01, 8, 7), pick(i));
      }
      break;
    }
    case "afroPuffs": {   // two big round puffs either side, a smooth front, accent ties at the base of each puff
      shell(0.665, 0.45, 0.86, -0.1);
      const ball = new THREE.IcosahedronGeometry(1, 2), tie = new THREE.MeshStandardMaterial({ color: accent, roughness: 0.6 });
      for (const sx of [-1, 1]) {
        const c = V(sx * 0.66, 1.3, -0.12);
        for (let i = 0; i < 30; i++) { const y = 1 - (i / 29) * 2, rr = Math.sqrt(1 - y * y), th = i * 2.39996; mesh(ball, pick(i), V(c.x + Math.cos(th) * rr * 0.3, c.y + y * 0.28, c.z + Math.sin(th) * rr * 0.3), [0.14, 0.13, 0.14]); }
        mesh(ball, mats[1], c, [0.33, 0.3, 0.33]);
        const t = mesh(new THREE.TorusGeometry(0.17, 0.06, 8, 16), tie, V(sx * 0.46, 1.18, -0.1)); t.rotation.y = Math.PI / 2; t.rotation.x = sx * 0.5;
      }
      break;
    }
    case "boxBraids": {   // long thin braids falling past the shoulders, accent beads at the tips
      shell(0.67, 0.5, 0.86, -0.08);
      const bead = new THREE.MeshStandardMaterial({ color: accent, roughness: 0.3, metalness: 0.2 });
      for (let i = 0; i < 22; i++) {
        const a = 0.9 + (i / 21) * (Math.PI * 2 - 1.8), top = surf(a, 0.55, 0.67), sa = Math.sin(a), ca = Math.cos(a);
        const tip = V(sa * 0.74, -0.75 - (i % 3) * 0.1, Math.min(ca * 0.7, -0.2 + Math.abs(sa) * 0.5));
        mesh(lockGeo([top, V(sa * 0.74, 0.55, ca * 0.74), V(sa * 0.76, 0.0, ca * 0.7), tip], 0.07, 0.05, 14, 6), pick(i));
        mesh(new THREE.SphereGeometry(0.07, 8, 6), bead, tip);
      }
      for (let i = 0; i < 9; i++) { const x = -0.36 + i * 0.09; mesh(lockGeo([V(x * 0.5, 1.33, 0.12), V(x * 0.9, 1.22, 0.52)], 0.07, 0.05, 8, 6), pick(i)); }
      break;
    }
    case "curlyTop": {   // short faded sides with a big round mop of curls on top
      const m = hairMat(color, -0.04, 0.8); mesh(new THREE.SphereGeometry(0.63, 28, 12, 0, Math.PI * 2, 0, Math.PI / 2), m, V(0, 0.9, -0.02), [1, 0.55, 1]);
      const ball = new THREE.IcosahedronGeometry(1, 2);
      for (let i = 0; i < 40; i++) { const y = 1 - (i / 39), rr = Math.sqrt(1 - y * y), th = i * 2.39996; mesh(ball, pick(i), V(Math.cos(th) * rr * 0.55, 1.22 + y * 0.28, 0.06 + Math.sin(th) * rr * 0.5), [0.15, 0.14, 0.15]); }
      for (let i = 0; i < 6; i++) mesh(ball, pick(i + 2), V(-0.35 + i * 0.14, 1.18, 0.56), [0.13, 0.12, 0.12]);   // curls falling onto the forehead
      break;
    }
    default: return null;
  }
  return grp;
};

export const buildHair = (style: HairStyle, color: string, accent = "#f0c030"): THREE.Group => {
  const modern = modernHair(style, color, accent);
  if (modern) return modern;
  // "...Streak": the base style plus one white lock at the front (the story's first white hair)
  if (style.endsWith("Streak")) {
    const g = buildHair(style.replace("Streak", "") as HairStyle, color);
    const white = new THREE.MeshStandardMaterial({ color: "#f4f2ee", roughness: 0.7 });
    const lock = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.5, 0.16), white);
    lock.position.set(0.3, 1.22, 0.5); lock.rotation.set(-0.45, 0, -0.25); lock.castShadow = true; g.add(lock);
    return g;
  }
  const grp = new THREE.Group();
  if (style === "bald") return grp;
  const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.75, flatShading: true });
  const R = 0.66;
  const spike = new THREE.ConeGeometry(0.16, 0.42, 4);
  const box = new THREE.BoxGeometry(1, 1, 1);
  switch (style) {
    case "sidePart": { // H01: smooth swept cap sitting low on the forehead, lower on one side, short pointed sideburns
      const smooth = new THREE.MeshStandardMaterial({ color, roughness: 0.75 });
      // hairline: high over the forehead (tilted back), lower at the back; tilted sideways so one side sits lower
      const dome = new THREE.SphereGeometry(0.71, 16, 8, 0, Math.PI * 2, 0, Math.PI * 0.5);
      add(grp, dome, smooth, [0, 0.8, -0.05], [-0.3, 0, -0.14], [1, 0.86, 1.03]);
      add(grp, new THREE.SphereGeometry(0.3, 10, 6), smooth, [0.22, 1.0, 0.34], [0, 0, -0.3], [1.25, 0.5, 1]); // the swept fringe bulge
      for (const sx of [-1, 1]) add(grp, spike, smooth, [sx * 0.59, 0.72, 0.1], [Math.PI, 0, 0], [0.3, 0.6, 0.8]);
      break;
    }
    case "bob": // H02: shoulder-length straight bob with a straight fringe
      add(grp, cap(R, 0.4), mat, [0, 0.9, 0]);
      add(grp, box, mat, [0, 0.42, -0.34], [0, 0, 0], [1.34, 1.05, 0.66]);
      for (const sx of [-1, 1]) add(grp, box, mat, [sx * 0.6, 0.45, 0], [0, 0, 0], [0.16, 1.0, 0.9]);
      add(grp, box, mat, [0, 0.98, 0.52], [0, 0, 0], [1.1, 0.2, 0.16]);
      break;
    case "long": // H03: long layered hair, one thick lock in front of the shoulder
      add(grp, cap(R + 0.04, 0.48), mat, [0, 0.9, 0]);
      add(grp, box, mat, [0, 0.1, -0.4], [0.08, 0, 0], [1.4, 1.9, 0.6]);
      add(grp, box, mat, [0.62, 0.0, 0.2], [0, 0, 0.08], [0.34, 1.8, 0.4]);
      add(grp, box, mat, [-0.62, 0.45, 0.05], [0, 0, 0], [0.18, 1.0, 0.8]);
      add(grp, spike, mat, [0.2, 0.98, 0.5], [1.75, 0, 0.9], [1.1, 1.1, 0.6]);
      break;
    case "ponytail": // H04
      add(grp, cap(R + 0.02, 0.46), mat, [0, 0.9, 0]);
      add(grp, box, mat, [0, 0.65, -0.3], [0, 0, 0], [1.3, 0.6, 0.7]);
      add(grp, box, mat, [0.5, -0.1, -0.2], [0, 0, 0.12], [0.36, 1.7, 0.36]);
      break;
    case "tufts": // H05
      add(grp, cap(R, 0.36), mat, [0, 0.92, 0]);
      for (let i = 0; i < 6; i++) add(grp, spike, mat, [Math.cos(i * 1.05) * 0.36, 1.2, Math.sin(i * 1.05) * 0.36], [Math.sin(i) * 0.5, 0, Math.cos(i * 2) * 0.5], [0.8, 0.7, 0.8]);
      break;
    case "bun": // H06
      add(grp, cap(R, 0.4), mat, [0, 0.9, 0]);
      add(grp, new THREE.IcosahedronGeometry(0.26, 0), mat, [0, 1.42, -0.1]);
      break;
    case "curly": // H07
      for (let i = 0; i < 9; i++) add(grp, new THREE.IcosahedronGeometry(0.3, 0), mat, [Math.cos(i * 0.7) * 0.42 * (i < 8 ? 1 : 0), 0.95 + (i % 3) * 0.13, Math.sin(i * 0.7) * 0.42 * (i < 8 ? 1 : 0) - 0.05]);
      break;
    case "spikyTop": // H08
      add(grp, cap(R, 0.3), mat, [0, 0.92, 0]);
      for (let i = 0; i < 7; i++) add(grp, spike, mat, [Math.cos(i * 0.9) * 0.3, 1.32, Math.sin(i * 0.9) * 0.3], [0, i, 0], [0.9, 1.3, 0.9]);
      break;
    case "rainHat": // a domed hat with a wide brim, lower at the back
      mat.flatShading = false;
      add(grp, cap(R + 0.04, 0.6, 20), mat, [0, 0.8, 0]);
      add(grp, new THREE.CylinderGeometry(R + 0.42, R + 0.5, 0.09, 24), mat, [0, 0.82, -0.06], [-0.12, 0, 0]);
      break;
    case "afro": // a big round faceted puff, sitting back on the head so the forehead stays clear
      add(grp, new THREE.IcosahedronGeometry(0.86, 1), mat, [0, 1.12, -0.12], [0, 0, 0], [1, 0.86, 0.95]);
      break;
    case "mohawk": // short sides, a tall crest of spikes front to back
      add(grp, cap(R + 0.01, 0.34), mat, [0, 0.96, 0]);
      add(grp, box, mat, [0, 1.36, -0.02], [0, 0, 0], [0.26, 0.34, 1.2]);
      for (let i = 0; i < 5; i++) add(grp, spike, mat, [0, 1.62, 0.48 - i * 0.24], [-0.25 + i * 0.12, 0, 0], [1.1, 1.4, 1.4]);
      break;
    case "pigtails": // a smooth cap with a centre parting and two tails at the sides
      add(grp, cap(R + 0.02, 0.44), mat, [0, 0.9, 0]);
      add(grp, box, mat, [0, 0.98, 0.5], [0, 0, 0], [1.1, 0.18, 0.14]);
      for (const sx of [-1, 1]) {
        add(grp, new THREE.IcosahedronGeometry(0.16, 0), mat, [sx * 0.66, 0.95, -0.1]);
        add(grp, box, mat, [sx * 0.8, 0.5, -0.12], [0, 0, -sx * 0.18], [0.3, 0.95, 0.3]);
      }
      break;
    case "topHat": { // a tall purple top hat with a gold band; the hair under the brim takes the colour
      add(grp, cap(R + 0.01, 0.34), mat, [0, 0.9, 0]);
      for (const sx of [-1, 1]) add(grp, box, mat, [sx * 0.6, 0.62, 0.05], [0, 0, 0], [0.14, 0.5, 0.55]);
      const felt = new THREE.MeshStandardMaterial({ color: "#5a2a78", roughness: 0.8 }), band = new THREE.MeshStandardMaterial({ color: "#d8b040", roughness: 0.5 });
      add(grp, new THREE.CylinderGeometry(1.05, 1.05, 0.08, 24), felt, [0, 1.16, 0]);
      add(grp, new THREE.CylinderGeometry(0.62, 0.66, 1.3, 24), felt, [0, 1.85, 0]);
      add(grp, new THREE.CylinderGeometry(0.665, 0.665, 0.18, 24), band, [0, 1.3, 0]);
      break;
    }
    case "buzz": // close-cropped: a thin smooth shell
      mat.flatShading = false;
      add(grp, cap(0.625, 0.42, 20), mat, [0, 0.86, -0.02], [-0.12, 0, 0]);
      break;
    case "crop": { // textured crop with faded sides: short shell, a choppy fringe of small blocks on top
      add(grp, cap(0.635, 0.4, 14), mat, [0, 0.88, -0.03], [-0.15, 0, 0]);
      for (let i = 0; i < 9; i++) add(grp, box, mat, [-0.4 + (i % 5) * 0.2, 1.22 + (i % 2) * 0.05, 0.25 - Math.floor(i / 5) * 0.3], [0.4, i * 0.7, 0.1], [0.26, 0.16, 0.34]);
      add(grp, box, mat, [0, 1.1, 0.46], [0.5, 0, 0], [0.9, 0.12, 0.22]);
      break;
    }
    case "quiff": { // short sides, a tall swept-up front
      const smooth = new THREE.MeshStandardMaterial({ color, roughness: 0.6 });
      add(grp, cap(0.64, 0.4, 16), smooth, [0, 0.88, -0.04], [-0.12, 0, 0]);
      add(grp, new THREE.SphereGeometry(0.4, 12, 8), smooth, [0.05, 1.28, 0.26], [0.5, 0, -0.15], [1.2, 0.62, 0.9]);
      add(grp, new THREE.SphereGeometry(0.3, 10, 6), smooth, [-0.12, 1.22, -0.12], [0, 0, 0], [1.4, 0.55, 1.1]);
      break;
    }
    case "curtains": { // middle part, two swept fringes framing the face, ear length
      const smooth = new THREE.MeshStandardMaterial({ color, roughness: 0.65 });
      add(grp, cap(0.68, 0.46, 18), smooth, [0, 0.86, -0.02]);
      for (const sx of [-1, 1]) {
        add(grp, new THREE.SphereGeometry(0.26, 10, 6), smooth, [sx * 0.26, 0.97, 0.47], [0.5, 0, sx * 0.3], [1.2, 0.3, 0.45]);
        add(grp, box, smooth, [sx * 0.6, 0.7, -0.02], [0, 0, 0], [0.1, 0.5, 0.9]);
      }
      add(grp, box, smooth, [0, 0.6, -0.36], [0, 0, 0], [1.3, 0.75, 0.55]);
      break;
    }
    case "braids": { // long box braids gathered back, beads at the ends
      add(grp, cap(R + 0.02, 0.44), mat, [0, 0.9, 0]);
      const bead = new THREE.MeshStandardMaterial({ color: "#d8b040", roughness: 0.4 });
      for (let i = 0; i < 11; i++) {
        const a = Math.PI * (0.15 + (i / 10) * 0.7), x = -Math.cos(a) * 0.62, z = -Math.sin(a) * 0.5 + 0.05, len = 1.5 + (i % 3) * 0.12;
        add(grp, box, mat, [x, 0.9 - len / 2, z], [0.06, 0, x * 0.08], [0.14, len, 0.14]);
        add(grp, new THREE.IcosahedronGeometry(0.08, 0), bead, [x, 0.9 - len, z]);
      }
      break;
    }
    case "wavy": { // shoulder-length waves, side-swept
      mat.flatShading = false;
      add(grp, cap(R + 0.04, 0.5, 18), mat, [0, 0.88, 0]);
      for (let i = 0; i < 7; i++) {
        const a = Math.PI * (0.05 + (i / 6) * 0.9), x = -Math.cos(a) * 0.66, z = -Math.sin(a) * 0.45;
        for (let k = 0; k < 3; k++) add(grp, new THREE.SphereGeometry(0.2, 8, 6), mat, [x + (k % 2 ? 0.06 : -0.06) * Math.sign(x || 1), 0.75 - k * 0.32, z], [0, 0, 0], [1, 1.2, 1]);
      }
      add(grp, new THREE.SphereGeometry(0.3, 10, 6), mat, [0.22, 1.02, 0.42], [0, 0, -0.4], [1.4, 0.5, 0.6]);
      break;
    }
    case "highBun": { // sleek pulled-back hair with a big top bun
      mat.flatShading = false;
      add(grp, cap(R + 0.01, 0.44, 18), mat, [0, 0.88, -0.02]);
      add(grp, new THREE.SphereGeometry(0.25, 12, 8), mat, [0, 1.36, -0.3]);
      add(grp, new THREE.TorusGeometry(0.2, 0.05, 6, 14), new THREE.MeshStandardMaterial({ color: "#e05a7a", roughness: 0.6 }), [0, 1.22, -0.26], [Math.PI / 2.6, 0, 0]);
      break;
    }
    case "beanie": // H11
      mat.flatShading = false;
      add(grp, cap(R + 0.03, 0.62, 20), mat, [0, 0.78, 0]);
      add(grp, new THREE.CylinderGeometry(R + 0.06, R + 0.06, 0.2, 20), mat, [0, 0.82, 0]);
      break;
  }
  return grp;
};
