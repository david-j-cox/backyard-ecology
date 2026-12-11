#!/bin/zsh
# usage: d1209_all4.sh  -> 4 fps sheets in 10 s chunks for every 2026-12-09 clip
cd /Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work
for f in raw_clips/2026-12-09_*.mp4; do
  C=${${f:t:r}#2026-12-09_}
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $f)
  s=0; i=0
  while (( s < d )); do
    e=$(( s + 10 )); [[ -f sheets/2026-12-09/${C}_a$i.jpg ]] || /usr/local/bin/python3 -I scripts/sheet.py $f sheets/2026-12-09/${C}_a$i.jpg --start $s --end $e --fps 4 --cols 8 --width 300 >/dev/null
    s=$e; i=$((i+1))
  done
done
echo done
