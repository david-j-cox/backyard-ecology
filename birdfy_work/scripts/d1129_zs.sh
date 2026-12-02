#!/bin/sh
# d1129: HHMMSS TAG START END CROP [WIDTH] [COLS] -> 15 fps small-tile zoom sheet
W=/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work
/usr/local/bin/python3 -I $W/scripts/sheet.py $W/raw_clips/2026-11-29_$1.mp4 $W/sheets/2026-11-29/${1}_z$2.jpg --start $3 --end $4 --fps 15 --cols ${7:-15} --width ${6:-160} --crop $5 | sed 's|.*/||'
