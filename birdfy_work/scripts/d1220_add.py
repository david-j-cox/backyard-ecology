"""Append rows (JSON list of dicts on stdin) to scores/scores_2026-12-20.csv; skip files already present.
Each animal row may carry _on (list of [t0,t1] 4 fps on-feeder spans, inclusive) and _L (spans with head
image-right = feeder left); these go to sheets/2026-12-20/d1220_frames.json for the check script."""
import csv, json, os, sys
W = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
OUT = W + "/scores/scores_2026-12-20.csv"
FR = W + "/sheets/2026-12-20/d1220_frames.json"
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
fr = json.load(open(FR)) if os.path.exists(FR) else {}
for r in rows:
    if str(r["individual"]) != "0":
        def n(sp): return sum(round((b - a) * 4) + 1 for a, b in sp)
        on, L = r.get("_on", []), r.get("_L", [])
        nL = n(L); nR = n(on) - nL
        r["left_time_s"] = nL * 0.25; r["right_time_s"] = nR * 0.25
        fr[f'{r["file"]}#{r["individual"]}'] = {"on": on, "L": L}
new = not os.path.exists(OUT)
with open(OUT, "a", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    if new:
        w.writeheader()
    for r in rows:
        w.writerow({c: r.get(c, "") for c in COLS})
json.dump(fr, open(FR, "w"), indent=0)
print("wrote", len(rows), [(r["individual"], r.get("left_time_s"), r.get("right_time_s")) for r in rows])
