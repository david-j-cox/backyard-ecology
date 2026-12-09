"""One-off text fix for the 2026-12-07_065236 row in scores/scores_2026-12-07.csv."""
import csv
OUT = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/scores/scores_2026-12-07.csv"
rows = list(csv.DictReader(open(OUT, newline="")))
cols = list(rows[0].keys())
for r in rows:
    if r["file"] == "2026-12-07_065236.mp4":
        r["seed_check"] = ("Pre-dawn, night infrared (greyscale). Near tray along the bottom edge heaped with pale pieces "
                           "on both sides; daylight at 06:54 shows these are dried mealworms (a fresh mealworm-heavy fill; "
                           "see 06:54). Types not fully distinguishable in infrared.")
        r["notes"] = r["notes"].replace(
            " Second possible dip not seen; range allows one missed dip in the wing-blur frames.",
            " Range allows one dip hidden in the wing-blur frames.")
with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
print("fixed")
