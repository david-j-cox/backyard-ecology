#!/bin/sh
# d1201: CLIP OUTTAG tag1 tag2 ... -> stack sheets/2026-12-01/CLIP_z<tag>.jpg into CLIP_<OUTTAG>.jpg
W=/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work; S=$W/sheets/2026-12-01
c=$1; o=$2; shift 2; a=""; for t in "$@"; do a="$a $S/${c}_z$t.jpg"; done
/usr/local/bin/python3 -I $W/scripts/d1201_stack.py $S/${c}_$o.jpg $a
