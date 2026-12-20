"""Check scores_2026-12-18.csv: manifest coverage, pecks vs times, and side time re-derived from the
saved 4 fps frame specs (sheets/2026-12-18/d1218_frames.json): left+right == on-feeder frames x 0.25."""
import csv, json, collections
B = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
rows = list(csv.DictReader(open(B + "/scores/scores_2026-12-18.csv", newline="")))
fj = json.load(open(B + "/sheets/2026-12-18/d1218_frames.json"))
man = [r["file"] for r in csv.DictReader(open(B + "/manifest.csv")) if r["date"] == "2026-12-18"]
files = {r["file"] for r in rows}
print("clips", len(man), "covered", len(files & set(man)), "missing", sorted(set(man) - files), "extra", sorted(files - set(man)))
print("rows", len(rows), "animal rows", sum(r["individual"] != "0" for r in rows))
bad = 0
for r in rows:
    if r["individual"] == "0":
        continue
    spec = fj[f'{r["file"]}#{r["individual"]}']
    ts = []
    for seg in spec.split(","):
        rng, side = seg.split(":")
        a, b = (rng.split("-") if "-" in rng else (rng, rng))
        ts += [(n, side) for n in range(round(float(a) * 4), round(float(b) * 4) + 1)]
    n = len(ts); assert n == len({t for t, _ in ts})
    L, R, G = float(r["left_time_s"]), float(r["right_time_s"]), float(r["guessed_time_s"])
    nl = sum(s[0] == "L" for _, s in ts); nr = sum(s[0] == "R" for _, s in ts); ng = sum(s.endswith("g") for _, s in ts)
    ok = abs(L + R - n * 0.25) < 1e-9 and abs(L - nl * .25) < 1e-9 and abs(R - nr * .25) < 1e-9 and abs(G - ng * .25) < 1e-9 and G <= L + R
    if not ok:
        bad += 1; print("TIME MISMATCH", r["file"], r["individual"], L, R, G, n)
    times = [t for t in r["peck_times_s"].split(";") if t]
    if int(r["left_pecks"]) + int(r["right_pecks"]) != len(times):
        bad += 1; print("PECK MISMATCH", r["file"], r["individual"])
    if r["species"] == "Eastern Gray Squirrel" and (r["left_pecks"] or r["right_pecks"]):
        bad += 1; print("squirrel pecks", r["file"])
print("problems", bad)
print(collections.Counter(r["species"] for r in rows if r["individual"] != "0"))
