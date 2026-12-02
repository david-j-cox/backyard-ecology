#!/bin/sh
# d1125: HHMMSS CROP WIDTH "s1-e1 s2-e2 ..." -> stacked 15 fps zoom sheet HHMMSS_zm.jpg (16 cols)
W=/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work
D=$W/sheets/2026-11-25; L=""; i=0
for win in $4; do s=${win%-*}; e=${win#*-}; i=$((i+1))
  /usr/local/bin/python3 -I $W/scripts/sheet.py $W/raw_clips/2026-11-25_$1.mp4 $D/${1}_m$i.jpg --start $s --end $e --fps 15 --cols 16 --width $3 --crop $2 >/dev/null 2>&1
  L="$L $D/${1}_m$i.jpg"; done
/usr/local/bin/python3 -I $W/scripts/d1125_stack.py $D/${1}_zm.jpg $L; rm $L
