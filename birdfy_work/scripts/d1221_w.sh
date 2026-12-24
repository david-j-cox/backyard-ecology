#!/bin/zsh
# usage: d1221_w.sh HHMMSS CROP|- WIDTH s1 e1 [s2 e2 ...] -> 15 fps sheets named p<s>
cd /Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work
C=$1; CR=$2; WD=$3; shift 3
while (( $# >= 2 )); do
  if [[ $CR == - ]]; then scripts/d1221_s.sh $C p$1 $1 $2 15 8 $WD; else scripts/d1221_s.sh $C p$1 $1 $2 15 8 $WD $CR; fi
  shift 2
done
