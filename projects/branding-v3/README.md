# Channel branding v3: new mascot, "a little AI slop" (made 2026-12-06)

The user asked for branding "without the character… inspired by all the youtube creators… a little ai slop".

The user then said "i want a character in it" and chose "a brand-new character".

**The mascot** (`make_char.py`, `cast.json`) is an original blocky kid with:
- lavender messy hair with a pink streak
- big pink eyes, freckles and rosy cheeks
- a cyan hoodie with white drawstrings
- a pink cross-bag
- a big open grin

He looks like none of the researched channels' mascots: not Gneef's beanie smiley, Kip's stripes, Loops' blue hair,
MidnightCommuter's suit and glasses, or Spok's cat. He is rendered floating in front of a flat green wall with bloom
off, and `finish.sh` cuts him out into `public/branding-v3/char_*.png`.

**The design:**
- The banner has the mascot waving on the right, with a pink glow, and the title on the left.
- The profile picture is his face, big. The watermark is his face with a glow.
- The glossy "S" block logo appeared only in the no-character version, kept as `out/branding-v3/nochar_*`.
- It sits on the empty neon night town from Paper Birds, seen from above with no people, blurred into bokeh.
- Around it are light rays, sparkles and a glow.
- The title is extruded, gradient-filled "STORIES BY / SVEN". It sits inside the 1546 × 423 band every device shows.

**Not changed:**
- v2 (Sven, approved 2026-12-06) is still the approved branding.
- v1 is untouched.
- This is an alternative until the user picks it.

| File | Size | YouTube Studio → Customization → Profile |
|---|---|---|
| `out/branding-v3/profile.png` | 800 × 800 | Picture |
| `out/branding-v3/banner.jpg` | 2560 × 1440 | Banner image |
| `out/branding-v3/watermark.png` | 150 × 150, transparent | Video watermark |

Rebuild (from the studio root). `logo.tsx` is its own Remotion entry, so `src/` is not touched:
```
.venv/bin/python projects/branding-v3/make_char.py
for n in char_avatar char_banner; do npx remotion still src/index.ts Final out/branding-v3/raw_$n.png --props=projects/branding-v3/$n.json --gl=angle --frame=0 --timeout=180000; done
zsh projects/branding-v3/finish.sh   # green cut-out -> public/branding-v3/char_*.png
.venv/bin/python projects/branding-v3/make_bg.py
npx remotion still src/index.ts Final public/branding-v3/town.png --props=projects/branding-v3/town.json --gl=angle --frame=0 --timeout=180000
npx remotion still projects/branding-v3/logo.tsx Banner out/branding-v3/Banner.png --frame=0
npx remotion still projects/branding-v3/logo.tsx Profile out/branding-v3/profile.png --frame=0
npx remotion still projects/branding-v3/logo.tsx Watermark out/branding-v3/watermark_600.png --image-format=png --frame=0
# then: ffmpeg Banner.png -> banner.jpg (-q:v 2); watermark_600.png -> watermark.png (scale 150)
```

## Branding v4 = this style with the approved v2 Sven (2026-12-06, the user: "mix this and do it with v2")

`out/branding-v4/` holds profile.png, banner.jpg and watermark.png, with the same layout as v3. He is lit neutral with
a blue fill, because the pink fill turned his black, white and blue outfit lavender. His face is `sly`.

Rebuild:
```
MASCOT=v2 FACE=sly .venv/bin/python projects/branding-v3/make_char.py
for n in char_avatar char_banner; do npx remotion still src/index.ts Final out/branding-v4/raw_$n.png --props=projects/branding-v3/v2_$n.json --gl=angle --frame=0 --timeout=180000; done
zsh projects/branding-v3/finish.sh v4
npx remotion still projects/branding-v3/logo.tsx Banner out/branding-v4/Banner.png --props='{"dir":"branding-v4"}' --frame=0   # likewise Profile, Watermark
```

## Branding v5 = blue — APPROVED by the user as the channel branding 2026-12-06 ( the user: "change the color to blue, use the banner for v2 and improve it")

`out/branding-v5/` contains three files:
- **banner.jpg:** the approved v2 night-pier render. It is graded with ffmpeg into `public/branding-v5/pier.png`,
  because a CSS filter posterized it. On top are the glossy blue title, soft light rays and a glow behind the title,
  the lantern and Sven's face, a few sparkles in the sky, and a dark fade on the left so the title stands out.
  Composition `BannerPier`.
- **profile.png and watermark.png:** v4's Sven cut-outs with the `blue` palette. The town is tinted blue, and the
  glows and bokeh are blue.

Rebuild (after the v4 cut-outs exist):
```
ffmpeg -i out/branding-v2/banner_raw.png -vf "eq=contrast=1.1:saturation=1.22:brightness=0.01" public/branding-v5/pier.png
npx remotion still projects/branding-v3/logo.tsx BannerPier out/branding-v5/Banner.png --frame=0
npx remotion still projects/branding-v3/logo.tsx Profile out/branding-v5/profile.png --props='{"dir":"branding-v4","blue":true}' --frame=0
npx remotion still projects/branding-v3/logo.tsx Watermark out/branding-v5/watermark_600.png --props='{"dir":"branding-v4","blue":true}' --image-format=png --frame=0
```
