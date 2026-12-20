"""Fix 2026-12-19_143849 individual 1 side time (14 on-feeder frames, not 13)."""
import csv
OUT = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/scores/scores_2026-12-19.csv"
rows = list(csv.DictReader(open(OUT, newline="")))
for r in rows:
    if r["file"] == "2026-12-19_143849.mp4" and r["individual"] == "1":
        r["left_time_s"] = "1.25"
        r["time_note"] = ("Image-right back rail 0-0.75 s (4 frames, head image-right). Flies to the lens at 1.0 s; 1.0 s straddling "
                          "the centre with the head out of frame (guessed image-right), then image-left near rim 1.25-3.25 s (9 frames, "
                          "head image-left; 2.0 s head on the line, guessed image-left); leaves 3.5 s. 14 frames.")
with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("fixed")
