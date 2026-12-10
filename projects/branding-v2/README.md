# Channel branding v2 — black, white and electric blue (made 2026-12-06, approved by the user 2026-12-06)

Made to the user's brief: an original blocky mascot in a cinematic, mystery-and-twists look. v1 (purple Sven,
`projects/branding/`, `out/branding/`) is kept unchanged.

**Sven v2:**
- Black spiky fauxhawk that catches a blue rim light
- White headphones with blue cups
- Electric-blue eyes
- Freckles
- A knowing half-smile: the new `sly` face, with open eyes, one raised brow and a smirk
- A near-black zip jacket with blue trim over a white tee
- An electric-blue paper lantern
The banner is set on the night pier under the stars. The profile picture and watermark put him in front of a flat
electric-blue wall.

**Changed after the competitor research (2026-12-06, CHANNEL_GUIDE.md §7):**
- The profile is now Sven on a flat blue backdrop. Every leading Roblox story channel uses its mascot on one bright colour.
- The banner tagline is gone and the title is bigger. The channel page shows the banner about 560 px wide.
- The watermark ring is now white.
- The first night versions are kept as `out/branding-v2/night_*`.
- The bio is in `BIO.md`.

| File | Size | YouTube Studio → Customization → Profile |
|---|---|---|
| `out/branding-v2/profile.png` | 800 × 800 | Picture (shown as a circle) |
| `out/branding-v2/banner.jpg` | 2560 × 1440, 0.4 MB | Banner image. The title and Sven's face are inside the 1546 × 423 band every device shows |
| `out/branding-v2/watermark.png` | 150 × 150, transparent | Video watermark |

`banner_check.png` shows the banner with the safe band outlined, for review only.

The engine lifts every character colour to a minimum lightness (the user's "no blacks" rule,
`src/engine/avatar/build.ts`), so the jacket renders as deep charcoal. The black in the palette comes from the sky,
the title outline and the shadows.

Rebuild (from the studio root):
```
cd projects/branding-v2 && KEY=2.8 ../../.venv/bin/python make_branding.py && cd ../..
npx remotion still src/index.ts Final out/branding-v2/avatar_raw.png --props=projects/branding-v2/avatar.json --gl=angle --frame=0 --timeout=180000
cd projects/branding-v2 && KEY=2.2 ../../.venv/bin/python make_branding.py && cd ../..
npx remotion still src/index.ts Final out/branding-v2/banner_raw.png --props=projects/branding-v2/banner.json --gl=angle --frame=0 --timeout=180000
projects/branding-v2/finish.sh
```
