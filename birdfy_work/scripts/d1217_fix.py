"""Align wren peck counts with their listed dip times (count every dip rule)."""
import csv
P = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/scores/scores_2026-12-17.csv"
rows = list(csv.DictReader(open(P, newline=""))); cols = list(rows[0].keys())
for r in rows:
    if r["file"] in ("2026-12-17_093409.mp4", "2026-12-17_135018.mp4"):
        r["right_pecks"] = "19"; r["peck_range"] = "14-22"
        r["notes"] = r["notes"].replace(" (19 listed; count given as the middle, 16)", "").replace(
            "; 19 dip times listed, count given as the middle of the range (16) because some quick bouts may be single digs", "; 19 dips listed (some quick bouts may be single digs, hence the range)")
with open(P, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
