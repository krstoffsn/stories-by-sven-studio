// Effects library. Every effect is stateless: what it shows at frame f is computed from f and a seed only, so frames
// can be rendered in any order and sub-frame samples (motion blur) just work. Sizes are studs, times are frames at 30 fps.
// Looks and timings follow the measurements in reconstruction report D, section 5, and were tuned by eye against
// reference frames on the effects sheet (data/fx_tests.json, scripts/fxsheet.sh).
import * as THREE from "three";
import { Registry } from "../core/registry";
import { hash01, rng } from "../core/rng";
import { softDiscTexture } from "../tex/textures";
import { mergeVertices } from "three/examples/jsm/utils/BufferGeometryUtils.js";

export type Vfx = { object: THREE.Object3D; update: (f: number, camera: THREE.PerspectiveCamera) => void };
export type VfxBuilder = (params: Record<string, any>, seed: number) => Vfx;
export const vfx = new Registry<VfxBuilder>("vfx");

const hdr = (hex: string, k: number) => new THREE.Color(hex).multiplyScalar(k);
let DISC: THREE.Texture | null = null;
const disc = () => (DISC ??= softDiscTexture(128, 0.05));

/** irregular starburst: a soft core with uneven rays (the reference fireballs and hand fire read as spiky stars) */
const starTextures: THREE.Texture[] = [];
const star = (variant: number) => {
  const v = variant % 4;
  if (starTextures[v]) return starTextures[v];
  const S = 256, c = document.createElement("canvas");
  c.width = c.height = S;
  const g = c.getContext("2d")!, r = rng(1234 + v * 17);
  const core = g.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S * 0.3);
  core.addColorStop(0, "rgba(255,255,255,1)"); core.addColorStop(0.45, "rgba(255,255,255,0.75)"); core.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = core; g.fillRect(0, 0, S, S);
  g.translate(S / 2, S / 2);
  const rays = 11 + Math.floor(r() * 5);
  for (let i = 0; i < rays; i++) {
    const a = (i / rays) * Math.PI * 2 + (r() - 0.5) * 0.5, len = S * (0.26 + r() * 0.22), w = S * (0.035 + r() * 0.04);
    const grd = g.createLinearGradient(0, 0, Math.cos(a) * len, Math.sin(a) * len);
    grd.addColorStop(0, "rgba(255,255,255,0.9)"); grd.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = grd;
    g.beginPath(); g.moveTo(Math.cos(a + 1.57) * w, Math.sin(a + 1.57) * w); g.lineTo(Math.cos(a) * len, Math.sin(a) * len); g.lineTo(Math.cos(a - 1.57) * w, Math.sin(a - 1.57) * w); g.closePath(); g.fill();
  }
  const t = new THREE.CanvasTexture(c);
  return (starTextures[v] = t);
};
const additive = (map: THREE.Texture, color: THREE.Color) => new THREE.SpriteMaterial({ map, color, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, transparent: true });

// ---------------------------------------------------------------- embers
// Rising sparks in a box that wraps around its centre: an endless field with no state. On the reference they are
// bright yellow teardrops, 4-14 px far away and soft ovals up to ~100 px close to the lens.
vfx.add("embers", (p, seed) => {
  const n = p.count ?? 450, box: [number, number, number] = p.box ?? [60, 30, 60], centre: [number, number, number] = p.centre ?? [0, 12, 0];
  const r = rng(seed), base = new Float32Array(n * 3), rnd = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) {
    base.set([r(), r(), r()], i * 3);
    rnd.set([r(), r(), r(), r()], i * 4);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(base, 3));
  geo.setAttribute("aRnd", new THREE.BufferAttribute(rnd, 4));
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false,
    uniforms: {
      uT: { value: 0 }, uBox: { value: new THREE.Vector3(...box) }, uCentre: { value: new THREE.Vector3(...centre) },
      uRise: { value: p.rise ?? 2.6 }, uWind: { value: new THREE.Vector2(...(p.wind ?? [1.2, 0.3])) },
      uSize: { value: p.size ?? 0.34 }, uPx: { value: 1920 }, uHot: { value: hdr(p.hot ?? "#fff3b4", p.gain ?? 2.2) }, uCool: { value: hdr(p.cool ?? "#f08a2c", p.gain ?? 2.2) },
    },
    vertexShader: /* glsl */ `
      attribute vec4 aRnd; uniform float uT, uRise, uSize, uPx; uniform vec3 uBox, uCentre; uniform vec2 uWind;
      varying float vK; varying float vNear;
      void main() {
        float sp = 0.6 + aRnd.x * 0.9;
        vec3 q = position;
        q.y = fract(q.y + uT * uRise * sp / uBox.y);
        q.x = fract(q.x + uT * uWind.x * sp / uBox.x + sin(uT * (0.6 + aRnd.y) + aRnd.z * 6.28) * 0.5 / uBox.x);
        q.z = fract(q.z + uT * uWind.y * sp / uBox.z + cos(uT * (0.5 + aRnd.z) + aRnd.w * 6.28) * 0.5 / uBox.z);
        vec4 mv = modelViewMatrix * vec4(uCentre + (q - 0.5) * uBox, 1.0);
        gl_Position = projectionMatrix * mv;
        float d = max(0.5, -mv.z);
        vNear = smoothstep(12.0, 3.0, d);
        gl_PointSize = min(220.0, uPx * 0.5 * uSize * (0.5 + aRnd.w) * (1.0 + vNear * 1.5) * projectionMatrix[1][1] / d);
        vK = (0.55 + 0.45 * aRnd.y) * (0.8 + 0.2 * sin(uT * 9.0 + aRnd.x * 40.0)) * smoothstep(0.0, 0.08, q.y) * smoothstep(1.0, 0.85, q.y);
      }`,
    fragmentShader: /* glsl */ `
      uniform vec3 uHot, uCool; varying float vK; varying float vNear;
      void main() {
        vec2 c = gl_PointCoord - 0.5;
        c.x *= 1.7;                              // taller than wide
        c.y += 0.12 * (1.0 - 4.0 * c.x * c.x);   // pointed top, round bottom: a teardrop
        float r = length(c) * 2.0;
        float a = smoothstep(1.0, mix(0.55, 0.25, vNear), r);
        gl_FragColor = vec4(mix(uCool, uHot, smoothstep(0.85, 0.2, r)) * a * vK, 1.0);
      }`,
  });
  const pts = new THREE.Points(geo, mat);
  pts.frustumCulled = false;
  return { object: pts, update: (f) => { mat.uniforms.uT.value = f / 30; } };
});

// ---------------------------------------------------------------- flame (braziers, torches, hand fire)
// A camera-facing teardrop of scrolling noise with a hot core, plus a small starburst and a modest halo and light.
const FLAME_FRAG = /* glsl */ `
  uniform float uT, uSeed; uniform vec3 uCore, uMid, uTip; varying vec2 vUv;
  float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
  float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
  void main() {
    vec2 u = vUv; float y = u.y;
    float x = (u.x - 0.5) * 2.0;
    float wob = (n(vec2(u.x * 3.0 + uSeed, y * 2.5 - uT * 3.7)) - 0.5) * 0.7 * y;
    float w = mix(0.85, 0.0, pow(y, 0.7)) * (0.9 + 0.2 * sin(uT * 23.5 + uSeed));
    float d = abs(x + wob) / max(w, 0.001);
    float body = smoothstep(1.0, 0.25, d) * smoothstep(0.0, 0.08, y);
    float fl = n(vec2(u.x * 5.0 + uSeed * 3.0, y * 4.0 - uT * 6.0));
    body *= 0.75 + 0.5 * fl;
    vec3 col = mix(uTip, uMid, smoothstep(0.95, 0.35, y + d * 0.3));
    col = mix(col, uCore, smoothstep(0.75, 0.1, d + y * 0.9));
    gl_FragColor = vec4(col * body, 1.0);
  }`;
const QUAD_VERT = /* glsl */ `varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
vfx.add("flame", (p, seed) => {
  const size = p.size ?? 1.2, gain = p.gain ?? 1.5;
  const g = new THREE.Group();
  g.position.set(...((p.pos ?? [0, 0, 0]) as [number, number, number]));
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, side: THREE.DoubleSide,
    uniforms: { uT: { value: 0 }, uSeed: { value: (seed % 97) * 0.37 }, uCore: { value: hdr("#fefea2", gain / Math.sqrt(Math.max(1, size / 1.6))) }, uMid: { value: hdr("#f08a3c", gain * 0.8) }, uTip: { value: hdr("#c04848", gain * 0.5) } },
    vertexShader: QUAD_VERT, fragmentShader: FLAME_FRAG,
  });
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(size, size * 1.7), mat);
  quad.position.y = size * 0.8;
  const big = Math.max(1, size / 1.6); // large flames: smaller, dimmer starburst and halo, so the flame shape survives the bloom
  const burst = new THREE.Sprite(additive(star(seed), hdr("#ffe9a0", (gain * 0.55) / big)));
  burst.scale.setScalar((size * 1.5) / Math.sqrt(big));
  burst.position.y = size * 0.45;
  const halo = new THREE.Sprite(additive(disc(), hdr("#ff9a3c", 0.16 / big)));
  halo.scale.setScalar(size * 3);
  halo.position.y = size * 0.6;
  const light = new THREE.PointLight("#ff9a3c", p.light ?? 9, p.reach ?? 14, 2);
  light.position.y = size * 0.8;
  g.add(quad, burst, halo, light);
  const base = light.intensity;
  return {
    object: g,
    update: (f, cam) => {
      mat.uniforms.uT.value = f / 30;
      quad.quaternion.copy(cam.quaternion);
      const k = 0.85 + 0.15 * Math.sin((f / 8) * Math.PI * 2 + seed) * Math.sin(f * 0.37 + seed * 1.7); // ~8-frame flicker
      light.intensity = base * k;
      burst.material.rotation = Math.floor(f / 2) * 1.3 + seed; // the rays re-arrange every other frame
      burst.scale.setScalar(((size * 1.5) / Math.sqrt(big)) * (0.85 + 0.3 * k));
    },
  };
});

// ---------------------------------------------------------------- flame jet (flamethrower from a hand)
// Measured: grows from 57 to 557 px in 15 frames, pale-yellow core, orange edge, red tip. A row of additive puffs
// along the direction, widening with distance and re-jittered every frame.
vfx.add("jet", (p, seed) => {
  const from: [number, number, number] = p.from ?? [0, 3, 0], dir = new THREE.Vector3(...((p.dir ?? [-1, 0, 0]) as [number, number, number])).normalize();
  const length = p.length ?? 10, start = p.start ?? 0, N = 26, g = new THREE.Group();
  const puffs = Array.from({ length: N }, (_, i) => { const s = new THREE.Sprite(additive(i % 3 ? disc() : star(i), new THREE.Color())); g.add(s); return s; });
  const core = new THREE.Color("#fffbd0"), mid = new THREE.Color("#f6a040"), tip = new THREE.Color("#c04848"), c = new THREE.Color();
  const light = new THREE.PointLight("#ffb347", 0, 26, 2);
  g.add(light);
  return {
    object: g,
    update: (f) => {
      const grow = Math.min(1, Math.max(0, (f - start) / 15)), reach = length * (0.1 + 0.9 * grow), k = Math.floor(f);
      light.intensity = f >= start ? 30 * grow : 0;
      light.position.set(from[0] + dir.x * reach * 0.4, from[1] + 1, from[2] + dir.z * reach * 0.4);
      puffs.forEach((s, i) => {
        const u = (i + hash01(i + k * 31, seed)) / N;
        s.visible = f >= start;
        const w = 0.9 + u * 3.6;
        s.position.set(from[0] + dir.x * reach * u, from[1] + dir.y * reach * u + (hash01(i * 3 + k * 17, seed) - 0.5) * w * 0.7, from[2] + dir.z * reach * u + (hash01(i * 5 + k * 13, seed) - 0.5) * w * 0.7);
        s.scale.setScalar(w * (0.8 + 0.5 * hash01(i + k * 7, seed)));
        if (u < 0.45) c.copy(core).lerp(mid, u / 0.45); else c.copy(mid).lerp(tip, (u - 0.45) / 0.55);
        s.material.color.copy(c).multiplyScalar(1.25 * (1 - u * 0.6));
        s.material.rotation = hash01(i + k, seed) * 6.28;
      });
    },
  };
});

// ---------------------------------------------------------------- fireballs with trails
// Each ball flies a straight line on a seeded launch schedule; its trail is the same path sampled at earlier frames.
// Measured look: saturated pale-yellow core, spiky rays, orange halo to about twice the core, grainy orange trail.
vfx.add("fireballs", (p, seed) => {
  const count = p.count ?? 6, from: [number, number, number] = p.from ?? [60, 26, -40], vel: [number, number, number] = p.velocity ?? [-1.6, -0.12, 0.25];
  const every = p.every ?? 14, spread: [number, number, number] = p.spread ?? [10, 10, 30], size = p.size ?? 3.2, life = p.life ?? 90, TRAIL = 22;
  const g = new THREE.Group();
  const balls = Array.from({ length: count }, (_, i) => {
    const core = new THREE.Sprite(additive(disc(), hdr("#ffe89a", 1.5)));
    core.scale.setScalar(size * 1.15);
    const rays = new THREE.Sprite(additive(star(i), hdr("#ffd27a", 1.1)));
    const halo = new THREE.Sprite(additive(disc(), hdr("#f7882c", 0.55)));
    halo.scale.setScalar(size * 3.4);
    const trail = Array.from({ length: TRAIL }, () => {
      const s = new THREE.Sprite(additive(disc(), new THREE.Color()));
      g.add(s);
      return s;
    });
    const light = new THREE.PointLight("#ffb347", 25, 34, 2);
    g.add(halo, rays, core, light);
    return { core, rays, halo, trail, light, i };
  });
  const hot = new THREE.Color("#ffd27a"), mid = new THREE.Color("#e0723b"), end = new THREE.Color("#3a1a12");
  const posAt = (i: number, f: number, out: THREE.Vector3) => {
    // launch k of ball i happens at frame k * every * count + i * every (+ jitter); position restarts at each launch
    const cycle = every * count, t0 = i * every + hash01(i, seed) * every * 0.6;
    const k = Math.floor((f - t0) / cycle), age = f - t0 - k * cycle;
    const j = (a: number) => (hash01(i * 31 + k * 7 + a, seed) - 0.5) * 2;
    out.set(from[0] + j(1) * spread[0] + vel[0] * age, from[1] + j(2) * spread[1] + vel[1] * age, from[2] + j(3) * spread[2] + vel[2] * age);
    return age;
  };
  const v = new THREE.Vector3(), c = new THREE.Color();
  return {
    object: g,
    update: (f) => {
      for (const b of balls) {
        const age = posAt(b.i, f, v);
        const alive = age >= 0 && age < life;
        b.core.visible = b.rays.visible = b.halo.visible = alive;
        b.light.intensity = alive ? 25 : 0;
        for (const o of [b.core, b.rays, b.halo, b.light]) o.position.copy(v);
        const fl = 0.85 + 0.3 * hash01(Math.floor(f) + b.i * 13, seed);
        b.rays.scale.setScalar(size * 2.3 * fl);
        b.rays.material.rotation = Math.floor(f / 2) * 0.9 + b.i;
        b.trail.forEach((s, n) => {
          const u = (n + 1) / TRAIL, back = (n + 1) * 1.4, a2 = posAt(b.i, f - back, v);
          s.visible = alive && a2 >= 0;
          s.position.copy(v);
          // grainy: each puff is offset and sized by a hash, and drifts up as it ages
          s.position.y += u * u * 1.5 + (hash01(n * 7 + b.i * 50, seed) - 0.5) * size * 0.5 * (0.3 + u);
          s.position.z += (hash01(n * 11 + b.i * 50, seed) - 0.5) * size * 0.4;
          s.scale.setScalar(size * (0.45 + u * 0.9) * (0.7 + 0.6 * hash01(n + b.i * 91, seed)));
          if (u < 0.35) c.copy(hot).lerp(mid, u / 0.35); else c.copy(mid).lerp(end, (u - 0.35) / 0.65);
          s.material.color.copy(c).multiplyScalar(0.5 * (1 - u));
        });
      }
    },
  };
});

// ---------------------------------------------------------------- rain
// Dense long streaks in a box in front of the camera, re-randomised every whole frame (the reference streaks have no
// frame-to-frame correspondence). Thin camera-facing quads, so they keep their width under supersampling.
vfx.add("rain", (p, seed) => {
  const n = p.count ?? 3200, box: [number, number, number] = p.box ?? [44, 30, 34], centre: [number, number, number] = p.centre ?? [0, 13, -2], len = p.length ?? 5.5, w = p.width ?? 0.03;
  const pos = new Float32Array(n * 12), alpha = new Float32Array(n * 4), idx = new Uint32Array(n * 6), geo = new THREE.BufferGeometry();
  for (let i = 0; i < n; i++) idx.set([i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 2, i * 4 + 1, i * 4 + 3], i * 6);
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geo.setAttribute("aA", new THREE.BufferAttribute(alpha, 1));
  geo.setIndex(new THREE.BufferAttribute(idx, 1));
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide,
    uniforms: { uColor: { value: new THREE.Color(p.color ?? "#f2f6fb") }, uOpacity: { value: p.opacity ?? 0.6 } },
    vertexShader: /* glsl */ `attribute float aA; varying float vA; void main() { vA = aA; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: /* glsl */ `uniform vec3 uColor; uniform float uOpacity; varying float vA; void main() { gl_FragColor = vec4(uColor, uOpacity * vA); }`,
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.frustumCulled = false;
  let last = NaN;
  const right = new THREE.Vector3();
  return {
    object: mesh,
    update: (f, cam) => {
      const k = Math.ceil(f);
      if (k === last) return;
      last = k;
      right.setFromMatrixColumn(cam.matrixWorld, 0);
      for (let i = 0; i < n; i++) {
        const h = (a: number) => hash01(i * 4 + a + k * 7919, seed);
        const x = centre[0] + (h(0) - 0.5) * box[0], y = centre[1] + (h(1) - 0.5) * box[1], z = centre[2] + (h(2) - 0.5) * box[2];
        const l = len * (0.5 + h(3)), lean = (hash01(i, seed) - 0.5) * 0.12 * l, ww = w * (0.6 + hash01(i + 5, seed) * 0.9);
        const rx = right.x * ww, rz = right.z * ww;
        pos.set([x - rx, y, z - rz, x + rx, y, z + rz, x + lean - rx, y - l, z - rz, x + lean + rx, y - l, z + rz], i * 12);
        const a = 0.35 + 0.65 * hash01(i + 9, seed);
        alpha.set([a * 0.2, a * 0.2, a, a], i * 4); // fades toward its tail (the top)
      }
      geo.attributes.position.needsUpdate = true;
      geo.attributes.aA.needsUpdate = true;
    },
  };
});

// ---------------------------------------------------------------- steam / smoke puffs
vfx.add("steam", (p, seed) => {
  const n = p.count ?? 12, at: [number, number, number] = p.pos ?? [0, 0, 0], spread = p.spread ?? 4, rise = p.rise ?? 6, size = p.size ?? 6, period = p.period ?? 120;
  const g = new THREE.Group(), r = rng(seed);
  const puffs = Array.from({ length: n }, () => {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: disc(), color: p.color ?? "#e6e2de", transparent: true, depthWrite: false, opacity: 0 }));
    g.add(s);
    return { s, x: (r() - 0.5) * spread, z: (r() - 0.5) * spread, ph: r(), k: 0.7 + r() * 0.6 };
  });
  return {
    object: g,
    update: (f) => {
      for (const q of puffs) {
        const u = (((f / period) * q.k + q.ph) % 1 + 1) % 1;
        q.s.position.set(at[0] + q.x * (1 + u), at[1] + u * rise, at[2] + q.z * (1 + u));
        q.s.scale.setScalar(size * (0.5 + u));
        q.s.material.opacity = (p.opacity ?? 0.3) * Math.sin(Math.PI * u);
      }
    },
  };
});

// ---------------------------------------------------------------- water surface
// Stylised near-opaque water. The reference shows a bright lattice of ripple lines drifting over a flat colour
// (milky turquoise by day, dark green at night), with foam patches. The lattice is the edge pattern of two moving
// cell-noise layers.
vfx.add("water", (p) => {
  const size: [number, number] = p.size ?? [40, 400];
  const mat = new THREE.ShaderMaterial({
    fog: true,
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, {
      uT: { value: 0 }, uDeep: { value: new THREE.Color(p.deep ?? "#58bcc6") }, uLight: { value: new THREE.Color(p.light ?? "#8fd6da") },
      uLine: { value: new THREE.Color(p.line ?? "#eafcff") }, uLineAmt: { value: p.lineAmount ?? 0.75 },
      uFoam: { value: new THREE.Color(p.foam ?? "#f2fbfc") }, uFoamAmt: { value: p.foamAmount ?? 0.12 },
      uGlint: { value: hdr(p.glint ?? "#ffffff", p.glintGain ?? 0) }, uScale: { value: p.scale ?? 0.42 }, uFlow: { value: p.flow ?? 0.5 },
    }]),
    vertexShader: /* glsl */ `
      #include <fog_pars_vertex>
      varying vec3 vW;
      void main() { vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; vec4 mvPosition = viewMatrix * w; gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */ `
      #include <fog_pars_fragment>
      uniform float uT, uScale, uFlow, uLineAmt, uFoamAmt; uniform vec3 uDeep, uLight, uLine, uFoam, uGlint; varying vec3 vW;
      vec2 h2(vec2 p) { return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5453); }
      float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
        return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
      // distance to the nearest cell edge: thin where two cells meet
      float cells(vec2 p, float t) {
        vec2 i = floor(p), f = fract(p); float d1 = 8.0, d2 = 8.0;
        for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
          vec2 g = vec2(float(x), float(y)), o = h2(i + g);
          o = 0.5 + 0.42 * sin(t + 6.2831 * o);
          float d = length(g + o - f);
          if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d;
        }
        return d2 - d1;
      }
      void main() {
        vec2 q = vW.xz * uScale;
        // warp the lattice so the cells read as wavy ripples, not straight-edged polygons
        q += 0.35 * vec2(n(q * 1.7 + vec2(uT * 0.4, 0.0)), n(q * 1.7 + vec2(5.2, uT * 0.5))) ;
        float t = uT * 1.6;
        float e1 = cells(q * vec2(1.0, 0.7) + vec2(0.0, uT * uFlow), t);
        float e2 = cells(q * vec2(1.7, 1.2) + vec2(3.1, -uT * uFlow * 0.7), t * 1.3 + 2.0);
        float lines = smoothstep(0.09, 0.0, e1) * 0.8 + smoothstep(0.07, 0.0, e2) * 0.45;
        float tone = n(q * 0.6 + vec2(uT * 0.1, uT * uFlow * 0.4));
        vec3 col = mix(uDeep, uLight, tone);
        col = mix(col, uLine, clamp(lines, 0.0, 1.0) * uLineAmt);
        float foam = smoothstep(1.0 - uFoamAmt, 1.0, n(q * 1.3 + vec2(-uT * 0.15, uT * uFlow)) * 0.6 + lines * 0.5);
        col = mix(col, uFoam, foam);
        float g = smoothstep(0.985, 1.0, n(q * 7.0 + vec2(uT * 1.3, -uT * 2.1))) * lines;
        gl_FragColor = vec4(col + uGlint * g, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size[0], size[1]), mat);
  m.rotation.x = -Math.PI / 2;
  m.position.set(...((p.pos ?? [0, 0, 0]) as [number, number, number]));
  return { object: m, update: (f) => { mat.uniforms.uT.value = f / 30; } };
});

// ---------------------------------------------------------------- cloud (a personal rain cloud)
// A matte lump of merged blobs that hangs over a spot, pops in, rains under itself and can pour itself out and vanish.
// size = width in studs (3.2 = pillow, 26 = barn). dark 0..1 goes from white to storm grey.
// appear: frame it pops in (default: already there). pour: frame the heavy rain starts. vanish: frame it starts to shrink away.
vfx.add("cloud", (p, seed) => {
  const at: [number, number, number] = p.pos ?? [0, 8, 0], size = p.size ?? 3.2, dark = p.dark ?? 0.25;
  const appear = p.appear ?? -1000, pour = p.pour ?? Infinity, vanish = p.vanish ?? Infinity, rainAmt = p.rain ?? 0.5;
  const g = new THREE.Group(), body = new THREE.Group(), r = rng(seed + 5);
  const top = new THREE.Color("#f4f6fa").lerp(new THREE.Color("#5b606c"), dark), under = new THREE.Color("#c9d0dc").lerp(new THREE.Color("#2c2f38"), dark);
  const glow = p.glow ?? 0; // a little self-light so the cloud still reads at night
  const mat = new THREE.MeshStandardMaterial({ color: top, roughness: 1, metalness: 0, emissive: top, emissiveIntensity: glow });
  const matUnder = new THREE.MeshStandardMaterial({ color: under, roughness: 1, emissive: under, emissiveIntensity: glow });
  const blobs = Math.round(7 + Math.min(14, size * 0.6)), depth = p.depth ?? size * 0.55, h = p.height ?? size * 0.34;
  for (let i = 0; i < blobs; i++) {
    const u = blobs === 1 ? 0.5 : i / (blobs - 1), edge = 1 - Math.abs(u - 0.5) * 1.3;
    const rad = h * (0.55 + 0.6 * edge) * (0.8 + 0.4 * r());
    const m = new THREE.Mesh(new THREE.IcosahedronGeometry(rad, 2), mat);
    m.position.set((u - 0.5) * size * 0.8 + (r() - 0.5) * size * 0.08, rad * 0.35 + (r() - 0.5) * h * 0.2, (r() - 0.5) * depth * 0.75);
    m.scale.set(1.25, 0.85, 1.1);
    m.castShadow = true;
    body.add(m);
  }
  const base = new THREE.Mesh(new THREE.SphereGeometry(0.5, 20, 12), matUnder); // flat dark belly
  base.scale.set(size * 0.92, h * 0.5, depth * 0.95);
  base.position.y = -h * 0.12;
  base.castShadow = true;
  body.add(base);
  g.add(body);
  g.position.set(...at);
  const fall = at[1] - h * 0.2, k = size / 3.2;
  const mk = (count: number, len: number, op: number, s: number) => {
    const v = vfx.get("rain")({ count, box: [size * 0.8, fall, depth * 0.8], centre: [at[0], fall / 2, at[2]], length: len, width: 0.02 + 0.002 * Math.min(6, k), opacity: op, color: p.rainColor ?? "#dfeaf6" }, s);
    return v;
  };
  const drizzle = rainAmt > 0 ? mk(Math.round(Math.min(420, 22 * rainAmt * k * k) + 6), Math.min(2.6, 0.7 + 0.22 * k), 0.6, seed + 1) : null;
  const heavy = Number.isFinite(pour) ? mk(Math.round(Math.min(1500, 160 * k * k)), Math.min(5, 1.6 + 0.5 * k), 0.55, seed + 2) : null;
  const holder = new THREE.Group();
  holder.add(g);
  if (drizzle) holder.add(drizzle.object);
  if (heavy) holder.add(heavy.object);
  return {
    object: holder,
    update: (f, cam) => {
      const a = Math.min(1, Math.max(0, (f - appear) / 5)), pop = a <= 0 ? 0 : 1 + 0.35 * Math.sin(a * Math.PI) * (1 - a) + (a - 1) * (a - 1) * -1 + 0; // overshoot then settle
      const v = Number.isFinite(vanish) ? Math.min(1, Math.max(0, (f - vanish) / 14)) : 0;
      const s = Math.max(0, (a <= 0 ? 0 : Math.min(1.12, a * 1.25) - Math.max(0, a - 0.8) * 0.6) * (1 - v));
      void pop;
      body.scale.setScalar(Math.max(0.0001, s));
      body.visible = s > 0.001;
      body.position.y = Math.sin(f * 0.07 + seed) * 0.06 * Math.sqrt(size);
      if (drizzle) { drizzle.object.visible = a >= 1 && f < pour && v <= 0; if (drizzle.object.visible) drizzle.update(f, cam); }
      if (heavy) { heavy.object.visible = f >= pour && v < 0.9; if (heavy.object.visible) heavy.update(f, cam); }
    },
  };
});

// ---------------------------------------------------------------- props (simple matte primitives)
// items: [{ shape: "box" | "cyl", pos: [x, y, z] (centre), size: [w, h, d] or [radius, height], color, rotY, rotZ, glow }]
vfx.add("props", (p) => {
  const g = new THREE.Group(), moves: { m: THREE.Mesh; from: THREE.Vector3; to: THREE.Vector3; f0: number; f1: number }[] = [];
  for (const it of (p.items ?? []) as any[]) {
    const s = it.size ?? [1, 1, 1];
    const geo = it.shape === "cyl" ? new THREE.CylinderGeometry(s[0], s[2] ?? s[0], s[1], 20) : it.shape === "ball" ? new THREE.SphereGeometry(s[0], 24, 16) : new THREE.BoxGeometry(s[0], s[1], s[2]);
    const mat = new THREE.MeshStandardMaterial({ color: it.color ?? "#8a7a6a", roughness: 0.9, emissive: it.glow ? new THREE.Color(it.color ?? "#ffffff") : new THREE.Color(0), emissiveIntensity: it.glow ?? 0 });
    const m = new THREE.Mesh(geo, mat);
    m.position.set(...((it.pos ?? [0, 0, 0]) as [number, number, number]));
    m.rotation.set(THREE.MathUtils.degToRad(it.rotX ?? 0), THREE.MathUtils.degToRad(it.rotY ?? 0), THREE.MathUtils.degToRad(it.rotZ ?? 0));
    m.castShadow = m.receiveShadow = true;
    g.add(m);
    if (it.move) moves.push({ m, from: m.position.clone(), to: new THREE.Vector3(...(it.move.to as [number, number, number])), f0: it.move.f0 ?? 0, f1: it.move.f1 ?? 10 });
  }
  // Mask Off (2026-12-09): item.move {to, f0, f1} slides an item in a straight line over local frames f0..f1 (a thrown dodgeball)
  return { object: g, update: (t: number) => { for (const v of moves) v.m.position.lerpVectors(v.from, v.to, THREE.MathUtils.clamp((t - v.f0) / Math.max(1, v.f1 - v.f0), 0, 1)); } };
});

// ---------------------------------------------------------------- a cat (2026-12-04): curled up asleep, or sitting
// params: pos [x, y, z], yaw (deg), color, stripe, pose "sleep" | "sit", scale
vfx.add("cat", (p) => {
  const g = new THREE.Group(), s = p.scale ?? 1;
  const fur = new THREE.MeshStandardMaterial({ color: p.color ?? "#d88a3a", roughness: 0.95 }), dark = new THREE.MeshStandardMaterial({ color: p.stripe ?? "#a85a20", roughness: 0.95 });
  const ink = new THREE.MeshStandardMaterial({ color: "#1a1410", roughness: 0.6 }), pink = new THREE.MeshStandardMaterial({ color: "#e89a9a", roughness: 0.8 });
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, pos: number[], sc: number[] = [1, 1, 1], rot: number[] = [0, 0, 0]) => { const o = new THREE.Mesh(geo, m); o.position.set(pos[0], pos[1], pos[2]); o.scale.set(sc[0], sc[1], sc[2]); o.rotation.set(rot[0], rot[1], rot[2]); o.castShadow = o.receiveShadow = true; g.add(o); return o; };
  const ball = new THREE.SphereGeometry(1, 20, 14);
  const sleep = (p.pose ?? "sleep") === "sleep";
  if (sleep) {
    add(ball, fur, [0, 0.55, 0], [1.25, 0.6, 0.95]);
    for (let i = 0; i < 4; i++) add(new THREE.TorusGeometry(0.62 + i * 0.001, 0.05, 6, 16, Math.PI), dark, [-0.5 + i * 0.32, 0.6, 0], [1, 1, 1.3], [0, Math.PI / 2, 0]);
    const head = new THREE.Group(); head.position.set(0.95, 0.55, 0.45); g.add(head);
    const hm = new THREE.Mesh(ball, fur); hm.scale.set(0.5, 0.42, 0.48); head.add(hm);
    for (const sz of [-1, 1]) { const e = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.3, 4), fur); e.position.set(0.05, 0.4, sz * 0.24); e.rotation.x = sz * 0.3; head.add(e); const lid = new THREE.Mesh(new THREE.TorusGeometry(0.07, 0.018, 4, 8, Math.PI), ink); lid.position.set(0.44, 0.08, sz * 0.15); lid.rotation.set(0, Math.PI / 2, Math.PI); head.add(lid); }
    const nose = new THREE.Mesh(new THREE.SphereGeometry(0.05, 6, 4), pink); nose.position.set(0.5, -0.04, 0); head.add(nose);
    const tail = new THREE.Mesh(new THREE.TorusGeometry(0.95, 0.13, 8, 24, Math.PI * 1.1), fur); tail.rotation.x = -Math.PI / 2; tail.position.set(0, 0.22, 0); tail.scale.set(1.05, 0.85, 1); g.add(tail);
  } else {
    add(ball, fur, [0, 0.75, 0], [0.55, 0.75, 0.6]);
    add(ball, fur, [0, 1.65, 0.15], [0.45, 0.4, 0.42]);
    for (const sx of [-1, 1]) { add(new THREE.ConeGeometry(0.14, 0.3, 4), fur, [sx * 0.24, 2.05, 0.15]); add(new THREE.SphereGeometry(0.07, 8, 6), ink, [sx * 0.16, 1.7, 0.53]); add(ball, fur, [sx * 0.2, 0.15, 0.38], [0.14, 0.12, 0.22]); }
    add(new THREE.TorusGeometry(0.6, 0.11, 8, 20, Math.PI), fur, [0, 0.2, -0.3], [1, 1, 1], [-Math.PI / 2, 0, 0]);
  }
  g.position.set(...((p.pos ?? [0, 0, 0]) as [number, number, number])); g.rotation.y = THREE.MathUtils.degToRad(p.yaw ?? 0); g.scale.setScalar(s);
  return { object: g, update: () => {} };
});

// ---------------------------------------------------------------- a golden retriever sitting, with a bow (2026-12-04)
// params: pos [x, y, z], yaw (deg), color, bow, scale
vfx.add("dog", (p) => {
  const g = new THREE.Group(), fur = new THREE.MeshStandardMaterial({ color: p.color ?? "#d8a04a", roughness: 0.95 }), dk = new THREE.MeshStandardMaterial({ color: "#b07a30", roughness: 0.95 });
  const ink = new THREE.MeshStandardMaterial({ color: "#16110e", roughness: 0.4 }), bow = new THREE.MeshStandardMaterial({ color: p.bow ?? "#d8283a", roughness: 0.5 });
  const ball = new THREE.SphereGeometry(1, 20, 14);
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, pos: number[], sc: number[] = [1, 1, 1], rot: number[] = [0, 0, 0]) => { const o = new THREE.Mesh(geo, m); o.position.set(pos[0], pos[1], pos[2]); o.scale.set(sc[0], sc[1], sc[2]); o.rotation.set(rot[0], rot[1], rot[2]); o.castShadow = o.receiveShadow = true; g.add(o); return o; };
  add(ball, fur, [0, 1.2, -0.3], [0.75, 1.0, 0.85], [-0.35, 0, 0]); // body, sitting up
  add(ball, fur, [0, 0.45, -0.6], [0.85, 0.45, 0.85]); // haunches
  for (const sx of [-1, 1]) { add(new THREE.CylinderGeometry(0.16, 0.14, 1.2, 10), fur, [sx * 0.32, 0.6, 0.25]); add(ball, fur, [sx * 0.32, 0.08, 0.38], [0.2, 0.1, 0.28]); add(ball, dk, [sx * 0.52, 2.15, 0.15], [0.14, 0.42, 0.26], [0, 0, sx * 0.2]); }
  add(ball, fur, [0, 2.3, 0.15], [0.55, 0.5, 0.55]); // head
  add(ball, fur, [0, 2.15, 0.62], [0.3, 0.24, 0.36]); // muzzle
  add(ball, ink, [0, 2.24, 0.96], [0.09, 0.07, 0.06]);
  for (const sx of [-1, 1]) add(ball, ink, [sx * 0.2, 2.45, 0.6], [0.07, 0.08, 0.05]);
  add(new THREE.TorusGeometry(0.42, 0.07, 6, 18), bow, [0, 1.85, 0.05], [1, 1, 1], [Math.PI / 2 + 0.2, 0, 0]); // collar
  for (const sx of [-1, 1]) add(new THREE.ConeGeometry(0.2, 0.42, 4), bow, [sx * 0.22, 1.82, 0.5], [1, 1, 0.5], [0, 0, sx * Math.PI / 2]);
  add(ball, bow, [0, 1.82, 0.5], [0.1, 0.1, 0.08]);
  const tail = add(new THREE.CylinderGeometry(0.1, 0.18, 1.1, 8), dk, [0.3, 0.3, -1.3], [1, 1, 1], [1.2, 0.4, 0]);
  g.position.set(...((p.pos ?? [0, 0, 0]) as [number, number, number])); g.rotation.y = THREE.MathUtils.degToRad(p.yaw ?? 0); g.scale.setScalar(p.scale ?? 1);
  // stopAt (Grey Summer): from this local frame the tail stops wagging and droops over 8 frames
  return { object: g, update: (f: number) => { const k = p.stopAt === undefined ? 0 : Math.min(1, Math.max(0, (f - p.stopAt) / 8)); tail.rotation.z = Math.sin(f * 0.5) * 0.5 * (1 - k); tail.rotation.x = 1.2 - 0.9 * k; } };
});

// ---------------------------------------------------------------- a kid's bike, lying on its side or standing; optional chain lock
// params: pos, yaw, color, lying (bool), lock (bool)
vfx.add("bike", (p) => {
  const g = new THREE.Group(), frame = new THREE.MeshStandardMaterial({ color: p.color ?? "#2a8ad0", roughness: 0.4, metalness: 0.3 });
  const tyre = new THREE.MeshStandardMaterial({ color: "#1a1a1c", roughness: 0.8 }), steel = new THREE.MeshStandardMaterial({ color: "#c8ccd0", roughness: 0.3, metalness: 0.8 });
  const b = new THREE.Group(); g.add(b);
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, pos: number[], rot: number[] = [0, 0, 0]) => { const o = new THREE.Mesh(geo, m); o.position.set(pos[0], pos[1], pos[2]); o.rotation.set(rot[0], rot[1], rot[2]); o.castShadow = true; b.add(o); return o; };
  for (const z of [-1.4, 1.4]) { add(new THREE.TorusGeometry(0.85, 0.12, 8, 24), tyre, [0, 0.95, z], [0, Math.PI / 2, 0]); add(new THREE.CylinderGeometry(0.08, 0.08, 0.3, 8), steel, [0, 0.95, z], [0, 0, Math.PI / 2]); }
  const bar = (a: number[], c: number[], m: THREE.Material = frame) => { const A = new THREE.Vector3(a[0], a[1], a[2]), C = new THREE.Vector3(c[0], c[1], c[2]), o = add(new THREE.CylinderGeometry(0.07, 0.07, A.distanceTo(C), 8), m, [(a[0] + c[0]) / 2, (a[1] + c[1]) / 2, (a[2] + c[2]) / 2]); o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), C.clone().sub(A).normalize()); };
  bar([0, 0.95, -1.4], [0, 1.0, 0]); bar([0, 1.0, 0], [0, 2.0, -0.3]); bar([0, 2.0, -0.3], [0, 2.0, 1.0]); bar([0, 2.0, 1.0], [0, 0.95, 1.4]); bar([0, 1.0, 0], [0, 2.0, 1.0]); bar([0, 0.95, -1.4], [0, 2.0, -0.3]);
  add(new THREE.BoxGeometry(0.35, 0.12, 0.7), tyre, [0, 2.2, -0.35]); bar([0, 2.0, 1.0], [0, 2.6, 1.1], steel); add(new THREE.CylinderGeometry(0.06, 0.06, 1.4, 8), steel, [0, 2.6, 1.1], [0, 0, Math.PI / 2]);
  if (p.lock) { const lk = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.06, 6, 24), new THREE.MeshStandardMaterial({ color: "#e8c030", roughness: 0.4, metalness: 0.4 })); lk.position.set(0, 0.95, -1.4); lk.rotation.y = 0.4; b.add(lk); }
  if (p.lying) { b.rotation.z = Math.PI / 2 - 0.08; b.position.y = 0.15; }
  g.position.set(...((p.pos ?? [0, 0, 0]) as [number, number, number])); g.rotation.y = THREE.MathUtils.degToRad(p.yaw ?? 0);
  return { object: g, update: () => {} };
});

// ---------------------------------------------------------------- an invisible wall (2026-12-04): clear until touched, then
// rings of light spread from the touch point and a faint hex shimmer shows its surface
// params: pos [x, y, z] (centre of the panel), width, height, yaw (deg, panel faces +Z at 0), hits [{ f, x, y }] (local frame,
// point on the panel relative to its centre), color
vfx.add("barrier", (p) => {
  const w = p.width ?? 24, h = p.height ?? 12, hits: { f: number; x: number; y: number }[] = p.hits ?? [];
  const uni: Record<string, { value: any }> = { uT: { value: 0 }, uHit: { value: new THREE.Vector4(0, 0, -999, 0) }, uHit2: { value: new THREE.Vector4(0, 0, -999, 0) }, uColor: { value: new THREE.Color(p.color ?? "#9fe4ff") }, uSize: { value: new THREE.Vector2(w, h) } };
  const mat = new THREE.ShaderMaterial({
    uniforms: uni, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }",
    fragmentShader: `uniform float uT; uniform vec4 uHit; uniform vec4 uHit2; uniform vec3 uColor; uniform vec2 uSize; varying vec2 vUv;
      float hex(vec2 q){ q.x *= 1.1547; q.y += mod(floor(q.x), 2.0) * 0.5; q = abs(fract(q) - 0.5); return abs(max(q.x * 1.5 + q.y, q.y * 2.0) - 1.0); }
      float ring(vec4 hit, vec2 pt){ float age = uT - hit.z; if (age < 0.0 || age > 40.0) return 0.0; float d = distance(pt, hit.xy); float r = age * 0.32;
        return (exp(-pow((d - r) * 1.6, 2.0)) * 0.9 + exp(-d * 1.2) * 0.8 * exp(-age * 0.12)) * exp(-age * 0.05) * hit.w; }
      void main(){ vec2 pt = (vUv - 0.5) * uSize; float a = ring(uHit, pt) + ring(uHit2, pt);
        float grid = smoothstep(0.08, 0.0, hex(pt * 1.4)) * 0.35 * clamp(a * 3.0, 0.0, 1.0);
        float edge = smoothstep(0.5, 0.42, abs(vUv.x - 0.5)) * smoothstep(0.5, 0.35, abs(vUv.y - 0.5));
        gl_FragColor = vec4(uColor * (a * 0.55 + grid), (a * 0.55 + grid) * edge); }`,
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
  m.position.set(...((p.pos ?? [0, h / 2, 0]) as [number, number, number])); m.rotation.y = THREE.MathUtils.degToRad(p.yaw ?? 0); m.renderOrder = 10;
  return { object: m, update: (f: number) => {
    uni.uT.value = f;
    const past = hits.filter((k) => k.f <= f + 0.01);
    const set = (u: THREE.Vector4, k?: { f: number; x: number; y: number }) => (k ? u.set(k.x, k.y, k.f, 1) : u.set(0, 0, -999, 0));
    set(uni.uHit.value, past[past.length - 1]); set(uni.uHit2.value, past[past.length - 2]);
  } };
});

// ---------------------------------------------------------------- "The Love Counter" (2026-12-04) set dressing
const sm = (color: string, rough = 0.8, metal = 0) => new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal });
const envelopeTex = (() => { let t: THREE.Texture | null = null; return () => {
  if (t) return t; const cv = document.createElement("canvas"); cv.width = 128; cv.height = 84; const q = cv.getContext("2d")!;
  q.fillStyle = "#f6f0e2"; q.fillRect(0, 0, 128, 84); q.strokeStyle = "#c8b89a"; q.lineWidth = 3; q.beginPath(); q.moveTo(2, 2); q.lineTo(64, 46); q.lineTo(126, 2); q.stroke();
  q.fillStyle = "#e05a7a"; q.beginPath(); q.arc(64, 50, 9, 0, Math.PI * 2); q.fill(); // a little heart-pink seal
  q.strokeStyle = "#3a4a8a"; q.lineWidth = 2; for (let k = 0; k < 3; k++) { q.beginPath(); q.moveTo(70, 62 + k * 6); q.lineTo(112, 62 + k * 6); q.stroke(); }
  t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; }; })();
// a public street mailbox (blue, rounded top, pull slot). params: pos, yaw
vfx.add("mailbox", (p) => {
  const g = new THREE.Group(), blue = sm("#2a5aa8", 0.45, 0.2), dark = sm("#1a1e26", 0.5);
  const body = new THREE.Mesh(new THREE.BoxGeometry(2.4, 2.6, 2.0), blue); body.position.y = 2.2; g.add(body);
  const top = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.0, 2.4, 24, 1, false, 0, Math.PI), blue); top.rotation.z = Math.PI / 2; top.position.y = 3.5; top.scale.set(1, 1, 1); g.add(top);
  const slot = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.18, 0.1), dark); slot.position.set(0, 3.3, 1.02); g.add(slot);
  const lid = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.35, 0.12), sm("#3a6ab8", 0.4, 0.3)); lid.position.set(0, 3.55, 1.05); lid.rotation.x = -0.25; g.add(lid);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.9, 0.22), dark); l.position.set(sx * 1.0, 0.45, sz * 0.8); g.add(l); }
  const plate = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.6), new THREE.MeshStandardMaterial({ map: (() => { const cv = document.createElement("canvas"); cv.width = 128; cv.height = 64; const q = cv.getContext("2d")!; q.fillStyle = "#2a5aa8"; q.fillRect(0, 0, 128, 64); q.fillStyle = "#f4f2ee"; q.font = "bold 30px Arial"; q.textAlign = "center"; q.fillText("MAIL", 64, 42); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; })(), roughness: 0.5 }));
  plate.position.set(0, 2.2, 1.01); g.add(plate);
  g.traverse((o) => { o.castShadow = true; o.receiveShadow = true; });
  g.position.set(...((p.pos ?? [0, 0, 0]) as [number, number, number])); g.rotation.y = THREE.MathUtils.degToRad(p.yaw ?? 0);
  return { object: g, update: () => {} };
});
// letters scattered on a surface (bed, floor): params pos [x, y, z], spread, count, seed; flat envelopes
vfx.add("letters", (p, seed) => {
  const g = new THREE.Group(), R = rng(seed + 5), mat = new THREE.MeshStandardMaterial({ map: envelopeTex(), roughness: 0.9, side: THREE.DoubleSide });
  const n = p.count ?? 14, sp = p.spread ?? 2.5;
  for (let k = 0; k < n; k++) { const e = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.6), mat); e.rotation.set(-Math.PI / 2, 0, R() * 6.28); e.position.set((R() - 0.5) * sp * 2, 0.01 + k * 0.004, (R() - 0.5) * sp); g.add(e); }
  if (p.box) { // the open shoebox they came from
    const box = new THREE.Group(), card = sm("#d8604a", 0.8), w = 2.2, d = 1.4, h = 0.8;
    const bottom = new THREE.Mesh(new THREE.BoxGeometry(w, 0.06, d), card); bottom.position.y = 0.03; box.add(bottom);
    for (const [x, z, sx, sz] of [[0, d / 2, w, 0.06], [0, -d / 2, w, 0.06], [w / 2, 0, 0.06, d], [-w / 2, 0, 0.06, d]] as const) { const s2 = new THREE.Mesh(new THREE.BoxGeometry(sx, h, sz), card); s2.position.set(x, h / 2, z); box.add(s2); }
    for (let k = 0; k < 10; k++) { const e = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.6), mat); e.position.set(-0.8 + k * 0.17, 0.42, 0); e.rotation.set(0, Math.PI / 2, 0.1 * (R() - 0.5)); box.add(e); }
    const lid = new THREE.Mesh(new THREE.BoxGeometry(w + 0.1, 0.1, d + 0.1), sm("#e07a5a", 0.8)); lid.position.set(w + 0.4, 0.05, 0.2); lid.rotation.y = 0.4; box.add(lid);
    box.position.set(p.box[0], 0, p.box[1]); g.add(box);
  }
  g.traverse((o) => { o.castShadow = true; o.receiveShadow = true; });
  g.position.set(...((p.pos ?? [0, 0, 0]) as [number, number, number])); g.rotation.y = THREE.MathUtils.degToRad(p.yaw ?? 0);
  return { object: g, update: () => {} };
});
// something dropped on the floor: kind "tray" (a lunch tray upside down, food splattered) or "groceries" (a paper bag on its
// side, oranges, apples and a loaf rolling out). params: pos, yaw, kind
vfx.add("spill", (p, seed) => {
  const g = new THREE.Group(), R = rng(seed + 9);
  if ((p.kind ?? "tray") === "tray") {
    const tray = new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.12, 1.4), sm("#e8a03a", 0.5)); tray.position.set(0.3, 0.3, 0.1); tray.rotation.set(0.25, 0.4, 0.1); g.add(tray);
    const foods = ["#f0d060", "#c8502a", "#7aa84a", "#f4ecd8", "#8a5a3a"];
    for (let k = 0; k < 14; k++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.12 + R() * 0.16, 10, 6), sm(foods[k % 5], 0.7)); b.scale.y = 0.45; b.position.set((R() - 0.5) * 3.6, 0.06, (R() - 0.5) * 2.4); g.add(b); }
    const milk = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.6, 0.4), sm("#f4f2ee", 0.5)); milk.position.set(-1.2, 0.2, 0.6); milk.rotation.z = Math.PI / 2; g.add(milk);
    const puddle = new THREE.Mesh(new THREE.CircleGeometry(0.7, 20), sm("#f8f8f4", 0.2)); puddle.rotation.x = -Math.PI / 2; puddle.position.set(-1.6, 0.03, 0.7); g.add(puddle);
  } else {
    const bag = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.6, 0.9), sm("#b89068", 0.95)); bag.position.set(0, 0.45, 0); bag.rotation.set(0, 0.3, Math.PI / 2 - 0.1); g.add(bag);
    for (let k = 0; k < 9; k++) { const c = ["#f08a2a", "#c8302a", "#f08a2a", "#9ac03a"][k % 4]; const f = new THREE.Mesh(new THREE.SphereGeometry(0.26, 12, 8), sm(c, 0.5)); f.position.set(0.8 + R() * 3.2, 0.26, (R() - 0.5) * 2.4); g.add(f); }
    const loaf = new THREE.Mesh(new THREE.CapsuleGeometry(0.35, 1.0, 4, 10), sm("#d8a060", 0.8)); loaf.rotation.set(0, 0.8, Math.PI / 2); loaf.position.set(1.4, 0.36, -0.9); g.add(loaf);
  }
  g.traverse((o) => { o.castShadow = true; o.receiveShadow = true; });
  g.position.set(...((p.pos ?? [0, 0, 0]) as [number, number, number])); g.rotation.y = THREE.MathUtils.degToRad(p.yaw ?? 0);
  return { object: g, update: () => {} };
});

// ---------------------------------------------------------------- "Say It Small" (2026-12-06): fear creatures
// params: kind "bean" | "spider" | "goose" | "giant", pos [x, y, z] (feet), yaw (deg), size (height in studs), color,
// walk (bool: waddle in place, pair with "follow"/"lag" to trail an actor), face (default true; the giant has none),
// scale: [{f, v}] keyframes, eased with a little overshoot (grow / shrink; 0 = gone), honk: [frames] (goose beak + wings).
const lumpy = (detail: number, amount: number, seed: number) => {   // a clay-like sphere: smooth noise pushed along the normals
  const g = new THREE.IcosahedronGeometry(1, detail), v = g.attributes.position as THREE.BufferAttribute, n = new THREE.Vector3();
  for (let i = 0; i < v.count; i++) {
    n.fromBufferAttribute(v, i).normalize();
    const k = Math.sin(n.x * 4.1 + seed) * Math.sin(n.y * 3.3 + seed * 1.7) * Math.sin(n.z * 3.7 + seed * 0.6);
    v.setXYZ(i, n.x * (1 + amount * k), n.y * (1 + amount * k), n.z * (1 + amount * k));
  }
  const m = mergeVertices(g); m.computeVertexNormals(); return m;   // merged so the clay shades smooth, not faceted
};
vfx.add("fear", (p, seed) => {
  const kind = p.kind ?? "bean", size = p.size ?? 0.8, col = new THREE.Color(p.color ?? "#8ad0a0");
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
  const giant = kind === "giant";
  const skin = giant
    ? new THREE.MeshStandardMaterial({ color: col, roughness: 0.92, emissive: col, emissiveIntensity: p.glow ?? 0.06 })
    : new THREE.MeshPhysicalMaterial({ color: col, roughness: 0.32, clearcoat: 1, clearcoatRoughness: 0.18, sheen: 0.4, sheenColor: col.clone().offsetHSL(0, 0, 0.2), emissive: col, emissiveIntensity: p.glow ?? 0.1 });
  const dark = new THREE.MeshStandardMaterial({ color: col.clone().multiplyScalar(0.62), roughness: 0.6 });
  const white = new THREE.MeshStandardMaterial({ color: "#fbfbf6", roughness: 0.25 }), ink = new THREE.MeshStandardMaterial({ color: "#101014", roughness: 0.15 });
  const shine = new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.85 }), blush = new THREE.MeshBasicMaterial({ color: "#ff8a9a", transparent: true, opacity: 0.55 });
  const ball = new THREE.SphereGeometry(1, 24, 16);
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, pos: number[], sc: number[] = [1, 1, 1], rot: number[] = [0, 0, 0], to: THREE.Object3D = body) => {
    const o = new THREE.Mesh(geo, m); o.position.set(pos[0], pos[1], pos[2]); o.scale.set(sc[0], sc[1], sc[2]); o.rotation.set(rot[0], rot[1], rot[2]);
    o.castShadow = o.receiveShadow = !(m === shine || m === blush); to.add(o); return o;
  };
  // eyes: white, a big glossy pupil and two catchlights; the lids drop on a blink
  const lids: THREE.Mesh[] = [];
  const eyes = (y: number, z: number, r: number, gap: number) => {
    for (const sx of [-1, 1]) {
      add(ball, white, [sx * gap, y, z], [r, r * 1.2, r * 0.55]);
      add(ball, ink, [sx * gap, y - r * 0.08, z + r * 0.4], [r * 0.62, r * 0.72, r * 0.3]);
      add(ball, shine, [sx * gap - r * 0.22, y + r * 0.22, z + r * 0.62], [r * 0.2, r * 0.2, r * 0.08]);
      add(ball, shine, [sx * gap + r * 0.18, y - r * 0.25, z + r * 0.6], [r * 0.09, r * 0.09, r * 0.05]);
      lids.push(add(ball, skin, [sx * gap, y + r * 0.9, z + r * 0.1], [r * 1.08, r * 0.5, r * 0.62]));
    }
  };
  const legs: THREE.Object3D[] = [], wiggle: THREE.Object3D[] = [];
  let beak: THREE.Object3D | null = null; const wings: THREE.Object3D[] = [];
  // everything is modelled 1 stud tall and scaled to `size`
  if (giant) {   // hunched and faceless: a lumpy clay body, a head lump, long hanging arms with mitten hands, thick legs
    add(lumpy(4, 0.07, seed % 7), skin, [0, 0.56, 0], [0.2, 0.27, 0.16], [0.15, 0, 0]);
    add(lumpy(3, 0.06, seed % 5 + 2), skin, [0, 0.86, 0.06], [0.12, 0.12, 0.12]);
    for (const sx of [-1, 1]) {
      const arm = new THREE.Group(); arm.position.set(sx * 0.2, 0.76, 0.04); body.add(arm); wiggle.push(arm);
      add(new THREE.CylinderGeometry(0.05, 0.035, 0.55, 12), skin, [sx * 0.03, -0.27, 0.01], [1, 1, 1], [0.1, 0, sx * 0.12], arm);
      add(lumpy(2, 0.12, sx + 3), skin, [sx * 0.065, -0.55, 0.03], [0.06, 0.075, 0.05], [0, 0, 0], arm);
    }
    for (const sx of [-1, 1]) legs.push(add(new THREE.CylinderGeometry(0.075, 0.065, 0.32, 12), dark, [sx * 0.09, 0.16, 0]));
  } else if (kind === "bean") {   // a glossy jellybean with feet, cheeks, a mouth and two bobbing antennae
    add(ball, skin, [0, 0.52, 0], [0.36, 0.42, 0.32], [0, 0, 0.1]);
    add(ball, shine, [-0.13, 0.78, 0.2], [0.07, 0.1, 0.04], [0, 0, 0.5]);
    if (p.face ?? true) {
      eyes(0.62, 0.25, 0.1, 0.12);
      for (const sx of [-1, 1]) add(ball, blush, [sx * 0.21, 0.5, 0.25], [0.06, 0.035, 0.02]);
      add(new THREE.TorusGeometry(0.05, 0.012, 6, 12, Math.PI), ink, [0, 0.47, 0.3], [1, 1, 1], [0, 0, Math.PI]);
    }
    for (const sx of [-1, 1]) {
      const ant = new THREE.Group(); ant.position.set(sx * 0.1, 0.9, 0); body.add(ant); wiggle.push(ant);
      add(new THREE.CylinderGeometry(0.012, 0.012, 0.16, 6), dark, [0, 0.08, 0], [1, 1, 1], [0, 0, -sx * 0.3], ant);
      add(ball, skin, [-sx * 0.025, 0.17, 0], [0.04, 0.04, 0.04], [0, 0, 0], ant);
    }
    for (const sx of [-1, 1]) legs.push(add(ball, dark, [sx * 0.13, 0.05, 0.04], [0.08, 0.05, 0.11]));
  } else if (kind === "spider") {   // fuzzy round body, six eyes' worth of shine in two big ones, jointed legs that scurry
    add(lumpy(3, 0.12, 4), skin, [0, 0.42, 0], [0.32, 0.26, 0.36]);
    add(ball, shine, [-0.1, 0.62, 0.12], [0.06, 0.04, 0.06]);
    eyes(0.5, 0.27, 0.075, 0.1);
    for (let i = 0; i < 8; i++) {
      const sx = i < 4 ? -1 : 1, k = i % 4, leg = new THREE.Group(); leg.position.set(sx * 0.26, 0.4, 0.2 - k * 0.14); leg.rotation.y = sx * (0.3 - k * 0.2); body.add(leg); legs.push(leg);
      add(new THREE.CylinderGeometry(0.025, 0.022, 0.3, 6), dark, [sx * 0.13, 0.08, 0], [1, 1, 1], [0, 0, sx * 1.2], leg);
      add(new THREE.CylinderGeometry(0.022, 0.012, 0.34, 6), dark, [sx * 0.3, -0.13, 0], [1, 1, 1], [0, 0, -sx * 0.35], leg);
    }
  } else if (kind === "goose") {   // white goose with an orange beak that opens on a honk and wings that flap
    add(ball, skin, [0, 0.42, 0], [0.26, 0.22, 0.36]);
    add(new THREE.ConeGeometry(0.12, 0.25, 8), skin, [0, 0.47, -0.38], [1, 0.6, 1], [-1.4, 0, 0]);   // tail
    add(new THREE.CylinderGeometry(0.055, 0.08, 0.42, 12), skin, [0, 0.72, 0.22], [1, 1, 1], [0.25, 0, 0]);
    add(ball, skin, [0, 0.95, 0.28], [0.11, 0.1, 0.12]);
    const orange = new THREE.MeshStandardMaterial({ color: "#f09a2a", roughness: 0.4 });
    add(new THREE.ConeGeometry(0.05, 0.16, 8), orange, [0, 0.95, 0.44], [1, 0.6, 1], [Math.PI / 2, 0, 0]);
    beak = add(new THREE.ConeGeometry(0.04, 0.14, 8), orange, [0, 0.91, 0.43], [1, 0.5, 1], [Math.PI / 2, 0, 0]);
    for (const sx of [-1, 1]) {
      add(ball, ink, [sx * 0.07, 0.98, 0.36], [0.026, 0.032, 0.02]); add(ball, shine, [sx * 0.07 - 0.006, 0.99, 0.378], [0.009, 0.009, 0.005]);
      const w = new THREE.Group(); w.position.set(sx * 0.22, 0.5, 0); body.add(w); wings.push(w);
      add(ball, skin, [sx * 0.04, -0.02, -0.05], [0.06, 0.15, 0.26], [0.2, 0, 0], w);
      legs.push(add(new THREE.CylinderGeometry(0.025, 0.025, 0.22, 6), orange, [sx * 0.1, 0.1, 0]));
    }
  }
  root.position.set(...((p.pos ?? [0, 0, 0]) as [number, number, number]));
  root.rotation.y = THREE.MathUtils.degToRad(p.yaw ?? 0);
  const keys: { f: number; v: number }[] = p.scale ?? [{ f: 0, v: 1 }];
  const back = (u: number) => { const c = 1.6; return 1 + (c + 1) * Math.pow(u - 1, 3) + c * Math.pow(u - 1, 2); };   // ease-out with overshoot
  const sAt = (f: number) => {
    if (f <= keys[0].f) return keys[0].v;
    for (let i = 1; i < keys.length; i++) if (f < keys[i].f) { const u = (f - keys[i - 1].f) / (keys[i].f - keys[i - 1].f); return keys[i - 1].v + (keys[i].v - keys[i - 1].v) * back(u); }
    return keys[keys.length - 1].v;
  };
  const honks: number[] = p.honk ?? [];
  const ph = hash01(seed, 7) * 6.28, walk = !!p.walk, blinkPeriod = 70 + Math.floor(hash01(seed, 3) * 50);
  return {
    object: root,
    update: (f) => {
      const s = size * Math.max(0, sAt(f));
      root.visible = s > 0.002; root.scale.setScalar(Math.max(0.0001, s));
      const t = f * (walk ? 0.55 : 0.08) + ph;
      body.position.y = walk ? Math.abs(Math.sin(t)) * 0.08 : Math.sin(t) * 0.015;
      body.rotation.z = walk ? Math.sin(t) * 0.14 : 0;
      body.scale.set(1 + Math.sin(f * 0.1 + ph) * 0.015, 1 - Math.sin(f * 0.1 + ph) * 0.02, 1);   // breathing
      legs.forEach((l, i) => { l.rotation.x = walk ? Math.sin(t + (i % 2) * Math.PI) * 0.6 : 0; });
      wiggle.forEach((w, i) => { w.rotation.z = Math.sin(f * (giant ? 0.05 : 0.18) + ph + i) * (giant ? 0.06 : 0.25); });
      const blink = ((f + Math.floor(ph * 10)) % blinkPeriod) < 3;
      lids.forEach((l) => { l.visible = blink; });
      const h = honks.find((x) => f >= x && f < x + 12), hk = h === undefined ? 0 : Math.sin(((f - h) / 12) * Math.PI);
      if (beak) beak.rotation.x = Math.PI / 2 + hk * 0.5;
      wings.forEach((w, i) => { w.rotation.z = (i ? -1 : 1) * hk * 0.9; });
    },
  };
});

// ---------------------------------------------------------------- "Say It Small" (2026-12-06): fire-hose spray, fishing net, pier crack
// spray: from [x,y,z] (nozzle), dir [x,y,z], speed (studs/frame), start, count. Droplets ride a parabola from the nozzle,
// so the stream grows out of the hose on `start`, arcs down under gravity and breaks into spray at the far end.
vfx.add("spray", (p, seed) => {
  const from = new THREE.Vector3(...((p.from ?? [0, 3, 0]) as [number, number, number])), dir = new THREE.Vector3(...((p.dir ?? [1, 0.3, 0]) as [number, number, number])).normalize();
  const speed = p.speed ?? 1.6, start = p.start ?? 0, N = p.count ?? 180, L = p.life ?? 22, G = 0.03, g = new THREE.Group();
  const drops = Array.from({ length: N }, (_, i) => {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: disc(), color: new THREE.Color(p.color ?? "#a8d0ea"), transparent: true, depthWrite: false, opacity: 0.5 }));   // dim blue-white: brighter reads as lightning under bloom
    g.add(s); return { s, ph: (i / N) * L, jx: hash01(i, seed) - 0.5, jy: hash01(i + 99, seed) - 0.5, jz: hash01(i + 199, seed) - 0.5 };
  });
  return {
    object: g,
    update: (f) => {
      const run = f - start;
      for (const d of drops) {
        const age = (run + d.ph) % L;
        d.s.visible = run >= 0 && age <= run;
        if (!d.s.visible) continue;
        const t = age, spread = 0.02 + t * 0.022;
        d.s.position.set(from.x + dir.x * speed * t + d.jx * spread * t, from.y + dir.y * speed * t - 0.5 * G * t * t + d.jy * spread * t, from.z + dir.z * speed * t + d.jz * spread * t);
        d.s.scale.setScalar(0.28 + t * 0.09);
        d.s.material.opacity = 0.5 * Math.min(1, (L - t) / 6);
      }
    },
  };
});

// net: from [x,y,z] (the thrower's hand), to [x,y,z] (top of the target), radius, height (how far it hangs down), start,
// flight (frames), snap (frame: it bursts and falls when the giant grows through it; omit to keep it on).
vfx.add("net", (p) => {
  const from = new THREE.Vector3(...((p.from ?? [0, 4, 0]) as [number, number, number])), to = new THREE.Vector3(...((p.to ?? [10, 10, 0]) as [number, number, number]));
  const r = p.radius ?? 6, h = p.height ?? r, start = p.start ?? 0, fl = p.flight ?? 14, snap = p.snap ?? 1e9;
  const c = document.createElement("canvas"); c.width = c.height = 64; const q = c.getContext("2d")!;
  q.strokeStyle = p.color ?? "#e2cf9a"; q.lineWidth = 5; q.strokeRect(0, 0, 64, 64);   // one mesh cell; repeated over the dome
  const tex = new THREE.CanvasTexture(c); tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(p.cells ?? 22, (p.cells ?? 22) / 3); tex.colorSpace = THREE.SRGBColorSpace;
  const mat = new THREE.MeshStandardMaterial({ map: tex, alphaTest: 0.4, transparent: true, side: THREE.DoubleSide, roughness: 1 });
  const dome = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 20, 0, Math.PI * 2, 0, Math.PI * 0.62), mat); dome.castShadow = true;
  const floats = Array.from({ length: 10 }, (_, i) => { const b = new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 6), new THREE.MeshStandardMaterial({ color: i % 2 ? "#e8402a" : "#f4f0e4", roughness: 0.5 })); dome.add(b); return b; });
  floats.forEach((b, i) => { const a = (i / 10) * Math.PI * 2; b.position.set(Math.cos(a) * Math.sin(Math.PI * 0.62), Math.cos(Math.PI * 0.62), Math.sin(a) * Math.sin(Math.PI * 0.62)); });
  const g = new THREE.Group(); g.add(dome);
  return {
    object: g,
    update: (f) => {
      const u = Math.min(1, Math.max(0, (f - start) / fl));
      g.visible = f >= start;
      if (u < 1) {   // flying: a spinning, opening disc on an arc
        g.position.lerpVectors(from, to, u); g.position.y += Math.sin(u * Math.PI) * (to.distanceTo(from) * 0.25);
        const open = 0.15 + 0.85 * u; dome.scale.set(r * open, r * 0.12, r * open); dome.rotation.set(0.3 * (1 - u), f * 0.5, 0);
        mat.opacity = 1;
      } else {   // draped: settles over the top with a small bounce, then bursts outward and drops on `snap`
        const k = f - start - fl, settle = Math.min(1, k / 8), b = Math.sin(Math.min(1, k / 10) * Math.PI) * 0.08;
        const s = Math.max(0, f - snap), burst = 1 + Math.min(0.6, s * 0.06);
        const sy = (r * 0.12 + (h / 1.37 - r * 0.12) * settle) * (1 + b);   // the dome's rim is 1.37 x its scale below its top
        g.position.copy(to); g.position.y -= sy + s * s * 0.06;
        dome.scale.set(r * burst, sy, r * burst); dome.rotation.set(0, 0, 0);
        mat.opacity = Math.max(0, 1 - s / 14);
      }
    },
  };
});

// crack: a jagged split across the pier deck. pos [x, y(deck top), z], length (across, along z), start (it races across in
// 8 frames, splinters jump), sag (frame: the boards next to it drop and tilt), yaw.
vfx.add("crack", (p, seed) => {
  const len = p.length ?? 9, start = p.start ?? 0, sag = p.sag ?? 1e9, g = new THREE.Group();
  const ink = new THREE.MeshBasicMaterial({ color: "#140c08" }), segs: THREE.Mesh[] = [];
  let x = 0, z = -len / 2;
  const n = 14;
  for (let i = 0; i < n; i++) {   // the split: short dark slabs zig-zagging across
    const nz = -len / 2 + ((i + 1) / n) * len, nx = (hash01(i, seed) - 0.5) * 0.9, dx = nx - x, dz = nz - z, l = Math.hypot(dx, dz);
    const m = new THREE.Mesh(new THREE.BoxGeometry(0.16 + 0.1 * hash01(i + 7, seed), 0.04, l + 0.05), ink);
    m.position.set((x + nx) / 2, 0.02, (z + nz) / 2); m.rotation.y = Math.atan2(dx, dz); g.add(m); segs.push(m); x = nx; z = nz;
  }
  const board = new THREE.MeshStandardMaterial({ color: "#a07a56", roughness: 0.9 });
  const slab = new THREE.Group(); slab.position.set(0.7, 0, 0); g.add(slab);   // the boards on the far side of the split
  for (let i = 0; i < 4; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.14, len), board); b.position.set(0.5 + i * 1.05, -0.02, 0); b.castShadow = b.receiveShadow = true; slab.add(b); }
  const chips = Array.from({ length: 12 }, (_, i) => { const m = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.06, 0.5), board); g.add(m); return { m, z: -len / 2 + (i / 11) * len, vx: hash01(i, seed) - 0.5, vy: 0.18 + 0.12 * hash01(i + 3, seed), sp: hash01(i + 5, seed) * 0.6 }; });
  g.position.set(...((p.pos ?? [0, 0.6, 0]) as [number, number, number])); g.rotation.y = THREE.MathUtils.degToRad(p.yaw ?? 0);
  return {
    object: g,
    update: (f) => {
      const u = Math.min(1, Math.max(0, (f - start) / 8));
      segs.forEach((m, i) => { m.visible = f >= start && i / n < u; });
      slab.visible = f >= start;
      const s = Math.max(0, f - sag), d = Math.min(1, s / 10);
      slab.position.y = d * 0.12; slab.rotation.z = d * 0.24;   // buckled up: the set deck is solid, a dropped section would vanish into it
      for (const c of chips) {
        const t = f - start - c.z * 0.4 - len * 0.4;   // they jump as the split passes
        c.m.visible = t > 0 && t < 20;
        c.m.position.set(c.vx * t * 0.12, Math.max(0, c.vy * t - 0.02 * t * t), c.z); c.m.rotation.set(t * c.sp, t * 0.3, 0);
      }
    },
  };
});

// ---------------------------------------------------------------- "Paper Birds" (2026-12-06): folded paper birds
// paperBird: one bird, or a flock when `count` > 1. Modelled 1 stud long (nose +z), scaled by `size` (1).
// One bird: pos, yaw, path [{f, pos}] (smooth curve through the points; the bird turns to face where it flies),
//   land (true: wings fold after the last point), say [[f0, f1], ...] (head bobs and the paper glows while it talks),
//   color ("#fbf6e8"), glow (0.06; emissive warmth; about doubled while it talks).
// Flock: count, area [x0, y0, z0, x1, y1, z1], vel [x, y, z] studs/frame; birds start spread through the area and
//   wrap round inside it along the flight direction (make the area run past the frame so the wrap is off screen).
vfx.add("paperBird", (p, seed) => {
  const size = p.size ?? 1, col = new THREE.Color(p.color ?? "#fbf6e8");
  const mat = new THREE.MeshStandardMaterial({ color: col, roughness: 0.8, flatShading: true, side: THREE.DoubleSide, emissive: new THREE.Color("#ffe2b0"), emissiveIntensity: p.glow ?? 0.06 });
  const tris = (...t: number[][][]) => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(t.flat(2), 3)); g.computeVertexNormals(); return g; };
  // origami crane: a folded diamond body, a solid three-sided neck and tail rising to points, a beak bent down,
  // and wings of two facets each (a crease along the middle) so they read as folded paper from any angle
  const bodyG = new THREE.OctahedronGeometry(1, 0);
  const spike = new THREE.ConeGeometry(0.05, 0.5, 3); spike.translate(0, 0.25, 0);
  const beakG = new THREE.ConeGeometry(0.035, 0.16, 3); beakG.translate(0, 0.08, 0);
  const wingG = tris([[0, 0, 0.2], [0.62, 0.05, -0.04], [0.3, 0.1, 0.02]], [[0, 0, -0.2], [0.3, 0.1, 0.02], [0.62, 0.05, -0.04]], [[0, 0, 0.2], [0.3, 0.1, 0.02], [0, 0, -0.2]]);
  const make = () => {
    const g = new THREE.Group(), body = new THREE.Group(); g.add(body);
    const b = new THREE.Mesh(bodyG, mat); b.scale.set(0.13, 0.11, 0.3); b.position.y = 0.06; body.add(b);
    const tail = new THREE.Mesh(spike, mat); tail.position.set(0, 0.06, -0.22); tail.rotation.x = -0.95; body.add(tail);
    const head = new THREE.Group(); head.position.set(0, 0.06, 0.22); head.rotation.x = 0.85; body.add(head);
    head.add(new THREE.Mesh(spike, mat)); const bk = new THREE.Mesh(beakG, mat); bk.position.y = 0.48; bk.rotation.x = 1.3; head.add(bk);
    const wings = [1, -1].map((sx) => { const w = new THREE.Group(); const m = new THREE.Mesh(wingG, mat); m.scale.x = sx; w.add(m); w.position.set(sx * 0.05, 0.12, 0); body.add(w); return w; });
    g.traverse((o) => { if ((o as THREE.Mesh).isMesh) o.castShadow = true; });
    return { g, body, head, wings };
  };
  const root = new THREE.Group();
  const flap = (w: THREE.Object3D[], a: number) => { w[0].rotation.z = a; w[1].rotation.z = -a; };
  if ((p.count ?? 1) > 1) {   // flock
    const [x0, y0, z0, x1, y1, z1] = (p.area ?? [-40, 10, -40, 40, 30, 40]) as number[], vel = (p.vel ?? [0.4, 0, 0]) as number[];
    const birds = Array.from({ length: p.count }, (_, i) => {
      const b = make(); b.g.scale.setScalar(size * (0.8 + 0.4 * hash01(i, seed + 5))); root.add(b.g);
      return { ...b, s: [x0 + (x1 - x0) * hash01(i, seed), y0 + (y1 - y0) * hash01(i, seed + 1), z0 + (z1 - z0) * hash01(i, seed + 2)], ph: hash01(i, seed + 3) * 6.28 };
    });
    const yaw = Math.atan2(vel[0], vel[2]), span = [x1 - x0, y1 - y0, z1 - z0], lo = [x0, y0, z0];
    const wrap = (v: number, k: number) => (span[k] > 0 ? lo[k] + ((((v - lo[k]) % span[k]) + span[k]) % span[k]) : v);
    return {
      object: root,
      update: (f) => {
        for (const b of birds) {
          b.g.position.set(wrap(b.s[0] + vel[0] * f, 0), wrap(b.s[1] + vel[1] * f, 1) + Math.sin(f * 0.12 + b.ph) * 0.4, wrap(b.s[2] + vel[2] * f, 2));
          b.g.rotation.y = yaw; flap(b.wings, Math.sin(f * 0.5 + b.ph) * 0.7);
        }
      },
    };
  }
  const b = make(); root.add(b.g); b.g.scale.setScalar(size);
  const keys: { f: number; pos: number[] }[] = p.path ?? [{ f: 0, pos: p.pos ?? [0, 0, 0] }];
  const cr = (a: number, b0: number, c: number, d: number, t: number) => 0.5 * (2 * b0 + (c - a) * t + (2 * a - 5 * b0 + 4 * c - d) * t * t + (3 * b0 - a - 3 * c + d) * t * t * t);
  const at = (f: number) => {   // Catmull-Rom through the path points, held at the ends
    if (f <= keys[0].f) return keys[0].pos;
    const n = keys.length - 1; if (f >= keys[n].f) return keys[n].pos;
    let i = 0; while (f >= keys[i + 1].f) i++;
    const t = (f - keys[i].f) / (keys[i + 1].f - keys[i].f), P = (k: number) => keys[Math.max(0, Math.min(n, k))].pos;
    return [0, 1, 2].map((c) => cr(P(i - 1)[c], P(i)[c], P(i + 1)[c], P(i + 2)[c], t));
  };
  const says: number[][] = p.say ?? [], last = keys[keys.length - 1].f, ph = hash01(seed, 9) * 6.28;
  let yaw = THREE.MathUtils.degToRad(p.yaw ?? 0);
  return {
    object: root,
    update: (f) => {
      const q = at(f), q2 = at(f + 1), dx = q2[0] - q[0], dy = q2[1] - q[1], dz = q2[2] - q[2], sp = Math.hypot(dx, dz);
      b.g.position.set(q[0], q[1], q[2]);
      if (sp > 0.01) yaw = Math.atan2(dx, dz);
      b.g.rotation.set(0, yaw, 0); b.body.rotation.x = sp > 0.01 ? -Math.atan2(dy, sp) * 0.6 : 0;
      const landed = (p.land ?? true) && f >= last && keys.length > 1, still = keys.length === 1;
      const talk = says.some(([a, c]) => f >= a && f < c);
      if (landed || (still && !p.hover)) flap(b.wings, 0.35 + Math.sin(f * 0.08 + ph) * 0.05);   // wings up in a V, like a crane at rest   // folded, breathing
      else flap(b.wings, Math.sin(f * 0.55 + ph) * 0.75);
      b.head.rotation.x = 0.85 + (talk ? Math.abs(Math.sin(f * 0.6)) * 0.35 : 0);
      mat.emissiveIntensity = (p.glow ?? 0.06) * (talk ? 1.8 + Math.sin(f * 0.6) * 0.6 : 1);   // brighter blew out white paper under bloom
    },
  };
});

// ================================================================ "Golden Mic" (2026-12-08)
// textTexture: lines of text on a canvas. font "marker" = a felt-tip hand (cards), "bold" = a painted sign.
export function textTexture(lines: string[], o: { w?: number; h?: number; font?: "marker" | "bold"; ink?: string; bg?: string; border?: string } = {}) {
  const w = o.w ?? 512, h = o.h ?? 256, cv = document.createElement("canvas"); cv.width = w; cv.height = h; const q = cv.getContext("2d")!;
  q.fillStyle = o.bg ?? "#f8f6ee"; q.fillRect(0, 0, w, h);
  if (o.border) { q.strokeStyle = o.border; q.lineWidth = w * 0.03; q.strokeRect(w * 0.03, w * 0.03, w - w * 0.06, h - w * 0.06); }
  const fam = o.font === "bold" ? "'Arial Black', 'Helvetica Neue', Arial, sans-serif" : "'Marker Felt', 'Chalkboard SE', 'Comic Sans MS', sans-serif";
  const ls = lines.filter((l) => l.length), n = Math.max(1, ls.length);
  let size = Math.min(h * 0.8 / n, w * 0.22);
  q.textAlign = "center"; q.textBaseline = "middle"; q.fillStyle = o.ink ?? "#2a2a3a";
  for (const l of ls) { q.font = `${o.font === "bold" ? 900 : 700} ${size}px ${fam}`; const m = q.measureText(l).width; if (m > w * 0.9) size *= (w * 0.9) / m; }
  q.font = `${o.font === "bold" ? 900 : 700} ${size}px ${fam}`;
  ls.forEach((l, i) => q.fillText(l, w / 2, h / 2 + (i - (n - 1) / 2) * size * 1.12));
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

// sign: a painted board with text. pos [x,y,z] (centre of the board), yaw (deg), size [w,h], lines ["WET", "PAINT"],
// bg, ink, border, font ("bold" | "marker"), glow (emissive, for a lit clock or a night sign), post (height of one post under it, 0 = none)
vfx.add("sign", (p) => {
  const g = new THREE.Group(), [w, h] = (p.size ?? [4, 2]) as number[];
  const tex = textTexture(p.lines ?? [], { w: 512, h: Math.max(64, Math.round(512 * h / w)), font: p.font ?? "bold", ink: p.ink, bg: p.bg, border: p.border });
  const board = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.15), new THREE.MeshStandardMaterial({ color: p.frame ?? "#6a5a4a", roughness: 0.8 })); g.add(board);
  const face = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.95, h * 0.92), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85, emissive: p.glow ? "#ffffff" : "#000000", emissiveMap: p.glow ? tex : null, emissiveIntensity: p.glow ?? 0 }));
  face.position.z = 0.08; g.add(face);
  if (p.back) { const b2 = face.clone(); b2.rotation.y = Math.PI; b2.position.z = -0.08; g.add(b2); }
  if (p.post) { const post = new THREE.Mesh(new THREE.BoxGeometry(0.22, p.post, 0.22), new THREE.MeshStandardMaterial({ color: p.frame ?? "#6a5a4a", roughness: 0.8 })); post.position.y = -h / 2 - p.post / 2; g.add(post); }
  g.traverse((o) => { o.castShadow = true; o.receiveShadow = true; });
  g.position.set(...((p.pos ?? [0, 0, 0]) as [number, number, number])); g.rotation.y = THREE.MathUtils.degToRad(p.yaw ?? 0);
  return { object: g, update: () => {} };
});

// goldMic: the Golden Microphone on its own, floating. pos or path [{f, pos}] (Catmull-Rom), size, glow (0 = cold grey),
// spin (deg per frame), bob (studs), sparkle (number of gold motes circling it)
vfx.add("goldMic", (p, seed) => {
  const root = new THREE.Group(), m = new THREE.Group(), gl = p.glow ?? 1, c = gl > 0 ? (p.color ?? "#f4c43a") : (p.color ?? "#9aa2ac");
  const gold = new THREE.MeshStandardMaterial({ color: c, roughness: 0.25, metalness: 0.8, emissive: c, emissiveIntensity: 0.35 * gl });
  const h = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.09, 1.1, 14), gold); h.position.y = 0.1; m.add(h);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.32, 20, 14), new THREE.MeshStandardMaterial({ color: c, roughness: 0.45, metalness: 0.6, emissive: c, emissiveIntensity: 0.6 * gl })); head.position.y = 0.82; m.add(head);
  const band = new THREE.Mesh(new THREE.TorusGeometry(0.31, 0.05, 8, 20), gold); band.rotation.x = Math.PI / 2; band.position.y = 0.7; m.add(band);
  const add = new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.18 * Math.min(gl, 2), depthWrite: false, blending: THREE.AdditiveBlending });
  if (gl > 0) { const halo = new THREE.Mesh(new THREE.SphereGeometry(0.75, 16, 12), add); halo.position.y = 0.5; m.add(halo); }
  m.traverse((o) => { o.castShadow = true; }); m.scale.setScalar(p.size ?? 1); root.add(m);
  const motes: THREE.Mesh[] = [];
  const mm = new THREE.MeshBasicMaterial({ color: "#fff2b0", transparent: true, opacity: 0.9, depthWrite: false, blending: THREE.AdditiveBlending });
  for (let i = 0; i < (gl > 0 ? p.sparkle ?? 0 : 0); i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.05 * (p.size ?? 1), 6, 4), mm); root.add(s); motes.push(s); }
  const keys: { f: number; pos: number[] }[] = p.path ?? [{ f: 0, pos: p.pos ?? [0, 0, 0] }];
  const at = (f: number) => { if (f <= keys[0].f) return keys[0].pos; const n = keys.length - 1; if (f >= keys[n].f) return keys[n].pos;
    let i = 0; while (f >= keys[i + 1].f) i++; const t = (f - keys[i].f) / (keys[i + 1].f - keys[i].f), e = t * t * (3 - 2 * t);
    return [0, 1, 2].map((k) => keys[i].pos[k] + (keys[i + 1].pos[k] - keys[i].pos[k]) * e); };
  const ph = hash01(seed, 3) * 6.28, sz = p.size ?? 1;
  return { object: root, update: (f) => {
    const q = at(f); root.position.set(q[0], q[1] + Math.sin(f * 0.09 + ph) * (p.bob ?? 0.15) * sz, q[2]);
    m.rotation.set(0.15 * Math.sin(f * 0.05 + ph), THREE.MathUtils.degToRad((p.spin ?? 1.5) * f + (p.yaw ?? 0)), 0.12 * Math.sin(f * 0.07));
    motes.forEach((s, i) => { const a = f * 0.06 + i * 2.39 + ph, r = (0.9 + 0.35 * Math.sin(i * 1.7 + f * 0.04)) * sz;
      s.position.set(Math.cos(a) * r, (0.2 + 0.9 * ((i * 0.37 + f * 0.01) % 1)) * sz, Math.sin(a) * r); (s.material as THREE.MeshBasicMaterial).opacity = 0.5 + 0.4 * Math.sin(f * 0.3 + i); });
  } };
});

// lawRing: a new law sweeping out over the town, a flat gold ring growing from pos [x,y,z] from frame `start` for `dur`
// frames to `radius` studs, fading as it goes (several: give `rings` and `gap`)
vfx.add("lawRing", (p) => {
  const root = new THREE.Group(), n = p.rings ?? 2, rs: THREE.Mesh[] = [];
  for (let i = 0; i < n; i++) {
    const r = new THREE.Mesh(new THREE.RingGeometry(0.86, 1, 96), new THREE.MeshBasicMaterial({ color: p.color ?? "#ffd25a", transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending }));
    r.rotation.x = -Math.PI / 2; root.add(r); rs.push(r);
  }
  root.position.set(...((p.pos ?? [0, 0.3, 0]) as [number, number, number]));
  const start = p.start ?? 0, dur = p.dur ?? 26, R = p.radius ?? 60, gap = p.gap ?? 7;
  return { object: root, update: (f) => rs.forEach((r, i) => {
    const t = (f - start - i * gap) / dur; r.visible = t > 0 && t < 1; if (!r.visible) return;
    const e = 1 - Math.pow(1 - t, 3); r.scale.setScalar(0.5 + R * e); (r.material as THREE.MeshBasicMaterial).opacity = (p.opacity ?? 0.85) * (1 - t) * Math.min(1, t * 8);
  }) };
});
