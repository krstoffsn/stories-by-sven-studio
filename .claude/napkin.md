# Napkin Runbook

## Curation Rules
- Re-prioritize on every read.
- Keep recurring, high-value notes only.
- Max 10 items per category.
- Each item includes date + "Do instead".

## Execution & Validation (Highest Priority)
1. **[2026-12-06] Strict self-review before showing any render**
   Do instead: take 20 frames, check focus/clipping, objects passing through each other, captions near edges, voice sync, nothing static > 2 s, sound-effect overload; fix, re-render, list fixes per version.
2. **[2026-12-06] Validate preview JSON before rendering**
   Do instead: `npx tsx <scratch>/val.ts projects/<name>/chars.json` style check against `shotsFile`/`castFile`; Remotion only prints "ZodError" with no field.
3. **[2026-12-06] Review moving previews with 20 frames on two contact sheets, spot-check stills between versions**
   Do instead: `.venv/bin/python <scratch>/frames20.py out/x.mp4 <scratch>/vN` (also prints the longest static run); render single `--frame=N` stills to test a fix before a full re-render.
4. **[2026-12-06] Show before/after for visual changes**
   Do instead: keep the old stills in `out/<name>_v1/`, render 3 at a time, compare side by side (cv2 hstack in `.venv`).
5. **[2026-12-06] Close-ups of small props get a dark AO halo (default AO radius 1.8)**
   Do instead: in macro shots set `lookOverrides.post.ao = {radius: 0.4, intensity: 0.9}`; check eyes at full size too (a thick outline ring read as target eyes at 540 px).
6. **[2026-12-06] Probe broken shots instead of re-rendering the storyboard**
   `.venv/bin/python scripts/probe_shots.py projects/<name> 8,9,11` renders those shots (0-based) at 15/50/85 % onto `out/<name>_probe_N.jpg` in about 20 s.


## Shell & Command Reliability
1. **[2026-12-06] Use `.venv/bin/python` (macOS), not `.venv/Scripts/python`**
   Do instead: the skill's commands are written for Windows; swap the path. The venv has cv2 + numpy, no PIL; no ffmpeg on PATH.
2. **[2026-12-06] ffmpeg: use the venv's `imageio_ffmpeg.get_ffmpeg_exe()`; Remotion's bundled ffmpeg fails (missing dylib)**
   Do instead: `FF=$(.venv/bin/python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())")`.
3. **[2026-12-06] Stills: `npx remotion still src/index.ts Final out/x.png --props=<file> --frame=<shot index> --gl=angle`**
   Do instead: put one 1-frame shot per still in chars.json; frame N = shot N.
4. **[2026-12-06] Project `make_preview.py` / `make_story.py` write their JSON to the current folder**
   Do instead: `cd projects/<name>` before running them; a run from the studio root drops cast/chars/motion.json there and renders the stale project copy.

## Domain Behavior Guardrails
- 2026-12-08: portrait two-shots need camera depth ≈ 10–11 at fov 40 (horizontal view is 0.5625 × vertical); stage in depth. Render a storyboard, read 8-per-row cv2 sheets, render `remotion still` mid-frames for anything suspicious.
1. **[2026-12-06] Rim light floods the ground if it comes from high up**
   Do instead: rim `from` y ≈ 0.3 (grazing), key ≈ 2.4, rim 3.4 to 4.2; check paths and white objects for blow-out.
2. **[2026-12-06] Crowds stand inside props unless told not to**
   Do instead: pass `keepOut: [[x, z, r], ...]` for every bench, planter and stall near a crowd area.
3. **[2026-12-06] Crossbag straps clip through blocky arms on adults**
   Do instead: keep crossbags for kids seen front-on only, or drop them.
4. **[2026-12-06] Foreground props near the lens turn into giant flat blocks**
   Do instead: long, low shapes (hedge rows) at the frame edge, never in the middle third.
5. **[2026-12-06] Suburb lighthouse is at (282, 20), 42 tall, north of the pier, not (330, -95)**
   Do instead: read `src/engine/sets/suburb.ts` for landmark spots; the header comment lists camera targets, not positions.
6. **[2026-12-06] Night bloom 0.85 turns pier lamps and lanterns into blobs over faces**
   Do instead: bloom strength 0.5 in moving night shots; drop lanterns within ~15 studs of the camera; keep crowds out of the lens with `keepOut` at the camera spot.
7. **[2026-12-06] The caption sits at 71 % height: a small subject down there is hidden under its own word**
   Do instead: hold the subject in the upper half while its word is on screen, then move the camera.
8. **[2026-12-06] Suburb pier deck is solid and only 1.7 studs above the water**
   Do instead: breaks buckle boards up (`crack`); "under the pier" is a props set built in open water (see say-it-small make_preview.py `fx`).
9. **[2026-12-06] Street props sit at lens height beside the sidewalks: mailboxes (x - W/2 + 0.5, z 14.2, 1 × 1 × 1.8 box on a post), lamps (z ±12.4)**
   Do instead: before a north-sidewalk tracking shot, check the angle from the camera to each prop against the ~15° half-width of a portrait 50° lens; one changed shot can be rendered alone (`--frames=a-b`) and spliced with ffmpeg `overlay=enable='between(n,a,b)'`, never `eof_action=pass` alone (drops the last frame).
10. **[2026-12-06] Suburb coordinates to check a camera against**
   Bakery café: tables at x -45 / -32, z -14.8, stools ±2.2, lamp (-46, -12.4), chalkboard (-36.5, -12.8). School: parked bus at (135.5, -4.2) on the street north side, entrance canopy (117.5, 6, -44) 14 × 8, lawn trees at (79, -36), (105, -32), (131, -36) (over the lunch serving table), (157, -32).
   Do instead: a tracking shot along the north sidewalk goes west from x 113, never east into the bus.

## Voice-over
- 2026-12-08: Qwen3 sentence-by-sentence narration pops at each sentence start (spiky "uh"); a single take the user supplies (mp3) avoids it. If using VoiceStudio, after every take run `scripts/declick_gaps.py` (fades clip edges) then `scripts/strip_tts_grunts.py` (silences the "uh" before each sentence, whisper-verified). An alignment-only grunt cut deleted real words ("Mom", "Pia"); always verify by transcript.
1. **[2026-12-06] ElevenLabs voice "Jon" carries 20-28 Hz rumble: voice_check flags it as background noise**
   Do instead: `highpass=f=70:poles=2,volume=0.84` (no alimiter: its make-up gain clips). Noise went -26.5 -> -44.5 dBFS.
2. **[2026-12-06] align.py marks compound words "not heard" (grown-ups', jellybeans): whisper splits them**
   Do instead: re-transcribe the clip with faster_whisper before telling the user a word is missing.
3. **[2026-12-08] Qwen3 take came out at 140 wpm with default tempo 0.75**
   Do instead: check voice_check first; re-run with `--tempo 0.88 --gap 0.22 --line-gap 0.42`, then `tighten_pauses.py --target 0.22` -> ~180 wpm.

## User Directives
1. **[2026-12-06] Approval gates: 10 ideas → script + 5 hooks → visuals → 10 s preview → full video**
   Do instead: stop at each gate; never change approved designs or story without asking.
2. **[2026-12-06] Premium look on every scene**
   Do instead: key + soft fill + strong rim, AO, bloom on lights, per-scene mood, foreground/middle/background layers, background extras.
3. **[2026-12-06] Use the installed skills at their pipeline points**
   Do instead: follow the "Companion skills" table in the blocky-3d-story-video skill.
- 2026-12-08: new assets = Blender scripts in `blender/` → `public/models/*.glb` (WORKFLOW_BLENDER.md). Blender binary: `/Applications/Blender.app/Contents/MacOS/Blender -b (2026-12-09: not installed there; it runs from the mounted DMG `/Volumes/Blender/Blender.app/Contents/MacOS/Blender`, DMG in ~/Downloads) --factory-startup -P <script>` (not on PATH). ffmpeg is not on PATH either: use `imageio_ffmpeg.get_ffmpeg_exe()` from `.venv`. Easing names are `easeInOutSine` etc., not `inOutSine`.
- 2026-12-08: Blender sets use DAY_CINE / NIGHT_CINE (night practicals from GLB material names + `Light_<kind>_<n>` empties, see WORKFLOW_BLENDER.md). Wardrobe: add new functions, never edit existing ones (approved characters rebuild through them).
- 2026-12-09 (Mask Off): Qwen3 VoiceStudio grunts ("uh/right/night") before ~1 in 4 sentences. `narrate_voicestudio.py --retries 5` regenerates a sentence until whisper hears it word for word (keeps the closest try); then cut the leftover grunts at the earliest valley after which whisper hears exactly the script words (deep silence, never inside the word). Short sentences ("Dex sighed." → "next slide") get misheard: check the valley depth instead. A take with retries took ~70 min while Blender/Remotion shared the machine.
