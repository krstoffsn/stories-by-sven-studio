# Channel guide

The working rulebook for the blocky story channel. Read it before every new video; update it after every video and
after every batch of performance data. Detailed engine lessons live in `lab/lessons.md` and `.claude/napkin.md`;
this file holds the decisions.

Last updated: 2026-12-08 (Blender → Three.js → Remotion asset workflow added; see WORKFLOW_BLENDER.md).

## 1. Creative direction

- **Format:** vertical 1080 × 1920 story Shorts for YouTube Shorts, TikTok and Instagram Reels. About 2 to 2.5 min
  (the niche leaders run 131 to 179 s; Say It Small is our first 150 s test).
- **Look:** original blocky toy characters with flat drawn faces in a lit, hazy, detailed modern town. Rendered in
  code only (Three.js + Remotion). Never Roblox Studio, Blender or AI image/video generators.
- **Audience (changed by the user 2026-12-09: "my channel are not meant for kids, they are meant to go viral"):** a broad
  meme/Shorts audience (Studio's top demographic was already male 25–34). Was: kids about 8 to 14, swiping after school. Kid-safe always: no innuendo, no swearing, no brand or game
  names.
- **Voice:** a deadpan kid narrator in the first person (`~/.claude/youtube/voice.md`). Impossible things stated as
  plain facts, undercut by something small and domestic. About 188 words per minute.
- **Edit:** one white caption word at a time (baseline at 71 % of the height), a new shot about every 1.5 to 1.9 s,
  push-ins on almost every shot, hard cuts and whip pans only.

## 2. Character design standards

- Approved casts are fixed. Reuse them exactly; never change an approved design without asking
  (`projects/suburb-design/`, memory "approved suburb designs").
- Every character must read at thumbnail size: one strong colour per character, a hair or hat silhouette, and no two
  characters sharing a colour under warm night light (yellow turns orange).
- Never the target channel hero's outfit (red jacket, white sleeves, brown trousers).
- Faces are alive in every shot: mouths follow the words, eyes blink and look, expressions change on the word that
  motivates them. Crowds have faces and moods and walk one way (never pacing).
- Adults are taller than kids; crossbag straps only on kids seen front-on (they clip on adult arms).
- **Character upgrade (2026-12-06, from Paper Birds on):**
  - *Light skin tones only (user, 2026-12-06):* pale to light peach (`#f6dcc4` to `#eab894`) for every character,
    crowds included (`SKINS` in `avatar/crowd.ts`). Approved earlier casts are left as they were rendered.
  - *Background hair:* crowds wear the cast's own generic hairstyles, merged and instanced (`CROWD_HAIR` in
    `avatar/crowd.ts`), in natural colours only; the leads' signature styles are kept out of crowds.
  - *Background clothes:* each crowd wears 10 full outfit designs drawn by the cast's texture code (hoodies, zip
    jackets, check shirts, graphic tees, cardigans, puffers, windbreakers, tracksuits, overalls, vests, jerseys,
    flannels; jeans, chinos, joggers, cargos; 3D shoes), dealt in turn so neighbours never match.
  - *No blacks.* The engine lifts every colour below 24 % lightness (`lightDef` in `avatar/build.ts`, crowds too);
    face ink is warm brown `#2a1d1a`. Pick dark hair as warm browns, not black.
  - *Silhouette first.* Every lead gets a hair or hat shape nobody else has (space buns, curly top, fauxhawk ridge,
    rain hat) and one signature colour; check a back view (`hair_backs` still) as well as the front.
  - *Detail:* outfits with shapes (overalls, quilted vest, numbered jersey, open flannel, windbreaker) plus one
    accessory (clip, bow, bandana, headband, glasses, watch, backpack). Big irises with two catchlights and a thin
    eye outline (a thick ring read as target eyes).
  - *Outfits per video, variants per story day:* design a fresh wardrobe for each story (reuse a piece only if it is
    the strongest choice); give leads a second outfit (`junoB`, `otisB`) for a new day and pyjamas for night.
  - *Never still:* actors breathe, sway and glance by default; a hand lifts on every third spoken word (wind-up,
    overshoot, hold, fall); big arm moves get a 4-frame wind-up; the head pops on each change of expression. Turn
    off with `idle: false` / `gesture: false` for a held pose (sleeping, hiding).
  - *Clips added for Paper Birds:* `sit` (hips 90°, hands forward; root y 0.25 for a scale-0.8 kid on a 1.43 bench,
    0.0 at scale 0.95) and `nod` (two dips of the head, for a character who answers without words).

- **Channel mascot Sven (2026-12-06):** blond fauxhawk, purple zip jacket, brown satchel (`projects/branding/`). He is
  the face of the profile picture, banner and watermark. No story hero wears purple. Never use a Roblox logo or
  anyone else's character in branding.
- **Branding v2 (2026-12-06, the user's brief: black, white, electric blue, mystery and twists):** Sven v2 has a black
  spiky hair, white headphones, electric-blue eyes, a near-black jacket with blue trim, a blue lantern and the `sly`
  face (`projects/branding-v2/`, `out/branding-v2/`). v1 (purple) is kept but not used.
  **Superseded: the user switched to v5 on 2026-12-06 (see below).** The user approved v2 as the channel branding on 2026-12-06. Use the competitor-matched files in
  `out/branding-v2/`:
  - profile.png (blue backdrop)
  - banner.jpg (no tagline)
  - watermark.png (white ring)
  - the bio in `BIO.md`
  Sven v2 is the mascot: keep his look exactly. Don't overwrite these files without asking.
- **Branding v3 (2026-12-06, the user asked for no character and "a little AI slop"):** a brand-new mascot (lavender
  messy hair, pink eyes, cyan hoodie, pink cross-bag) waving over the blurred neon night town, with light rays and
  sparkles (`projects/branding-v3/`, `out/branding-v3/`). It is an alternative only.
- **Branding v4 (2026-12-06):** the v3 neon style with the approved v2 Sven (`out/branding-v4/`). It is an
  alternative only.
- **Branding v5 (2026-12-06):** all blue.
  - The banner is the v2 night-pier banner with a glossy blue title, rays, glows and sparkles.
  - The profile picture and watermark are v4 in blue.
  - Files: `out/branding-v5/`.
  - **The user approved v5 as the channel branding on 2026-12-06 ("Switch to v5").**
  - Upload `out/branding-v5/` profile.png, banner.jpg and watermark.png, and the bio in `projects/branding-v2/BIO.md`.
  - The mascot is still v2 Sven; keep his look exactly.
  - Don't overwrite `out/branding-v5/`, `public/branding-v5/` or the v2 and v4 sources it is built from without asking. v2 stays approved until the user says to switch.

## 3. Storytelling preferences

- **Opener:** the rule in the first sentence, on screen in the first second. "In this town," has worked; viewers show
  mild fatigue with it, so test hooks that open on the image instead (Say It Small: "Mine are the smallest. His is
  taller than the lighthouse.").
- **Structure:** rule → narrator's problem with the rule → a bully or rival → stakes rise → the villain almost wins
  (seconds, not half the video) → twist that re-reads earlier clues → heartfelt or karma payoff → short "Now …" ending.
- **Every story needs:**
  - the obvious "just do X" loophole a 12-year-old would shout, closed in one line;
  - one deliberately quotable, kid-safe line;
  - three or more fair clues planted before the twist, each paid off on screen;
  - one sound word as its own sentence ("Crack!").
- **Variety rule (new, 2026-12-06):** five of our seven twists are the same move: *the rule secretly measured the
  opposite* (Love Counter, Hair Promise, Lie Glow) or *the narrator was the cause* (Everything Comes Back, Left
  Behind). Five of seven also end on "But tonight …" with an ominous sting. The next stories must use a different twist
  engine (for example a hidden helper, a sacrifice revealed, a rule used cleverly, a villain redeemed by the rule
  itself, a time-loop payoff) and vary the ending (a warm button, a funny button, or a cliffhanger, rotated).
- **Never moral-of-the-story lines**, never "subscribe" inside the story.

## 4. Production rules

- **Asset workflow (user, 2026-12-08): Blender → Three.js → Remotion.** New characters, props and places are modelled
  in Blender as Python scripts (`blender/`) and exported as GLB to `public/models/`; the engine animates them with the
  existing clips, faces and cameras; Remotion mixes and renders. Read `WORKFLOW_BLENDER.md` before making assets. Day look for Blender sets: `DAY_CINE`, night: `NIGHT_CINE` (both APPROVED 2026-12-08; user: "cinematic but not too much"; both with
  gentle depth of field; night switches on lit windows and lamp lights). Jasper and Maple
  Corner are approved (2026-12-08); reuse them exactly.
  Approved videos and their procedural characters and sets stay unchanged; a Blender version of an approved character
  needs the user's approval first.
- **Pipeline:** `blocky-3d-story-video` skill in the studio (`projects/<name>/make_story.py` → `story.json` →
  `scripts/build-video.ts` → `final.json` → `scripts/mix_audio.py` → Remotion render with `--gl=angle --crf=16
  --concurrency=2 --timeout=180000`).
- **Work autonomously** from research to packaging. Never publish or upload, never spend money or use a paid service
  (the ElevenLabs voice included) without permission; the local VoiceStudio voice is free to use, never delete or overwrite approved work.
- **Posting (user, 2026-12-06):** every approved video gets a slot in `POSTING_CALENDAR.md` (Mon/Wed/Fri, file, title,
  description, cover frame and text, pinned comment). The user uploads it in YouTube Studio and presses Schedule.
- **Voice-over (user, 2026-12-06): the channel voice is the user's "youtube" voice profile in VoiceStudio, cloned by
  Qwen3-TTS Base** (local, free, listed as Apache-2.0, so fine for monetized videos; backup and A/B samples in `voice/`).
  Make it with `scripts/narrate_voicestudio.py projects/<name>/script.txt projects/<name>/audio/narration.wav`
  (VoiceStudio open, MLX-Audio set to Qwen3-TTS Base). It generates one sentence at a time (seed 4242), slows each with a
  pitch-kept `atempo` 0.75 (Qwen3 ignores `speed` and reads ~258 wpm) and joins them with 0.30 / 0.55 s pauses: 195 wpm.
  About 16 s per sentence. Pace and tone may be adjusted per video. Then align.py and voice_check.py as usual (70 Hz
  high-pass). The user first liked OmniVoice (non-commercial weights, CC-BY-NC) and picked Qwen3 for the licence;
  `--engine omnivoice --tempo 1` brings OmniVoice back if ever wanted. Earlier videos used ElevenLabs voices.
- **Strict self-review of every render** before showing it: 20 frames, a static-run check (nothing still over 2 s),
  clipping, focus, captions near edges, voice sync, sound-effect overload; fix and re-render; list fixes per version.
- **Cheap previews first:** stills at 20 % and 80 % of changed shots (`--sequence` with `startAt`), not full renders.
  When one shot changes after the full render, render only its frames and splice them in with ffmpeg
  `overlay=enable='between(n,a,b)'`.
- **Sound:** the user's 18-sound pack plus story-world sounds; transition sounds only on a change of place (a
  different room, day to night; the street, school lawn and lunch yard are one place: Paper Birds went 26 → 16).
  Dip the music for a silence beat (`--swell t0:t1:-14` after a crash) and lift it 2 dB for the warm ending.
- **Music (user, 2026-12-06): always the channel track** `music/in-this-town.wav` (from the user's "In this town"
  file, kept as `music/in-this-town_original.mp3`; 3:02, trimmed before its fade-out so it loops cleanly).
  `mix_audio.py` uses it by default, 7 dB under the voice. Trim, fade, duck or swell it as a scene needs; never
  swap in other music unless the user asks.
- **Keep earlier versions** as `out/<name>_vN.mp4` until the user approves the final.

## 5. Premises already used (never repeat the premise, characters, dialogue or twist)

| Story | Premise | Twist engine | Ending |
|---|---|---|---|
| Dinner Wishes | what you say at dinner comes true by morning | wordplay wish (knight / night) | warm + funny |
| Rain Liars (test) | rain clouds over liars | — | — |
| Hair Promise | hair turns white when a promise is broken | rule measures the opposite (broken *to* you) | ominous sting |
| Everything Comes Back | lost things return on your doorstep | narrator was the cause (sleepwalking) | ominous sting |
| Left Behind | movers leave a copy behind | narrator was the copy | ominous sting |
| Love Counter | number over your head = people who love you | rule measures the opposite (who *you* love) | ominous sting |
| Lie Glow | head glows red when you lie | the honest one was the biggest liar (for love) | ominous sting |
| Say It Small | your fears follow you as creatures | the bully's giant fear; say it small to shrink it | warm button |
| Paper Birds (approved 2026-12-06, 158 s) | talk behind someone's back and a paper bird tells them, in your voice | mystery voice = the silent kid; bully redeemed by the rule | warm button |
| Golden Mic (made 2026-12-08, not yet approved) | whatever the loudest kid says into the Golden Microphone becomes law | rule used cleverly: the silenced kid's flattering card makes the bully read his own undoing into the mic | funny button ("door hinge") |
| Grey Summer (made 2026-12-08, fast cut 97 s APPROVED 2026-12-08) | lose anything and you turn grey until you win | the unbeaten kid was grey under paint all along; the rain shows it, and Mom has a patch too | ominous sting |

Pitched but not made: Borrowed Hours (give hours of life to someone you love; dropped 2026-12-06: its twist repeats
Lie Glow's hidden parent sacrifice), Price Tags (tags show what you'd sell your best friend for; weak at 150 s).
The Echo became Paper Birds.

## 6. Lessons from previous videos

- **Audit 2026-12-06 (see section 7): don't repost a story, space uploads (Mon/Wed/Fri), give every video a real
  cover that shows the rule (not an auto caption frame), keep titles under 40 characters with the subject first, and
  name the town in a description only if the video does.** Judge length, titles and hooks only on Studio's
  swipe-away and % viewed numbers, not on public view counts.
- **Studio 2026-12-06: of our 8 videos, only the ones with ≥ 80% stayed to watch and ≥ 75% still there at 0:30 got pushed** (the
  two winners 82–86% / 79–85%; every stalled one 61–72% / 50–74%). So the first 30 seconds must show the strange rule
  working on the town, not set up the narrator's family. Move "I'm <name>. I'm twelve, and it's just me and Mom"
  lines after 0:30 or cut them. Read both numbers 48 hours after each post and log them in section 7.
- Leaders' length is 131 to 179 s; ours were 94 to 115 s until Say It Small (150 s) and Paper Birds (158 s). Compare its retention with the
  shorter ones once posted.
- Karma and heartfelt payoffs pull the comments; keep the villain winning only for seconds.
- One quotable line drives the comment section.
- Titles: test both leader shapes, 1 to 3 words + one emoji ("Say It Small 🐛") and the rule as the title.
- Visual: camera movement and detail density were our weakest measured categories; push harder, dress every set,
  use six or more distinct places per story.
- Tracking cameras in the suburb hit parked cars, mailboxes and lamps: check the angle to street props first.
- Crowds that walk back and forth read as pacing (fixed in the engine 2026-12-06: lanes walk one way and wrap).
- **The portrait frame is narrow** (Paper Birds storyboard, 2026-12-06): at fov 46 only about 13° either side of the
  camera's aim is in frame, so a subject 5 studs off the aim line at 10 studs is gone. Aim at the subject, not between
  two subjects, and put the second one behind or over the shoulder. Most of the 20 storyboard faults were this.
- **Close-ups face the camera:** give actors in near shots `("cam", ±30)` yaw, not a fixed yaw; fixed yaws showed
  backs of heads three times.
- **White objects in close-ups clip:** a white paper bird under the close key light plus bloom burned out. Use an
  off-white (`#e6dccb`) and bloom ≤ 0.12 for macro shots; keep "glowing while talking" subtle (×1.8, not ×3).
- **Golden Mic (2026-12-08): fit signs before framing them.** A readable sign or card is the gag in this format (NO
  BROCCOLI, two Saturdays, the orange card); cropped signs were the most common storyboard fault. A kid standing
  behind a low sign reads as a protest sign and keeps the face in the upper half. Hand props stay beside the face, never
  in front of it.
- **Check every storyboard shot at 15 / 50 / 85 %**, not just the middle frame: birds already through a window by
  mid-shot, walkers out of frame, and a camera that tracks into a parked bus only show at the ends.

## 7. Performance log

YouTube channel **@svennblox** ("storiesbysven"). Public counts and **YouTube Studio numbers read on 2026-12-06
~23:00 Pacific** (the user signed in; "since published", so newer videos have had less time). Subscribers: 24 (+25
in 28 days). Channel, last 28 days: 17.9K views, 335.5 watch hours. Times are YouTube's (Pacific).

| Video (studio project) | Posted | Length | YouTube title | Views | Likes | Cover |
|---|---|---|---|---|---|---|
| Dinner Wishes | 2 Dec 02:58 | 139 s | Two kingdoms stand divided, and the story is just beginning… ⚔️ | 3,278 | 28 | custom image with text (the only one) |
| Hair Promise (island) | 3 Dec 01:20 | 169 s | This Town Has a TERRIFYING Rule About Broken Promises… 😨 #shorts | **8,360** | **164** | auto frame, caption "isn't" |
| Hair Promise (suburb), **same story again** | 3 Dec 23:56 | 169 s | Everyone Feared the White-Haired People… But They Were Wrong. 😳 #shorts | 1,401 | 25 | auto frame, "crow" |
| Everything Comes Back | 4 Dec 02:24 | 118 s | Something Strange Is Happening on Linden Ct… 👀🏡 | 1,331 | 35 | auto frame, "morning" |
| Left Behind | 5 Dec 02:34 | 115 s | What If Everyone Who Moved Away Left a Copy Behind? 😳 | 1,135 | 17 | auto frame, "crying" |
| Love Counter | 5 Dec 10:29 | 108 s | The Number Above His Head Changed Everything… ❤️ | 1,241 | 14 | auto frame, "my" |
| Lie Glow | 5 Dec 10:41 | 94 s | My Mom's Head Was Always Glowing Red… 🔴 | 1,181 | 33 | auto frame, "says" |
| Say It Small | 6 Dec 11:54 | 151 s | In This Town, Your Fears Follow You… And His Was HUGE 😨 | 1,246 | 30 | auto frame, "that" |
| Paper Birds | 7 Dec (see POSTING_CALENDAR.md) | 158 s | In This Town, Never Talk Behind Their Back 🕊️ | — | — | `out/paper-birds_cover.png` |
| Grey Summer (fast cut) | 9 Dec 16:43 | 97 s | In This Town, Losers Turn Grey 🩶 | — | — | `out/covers/grey-summer_cover.png` (STUCK / ALL SUMMER?) |

### Studio numbers (since published, read 2026-12-06)

| Video | Views | Stayed to watch | Swiped away | Avg % viewed | Still watching at 0:30 | Avg view duration | Subs gained | Shares |
|---|---|---|---|---|---|---|---|---|
| Hair Promise (island) | 8.3K | **86.3%** | 13.7% | **74%** | **84.6%** | 2:06 / 2:49 | +15 | 4 |
| Dinner Wishes | 3.2K | **82.0%** | 18.0% | **66%** | **79.2%** | 1:31 / 2:19 | +6 | 1 |
| Hair Promise (suburb repost) | 1.4K | 72.2% | 27.8% | 48% | 61.1% | 1:21 | +1 | 27 |
| Say It Small | 1.2K | 71.6% | 28.4% | 42% (dashboard; curve not ready) | — | 1:04 / 2:31 | 0 | 0 |
| Everything Comes Back | 1.3K | 70.7% | 29.3% | 51% | 56.9% | 1:00 / 1:58 | +4 | 0 |
| Left Behind | 1.1K | 66.8% | 33.2% | 65% | 73.8% | 1:15 / 1:55 | 0 | 0 |
| Lie Glow | 1.1K | 62.7% | 37.3% | 46% | 50.3% | 0:43 / 1:34 | +4 | 0 |
| Love Counter | 1.2K | 61.2% | 38.8% | 46% | 51.2% | 0:51 / 1:48 | 0 | 0 |

Traffic: almost all from the Shorts feed (YouTube search about 2%). Top demographic per video (YouTube shows no
under-13 data): male 25–34 on 5 of 8, 13–17 on Love Counter and Lie Glow, female 35–44 on Dinner Wishes. Top
country: US (31–56%), then India, Philippines, UK. "New viewers" 99% on the two best: almost nobody returns yet.

### What the Studio numbers show (the main finding)

- **Stayed-to-watch decides the views.** The only two videos YouTube pushed past ~1.4K kept **82–86%** of the Shorts
  feed (13–18% swiped) and **79–85% were still watching at 0:30**. Every video that stalled kept 61–72% and had
  50–74% at 0:30. Target for every new video: **≥ 80% stayed to watch** and **≥ 75% at 0:30**, read in Studio 48 hours
  after posting.
- **The newest videos lose people fastest.** Love Counter and Lie Glow lost almost 4 in 10 on the swipe and half the
  rest by 0:30. Their first 30 s are setup: who the narrator is, Mom's job, the school ("I'm Theo. I'm twelve, and it's
  just me and Mom."). The two winners spend those seconds on the strange rule working on a whole town.
- **Same script, different result.** Both Hair Promise videos have the same script and narration. The island version
  kept 86% (85% at 0:30) and the suburb repost 72% (61%). Some of the gap is people who had already seen it, so it
  proves little alone. But it means the script alone doesn't carry a video.
- **Length isn't the problem.** The two best are the two longest (139 s, 169 s), and Left Behind (115 s) still had 74%
  at 0:30. Don't shorten to fix retention.
- **Shares came from one video:** 27 of the channel's 32 shares are on the Hair Promise repost. That is the one
  "share this with someone" topic so far (promises, trust); worth a similar premise.
- **Hypotheses, not proven (8 videos):** (1) the winners were the first two uploads and were posted alone, while
  later ones went out 2–3 a day; (2) the winners are town-wide, funny-ominous stories with a villain, while the
  stalled ones are quieter sad-family twists; (3) the audience skews older than the 8–14 kid in `voice.md`. Test one at
  a time and read stayed-to-watch for each.

### Audit 2026-12-06: what the public numbers show

- **One breakout, then a flat line.** Hair Promise (island) reached 8.4K; the six videos after it all stopped between
  1.1K and 1.4K (the Studio section above says why).
- **The same story was posted twice** (Hair Promise, 22 hours apart). The repeat got 1/6 of the views. Never repost a
  story, even a re-render: it competes with itself, and repeated content is a monetization risk.
- **Uploads bunched up.** Eight videos in five days, and three in eight hours on 5 Dec (two of them 12 minutes apart).
  Space them; `POSTING_CALENDAR.md` now uses Mon/Wed/Fri.
- **Covers are random caption frames.** Seven of eight covers are the auto frame, showing one random caption word ("that",
  "says", "my"). None shows the rule. The one custom text cover (Dinner Wishes) is the second-best video, but its title
  doesn't match its story, so it proves nothing alone.
- **Titles are long and get cut.** Average about 55 characters, 3 of 8 over 60, all cut on mobile before the payoff
  word. "Everything" and "HUGE" are vague. The breakout's title was 64 characters too, so titles alone don't explain
  the flat line.
- **Hooks all use one shape.** Every first line is "In this town, <rule>." Each scored 35 to 46 on `hookscore.py`, the
  breakout included, so the score doesn't separate hits from misses here (the tool says the same of itself).
- **Channel identity doesn't match the content.** The name is "storiesbysven", the handle "@svennblox", and the
  avatar looks like an anime character's art, not this channel's own. The banner shows a Roblox-style logo.
  Someone else's character or a brand logo is a takedown risk, and neither tells a viewer what the channel makes.
- **Descriptions have small mismatches.** Left Behind's says "In Bayview" (the video never names the town); the Dinner
  Wishes title talks about kingdoms.

### Competitor branding check (2026-12-06)

Channels checked (public pages, read in the browser pane): Gneef, Spok Stories, Kip Stories, Loops, MidnightCommuter,
GnarlyWords Animation, Tyler, Tsumazi, TimmyStories and Benny Animations. Subscriber counts as shown that day: Gneef
2.38M, Spok 204K, MidnightCommuter 199K, Kip 80.5K, Loops 21K, GnarlyWords 9.9K.

- **Profile:** the channel's own mascot, from the shoulders up, facing front, on **one bright flat colour**: Gneef
  purple, Kip white, Loops pale blue, MidnightCommuter yellow. The mascot is the same character who stars in their
  videos.
- **Banner:** the page now shows it as a thin strip, about 6:1 and about 560 px wide. The leaders use **one or two big
  words and the mascot**: a name logo (Gneef, Spok) or a joke "Subscribe for…" line (Loops, MidnightCommuter, Kip).
  None of them has a small tagline. Two of the ten have no banner at all.
- **Bio:** only the first line shows before "...more", so they open with a hook or a plea ("Help me reach 3M subs!",
  "Subscribe so I can stay unemployed"). Then comes what they make, a "made by me / my team" line, and a Discord or
  Google Forms link. The one closest to us (GnarlyWords, rule towns) ends with a comment prompt about the next town's
  rule.
- **Applied to ours:**
  - Sven's profile now has an electric-blue backdrop.
  - The banner tagline is gone and the title is bigger.
  - The watermark ring is white.
  - A bio with a first-line hook is in `projects/branding-v2/BIO.md`.
- **Still open:** Sven does not appear in our videos, while every leader's mascot does. Giving him a cameo or the
  narrator's seat would tie the avatar to the stories. Do this only if the user wants him as the mascot.

### Channel check (2026-12-07, public page + Studio)

v5 branding is live: the profile picture, banner and bio. The TikTok link works.

Problems found:
- The display name is "storiesbysven", lowercase with no spaces. It should be "Stories by Sven".
- Channel keywords are empty.
- Paper Birds is not uploaded or scheduled, though its slot was Mon 7 Dec 16:00.
- All 8 covers are auto frames with half a caption word. Studio now offers custom Shorts thumbnails (a Studio news
  card, 2026-12-07).
- The Love Counter description says "how many people you love". The story's rule is how many people love *you*.
- The Everything Comes Back description is vague and never states the rule.
- Descriptions tag #Roblox / #RobloxStory, although the videos are not made in Roblox.
- One comment is unanswered (Love Counter).
- The Posts tab is empty.
- **Covers made 2026-12-07:**
  - Files: `out/covers/<name>_cover.png`, one per Short. The video-to-cover list is in `out/covers/README.md`.
  - Each cover is a clean frame plus two lines in the banner's glossy title style.
  - The text says the rule and never repeats the title.
  - Make one this way for every new video (the `Cover` composition, `projects/branding-v3/covers.json`).
- **Cover check against the leaders (2026-12-07):**
  - Gneef, Spok, MidnightCommuter and Loops use auto frames with a caption word, so a text cover is not required at
    the top of the niche.
  - Kip and GnarlyWords, the closest to us, use text covers. Their rules: 2–4 huge words in the **top quarter**, one
    brand colour, a dark backdrop behind the words, and a big face below.
  - Ours now follow that layout. The text is at the top because the YouTube app lays the title over the bottom of a
    Shorts thumbnail. Where a frame's key visual (Theo's "0", the red glow, the top hat) sat high, the frame is pushed
    down with `shift`.
  - The yt-package `title.py` check found two covers repeating a title word: "ONE BROKEN PROMISE" and "LIARS GLOW RED".
    They are now "LIARS GO WHITE" and "EVERY LIE SHOWS". Run `title.py --title … --thumb …` for every new cover.
  - Not changed: their condensed heavy font fits bigger letters; ours is Poppins Bold, the only font in the studio.
