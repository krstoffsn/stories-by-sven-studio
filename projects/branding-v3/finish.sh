#!/bin/zsh
# Cut the v3 mascot out of the green wall (raw renders -> transparent PNGs that logo.tsx composites). Run from anywhere.
set -e
cd "$(dirname "$0")/../.."
FF=$(.venv/bin/python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
V=${1:-v3}   # v3 = new mascot, v4 = v2 Sven (MASCOT=v2 make_char.py)
for n in char_avatar char_banner; do
  "$FF" -v error -y -i out/branding-$V/raw_$n.png -vf "format=rgba,colorkey=0x00ff00:0.32:0.08,despill=type=green" public/branding-$V/$n.png
done
ls -la public/branding-$V
