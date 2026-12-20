"""Append rows (JSON list of dicts on stdin) to scores/scores_2026-12-17.csv; skip files already present.
Each animal row has "segs": on-feeder 4 fps frames as "a-b SIDE; t SIDE; ..." where SIDE is the IMAGE side
(il = image-left -> right_time_s, ir = image-right -> left_time_s; prefix g = guessed). Times inclusive on a 0.25 grid.
Side times are computed from segs; segs are saved to sheets/2026-12-17/segs.json for the check script."""
import csv, json, os, sys
W = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
OUT = W + "/scores/scores_2026-12-17.csv"
SEG = W + "/sheets/2026-12-17/segs.json"
COLS = ["file","individual","species","sex_if_known","left_pecks","right_pecks","peck_range","confidence",
        "peck_times_s","left_time_s","right_time_s","guessed_time_s","time_censored","time_note","seed_check",
        "notes","birdfy_label"]
def frames(segs):
    out = {}
    for part in [p.strip() for p in segs.split(";") if p.strip()]:
        rng, side = part.split()
        a, b = (rng.split("-") + [rng])[:2] if "-" in rng else (rng, rng)
        a, b = round(float(a) * 4), round(float(b) * 4)
        assert side in ("il", "ir", "gil", "gir"), part
        for k in range(a, b + 1):
            assert k not in out, f"dup frame {k/4} in {segs}"
            out[k] = side
    return out
def fmt(x):
    return ("%.2f" % x).rstrip("0").rstrip(".")
rows = json.load(sys.stdin)
have = set()
if os.path.exists(OUT):
    have = {r["file"] for r in csv.DictReader(open(OUT, newline=""))}
files = {r["file"] for r in rows}
if files & have:
    sys.exit(f"already present: {files & have}")
segdb = json.load(open(SEG)) if os.path.exists(SEG) else {}
for r in rows:
    if str(r["individual"]) != "0":
        fr = frames(r["segs"])
        r["right_time_s"] = fmt(0.25 * sum(1 for s in fr.values() if s.endswith("il")))
        r["left_time_s"] = fmt(0.25 * sum(1 for s in fr.values() if s.endswith("ir")))
        r["guessed_time_s"] = fmt(0.25 * sum(1 for s in fr.values() if s.startswith("g")))
        segdb[f'{r["file"]}#{r["individual"]}'] = r["segs"]
        print(r["file"], r["individual"], "L", r["left_time_s"], "R", r["right_time_s"], "G", r["guessed_time_s"], "frames", len(fr))
new = not os.path.exists(OUT)
with open(OUT, "a", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    if new:
        w.writeheader()
    for r in rows:
        w.writerow({c: r.get(c, "") for c in COLS})
json.dump(segdb, open(SEG, "w"), indent=0)
print("wrote", len(rows))
