#!/bin/sh
# d1203: HHMMSS TAG CROP WIDTH COLS WIN1 WIN2 ... (WIN = start:end) -> 15 fps zooms stacked into one sheet
W=/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work
S=$W/sheets/2026-12-03
c=$1; t=$2; cr=$3; wd=$4; co=$5; shift 5; i=0; L=""
for w in "$@"; do i=$((i+1))
  /usr/local/bin/python3 -I $W/scripts/sheet.py $W/raw_clips/2026-12-03_$c.mp4 $S/${c}_${t}$i.jpg --start ${w%:*} --end ${w#*:} --fps 15 --cols $co --width $wd --crop $cr >/dev/null
  L="$L $S/${c}_${t}$i.jpg"
done
/usr/local/bin/python3 -I $W/scripts/d1203_stack.py $S/${c}_${t}.jpg $L
