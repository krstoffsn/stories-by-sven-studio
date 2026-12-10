# Channel branding (made 2026-12-06)

The mascot **Sven** is the channel's storyteller. He has a blond fauxhawk, a purple zip jacket, a brown satchel,
freckles and blue eyes. Purple is his colour, so no story hero wears it.

| File | Size | Where it goes (YouTube Studio → Customization → Profile) |
|---|---|---|
| `out/branding/profile.png` | 800 × 800 | Picture (YouTube crops it to a circle) |
| `out/branding/banner.jpg` | 2560 × 1440 | Banner image. The title and all four faces sit inside the 1546 × 423 band every device shows |
| `out/branding/watermark.png` | 150 × 150, transparent | Video watermark |

`out/branding/banner_check.png` shows the banner with the safe band outlined, for review only. The banner shows
Sam (Say It Small), Theo with his glowing 1 (Love Counter), Sven, and Juno with a paper bird (Paper Birds).

Rebuild:
```
cd projects/branding && ../../.venv/bin/python make_branding.py && cd ../..
npx remotion still src/index.ts Final out/branding/avatar_raw.png --props=projects/branding/avatar.json --gl=angle --frame=0 --timeout=180000
npx remotion still src/index.ts Final out/branding/banner_raw.png --props=projects/branding/banner.json --gl=angle --frame=0 --timeout=180000
projects/branding/finish.sh
```
The banner's tagline says "NEW STORY MON · WED · FRI" (`POSTING_CALENDAR.md`). Change it in `finish.sh` if the
schedule changes.
