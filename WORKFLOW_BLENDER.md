# Blender → Three.js → Remotion workflow (since 2026-12-08)

The production workflow for every new video. **Blender** models the characters, props and places; **Three.js** (our
engine in `src/engine`) poses, animates, lights and films them; **Remotion** puts the voice, music, sound effects and
captions together and renders the Short. Approved videos and their procedural characters and sets stay as they are.
The two kinds of asset work side by side in one shot.

## Why it is built this way

| Decision | Reason |
|---|---|
| **Models as code:** each asset is a Python script run in headless Blender (`blender/…/*.py`) | Rebuilt the same way every time, can be reviewed and changed like the rest of the studio, needs no clicks in the Blender UI. Opening the `.glb` in Blender to tweak it by hand still works, but a hand edit is lost the next time its script runs. |
| **GLB (binary glTF)** in `public/models/` | The format three.js and Blender both recommend. One file per asset, Y-up, Principled BSDF → MeshStandardMaterial. |
| **Rigid parts, no skinning** (R6-style) | Blocky characters are separate blocks turning at the joints. That exports cleanly, a clone needs no skeleton utilities, and the engine's existing pose and clip code drives it frame by frame, so renders are deterministic. |
| **Faces stay in the engine** | The head's `Face` material receives the engine's live face texture: every expression, the talking mouth, blinks, eye looks, freckles and blush work as before. |
| **Rendering stays on our `CanvasHost`** (not `@remotion/three` or React Three Fiber) | It keeps motion blur, supersampling and the post chain. GLBs are loaded once before the engine starts, inside `delayRender`. |

Sources checked on 2026-12-08:
- three.js forum on Blender export: https://discourse.threejs.org/t/how-to-export-correctly-from-blender-to-three-js/67469 and https://discourse.threejs.org/t/set-pivot-point-to-center-of-object-imported-from-blender/14104
- Blender glTF exporter manual: https://docs.blender.org/manual/en/3.6/addons/import_export/scene_gltf2.html
- Remotion docs: https://www.remotion.dev/docs/delay-render, https://remotion.dev/docs/three and https://github.com/remotion-dev/glb-example
- Roblox DevForum R6 rig threads, read to see how others rig R6 characters: https://devforum.roblox.com/t/r6-ik-fk-blender-rig-v25/3586405

## Folders

```
blender/lib/blocky.py        helpers: Model (box, cyl, ball, dome, prism, lathe, text), mat(), node(), export()
blender/lib/character.py     character builder: spec dict → rigid-part GLB (tops, legs, shoes, hair, accessories)
blender/characters/<id>.py   one script per character (spec + any custom pieces)
blender/environments/<id>.py one script per place
blender/props/<id>.py        one script per prop (same pattern)
public/models/characters/<id>.glb, public/models/environments/<id>.glb, public/models/props/<id>.glb   (built output)
src/engine/assets/models.ts  GLB cache: modelPaths / loadModels / model / placeModel
```

Build an asset (about 1–2 s each):
```
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/characters/jasper.py
```

## Authoring rules

- **Units and axes:** write everything in **engine space** (studs; x right, y up, +z = the character's front and the
  default camera). `blocky.py` converts to and from Blender's Z-up, so a number in a script is the number the engine sees.
- **Scale:** an adult is 5 studs high (legs 0–2, torso 2–4, head 3.96–5.16); kids use `scale` 0.8–0.85 in the cast.
  Doors are about 7 high, a storey about 9–10.
- **Character node contract** (names and pivots must match, see `blender/lib/character.py`):
  `Torso` (0,0,0) · `Arm_L` (1,4,0) · `Arm_R` (−1,4,0) · `Leg_L` (0.5,2,0) · `Leg_R` (−0.5,2,0) · `Head` (0,3.96,0).
  "L" is the character's own left (+x). The head is the engine's head profile (radius 0.6, 1.2 high) with the material
  named `Face`. Keep hair and fringes above y 0.9 on the head, or they cover the brows.
- **Colours:** light skin tones only. No black: `character.py` raises every dark colour to the engine's minimum
  lightness (0.24). Bevel the blocks (0.04–0.12), give every material roughness 0.6–0.9, use no metal except fittings.
- **Originals only:** new characters and places, never copies of Roblox avatars, other creators' characters or an
  approved design. A Blender version of an **approved** character must match the approved colours and shapes, and it
  goes to the user for approval before it is used.
- **Detail budget:** a character is about 6k triangles, a full environment 70k (Maple Corner: 71k triangles, 2.7 MB).
  Merge parts per area (one `Model` per building) so the draw calls stay low.
- **Glass:** opaque with lighter reflection streaks in front of it. Transparent glass with shadows costs more and is
  not needed.

## Using assets in a video

- **Character:** in `cast.json` (or `final.json` → `cast`) add `"model": "models/characters/<id>.glb"`. The rest of the
  entry stays as it is: `skin`, `face` and `features` drive the face texture, `scale` sizes the character, and `hair`
  and `outfit` are still required by the schema (they are ignored for the body). Every existing clip, gesture, `talk`,
  `faces`, `look`, `path`, walk/run and hand `prop` works unchanged.
- **Environment:** `"set": "model", "setParams": {"file": "models/environments/<id>.glb", "pos": [x, z], "yaw": 0}`.
  It sits under the usual `look`, `lookOverrides`, `shadow` and camera keys.
- **Lighting (user, 2026-12-08: "cinematic but not too much"): use the look `DAY_CINE`** for day shots. It has neutral
  tone mapping (highlights roll off instead of clipping), a lower warm sun, cool sky fill, a soft warm rim, AO, a light
  warm haze, a mild grade and a 0.22 vignette. It was picked from three strengths: the golden-hour AgX one washed out,
  and the subtle one was flat. Keep per-shot `lookOverrides` small (a key-direction nudge, a little face fill), never
  a new grade.
- **Night (2026-12-08, APPROVED by the user with the depth of field): use the look `NIGHT_CINE`.** It has a cool moonlit key (the only shadow), a blue rim, a warm
  fill from the camera side so skin stays light, and `practicals: 1`. Practicals switch on lighting the GLB carries
  for night:
  - **Materials by name:** `GlassLit` (about 60 % of house windows, chosen by their own random generator), `GlassShop`,
    `Lamp` and `PorchLight` glow warm.
  - **Marker empties** `Light_<kind>_<n>` become lights: `street` and `shop` are downward spotlights (40° cone, so
    nearby trees stay dark), `porch` and `window` are small point lights.
  - **Strengths** are in `src/engine/assets/models.ts` (GLOW, BULB).
  - **In a new environment,** call `light("street", (x, y, z))` in its script wherever a lamp should shine, and use
    the material names above for anything that should glow.
- **Depth of field:** both cine looks carry `post.dof` (aperture 0.0007, maxblur 0.009). It focuses every frame on the
  camera's target, so put the target on the speaker's face. It costs almost nothing (0.17 s per frame with it on).
- **Mixing:** Blender and procedural characters and sets can share a shot (test shot 4).
- **Loading:** `CanvasHost` finds every string ending in `.glb` in the props and loads it before the first frame. A
  video with no GLBs starts exactly as before.

## Pipeline per video (what changes)

1. Story, script, voice: unchanged (`CHANNEL_GUIDE.md`).
2. **Cast:** for each new character write `blender/characters/<id>.py`, build it, add `model` to the cast entry, and
   render the cast and face sheets (`scripts/sheet-props.ts`, CastSheet/FaceSheet) as before.
3. **Places:** reuse an environment GLB if the story fits it; otherwise write `blender/environments/<id>.py` and lay
   out the places the beats need (note in the script header where each place is, as Maple Corner does).
4. `make_story.py` → `story.json` → `build-video.ts` → `mix_audio.py` → render: unchanged.
5. Review: unchanged (20 frames, stills first). Rebuilding a GLB never needs a code change, only a re-render.

## Test (2026-12-08) — Jasper and Maple Corner APPROVED by the user as the channel style

`projects/blender-test/make_test.py` → `out/blender-test/blender-test_v5.mp4` (14.8 s, 4 day shots in DAY_CINE and 2 night shots in NIGHT_CINE; v1-v4 kept): Jasper
(`blender/characters/jasper.py`) walks past the modern house, talks with gestures and face swaps in front of the
corner shop, runs along the sidewalk, then stands beside Ezra (procedural, Golden Mic) at the gabled house.
Everything is in `blender/environments/maple_corner.py` (two houses, corner shop, park with playground, lamps,
trees, crossings, houses across the road).

## Wardrobe (blender/lib/character.py, 2026-12-08)

| Part | Kinds |
|---|---|
| top | `hoodie`, `tee`, `zipJacket` (color, inner, trim), `buttonShirt` (color, collar, long) |
| legs | `jeans`, `joggers` (stripe), `shorts` (socks), `skirt` (tights, hem) |
| shoes | `sneaker`, `boot`, `flat` (bow) |
| hair | `swoop`, `bob`, `ponytail` (tie), `curly`, `buzz`, `bun` |
| accessories | `backpack`, `glasses`, `cap`, `headphones`, `scarf` |

The library samples Mira, Theo, Ada and Sam (`blender/characters/*.py`, `projects/blender-library/cast.json`,
`out/blender-test/library_cast.png` and `library_faces.png`) show each piece. **They are not approved designs:**
use them as starting points, not as cast. Add new pieces as functions and add each to its dictionary. Never edit
an existing function: approved characters such as Jasper rebuild through those functions, so keep them identical
(check the triangle count before and after).

## Added for "Grey Summer" (2026-12-08, the first video made with this workflow)

- **Drained twins:** `grey(spec)` and `grey_materials()` in `character.py` turn any built character into a cool,
  narrow-range grey version (luminance 0.25 + 0.5 L); `blender/characters/grey_summer.py` builds the cast this way
  (`<name>_grey.glb`). Give the twin's cast entry the same formula's grey skin; the engine then skips the pink cheek
  blush on unsaturated skin (`faces.ts`).
- **Actor wipe** (`wipe: {f0, f1, keep: "below" | "above", h0?, h1?}` in shots): the actor is clipped at a level plane
  moving from h0 to h1. Two actors on one spot, one `below` and one `above`, make a colour wipe: up from the shoes
  (h0 -0.3 → h1 6.2) or pouring down from the head (6.2 → -0.3). Give the second actor `contactShadow: 0`.
- **Dog `stopAt`:** the tail stops wagging and droops from that local frame.
- **Portrait framing rule (most storyboard faults):** the horizontal view is only 0.5625 × the vertical. A pair
  standing w studs apart needs camera depth ≥ (w/2 + 1) / (tan(fov/2) × 0.5625): about 9–11 studs at fov 40 for a
  two-shot. Prefer depth staging (over the shoulder, people walking toward the lens) to side-by-side staging.
- **Sitting on the ground:** `hugKnees` does not lower the body; give the actor `y = 0.5 − 2 × scale` (−1.15 for a kid).
- **Generated-voice junk:** one Qwen3 take had 16 s of loud non-speech after a sentence (the aligner showed it as a
  long gap). Check `voice_check` long gaps, then cut the stretch and re-align.

## Not migrated yet (do these when a story needs them, not before)

- Blender versions of approved characters (each one needs the user's approval) and of the procedural sets.
- Props in Blender (the engine's hand props still work on Blender characters).
- Dresses, coats, long hair and adult-specific shapes (add them to the wardrobe when a cast needs them).

## Added for "Mask Off" (2026-12-09)

- **Blender lives on the mounted DMG:** `/Volumes/Blender/Blender.app/Contents/MacOS/Blender` (not in /Applications).
- **Wardrobe:** accessories `mask` (surgical mask, 5 curved slats, dots, ear loops; `drop` slides it down: 0.18 = "one
  inch") and `sunglasses` (`crack: true` draws cracked lenses).
- **Extra GLBs in a shot:** `"setParams": {"file": <environment>, "extra": [{"file": "models/props/<id>.glb", "pos": [x, z], "y", "yaw"}]}`.
  Props are `blender/props/<id>.py` (Mask Off: debate_table, sign_unless, class_photo, picture_day).
- **`props` effect:** `shape: "ball"` and `move: {to: [x, y, z], f0, f1}` (a thrown ball).
- **Sitting on the ground (`hugKnees`):** the body leans toward where the actor faces and the head bows: face the actor
  to the camera (`yaw: ("cam", 0)`) and shoot close-ups from about y 1.1 looking up, or only hair shows.
- **Real meme audio between narration lines:** `projects/mask-off/assemble_voice.py` (cuts narration at the quietest
  point between lines, levels the clips to the voice) + `script_full.txt` (narration and clip lines) aligned together, so
  the captions show the clip lines too.

- **Hair styles added (2026-12-09):** `mod` (modern mod cut: textured mop top, piecey swept fringe, over the ears; Dex)
  and `quiff` (swept-up pompadour with a side part; unused).
