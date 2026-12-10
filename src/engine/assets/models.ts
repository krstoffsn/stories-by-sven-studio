// GLB models made in Blender (blender/*.py -> public/models/*.glb). The engine draws frames synchronously, so every
// model a video uses is loaded once before the engine starts (CanvasHost does it under delayRender) and then read
// from this cache. Any string in the render props that ends in ".glb" is a model path relative to public/.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

const cache = new Map<string, THREE.Group>();

export const modelPaths = (v: unknown, out = new Set<string>()): Set<string> => {
  if (typeof v === "string") { if (v.endsWith(".glb")) out.add(v); }
  else if (Array.isArray(v)) v.forEach((x) => modelPaths(x, out));
  else if (v && typeof v === "object") Object.values(v).forEach((x) => modelPaths(x, out));
  return out;
};

export const loadModels = async (paths: Iterable<string>, url: (p: string) => string) => {
  const loader = new GLTFLoader();
  await Promise.all([...paths].filter((p) => !cache.has(p)).map(async (p) => cache.set(p, (await loader.loadAsync(url(p))).scene)));
};

export const model = (p: string) => {
  const m = cache.get(p);
  if (!m) throw new Error(`model not loaded: ${p} (is it under public/ and named in the props?)`);
  return m;
};

/** a copy for one placement (geometry and materials shared), with shadows on */
export const placeModel = (p: string) => {
  const o = model(p).clone();
  o.traverse((c) => { if ((c as THREE.Mesh).isMesh) { c.castShadow = true; c.receiveShadow = true; } });
  return o;
};

// Night practicals (2026-12-08). Materials by name (blender/environments/*.py): emissive colour and strength at full
// practicals; marker empties "Light_<kind>_<n>": warm point lights (candela, inverse-square, no shadows: only the moon
// key casts shadows, and every shadowed point light would cost six depth passes).
const GLOW: Record<string, [string, number]> = { GlassLit: ["#ffc477", 1.0], GlassShop: ["#ffd9a0", 0.35], Lamp: ["#ffe2a8", 3], PorchLight: ["#ffd08a", 3] };
const BULB: Record<string, [string, number, number]> = { street: ["#ffd29a", 190, 26], shop: ["#ffd8a8", 70, 14], porch: ["#ffcc88", 40, 12], window: ["#ffcf96", 9, 8] };
const DOWN = new Set(["street", "shop"]);
export const lightPracticals = (scene: THREE.Object3D, k: number) => {
  if (!k) return;
  const lit = new Map<THREE.Material, THREE.Material>();
  scene.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (mesh.isMesh) {
      const swap = (m: THREE.Material) => {
        const g = GLOW[m.name];
        if (!g) return m;
        if (!lit.has(m)) { // own copy: the cached model is shared with day shots
          const c = (m as THREE.MeshStandardMaterial).clone();
          c.emissive.set(g[0]); c.emissiveIntensity = g[1] * k;
          lit.set(m, c);
        }
        return lit.get(m)!;
      };
      mesh.material = Array.isArray(mesh.material) ? mesh.material.map(swap) : swap(mesh.material);
    }
    const b = /^Light_([a-z]+)_\d+$/.exec(o.name);
    if (b && BULB[b[1]]) {
      const [color, cd, dist] = BULB[b[1]];
      if (DOWN.has(b[1])) { // lamps on poles and walls shine down, so nearby tree canopies stay dark (no green bloom)
        const spot = new THREE.SpotLight(color, cd * k, dist, THREE.MathUtils.degToRad(40), 0.5, 2);
        spot.target.position.set(0, -1, 0);
        o.add(spot, spot.target);
      } else o.add(new THREE.PointLight(color, cd * k, dist, 2));
    }
  });
};
