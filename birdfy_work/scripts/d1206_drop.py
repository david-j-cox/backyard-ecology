"""Remove all rows for one file from scores/scores_2026-12-06.csv (to re-score it)."""
import csv, sys
OUT = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/scores/scores_2026-12-06.csv"
f = sys.argv[1]
rows = list(csv.DictReader(open(OUT, newline="")))
cols = next(csv.reader(open(OUT, newline="")))
keep = [r for r in rows if r["file"] != f]
with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(keep)
print("dropped", len(rows) - len(keep))
