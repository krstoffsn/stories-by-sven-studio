# Lessons

Read this file before every stage of every video and apply what it says. After each finished video, add at most five
new lessons at the top of "Open" (newest first). A lesson must name the thing to change (a file, a field, a number)
and the evidence. When a lesson has been built into the engine or a preset default, move it to "Built in".
Remove a lesson that turned out to be wrong, and say so in the report.

## Open
- **2026-12-08 Grey Summer fast cut (user: "too slow, boring, people scroll").** The first cut spent 0:10–0:34 on
  world facts and backstory; the cheat came at 0:40 and the stakes at 1:21. The fast cut puts the stakes in line 2
  (0:03) and the cheat in line 3 (0:07), and turns every clue into one line. It runs 337 words in 97 s (212 wpm, pauses
  tightened to 0.28 s with `tighten_pauses --target 0.28`) over 58 shots of about 1.7 s. Rule: in the first 10 s,
  name the rule, what's at stake and the villain's first move; backstory goes in a single "only two people..." line.
  Whisper put some sentence starts up to 0.5 s early; insert holds only at points measured below −55 dB, never at a
  whisper time.
- **2026-12-08 Grey Summer (first full Blender-workflow video).** (1) Portrait framing: a two-shot needs camera depth
  ≥ (gap/2 + 1) / (tan(fov/2) × 0.5625), about 10–11 studs at fov 40; most storyboard faults were pairs and signs cut
  by the narrow frame. Stage in depth (OTS, walking toward the lens) instead. (2) A generated voice can hide 16 s of
  loud non-speech after a sentence; the aligner shows it as a long gap, so check voice_check gaps and cut it. (3) Grey
  skin read peach under the warm low sun; drain the skin darker (`#8e9099`) and use the overcast look for grey beats.
  (3b) The user heard a pop at every line end (confirmed at 10.3 s): Qwen3 starts each sentence clip with an "uh" that
  opens on a sharp spike, and the script also hard-cut clip ends. Fix: `declick_gaps.py` then `strip_tts_grunts.py`.
  Never cut after a sentence's last word (aligner word ends are early; it clipped "shoes"/"Friday"). Old note: the narration script hard-cut each sentence clip into digital
  silence (clicks up to -9.6 dBFS) and Qwen3 says a short "uh" before every sentence. Run `scripts/declick_gaps.py`
  then `scripts/strip_tts_grunts.py` (whisper-checked, never removes a word) on every VoiceStudio take; the fades are
  now built into `narrate_voicestudio.py`.
  (4) `hugKnees` keeps the body at standing height; set `y = -1.15` for a kid sitting on the ground. (5) The actor
  `wipe` (clip plane) gives colour-drain / colour-return wipes with two actors on one spot.
- **2026-12-08 Blender assets (WORKFLOW_BLENDER.md).** Blender GLBs plug into the same engine: cast `model`, set `model`.
  From the test: (1) bloom blows out near-white walls on the sun or rim side, so keep walls at or below `#d8d0c1`,
  trim at or below `#ebe6da`; (2) the underside of a striped awning picks up the green hemi ground light, so give its white
  a faint emission; (3) any detail placed "on" glass must sit in front of the glass's front face (zf + 0.24), not at
  zf + 0.2; (4) for a walking intro, put the camera ahead of the walker so the face reads; (5) check run shots for
  lamp posts between camera and runner.
- **2026-12-08 night and DOF (NIGHT_CINE).** (1) A point light near a tree blooms its canopy into a green ball; use
  downward spotlights (40° cone) for lamps. (2) Practical lights right behind a head and bloom below threshold 0.86
  blow the shot out; keep window lights small (9 cd) and the shop glass emission low (0.35). (3) Never move a piece of
  an approved environment to fix lighting; it broke the day walk shot (the tree at x −6). Fix it in the lights. (4) Any
  new random draws in an environment script get their own generator, or the approved layout shifts. (5) DOF aperture
  0.00035 was invisible; 0.0007/0.009 is gentle. (6) A cap brim shades the face brown; keep brims short and tipped up.

**Voice-over (user, 2026-12-06): stage 3 no longer waits for the user.** The narrator for every video is the user's
"youtube" voice profile in VoiceStudio, cloned by Qwen3-TTS Base (Apache-2.0; backup and notes in `voice/`). Make it with
`.venv/bin/python scripts/narrate_voicestudio.py projects/<name>/script.txt projects/<name>/audio/narration.wav`
(open VoiceStudio first; defaults: engine mlx-audio, seed 4242, tempo 0.75, one sentence at a time with 0.30 / 0.55 s
pauses = 195 wpm; check the median pause against the 0.36 s target with voice_check). Then align.py and voice_check.py
as usual. Never swap in another voice unless asked.

**Golden Mic (2026-12-08), five lessons:**
- **The Qwen3 voice's pace varies by script.** Default tempo 0.75 gave 140 wpm (210 s) on this one. `--tempo 0.88
  --gap 0.22 --line-gap 0.42`, then `tighten_pauses.py --target 0.22` (run on the raw take's own words.json) gave
  179 wpm, 164 s. Always run voice_check before building shots.
- **Held props: the shoulder turns pitch first, then roll (Euler ZXY), so roll cannot swing a forward arm inward.** The
  hand sits in front of its shoulder. An actor facing the camera puts an inward-offset prop between face and lens; keep
  hand props at hand-local x ≈ -0.1 (right hand) so they sit beside the face. Hand axes with the arm forward: +z up,
  +y backward (a mic needs `rotation.x ≈ 1.4` to stand up).
- **Signs and clocks need distance:** to fit a sign `w` studs wide, depth ≥ (w / 2) / (tan(fov / 2) × 0.5625). Cropped
  signs, cards and clocks were 7 of the 17 storyboard faults. Work it out before placing the camera.
- **Glowing props bloom at night:** a 0.6 emissive head plus halo covered a face in 8 night close-ups; now 0.4 and a
  0.46 halo (engine). Keep `glow` ≤ 1 in close-ups.
- **Night close-ups turned light skin brown** (blue night key #a8c0ff). Close night shots (camera < 9 studs) and night
  interiors now get a warm face key (#ffe2c4, 2.4) in `make_story.py` `S()`; motivate it with a practical light (stage
  string lights, a lamp). A card held overhead shades the face, so `bigCard` casts no shadow (engine).
- `mix_audio.py --swell` takes ONE comma list (`a:b:dB,c:d:dB`); repeating the flag keeps only the last.

From the competitor research (2026-12-06, `founder/competitors.md`; leader = Gneef, 2.36M subs, Shorts 0.8M-14M views):
- **Length: the leaders run 131-179 s, not 60-110 s.** Gneef's 24 latest Shorts are 143-179 s (median ~160 s); Kip
  Stories 167-174 s, SpokStories 150-167 s, LoopsRBLX 131-155 s. The one daily 55-60 s channel (MidnightCommuter,
  199K subs) gets 2.5K-31K a Short. Ours were 94-115 s. The user approved (2026-12-06): test
  one ~150 s story (about 470 words at 188 wpm) against our 90-110 s ones.
- **Close the obvious loophole on screen.** The most-liked complaint is "just do X" ("Bro just say the monster name",
  3.4K likes). In the script stage, list what a 12-year-old would shout at the rule and close the best one in one line.
- **Karma and heartfelt payoffs pull the comments** (Gneef "Sorry" 7.9M: "For a sec i thought the bad guy would win.
  I was SO releaived", 8.6K; "Almost scrolled ... thinking it was bad ending"). Keep the villain winning for seconds,
  not half the video, and pay it off.
- **One quotable line drives comments** (Gneef "Sun Vs. Moon": the top 20 comments repeat one line, 23K likes). Write
  one deliberately quotable, kid-safe line per story; never innuendo (the audience is children).
- **Titles: test both shapes the leaders use.** Gneef: 1-3 words + one emoji, no rule ("Sorry ⚡️", "Sun Vs. Moon 🌗").
  Kip/Loops: the rule as the title + hashtags ("In This Town, Never Let It See You Cry"). Viewers show mild fatigue with
  the "In this town" opener; Gneef's titles avoid it. Read top comments after posting: viewers post premises there.

From the user's production upgrade of "dinner-wishes" (2026-12-02, final 68.5: measured 69.6, visual 66):
- **The user wants the music to duck under speech, swell on big moments, fade in, and ring out after the last word**
  (`mix_audio.py --bed-db 8 --duck 3 --lift 4 --fade-in 1.5 --tail 1.0 --swell t0:t1:dB,...`). The scorer's `sound`
  category expects a dead stop and scores this 0 (5 points); that is the user's choice, keep it.
- **No `reachForward` behind a table**: the arm goes down through the tabletop. Use `presentPlate` (level arm) in
  medium shots, and only `handUpQuick` / `shrugOut` / `pointUp` in close-ups (a level arm looms at the lens).
- **Walkers turn to camera on arrival**: give the last path point `"yaw"` (new, engine), or they end facing the way
  they walked (Tobi ended with his back to the camera).
- **Anything carried by a walker** (the pumpkin) needs `"follow": <actor index>` on its props effect, placed at the
  walker's START position, or it floats where they end up.
- **Final renders at 1080x1440** (`"width"`/`"height"` in story.json), `--crf=12 --jpeg-quality=95`: about 15 min
  for 2.5 min of video, 177 MB.

From "dinner-wishes" (2026-12-02, final 70.5: measured 73.7, visual 63; see `lab/reports/dinner-wishes.md`):
- **Camera moves far too little** (camera 51: frame-to-frame change 1.96 vs 9.62). Applied in dinner-wishes'
  `make_story.py` `cam()` (push ×1.9, drift 1.8 / 1.5 studs, auto whip-in every fourth shot): camera rose to 62.
  Copy that `cam()` and `S()` into the next generator; still short of the target, so push harder next time.
- **Too few cuts** (pacing 72: mean 1.95 s vs 1.46, 30 vs 40 cuts/min). Plan ~100 shots per 150 s; cut on clause
  starts (", and", ", with") and on punchline words too.
- **One location for 25+ shots looks like one shot** (the courtyard table). Rotate angles: over a diner's shoulder,
  high down the table, a reverse toward the gate, low for the threat.
- **Plain surfaces cost detail** (63: edge density 9.2 % vs 13.6 %). Dress kitchen and bedroom with more props, give
  tablecloths a pattern, avoid close-ups that are mostly plain cloth.
- **Night interiors need far less light than `KITCH_N`**: hemi 0.55 / key 1.25 / exposure 0.85 still read as day.
  Try hemi 0.3, key 0.9 from the lamp side, exposure 0.75.

From the user (2026-12-02, "dinner-wishes"):
- **Keep "In this world,"** as the opener (the user tried "In this town," and went back).
- **The user supplies the background music** as a file. Before mixing any file, run Whisper over it: the first file
  the user gave (a TikTok download) held another creator's full narration, not music. Never mix another creator's
  narrated video, and never separate the music out of one.
- **This Python (python.org 3.15 on macOS) has no CA certificates:** run `sfx_fetch.py` with
  `SSL_CERT_FILE=$(.venv/bin/python -c "import certifi;print(certifi.where())")`. `onnxruntime` has no 3.15 build;
  `faster-whisper` is installed with `--no-deps` and works because the scripts never use its VAD filter.

From the user's sound pack (2026-11-21):
- **Use the user's 18 labelled sounds in every video**, as `sfx/usage.md` says: pops and clicks on appearances and changes,
  whooshes on whips, risers ending on reveals (`lead` = the riser's length), `transition` on changes of place or time,
  `riser_fear` before the disaster, `money` on money. They are added to the rain, fire and crowd layers, not instead of them.

From the user's frame-by-frame review and round 3 (2026-11-21, final 75.3: measured 83.5, visual 56):
- **Faces must be alive in every shot** (the user). Nobody holds one expression: the speaker's mouth follows the words
  (`talk` on the actor), everyone blinks (automatic), expressions change on the meaningful word, eyes look at things
  (`look`). The generator adds a second expression to any actor left on one.
- **Walking and running must really travel** (the user). Give the actor `to` or `path`; attach what belongs to them
  with `follow` on the effect; move the camera with them. Keep crowds out of the walker's lane.
- **Crowds have faces and move** (the user): set `mood` to fit the beat and `walk` above 0 in street scenes.
- **Never put a table or prop between two characters and the camera side-on** (the user). Use over-the-shoulder,
  then a close-up, then a front two-shot with furniture low in the frame.
- **Day scenes need haze as well as a blue sky.** Keep fog density near 0.004 with a pale blue fog colour, and add
  bloom 0.3: a clean sky without haze reads flatter than the target.
- **Caption on the face:** in any close-up, keep the chin above 62 % of the frame height (the mop shot and Grandma's
  close-up failed). Check the last frame of each close-up.
- **Reviewer scores vary by about 4 points** between runs on similar pictures. Do not read a 2-point change as real;
  compare item by item.
- **Check a patch script saved its file.** An assertion half-way through a patch aborted before writing, and a
  20-minute render started on the old shots. Verify one changed line after every patch.

From "rain-liars" round 2 (2026-11-21, final 76.6: measured 84.1, visual 59):
- **A push-in on a close-up ends on a torso.** For close-ups use a push of 8 % at most (or a sideways drift only),
  so the last frame still holds the whole head. Check the LAST frame of each close-up, not the middle one.
- **The day act is the weak act.** `DAY_SUN` and `DAY_COOL` skies read as flat grey: give day scenes a blue sky with
  cumulus (`sky.top` bluer, `cloudCover` 0.35, brighter `cloudLight`), a warm key with visible shadows, and haze.
- **One street, one square, one kitchen is too few places for 2 minutes.** Plan at least six distinct locations and
  open each with a wide or high establishing shot; use one low angle for the threat.
- **The hero's saturated top looks pasted in at night.** Lower its saturation a step, or tint characters with the
  scene (lower hemisphere light, stronger coloured key) so they take the firelight.
- **White-outs:** cap bloom on shots with many flames (`post.bloom.strength` 0.35) and keep the lightning frame's
  exposure at 1.1.

From "rain-liars" (2026-11-20, final 74.4: measured 82.7, visual 55):
- **Too few sound effects** (the user, 2026-11-21: "very less sfx"). Hit and whoosh are not enough. Every video gets
  recorded sounds for what is on screen: fetch them with `scripts/sfx_fetch.py` and place them with `sfx` on the
  shots (rain-liars went from 17 sounds to 120: rain under every cloud, fire, pops, drips, thunder, crowd).
- **Close-ups show too much torso and crop the head.** Use camera target y 4.6-4.8 and distance 7.5-8.5 for a
  close-up, so the face sits in the upper-middle and the torso takes under half the frame.
- **Night flames blow out to white discs.** Keep `flame` size at 3 or less at night, or lower its burst and halo
  gain in `src/engine/vfx/index.ts`; add a `steam` puff above each as smoke.
- **Crowds stand in one flat row; sets are bare.** Use two or three crowd bands at different depths and at least two
  props in every shot longer than 1.5 s (kitchen and street especially).
- **Day and dusk scenes are flatly lit and skies are flat.** `DUSK_MAGENTA` needs cloud cover and a key from the
  camera side; always add the street fog override to `DAY_SUN`.
- **A resolved story ends in daylight, which flattens the arc score.** Grade the coda as late afternoon (lower
  exposure, warmer key) instead of full day.
- **A long video must be rendered with `--timeout=180000`**, and storyboards in batches of about 17 frames
  (`--frames=a-b`, then rename to three-digit numbers); frame files from short ranges get two-digit names.

Earlier:
- **Scenes are too still.** Both test videos measured a frame-to-frame change of 1.3–1.7 against the target's 9.6
  (QA category "camera", 48–49 of 100). In `story.json`: push in 15–25 % on every shot instead of 8–15 %; use more
  whip-ins on new subjects; put a crowd, a moving effect (embers, flames, fireballs, rain) or a second gesture in
  every shot longer than 1.5 s.
- **Frames are too empty.** Edge density 6–9 % against the target's 13.6 % (category "detail", 50–56). Stage shots with
  crowds, props and textured walls behind the subject; avoid framings that are mostly plain ground or sky.
- **Night shots run too warm.** Warmth in the last third was 2.8–3.0 times the first third; the target's is 1.7
  (category "arc", 51–66). For night shots add `lookOverrides` with a less saturated key light
  (`"color": "#ffd8c0"`) or a lower `post.grade.gain` red, and check the storyboard's colour score.
- **Cut more often.** By this tool's detector the target has 40 cuts per minute and a mean shot of 1.46 s. One shot
  per sentence is the minimum; add cuts on clause starts and punchline words.
- **Pauses.** The stand-in voice left a median pause of 0.56–0.58 s; the target's is 0.36 s. Ask the narrator to keep
  the gaps between sentences short.

## Built in

- **Scenes are too still / frames too empty** (first two tests): push-ins of 15-25 %, crowds and effects in every shot. Camera rose from 48 to 78 and detail from 50-56 to 75 on rain-liars. Now the default in the story helpers (`projects/rain-liars/make_story.py`).
- **Pauses too long:** `scripts/tighten_pauses.py` shortens them in the recording.
- 2026-12-02, `src/engine/avatar/crowd.ts`: crowds stand on a jittered grid (no overlapping members), walkers move in
  lanes as one block (nobody walks through anybody), `keepOut` circles keep crowds off actors and props (the
  dinner-wishes generator fills them in automatically), standing members sway, members get 5 hair shapes, belts and
  two-tone jackets. `hair.ts`: new styles `afro`, `mohawk`, `pigtails`. `outfits.ts`: plain, striped and plaid tops
  get a neckline and hem. `reel.ts`: a path point's `yaw` turns the walker on arrival. Backup of the old engine:
  `lab/backup-2026-12-02/`.
- 2026-12-02: Roblox Studio is out of the workflow for good (user's decision). Every video is made with this skill's
  Three.js + Remotion pipeline. Keep explanations short and avoid repeat iterations: the user watches usage.

## Approved designs (the user, 2026-12-03) — reuse exactly, do not redesign
- **Cast:** `projects/suburb-design/cast.json` (generated by `make_preview.py` there): me, mom, gran, penrose, sable
  (keeps the purple top hat), mayor, abernathy, townieA, townieB, ashA, ashB, cardKidA, cardKidB, bald. Copy these defs
  into the video's cast.json unchanged; story variants (white hair, streaks) change only `hair`.
- **Town:** set `"suburb"` (`src/engine/sets/suburb.ts`), `setParams: {"night": true}` for night. Layout and camera
  spots are in the file header. Look: DAY_SUN + the day/night `look()` overrides in `make_preview.py`.
- **Engine additions:** torso kinds hoodie, zipJacket, blazer, buttonShirt, graphicTee, cardigan, puffer; leg styles
  jeans/chinos/joggers/slacks/skirt; 3D shoes (`shoeStyle`); `extras` (glasses, sunglasses, cap, backpack, headphones,
  apron, crossbag, watch, earrings, scarf, lanyard); `features` (stubble, beard, mustache, freckles, mole, wrinkles,
  lashes, rosy); hair crop, quiff, braids, wavy, buzz, curtains, highBun.
- **Framing lesson:** avatars are 4 studs wide; in portrait, two or three people need the camera 14+ studs away;
  line-ups and character sheets read better in landscape. Keep 4.6 studs between actors.

## Approved designs: "Everything Comes Back" (the user, 2026-12-04) — designs and 10 s sample approved
- **Cast:** `projects/everything-comes-back/cast.json` (from `make_preview.py` there): wren (scale 0.82), mom (Dana),
  felix (scale 0.85), pruitt, okafor + variants wren_mud, wren_brace, wren_pj, felix_hood, mom_scrubs; neighbours copied
  unchanged from the suburb cast. Sheets: `out/everything-comes-back_characters.jpg`, `out/everything-comes-back_places.jpg`.
- **Sets:** `lindenCourt` (cul-de-sac; house i local frame + `L()`/`Lyaw()` helpers in make_preview.py; Wren = house 3,
  Felix = 4, Pruitt = 2; params packages/moving/porchCam/night), `modernHome` (room kitchen|bedroom, night, sneakers,
  crutches), `suburb` (park play tower now has a curved slide; the cat sits under it at (-139.5, 0.12, -30.5)).
- **Engine additions:** smooth hair (tapered-tube locks, curl clusters): puffCurls, clawUpdo, messyWave, silverBob,
  shortCrop, with `hair.accent`; per-character `face` (eyeStyle round/almond/sleepy/small, eyeColor, browColor,
  browStyle) and a painted hairline; `scale` for kids; torso windbreaker/tracksuit/scrubs; legs pajama/cargo + `mud`;
  shoes slides/hightop; extras hoodUp, visor, brimHat, fannyPack, whistle, satchel, coatTails, brace; feature `tired`;
  the beard now follows the jaw and leaves the mouth bare (fixes "beard reads as a mask"); actor props sack, parcel,
  phone, crutches; vfx `cat`; modern crowd palette; Final `overlays` (`kind: "cam"` security-camera HUD with ticking
  timestamp) and greyscale `cam` look in make_preview.py.
- **Sample:** `projects/everything-comes-back/make_sample.py` → `out/everything-comes-back_sample.mp4` (1080x1920).
- **Framing lessons:** in portrait the horizontal view is only ~28°; two people side by side need a side-on camera
  ~19 studs away. A prop on the actor's back is invisible from the front: hang it outside the shoulder.

## Review: "Everything Comes Back" (2026-12-04) — out/everything-comes-back_v2.mp4 (v1 kept)
- **Result:** 118 s, 87 shots (mean 1.36 s), 1080x1920; captions 427/428 exact; cuts on the planned frames; mix = the
  hair-promise music bed (`projects/hair-promise/audio/music.wav`) with swells on the reveal and the ending.
- **Improved this time (keep):** smooth hair, per-character eyes/brows, kid scale, the jaw beard, modern sets with
  windows on every side and filled backgrounds, interiors, props (sack, parcel, crutches, phone, clipboard), cat/dog/bike
  effects, the porch-cam HUD overlay (`"overlay"` on a story shot -> Final `overlays`), more distinct silhouettes.
- **Mistakes caught in review (now rules):**
  - Close-ups with a fixed yaw showed the back of the head in a dozen shots. Give close/medium actors
    `yaw=("cam", turn)` in make_story.py (faces the camera, turned 3/4); use fixed yaws only for walkers and wides.
  - A camera under ~4 studs from a 3-4 stud wide actor ends inside them after the push; keep 6+ studs.
  - A low camera on a doorstep parcel filled the frame with the door. Shoot parcels from above
    (`L(i, -3.0, 4.2, 6.2)` looking at `L(i, -3.6, 1.0, 1.6)`).
  - The storyboard contact sheet is too small to judge faces; zoom into close-ups before the final render.
  - To fix a few shots after the final render, render only their frame ranges (`--frames=a-b --muted`) and splice
    them with ffmpeg trim/concat into a new file (minutes instead of a full re-render).
- **Still weak (next video):** hollowShock eyes read as sunglasses on kids; night parcel drops are dark; a side-on
  wave is hard to read; the narration ran 217 words/min (target 188), so ask for a slightly slower read.

## Approved designs: "Left Behind" (the user, 2026-12-04) — script and 10 s preview approved
- **Cast:** `projects/left-behind/cast.json` (from `make_preview.py` there, safe to import: it only writes its own
  files): ava (scale 0.82, hair longBangs), jonah (scale 0.85, shortCurls, glasses), mom, dad, chen, ava_real (Ava's face,
  other clothes), lunchLady, jonahMom; neighbours copied unchanged from the suburb cast. Lineup: `out/left-behind_cast.jpg`.
- **Places:** Linden Court (Ava = house 1, Jonah = 0, Mrs. Chen = 5); the town line on the entry road at z -150
  (`townLine` param: stripe, "NOW LEAVING BAYVIEW" sign at x -11.8, fields, fence); `leafCar` (Dad's car under leaves);
  `movingAt` (truck at any house); suburb `lunch` param (picnic tables + serving table on the school lawn; kids stand on
  the north side facing +Z so the school is behind them).
- **Engine additions:** hair longBangs/shortCurls; hollowShock eyes are now white with pinprick pupils (no more
  "sunglasses"); vfx `barrier` (invisible wall: ripples + hex shimmer at `hits [{f, x, y}]`, shot-local frames); clip
  `pushBoth`; props pizza, lunchbox, ladle, wateringCan, movingBox (hugged at the chest, "AVA'S ROOM" label); an
  `autumn` look; brighter night looks (hemi 1.5 / key 1.9).
- **Preview:** `out/left-behind_preview.mp4` (v1 kept as `_preview_v1`).

## Review: "Left Behind" (2026-12-04) — out/left-behind.mp4
- **Result:** 114.5 s, 86 shots (mean 1.33 s), 1080x1920; captions 435/435 exact; every cut on its planned frame;
  narration "Adam - Radio Announcer" (231 words/min, kept as recorded), hair-promise music bed with swells on the wall
  hit, "left behind" and the final reveal; 64 sounds (crowd gasp/cheer, ice_crack on the wall, chewing, crickets).
- **Improved this time (keep):** readable shocked eyes; a visible effect for the story's rule (the barrier ripple);
  a labelled prop that lands the last line; the same character placed twice to show "a copy"; stronger camera pushes
  (0.3-0.45); close-ups all `("cam", turn)`; a draft storyboard built on placeholder timing (188 wpm) BEFORE the
  narration arrived, so all framing fixes were done while waiting.
- **Mistakes caught in review (now rules):**
  - In portrait (~28° across) a walker heading sideways leaves frame within a second: aim ahead of them, keep the walk
    short (<= 5 studs across the frame).
  - An actor placed where a car or table stands disappears; check car (`gx`, z 7) and table footprints first.
  - Props in the right hand hang at the hip and miss close-ups: big props go on the body (`attachBody`), hand props
    need a raise clip (`presentPlate`) on the word they matter.
  - A wide on a lunch scene aimed at the gap between tables shows nothing; aim at the subject's table.
  - A placeholder `words.json` in a scratch copy of the project (with cast.json) lets build-video and the storyboard run
    before the voice-over exists.
- **Still weak (next video):** the pizza reads small; one wall close-up ("nothing there") sees Ava from the side/back;
  Dad's windshield shot is dark; the read is fast (231 wpm) — ask again for ~190 wpm or allow more cuts.

## Approved designs: "The Love Counter" (the user, 2026-12-04) — 90 s script, cast, preview and storyboard approved
- Picked from researched viral pitches; the user chose **90 s** over 60 s or 2 min. Script, cast (`projects/love-counter/cast.json`),
  10 s preview and the full storyboard all approved first time after the preview fixes.
- Viral rules applied (keep): the title is the rule; the rule (a number over every head) is on screen at 0 s; every scene shows
  the rule (every actor carries a counter); a fair twist that flips line 1 (it counts who YOU love); an emotional core
  (Mom's 1 was always Theo); a cliffhanger last line that sets up Part 2 (Mom's number drops to zero).

## Review: "The Love Counter" (2026-12-04) — out/love-counter.mp4
- Narration "Adam - Radio Announcer" at 187 wpm (asked for ~190 after Left Behind's 231: much easier to cut to). 107.4 s speech,
  334/334 words, 62 shots, mean 1.75 s.
- **New check (keep):** list the word-level differences between the heard words and the script (faster-whisper + difflib opcodes,
  not just align's count). Digits ("42"), hyphens ("pick-up") and same-sounding words ("cousin's") are not errors; anything
  else is a misread to report.
- **Improved this time (keep):** a reusable `counter` actor field (glowing number with halo, pop and ring on change, gold up /
  grey down, keys by word); new props (letter, shoebox, tray, groceryBag, movingBox...) and vfx (mailbox, letters, spill, rain);
  four music swells on the rule's turning points (lit up, twist, "Two.", the cliffhanger).
- **Mistakes caught in review (now rules):**
  - Floating labels above heads need the camera 6+ studs back and the target raised, or the number is cut off in portrait.
  - Put the camera in front of the subject for emotional beats (mailbox, hug); behind-the-back reads as nothing.
  - A kitchen island between camera and actor leaves only a floating head: stand actors in FRONT of the island (z -0.6 in
    modernHome) with the island behind them.
  - At desks and walls, put the camera between the actor and the wall, or turn the actor `("cam", ±55)`.
- **Still weak (next video):** low-angle "look up at my number" shots crop the face at the bottom; the rain shots are dark blue.

## Approved designs: "The Lie Glow" (the user, 2026-12-05) — script, cast, preview and storyboard approved
- Same "visible rule over your head" idea as The Love Counter. The user asked for new names and to drop the "I'm <name>"
  intro line (the narrator's name is first heard from Mom at the emotional peak). 295 words, ~94 s.
- Cast `projects/lie-glow/cast.json`: Rory (copper curls, teal zip jacket; `roryG` = red-framed test glasses), Mom (dark bun,
  green work polo, lanyard), Jace, Ms. Park, the nurse, momA, momB. Rory's house = Linden Court house 5 (green door).

## Review: "The Lie Glow" (2026-12-05) — out/lie-glow.mp4
- **Improved this time (keep):** two reusable engine features. Actor `glow` (red ring + soft aura + slight head flush; keys
  by word, 0 off / 1 lie / 2 blazing, 5-frame fades). Shot `cvd` (red-blind grade, Machado protanopia, keys by word,
  4-frame blend) - one shot can snap from the narrator's view to full colour on a word. A story told in two colour
  worlds, with flashbacks replayed in the "true" colour, is a strong reveal device.
- **Narration:** the ElevenLabs take came in at 221 wpm (80 s). Slowing it with ffmpeg `atempo=0.85` (pitch kept) gave
  188 wpm, then `tighten_pauses.py` trimmed 1.7 s -> 191 wpm, 92.5 s. Offer this when a take is too fast; ask the user to
  listen, since the stretch can't be checked by ear here.
- **Mistakes caught (now rules):**
  - Additive glow sprites must not be depth-tested when a wall stands right behind the actor (a doorway cuts them into a
    square), and a wide filled disc covers the face: use a ring texture that is clear in the middle.
  - A red door behind a red glow reads as one red blob: pick a set piece of another colour (house 3 -> house 5).
  - Over-the-shoulder shots on the moms: with ~28° portrait width, actors 2.5+ studs either side of the aim point at 9
    studs are out of frame - stand them within ~1.6 studs.
  - Draft placeholder `words.json` must be `{"speech_end": t, "words": [...]}`; ~0.32 s a word gives 188 wpm.
- **Still weak (next video):** the night "two jobs" shot is dark; a "Bayview" sign fills the bottom of one wide; two
  over-the-shoulder shots have the narrator's curls large in the foreground.

## Next video (the user's brief, 2026-12-03)
- **Setting:** superseded on 2026-12-03 by the approved modern suburban coastal town (see Approved designs).
- **Cast:** superseded on 2026-12-03 by the approved cast (see Approved designs).
- **Reuse everything else as built:** `projects/hair-promise/make_story.py` is the template generator: shared helpers
  (cam/med/close/wide/track, walk_in with turn-on-arrival, crowd keep-out, auto whips, gestures, every-face-alive),
  the plan-driven shot assembly from shots.json, per-line hair/variant switching (`who()`), moods (`mood()`),
  key light from the camera side on every shot, golden-hour DAY_POST/FOG and blue NIGHT_L looks, raised decks
  (`y` on actors and crowds), transitions on scene changes, story sounds by word.
- **Keep the user's production rules:** the director rules (rule visible at 0 s, line 2 "You see,", three plants P1-P3
  with payoffs, one physical solution, twist flips line 1, last line = next danger, no moral); shot pacing (about one
  picture a second, half under 0.95 s, none over 2.5 s, push/pull/snap/hold/Dutch mix, 1-2 whips); the mix
  (`mix_audio.py --bed-db 8 --duck 3 --lift 4 --fade-in 1.5 --tail 1.0 --swell ...`); final render 1080x1440,
  `--crf=12 --jpeg-quality=95`. Minimal usage: batch work, one fix round, few screenshots.
