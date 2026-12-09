"""Append rows (JSON list of dicts on stdin) to scores/scores_2026-12-08.csv; skip files already present."""
import csv, json, os, sys
OUT = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/scores/scores_2026-12-08.csv"
COLS = ["file","individual","species","sex_if_known","left_pecks","right_pecks","peck_range","confidence",
        "peck_times_s","left_time_s","right_time_s","guessed_time_s","time_censored","time_note","seed_check",
        "notes","birdfy_label"]
rows = json.load(sys.stdin)
have = set()
if os.path.exists(OUT):
    have = {r["file"] for r in csv.DictReader(open(OUT, newline=""))}
new = not os.path.exists(OUT)
with open(OUT, "a", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    if new:
        w.writeheader()
    files = {r["file"] for r in rows}
    if files & have:
        sys.exit(f"already present: {files & have}")
    for r in rows:
        w.writerow({c: r.get(c, "") for c in COLS})
print("wrote", len(rows))
