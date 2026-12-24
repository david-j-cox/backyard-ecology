"""Replace all rows for one file in scores/scores_2026-12-23.csv with rows given as JSON on stdin (keeps file order)."""
import csv, json, sys
OUT = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/scores/scores_2026-12-23.csv"
COLS = ["file","individual","species","sex_if_known","left_pecks","right_pecks","peck_range","confidence",
        "peck_times_s","left_time_s","right_time_s","guessed_time_s","time_censored","time_note","seed_check",
        "notes","birdfy_label"]
new = json.load(sys.stdin)
f = new[0]["file"]
rows = list(csv.DictReader(open(OUT, newline="")))
out, done = [], False
for r in rows:
    if r["file"] == f:
        if not done:
            out += [{c: n.get(c, "") for c in COLS} for n in new]; done = True
        continue
    out.append(r)
assert done
with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS); w.writeheader(); w.writerows(out)
print("replaced", f, len(new))
