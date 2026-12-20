#!/bin/zsh
# usage: d1213_s.sh DATE HHMMSS NAME START END FPS COLS WIDTH [CROP]
cd /Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work
D=$1; C=$2; N=$3; extra=()
[[ -n "$9" ]] && extra=(--crop $9)
mkdir -p sheets/$D
/usr/local/bin/python3 -I scripts/sheet.py raw_clips/${D}_$C.mp4 sheets/$D/${C}_$N.jpg --start $4 --end $5 --fps $6 --cols $7 --width $8 $extra
