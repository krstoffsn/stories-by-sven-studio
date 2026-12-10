// Accessories and 3D clothing parts that are not flat print: glasses, caps, bags, headphones, apron, scarf, a hood
// bunched behind the neck (automatic for hoodies), and a skirt. Head origin = chin, face toward +Z, eyes at y 0.67.
import * as THREE from "three";
import type { CharacterDef } from "../../schema/cast";

type Parts = { lean: THREE.Group; head: THREE.Group; armL: THREE.Group; legR?: THREE.Group; mat: (o: THREE.MeshStandardMaterialParameters) => THREE.MeshStandardMaterial };
const box = new THREE.BoxGeometry(1, 1, 1);
const put = (parent: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, p: [number, number, number], s: [number, number, number] = [1, 1, 1], r: [number, number, number] = [0, 0, 0]) => {
  const o = new THREE.Mesh(geo, m); o.position.set(...p); o.scale.set(...s); o.rotation.set(...r); o.castShadow = true; o.receiveShadow = true; parent.add(o); return o;
};
const shade = (c: string, k: number) => { const col = new THREE.Color(c); col.offsetHSL(0, 0, k); return col; };

const apronTex = (c: string, c2: string) => {
  const cv = document.createElement("canvas"); cv.width = 256; cv.height = 320; const g = cv.getContext("2d")!;
  g.fillStyle = c; g.fillRect(0, 0, 256, 320);
  g.fillStyle = "rgba(0,0,0,0.08)"; for (let y = 0; y < 320; y += 4) g.fillRect(0, y, 256, 1);
  g.strokeStyle = c2; g.lineWidth = 6; g.strokeRect(6, 6, 244, 308);
  g.fillStyle = "rgba(0,0,0,0.1)"; g.fillRect(48, 190, 160, 70); g.strokeStyle = c2; g.lineWidth = 4; g.strokeRect(48, 190, 160, 70); g.beginPath(); g.moveTo(128, 190); g.lineTo(128, 260); g.stroke();
  g.fillStyle = c2; g.beginPath(); g.ellipse(128, 100, 34, 22, 0, 0, Math.PI * 2); g.fill(); g.fillStyle = c; g.beginPath(); g.ellipse(128, 100, 22, 12, 0, 0, Math.PI * 2); g.fill(); // a bread-roll emblem
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
};

export const buildExtras = (def: CharacterDef, P: Parts) => {
  const { lean, head, armL, legR, mat } = P;
  const list = [...(def.extras ?? [])];
  if (def.outfit.torso.kind === "hoodie" && !list.some((e) => e.kind === "hood")) list.push({ kind: "hood", color: def.outfit.torso.color });
  if (def.outfit.legs.style === "skirt") {
    const c = def.outfit.legs.color;
    // a flared skirt: 24-sided cone with soft pleat ripples, flattened front-to-back to fit the body
    const g = new THREE.CylinderGeometry(1.06, 1.36, 1.1, 48, 1, true), pos = g.getAttribute("position");
    for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), z = pos.getZ(i), y = pos.getY(i), a = Math.atan2(z, x), k = 1 + (y < 0 ? 0.04 * Math.sin(a * 12) : 0); pos.setX(i, x * k); pos.setZ(i, z * k); }
    g.computeVertexNormals();
    const skm = mat({ color: c, side: THREE.DoubleSide });
    put(lean, g, skm, [0, 1.47, 0], [1.0, 1, 0.58]);
    put(lean, box, mat({ color: shade(c, -0.12) }), [0, 1.98, 0], [2.04, 0.12, 1.04]);
  }
  for (const e of list) {
    const c = e.color ?? "#222226", c2 = e.color2 ?? "#f2f2f2";
    switch (e.kind) {
      case "glasses": case "sunglasses": {
        const frame = mat({ color: c, roughness: 0.4 }), lens = new THREE.MeshStandardMaterial({ color: e.kind === "sunglasses" ? "#141820" : "#cfe6f2", transparent: true, opacity: e.kind === "sunglasses" ? 0.92 : 0.18, roughness: 0.1, metalness: 0.2 });
        for (const sx of [-1, 1]) {
          const x = sx * 0.205, z = 0.6;
          put(head, new THREE.TorusGeometry(0.15, 0.025, 6, 20), frame, [x, 0.67, z], [1.1, 0.85, 1]);
          put(head, new THREE.CircleGeometry(0.15, 20), lens, [x, 0.67, z - 0.005], [1.1, 0.85, 1]);
          put(head, box, frame, [sx * 0.6, 0.7, 0.25], [0.03, 0.04, 0.7]);
        }
        put(head, box, frame, [0, 0.7, 0.62], [0.1, 0.03, 0.03]);
        break;
      }
      case "cap": {
        const m = mat({ color: c });
        put(head, new THREE.SphereGeometry(0.68, 20, 8, 0, Math.PI * 2, 0, Math.PI / 2), m, [0, 0.9, -0.02], [1, 0.72, 1.02]);
        put(head, new THREE.CylinderGeometry(0.42, 0.42, 0.05, 20, 1, false, -Math.PI / 2, Math.PI), mat({ color: c2 }), [0, 0.92, 0.6], [1, 1, 1.25], [0.12, 0, 0]);
        put(head, new THREE.SphereGeometry(0.06, 8, 6), m, [0, 1.39, 0]);
        break;
      }
      case "headphones": {
        const m = mat({ color: c, roughness: 0.5 }), pad = mat({ color: c2 });
        put(head, new THREE.TorusGeometry(0.72, 0.06, 8, 24, Math.PI), m, [0, 0.62, -0.05]);
        for (const sx of [-1, 1]) { put(head, new THREE.CylinderGeometry(0.22, 0.22, 0.16, 16), m, [sx * 0.7, 0.6, -0.05], [1, 1, 1], [0, 0, Math.PI / 2]); put(head, new THREE.CylinderGeometry(0.17, 0.17, 0.05, 16), pad, [sx * 0.61, 0.6, -0.05], [1, 1, 1], [0, 0, Math.PI / 2]); }
        break;
      }
      case "earrings": for (const sx of [-1, 1]) put(head, new THREE.TorusGeometry(0.07, 0.018, 6, 12), mat({ color: c, metalness: 0.6, roughness: 0.3 }), [sx * 0.61, 0.42, 0.05], [1, 1, 1], [0, Math.PI / 2, 0]); break;
      case "backpack": {
        const m = mat({ color: c }), t = mat({ color: c2 });
        put(lean, box, m, [0, 3.0, -0.78], [1.5, 1.7, 0.55]);
        put(lean, box, t, [0, 2.6, -1.08], [1.1, 0.7, 0.1]);
        put(lean, box, mat({ color: shade(c, -0.15) }), [0, 3.85, -0.78], [1.3, 0.12, 0.5]);
        for (const sx of [-1, 1]) put(lean, box, mat({ color: shade(c, -0.1) }), [sx * 0.55, 3.35, 0.52], [0.2, 1.3, 0.04]);
        break;
      }
      case "crossbag": {
        put(lean, box, mat({ color: c }), [0, 3.0, 0.53], [0.14, 2.5, 0.04], [0, 0, 0.72]);
        put(lean, box, mat({ color: c2 }), [-0.62, 2.25, 0.66], [0.7, 0.55, 0.26]);
        put(lean, box, mat({ color: shade(c2, -0.12) }), [-0.62, 2.45, 0.8], [0.72, 0.2, 0.04]);
        break;
      }
      case "lanyard": {
        const m = mat({ color: c });
        for (const sx of [-1, 1]) put(lean, box, m, [sx * 0.22, 3.6, 0.52], [0.07, 0.8, 0.03], [0, 0, sx * 0.35]);
        put(lean, box, mat({ color: c2 }), [0, 3.05, 0.53], [0.36, 0.48, 0.03]);
        put(lean, box, mat({ color: "#2a6ab0" }), [0, 3.2, 0.55], [0.3, 0.1, 0.02]);
        break;
      }
      case "watch": put(armL, box, mat({ color: c, roughness: 0.4 }), [0.5, -1.72, 0], [1.03, 0.07, 1.03]); put(armL, new THREE.CylinderGeometry(0.1, 0.1, 0.03, 16), mat({ color: c2, roughness: 0.2, metalness: 0.4 }), [0.5, -1.72, 0.53], [1, 1, 1], [Math.PI / 2, 0, 0]); break;
      case "hoodUp": { // the hood worn up: a soft shell around the head, face opening at the front
        const m = mat({ color: shade(c, -0.05), side: THREE.DoubleSide });
        const hg = new THREE.SphereGeometry(0.8, 28, 16, Math.PI * 0.5 + 0.95, Math.PI * 2 - 1.9, 0, Math.PI * 0.72);
        put(head, hg, m, [0, 0.58, -0.06], [1, 1.08, 1.05]);
        put(head, new THREE.TorusGeometry(0.66, 0.09, 8, 28, Math.PI * 1.25), mat({ color: shade(c, -0.12) }), [0, 0.62, 0.42], [0.95, 1.05, 1], [0, 0, -Math.PI * 0.125]);
        for (const sx of [-1, 1]) put(lean, new THREE.CylinderGeometry(0.025, 0.025, 0.6, 6), mat({ color: c2 }), [sx * 0.25, 3.62, 0.54]);
        break;
      }
      case "visor": {
        const m = mat({ color: c });
        put(head, new THREE.TorusGeometry(0.7, 0.07, 6, 30), m, [0, 1.0, 0], [1, 1, 1], [Math.PI / 2, 0, 0]);
        put(head, new THREE.CylinderGeometry(0.5, 0.5, 0.04, 24, 1, false, -Math.PI / 2, Math.PI), mat({ color: c2 }), [0, 1.0, 0.62], [1, 1, 1.15], [0.18, 0, 0]);
        break;
      }
      case "brimHat": {
        const m = mat({ color: c, roughness: 0.85 });
        put(head, new THREE.CylinderGeometry(0.58, 0.7, 0.5, 24), m, [0, 1.22, -0.02]);
        put(head, new THREE.CylinderGeometry(1.08, 1.08, 0.05, 32), m, [0, 0.98, -0.02], [1, 1, 1], [0.08, 0, 0]);
        put(head, new THREE.CylinderGeometry(0.71, 0.71, 0.12, 24), mat({ color: c2 }), [0, 1.05, -0.02]);
        break;
      }
      case "fannyPack": {
        put(lean, box, mat({ color: shade(c, -0.2) }), [0, 2.15, 0], [2.04, 0.1, 1.04]);
        put(lean, new THREE.CapsuleGeometry(0.22, 0.7, 4, 12), mat({ color: c }), [0.15, 2.15, 0.62], [1, 1, 0.75], [0, 0, Math.PI / 2]);
        put(lean, box, mat({ color: c2, metalness: 0.4 }), [0.15, 2.27, 0.8], [0.9, 0.03, 0.03]);
        break;
      }
      case "whistle": {
        put(lean, new THREE.TorusGeometry(0.55, 0.02, 6, 24, Math.PI), mat({ color: c2 }), [0, 3.98, 0.15], [1, 1.5, 1], [Math.PI * 0.62, 0, Math.PI]);
        put(lean, box, mat({ color: c, metalness: 0.7, roughness: 0.25 }), [0, 3.15, 0.56], [0.12, 0.26, 0.1]);
        put(lean, new THREE.CylinderGeometry(0.08, 0.08, 0.12, 12), mat({ color: c, metalness: 0.7, roughness: 0.25 }), [0, 3.05, 0.6], [1, 1, 1], [0, 0, Math.PI / 2]);
        break;
      }
      case "satchel": { // a big mail satchel on the right hip, strap across the chest
        // strap from the right shoulder down to the left hip; the bag hangs in front of the left thigh, clear of the arm
        put(lean, box, mat({ color: shade(c, -0.1) }), [0.05, 3.05, 0.53], [0.16, 2.7, 0.04], [0, 0, 0.72]);
        put(lean, box, mat({ color: c }), [0.62, 1.75, 0.78], [1.2, 1.0, 0.45]);
        put(lean, box, mat({ color: shade(c, -0.08) }), [0.62, 2.0, 1.02], [1.22, 0.55, 0.05]);
        put(lean, box, mat({ color: c2 }), [0.62, 1.85, 1.05], [0.25, 0.12, 0.04]);
        for (let i = 0; i < 3; i++) put(lean, box, mat({ color: ["#f4f2ea", "#e8dcc0", "#cfe0f0"][i] }), [0.3 + i * 0.3, 2.32, 0.78], [0.25, 0.3, 0.35]); // envelopes poking out
        break;
      }
      case "coatTails": { // a long open cardigan/coat hanging below the hips, open at the front
        const m = mat({ color: c });
        for (const sx of [-1, 1]) put(lean, box, m, [sx * 0.6, 1.45, 0.02], [0.86, 1.2, 1.08]);
        put(lean, box, m, [0, 1.45, -0.32], [2.08, 1.2, 0.44]);
        for (const sx of [-1, 1]) put(lean, box, mat({ color: shade(c, -0.1) }), [sx * 0.2, 2.6, 0.54], [0.12, 2.6, 0.03]);
        break;
      }
      case "brace": if (legR) { put(legR, box, mat({ color: c, roughness: 0.8 }), [0, -1.55, 0], [1.1, 0.55, 1.1]); for (const y of [-1.4, -1.7]) put(legR, box, mat({ color: c2 }), [0, y, 0], [1.12, 0.08, 1.12]); } break;
      // ---- 2026-12-06 (user: more accessories): headband, hair clips, bow, neck bandana, bobble beanie
      case "headband": put(head, new THREE.TorusGeometry(0.71, 0.07, 8, 28, Math.PI), mat({ color: c, roughness: 0.5 }), [0, 0.62, 0.1], [1, 1, 1], [-0.38, 0, 0]); break;
      case "hairClip": for (const k of [0, 1]) put(head, box, mat({ color: k ? c2 : c, roughness: 0.35 }), [0.46 - k * 0.02, 1.12 - k * 0.14, 0.42 + k * 0.04], [0.3, 0.08, 0.06], [0, -0.5, 0.45]); break;
      case "bow": {
        const m = mat({ color: c, roughness: 0.45 });
        for (const sx of [-1, 1]) put(head, new THREE.ConeGeometry(0.17, 0.32, 4), m, [0.38 + sx * 0.16, 1.34, -0.02], [1, 1, 0.5], [0, 0, sx * Math.PI / 2]);
        put(head, new THREE.SphereGeometry(0.08, 10, 8), m, [0.38, 1.34, -0.02]);
        break;
      }
      case "bandana": {
        const m = mat({ color: c, roughness: 0.8 });
        put(lean, box, m, [0, 3.95, 0], [2.08, 0.2, 1.08]);
        put(lean, new THREE.ConeGeometry(0.6, 0.75, 3), m, [0, 3.55, 0.52], [1, 1, 0.12], [Math.PI, 0, 0]);
        break;
      }
      case "bobbleBeanie": {
        const m = mat({ color: c, roughness: 0.95 });
        put(head, new THREE.SphereGeometry(0.69, 24, 10, 0, Math.PI * 2, 0, Math.PI / 2), m, [0, 0.86, 0], [1, 0.82, 1]);
        put(head, new THREE.CylinderGeometry(0.71, 0.71, 0.26, 24, 1, true), mat({ color: shade(c, -0.08).getStyle(), roughness: 0.95, side: THREE.DoubleSide }), [0, 0.92, 0]);
        put(head, new THREE.IcosahedronGeometry(0.2, 1), mat({ color: c2, roughness: 1 }), [0, 1.48, -0.02]);
        break;
      }
      case "apron": {
        const am = mat({ map: apronTex(c, c2) });
        put(lean, new THREE.PlaneGeometry(1.7, 2.1), am, [0, 2.5, 0.52]);
        put(lean, box, mat({ color: c2 }), [0, 3.15, 0], [2.06, 0.08, 1.06]);
        for (const sx of [-1, 1]) put(lean, box, mat({ color: c2 }), [sx * 0.7, 3.8, 0.51], [0.08, 0.6, 0.02]);
        break;
      }
      case "scarf": {
        const m = mat({ color: c });
        put(lean, new THREE.TorusGeometry(0.62, 0.17, 8, 20), m, [0, 4.02, 0], [1.1, 1, 0.8], [Math.PI / 2, 0, 0]);
        put(lean, box, m, [0.35, 3.45, 0.56], [0.36, 0.9, 0.1], [0.05, 0, 0.1]);
        put(lean, box, mat({ color: c2 }), [0.37, 3.05, 0.61], [0.36, 0.08, 0.1], [0.05, 0, 0.1]);
        break;
      }
      case "hood": {
        const m = mat({ color: shade(c, -0.04) });
        put(lean, new THREE.CapsuleGeometry(0.26, 1.0, 4, 10), m, [0, 4.05, -0.38], [1, 1, 1], [0, 0, Math.PI / 2]);
        put(lean, box, m, [0, 3.75, -0.52], [1.2, 0.55, 0.12]);
        break;
      }
    }
  }
};
