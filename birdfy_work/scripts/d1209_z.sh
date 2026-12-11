#!/bin/zsh
# usage: d1209_z.sh HHMMSS CROP S1-E1 [S2-E2 ...]  -> 15 fps zoom windows stacked into sheets/2026-12-09/HHMMSS_z.jpg
cd /Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work
C=$1; CR=$2; shift 2; outs=(); i=0
for w in $@; do
  s=${w%-*}; e=${w#*-}
  /usr/local/bin/python3 -I scripts/sheet.py raw_clips/2026-12-09_$C.mp4 sheets/2026-12-09/${C}_zw$i.jpg --start $s --end $e --fps 15 --cols 12 --width 200 --crop $CR >/dev/null
  outs+=(sheets/2026-12-09/${C}_zw$i.jpg); i=$((i+1))
done
/usr/local/bin/python3 -I scripts/d1207_stack.py sheets/2026-12-09/${C}_z.jpg $outs
rm $outs
