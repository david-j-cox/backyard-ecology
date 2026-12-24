"""Check scores_2026-12-21.csv: coverage vs manifest, peck_times format/count, and side time re-derived from saved 4 fps frame segments."""
import csv, json, collections, re
W = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
rows = list(csv.DictReader(open(W + "/scores/scores_2026-12-21.csv", newline="")))
man = [r["file"] for r in csv.DictReader(open(W + "/manifest.csv", newline="")) if r["date"] == "2026-12-21"]
segs = json.load(open(W + "/sheets/2026-12-21/d1221_frames.json"))
files = {r["file"] for r in rows}
print("manifest", len(man), "scored clips", len(files), "missing", set(man) - files, "extra", files - set(man))
bad = 0
for r in rows:
    k = f'{r["file"]}#{r["individual"]}'
    if r["individual"] == "0": continue
    frames = set()
    for t0, t1, s, g in segs[k]:
        n = round((t1 - t0) / 0.25) + 1
        fs = {round(t0 * 4) + i for i in range(n)}
        if fs & frames: print("overlap", k); bad += 1
        frames |= fs
    tot = float(r["left_time_s"]) + float(r["right_time_s"])
    if abs(tot - len(frames) * 0.25) > 1e-9: print("time mismatch", k, tot, len(frames)); bad += 1
    pt = r["peck_times_s"]
    if pt and not re.fullmatch(r"\d+(\.\d+)?(;\d+(\.\d+)?)*", pt): print("bad peck fmt", k, pt); bad += 1
    if "Squirrel" in r["species"]:
        if r["left_pecks"] or r["right_pecks"] or pt: print("squirrel pecks", k); bad += 1
    else:
        n = len(pt.split(";")) if pt else 0
        if n != int(r["left_pecks"]) + int(r["right_pecks"]): print("peck count", k); bad += 1
print("rows", len(rows), "problems", bad)
print(collections.Counter(r["species"] for r in rows))
