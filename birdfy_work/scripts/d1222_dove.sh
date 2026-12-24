#!/bin/zsh
# usage: d1222_dove.sh HHMMSS  -> 6 fps half-frame sheets (L = image-left half, R = image-right half), 15 s per sheet
cd /Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work
C=$1
for h in L R; do
  [[ $h == L ]] && cr=0,0,1152,1296 || cr=1152,0,1152,1296
  for s in 0 15; do
    /usr/local/bin/python3 -I scripts/sheet.py raw_clips/2026-12-22_$C.mp4 sheets/2026-12-22/${C}_d$h$s.jpg --start $s --end $((s+15)) --fps 6 --cols 15 --width 150 --crop $cr
  done
done
