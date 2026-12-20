"""Append rows (JSON list of dicts on stdin) to scores/scores_2026-12-18.csv; skip files already present.
Each animal row carries "frames": "a-b:S[g],..." with 4 fps times (inclusive) and S = L (feeder left,
image-right) or R (feeder right, image-left), g = guessed. Side times are computed from it and the
spec is saved to sheets/2026-12-18/d1218_frames.json for the check script.
Rows may give "pk": [[t, "L"|"R"], ...] to fill pecks and peck_times_s."""
import csv, json, os, sys
B = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
OUT = B + "/scores/scores_2026-12-18.csv"
FJ = B + "/sheets/2026-12-18/d1218_frames.json"
COLS = ["file","individual","species","sex_if_known","left_pecks","right_pecks","peck_range","confidence",
        "peck_times_s","left_time_s","right_time_s","guessed_time_s","time_censored","time_note","seed_check",
        "notes","birdfy_label"]
LAB = {r["file"]: r["birdfy_label"] for r in csv.DictReader(open(B + "/manifest.csv"))}
def frames(spec):
    out = []
    for seg in [s for s in spec.split(",") if s.strip()]:
        rng, side = seg.strip().split(":")
        a, b = (rng.split("-") + [rng])[:2] if "-" in rng else (rng, rng)
        n0, n1 = round(float(a) * 4), round(float(b) * 4)
        assert n1 >= n0 and side[0] in "LR", seg
        out += [(n / 4, side) for n in range(n0, n1 + 1)]
    ts = [t for t, _ in out]
    assert len(ts) == len(set(ts)), ("overlap", spec)
    return out
rows = json.load(sys.stdin)
have = set()
if os.path.exists(OUT):
    have = {r["file"] for r in csv.DictReader(open(OUT, newline=""))}
files = {r["file"] for r in rows}
if files & have:
    sys.exit(f"already present: {files & have}")
fj = json.load(open(FJ)) if os.path.exists(FJ) else {}
for r in rows:
    r.setdefault("birdfy_label", LAB[r["file"]])
    if str(r["individual"]) == "0":
        continue
    fr = frames(r.get("frames", ""))
    r["left_time_s"] = sum(0.25 for _, s in fr if s[0] == "L")
    r["right_time_s"] = sum(0.25 for _, s in fr if s[0] == "R")
    r["guessed_time_s"] = sum(0.25 for _, s in fr if s.endswith("g"))
    fj[f'{r["file"]}#{r["individual"]}'] = r.get("frames", "")
    if "pk" in r:
        pk = sorted(r["pk"])
        r["left_pecks"] = sum(1 for _, s in pk if s == "L")
        r["right_pecks"] = sum(1 for _, s in pk if s == "R")
        r["peck_times_s"] = ";".join(f"{t:g}" for t, _ in pk)
new = not os.path.exists(OUT)
with open(OUT, "a", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    if new:
        w.writeheader()
    for r in rows:
        w.writerow({c: r.get(c, "") for c in COLS})
json.dump(fj, open(FJ, "w"), indent=0)
print("wrote", len(rows), [(r["individual"], r.get("left_time_s"), r.get("right_time_s"), r.get("guessed_time_s")) for r in rows])
