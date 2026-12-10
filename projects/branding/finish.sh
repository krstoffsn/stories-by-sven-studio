#!/bin/zsh
# Turn the two rendered stills into the upload files (run from the studio root after rendering; see README.md):
#   out/branding/avatar_raw.png (1080) -> profile.png  800 x 800   (YouTube crops it to a circle)
#   out/branding/banner_raw.png (2560 x 1440) -> banner.jpg  with the title in the caption font, inside the
#                                             1546 x 423 band every device shows (x 507-2053, y 508-931)
#   avatar_raw.png -> watermark.png  150 x 150, transparent outside a ringed circle (YouTube's video watermark)
#   banner_check.png: the banner with the safe band outlined, for review only
set -e
cd "$(dirname "$0")/../.."
FF=$(.venv/bin/python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
O=out/branding; FONT=public/fonts/Poppins-Bold.ttf
TXT="fontfile=$FONT:fontcolor=white:borderw=12:bordercolor=0x1c1a2e:shadowcolor=0x1c1a2e@0.6:shadowx=6:shadowy=8"

"$FF" -v error -y -i $O/avatar_raw.png -vf "crop=820:820:165:0,scale=800:800:flags=lanczos" $O/profile.png

"$FF" -v error -y -i $O/banner_raw.png -vf "\
drawtext=${TXT}:text='STORIES BY':fontsize=112:x=860-text_w/2:y=548,\
drawtext=${TXT}:fontcolor=0xffd23f:text='SVEN':fontsize=168:x=860-text_w/2:y=650,\
drawtext=${TXT}:borderw=8:text='NEW STORY MON · WED · FRI':fontsize=42:x=860-text_w/2:y=850" -q:v 2 $O/banner.jpg

"$FF" -v error -y -i $O/banner.jpg -vf "drawbox=x=507:y=508:w=1546:h=423:color=0x00ff66:t=6,drawbox=x=0:y=508:w=2560:h=423:color=0xff3366@0.9:t=3" $O/banner_check.png

"$FF" -v error -y -i $O/avatar_raw.png -vf "crop=720:720:215:0,scale=150:150:flags=lanczos,format=rgba,\
geq=r='if(between(hypot(X-74.5,Y-74.5),66,73),255,r(X,Y))':g='if(between(hypot(X-74.5,Y-74.5),66,73),255,g(X,Y))':b='if(between(hypot(X-74.5,Y-74.5),66,73),255,b(X,Y))':a='if(lte(hypot(X-74.5,Y-74.5),73),255,0)'" $O/watermark.png

ls -la $O/profile.png $O/banner.jpg $O/watermark.png
