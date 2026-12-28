"""Check scores_2026-12-26.csv: coverage, side-time = 4 fps frame count x 0.25 (re-derived from the frame log), pecks vs peck_times."""
import csv, json, re
W = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
rows = list(csv.DictReader(open(W + "/scores/scores_2026-12-26.csv", newline="")))
man = [l.split(",")[0] for l in open(W + "/manifest.csv") if ",2026-12-26," in l]
log = {}
for l in open(W + "/sheets/2026-12-26/d1226_frames.jsonl"):
    d = json.loads(l); log[(d["file"], str(d["individual"]))] = d["segs"]
bad = 0
assert set(man) == {r["file"] for r in rows}, "coverage"
for r in rows:
    k = (r["file"], r["individual"])
    segs = log.get(k)
    if segs is None:
        print("no frame log", k); bad += 1; continue
    fr = set(); il = ir = g = 0
    for t0, t1, side, gu in segs:
        for i in range(round(t0 * 4), round(t1 * 4) + 1):
            assert i not in fr; fr.add(i)
            il += side == "IL"; ir += side == "IR"; g += gu
    L, R, G = float(r["left_time_s"]), float(r["right_time_s"]), float(r["guessed_time_s"])
    ok = abs(L + R - len(fr) * 0.25) < 1e-9 and L == ir * 0.25 and R == il * 0.25 and G == g * 0.25 and G <= L + R
    pt = r["peck_times_s"]
    if pt and not re.fullmatch(r"\d+(\.\d+)?(;\d+(\.\d+)?)*", pt):
        print("bad peck_times", k, pt); ok = False
    n = len(pt.split(";")) if pt else 0
    if "Squirrel" in r["species"]:
        ok &= r["left_pecks"] == r["right_pecks"] == "" and pt == ""
    else:
        ok &= int(r["left_pecks"]) + int(r["right_pecks"]) == n
    if not ok:
        print("FAIL", k, L, R, G, len(fr), il, ir, g, n); bad += 1
print(len(man), "clips,", len(rows), "rows,", "failures:", bad)
