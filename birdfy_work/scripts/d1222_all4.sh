#!/bin/zsh
# make 4 fps sheets in 10 s chunks for every 2026-12-22 clip
cd /Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work
grep '^2026-12-22_' manifest.csv | while IFS=, read f d st ct lab dur rest; do
  c=${f#2026-12-22_}; c=${c%.mp4}
  s=0; i=0
  while (( s < dur )); do
    e=$(( s + 10 )); (( e > dur )) && e=$dur
    [[ -f sheets/2026-12-22/${c}_q$i.jpg ]] || /usr/local/bin/python3 -I scripts/sheet.py raw_clips/$f sheets/2026-12-22/${c}_q$i.jpg --start $s --end $e --fps 4 --cols 8 --width 300 >/dev/null 2>&1
    s=$e; i=$((i+1))
    (( dur - s < 0.1 )) && break
  done
done
ls sheets/2026-12-22 | wc -l
