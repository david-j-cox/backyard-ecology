"""Append rows (JSON list of dicts on stdin) to scores/scores_2026-12-24.csv; skip files already present.
Each row may carry "_on": list of [t0, t1] (inclusive, 4 fps grid) on-feeder spans; saved to d1224_frames.json."""
import csv, json, os, sys
B = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
OUT = B + "/scores/scores_2026-12-24.csv"
FJ = B + "/scripts/d1224_frames.json"
COLS = ["file","individual","species","sex_if_known","left_pecks","right_pecks","peck_range","confidence",
        "peck_times_s","left_time_s","right_time_s","guessed_time_s","time_censored","time_note","seed_check",
        "notes","birdfy_label"]
rows = json.load(sys.stdin)
have = set()
if os.path.exists(OUT):
    have = {r["file"] for r in csv.DictReader(open(OUT, newline=""))}
files = {r["file"] for r in rows}
if files & have:
    sys.exit(f"already present: {files & have}")
fr = json.load(open(FJ)) if os.path.exists(FJ) else {}
for r in rows:
    if "_on" in r:
        fr[f'{r["file"]}#{r["individual"]}'] = r["_on"]
json.dump(fr, open(FJ, "w"), indent=0)
new = not os.path.exists(OUT)
with open(OUT, "a", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    if new:
        w.writeheader()
    for r in rows:
        w.writerow({c: r.get(c, "") for c in COLS})
print("wrote", len(rows))
