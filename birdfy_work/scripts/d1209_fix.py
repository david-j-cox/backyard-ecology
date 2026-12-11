"""One-off fixes to scores_2026-12-09.csv (peck counts vs peck_times)."""
import csv
P = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/scores/scores_2026-12-09.csv"
rows = list(csv.DictReader(open(P, newline="")))
cols = list(rows[0].keys())
for r in rows:
    if r["file"] == "2026-12-09_094643.mp4" and r["individual"] == "2":
        r["right_pecks"] = "3"
        r["notes"] = r["notes"].replace("(counted as a second, right-side dip; range allows them as one)", "(counted as a second, right-side dip; range allows them as one). Totals: left 2 (6.3, 28.1 s), right 3 (9.6, 20.4, 28.3 s)")
    if r["file"] == "2026-12-09_152409.mp4" and r["individual"] == "1":
        r["peck_times_s"] = "0.1;1.75;3.5;4.25;5.25;11.75;12.75;14.25;16.25;20.6"
        r["notes"] = r["notes"].replace("(peck_times list 11 dip moments; 14.0 and 14.5 s may be one dig, so 10 counted, range 8-12)", "(14.0-14.5 s treated as one dig, so 10 counted, range 8-12)")
with open(P, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
print("fixed")
