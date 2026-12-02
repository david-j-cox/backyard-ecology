#!/bin/sh
# d1130: CLIP OUTTAG tag1 tag2 ... -> stack sheets/2026-11-30/CLIP_z<tag>.jpg into CLIP_<OUTTAG>.jpg
W=/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work; S=$W/sheets/2026-11-30
c=$1; o=$2; shift 2; a=""; for t in "$@"; do a="$a $S/${c}_z$t.jpg"; done
/usr/local/bin/python3 -I $W/scripts/d1130_stack.py $S/${c}_$o.jpg $a
