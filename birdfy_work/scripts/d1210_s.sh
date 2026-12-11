#!/bin/zsh
# usage: d1210_s.sh HHMMSS NAME START END FPS COLS WIDTH [CROP]
cd /Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work
C=$1; N=$2; extra=()
[[ -n "$8" ]] && extra=(--crop $8)
/usr/local/bin/python3 -I scripts/sheet.py raw_clips/2026-12-10_$C.mp4 sheets/2026-12-10/${C}_$N.jpg --start $3 --end $4 --fps $5 --cols $6 --width $7 $extra
