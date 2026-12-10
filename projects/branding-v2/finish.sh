#!/bin/zsh
# Upload files from the two renders (run from anywhere after rendering; see README.md):
#   out/branding-v2/avatar_raw.png (1080) -> profile.png 800 x 800 (YouTube crops it to a circle)
#   out/branding-v2/banner_raw.png (2560 x 1440) -> banner.jpg: title inside the 1546 x 423 band every device shows
#                                                (x 507-2053, y 508-931); banner_check.png outlines that band (review only)
#   avatar_raw.png -> watermark.png 150 x 150, transparent outside a white ring (the backdrop is blue now)
set -e
cd "$(dirname "$0")/../.."
FF=$(.venv/bin/python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
O=out/branding-v2; FONT=public/fonts/Poppins-Bold.ttf
TXT="fontfile=${FONT}:fontcolor=white:borderw=12:bordercolor=0x05060a:shadowcolor=0x2f8cff@0.55:shadowx=0:shadowy=0"

"$FF" -v error -y -i $O/avatar_raw.png -vf "crop=760:760:203:20,scale=800:800:flags=lanczos,eq=brightness=0.035:contrast=1.08:saturation=1.08" $O/profile.png

"$FF" -v error -y -i $O/banner_raw.png -vf "\
drawtext=${TXT}:text='STORIES BY':fontsize=128:x=930-text_w/2:y=548,\
drawtext=${TXT}:fontcolor=0x3a9bff:text='SVEN':fontsize=250:x=930-text_w/2:y=680" -q:v 2 $O/banner.jpg
# no tagline (2026-12-06): the channel page shows the banner about 560 px wide, so a 42 px line was ~9 px; the bio says it

"$FF" -v error -y -i $O/banner.jpg -vf "drawbox=x=507:y=508:w=1546:h=423:color=0x00ff66:t=6,drawbox=x=0:y=508:w=2560:h=423:color=0xff3366@0.9:t=3" $O/banner_check.png

R="hypot(X-74.5,Y-74.5)"
"$FF" -v error -y -i $O/avatar_raw.png -vf "crop=660:660:253:40,scale=150:150:flags=lanczos,eq=brightness=0.035:contrast=1.08:saturation=1.08,format=rgba,\
geq=r='if(between($R,66,73),242,r(X,Y))':g='if(between($R,66,73),244,g(X,Y))':b='if(between($R,66,73),248,b(X,Y))':a='if(lte($R,73),255,0)'" $O/watermark.png

ls -la $O/profile.png $O/banner.jpg $O/watermark.png
