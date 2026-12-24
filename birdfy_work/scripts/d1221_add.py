"""Append rows (JSON list of dicts on stdin) to scores/scores_2026-12-21.csv; skip files already present.
Each animal row may carry "segs": [[t0, t1, "L"|"R", guessed(0/1)], ...] in 4 fps frame times (inclusive).
L = feeder left (image-right), R = feeder right (image-left). Times are derived from segs and segs are saved
to sheets/2026-12-21/d1221_frames.json for the check script."""
import csv, json, os, sys
W = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
OUT = W + "/scores/scores_2026-12-21.csv"
SEGF = W + "/sheets/2026-12-21/d1221_frames.json"
COLS = ["file","individual","species","sex_if_known","left_pecks","right_pecks","peck_range","confidence",
        "peck_times_s","left_time_s","right_time_s","guessed_time_s","time_censored","time_note","seed_check",
        "notes","birdfy_label"]
man = {r["file"]: r["birdfy_label"] for r in csv.DictReader(open(W + "/manifest.csv", newline=""))}
rows = json.load(sys.stdin)
have = set()
if os.path.exists(OUT):
    have = {r["file"] for r in csv.DictReader(open(OUT, newline=""))}
files = {r["file"] for r in rows}
if files & have:
    sys.exit(f"already present: {files & have}")
segdb = json.load(open(SEGF)) if os.path.exists(SEGF) else {}
for r in rows:
    r["birdfy_label"] = man[r["file"]]
    if "segs" in r:
        L = R = G = 0
        for t0, t1, s, g in r["segs"]:
            n = round((t1 - t0) / 0.25) + 1
            assert n > 0 and s in "LR"
            if s == "L": L += n
            else: R += n
            if g: G += n
        r["left_time_s"], r["right_time_s"], r["guessed_time_s"] = L * 0.25, R * 0.25, G * 0.25
        segdb[f'{r["file"]}#{r["individual"]}'] = r.pop("segs")
    if r.get("peck_times_s"):
        pt = [x for x in str(r["peck_times_s"]).split(";") if x]
        assert all(float(x) >= 0 for x in pt)
        if r.get("left_pecks", "") != "" or r.get("right_pecks", "") != "":
            assert len(pt) == int(r.get("left_pecks") or 0) + int(r.get("right_pecks") or 0), r["file"]
new = not os.path.exists(OUT)
with open(OUT, "a", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    if new:
        w.writeheader()
    for r in rows:
        w.writerow({c: r.get(c, "") for c in COLS})
json.dump(segdb, open(SEGF, "w"), indent=0)
print("wrote", len(rows), [(r["individual"], r.get("left_time_s"), r.get("right_time_s"), r.get("guessed_time_s")) for r in rows])
