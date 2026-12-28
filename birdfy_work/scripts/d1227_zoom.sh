#!/bin/zsh
# usage: d1227_zoom.sh HHMMSS CROP "s e" "s e" ... -> sheets/2026-12-27/HHMMSS_zall.jpg (stacked 15 fps windows, 10 cols x 200 px)
cd /Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work
C=$1; CR=$2; shift 2; i=0; fl=()
for w in "$@"; do set -- ${=w}; i=$((i+1)); /usr/local/bin/python3 -I scripts/sheet.py raw_clips/2026-12-27_$C.mp4 sheets/2026-12-27/${C}_w$i.jpg --start $1 --end $2 --fps 15 --cols 10 --width 200 --crop $CR >/dev/null; fl+=(sheets/2026-12-27/${C}_w$i.jpg); done
/usr/local/bin/python3 -I -c "
import sys
from PIL import Image
ims=[Image.open(f) for f in sys.argv[2:]]
W=max(i.width for i in ims);H=sum(i.height for i in ims)+6*len(ims)
s=Image.new('RGB',(W,H),'white');y=0
for im in ims: s.paste(im,(0,y)); y+=im.height+6
s.save(sys.argv[1],quality=85)" sheets/2026-12-27/${C}_zall.jpg $fl
echo sheets/2026-12-27/${C}_zall.jpg
