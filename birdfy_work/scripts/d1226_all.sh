#!/bin/zsh
# make 4 fps sheets in 10 s chunks for every 2026-12-26 clip: sheets/2026-12-26/HHMMSS_aN.jpg
cd /Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work
for f in raw_clips/2026-12-26_*.mp4; do
  c=${${f:t:r}#2026-12-26_}
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $f)
  s=0; n=0
  while (( s < d )); do
    e=$(( s + 10 )); 
    [[ -f sheets/2026-12-26/${c}_a$n.jpg ]] || /usr/local/bin/python3 -I scripts/sheet.py $f sheets/2026-12-26/${c}_a$n.jpg --start $s --end $e --fps 4 --cols 6 --width 320 >/dev/null
    s=$e; n=$((n+1))
  done
done
