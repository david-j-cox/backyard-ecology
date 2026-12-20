"""Append rows (JSON list of dicts on stdin) to scores/scores_DATE.csv; skip files already present.
usage: d1213_add.py DATE < rows.json"""
import csv, json, os, sys
DATE = sys.argv[1]
OUT = f"/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/scores/scores_{DATE}.csv"
COLS = ["file","individual","species","sex_if_known","left_pecks","right_pecks","peck_range","confidence",
        "peck_times_s","left_time_s","right_time_s","guessed_time_s","time_censored","time_note","seed_check",
        "notes","birdfy_label"]
rows = json.load(sys.stdin)
have = set()
if os.path.exists(OUT):
    have = {r["file"] for r in csv.DictReader(open(OUT, newline=""))}
new = not os.path.exists(OUT)
files = {r["file"] for r in rows}
if files & have:
    sys.exit(f"already present: {files & have}")
assert all(f.startswith(DATE) for f in files)
with open(OUT, "a", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    if new:
        w.writeheader()
    for r in rows:
        w.writerow({c: r.get(c, "") for c in COLS})
print("wrote", len(rows))
