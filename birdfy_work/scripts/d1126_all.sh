#!/bin/sh
# d1126: HHMMSS -> one 4 fps sheet of the whole clip, 12 cols, 200 px, crop y 100-1200
W=/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work
/usr/local/bin/python3 -I $W/scripts/sheet.py $W/raw_clips/2026-11-26_$1.mp4 $W/sheets/2026-11-26/${1}_all4.jpg --start 0 --end 30 --fps 4 --cols 12 --width 200 --crop ${2:-0,100,2304,1100} 2>/dev/null | sed 's|.*/||'
