#!/bin/zsh
# usage: d1216_4.sh HHMMSS  -> 4 fps overview sheets in 15 s chunks (a, b)
cd /Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work
C=$1
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 raw_clips/2026-12-16_$C.mp4)
/usr/local/bin/python3 -I scripts/sheet.py raw_clips/2026-12-16_$C.mp4 sheets/2026-12-16/${C}_a.jpg --start 0 --end 15 --fps 4 --cols 6 --width 330
if (( D > 15.05 )); then
/usr/local/bin/python3 -I scripts/sheet.py raw_clips/2026-12-16_$C.mp4 sheets/2026-12-16/${C}_b.jpg --start 15 --end 30 --fps 4 --cols 6 --width 330
fi
