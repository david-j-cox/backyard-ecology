"""One-off fix of a row in scores_2026-12-25.csv (rewrites the file with csv module)."""
import csv
P = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/scores/scores_2026-12-25.csv"
rd = csv.DictReader(open(P, newline="")); cols = rd.fieldnames; rows = list(rd)
for r in rows:
    if r["file"] == "2026-12-25_152823.mp4" and r["individual"] == "1":
        r["left_time_s"] = "1.5"
        r["time_note"] = r["time_note"].replace("(8 frames; 1.0-1.25 s hopping on the near rail)", "(8 frames)")
with open(P, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
print("fixed")
