#!/bin/zsh
# usage: d1218_all.sh HHMMSS [HHMMSS...]  -> 4 fps sheets in 15 s chunks (a, b)
cd /Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work
for C in "$@"; do
  D=$(grep "2026-12-18_$C.mp4" manifest.csv | cut -d, -f6)
  scripts/d1218_s.sh $C a 0 14.99 4 6 320
  if (( D > 15.0 )); then scripts/d1218_s.sh $C b 15 30 4 6 320; fi
done
