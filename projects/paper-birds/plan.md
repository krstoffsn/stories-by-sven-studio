# Paper Birds — production plan (2026-12-06)

Script: `script.txt` (470 words, ~151 s at 188 wpm; draft 1 kept as `script_draft1.txt`). Hooks: `hooks.md`.

## Why this story
Picked over the pending pitches: Borrowed Hours' twist (a grandparent secretly giving up life for the child) repeats
Lie Glow's hidden-parent-sacrifice engine. This is The Echo, rebuilt: a mystery voice (the silent kid is the only one
whose voice nobody knows, so he is the only one who can talk about the bully) + a bully redeemed by the rule itself.
Twist engine and warm ending are both new for the channel (CHANNEL_GUIDE.md section 3).

Clues before the reveal: the voice knows she hums at math (Otis sits behind her); it saw the umbrella (Otis rides her
bus); she knows every voice but his (he never talks). Planted line paid off: Dex's bird "Leave Juno alone" → Otis says
"Leave. Juno. Alone." Loophole closed: birds fly through glass. Quotable: "Talk behind their backs, but make it nice."
Comment bait: guess the voice; "what would your bird say?"

## Cast (new, original; none of the approved casts' outfits)
Juno (11, narrator), Otis (11, silent, sits behind her), Dex (12, bully, big), Pip (Dex's little sister, 7),
Mr. Hale (teacher), the principal (tie!), crossing guard, lunch lady, school crowd.

## Places (suburb set + bedroom)
Juno's bedroom at dawn (modernHome bedroom, re-dressed), the principal's bedroom (gag), bus stop on the street
(add a shelter and a blocky bus with props), school lawn roll call, the lunch yard (picnic tables as props; the
script says "cafeteria": stage it outdoors under a canopy, or add a small interior), Dex's house window at dawn,
a hero shot of hundreds of birds crossing the roofs at 7 a.m.

## Engine work
- New vfx `paperBird`: folded white paper crane/dove from boxes, flapping wings, faint glow, `path` flight with a
  landing; a `swarm` mode for the town shot. Reuse the `fear` creature code pattern (`src/engine/vfx/index.ts`).
- Picnic tables, bus shelter, bus: `props` boxes.

## Needs from the user
The voice-over of `script.txt` (they record it with their paid voice service; Claude never generates or pays for it).
