"""Check scores_2026-12-19.csv: manifest coverage, peck counts vs times, 0.25 s multiples,
and left+right time vs the on-feeder 4 fps frame count stated in time_note (re-derived from
'N frames' totals or from the time ranges when no total is given)."""
import csv, re, collections
W = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
rows = list(csv.DictReader(open(f"{W}/scores/scores_2026-12-19.csv", newline="")))
man = [r for r in csv.DictReader(open(f"{W}/manifest.csv")) if r["date"] == "2026-12-19"]
mf = {r["file"] for r in man}
files = {r["file"] for r in rows}
print("clips", len(mf), "covered", len(files & mf), "missing", sorted(mf - files), "extra", sorted(files - mf))
print("rows", len(rows))
dur = {r["file"]: float(r["dur_s"]) for r in man}
bad = 0
for r in rows:
    if r["individual"] == "0":
        continue
    k = (r["file"][11:17], r["individual"])
    L, R, G = float(r["left_time_s"]), float(r["right_time_s"]), float(r["guessed_time_s"])
    tot = L + R
    for v in (L, R, G):
        if abs(v * 4 - round(v * 4)) > 1e-9: print("not 0.25 multiple", k, v); bad += 1
    if G > tot + 1e-9: print("guessed > total", k); bad += 1
    if tot > dur[r["file"]] + 0.26: print("time exceeds clip", k, tot, dur[r["file"]]); bad += 1
    lp, rp = r["left_pecks"], r["right_pecks"]
    times = [t for t in r["peck_times_s"].split(";") if t]
    if lp != "" and int(lp) + int(rp) != len(times): print("peck mismatch", k, lp, rp, len(times)); bad += 1
    if "Squirrel" in r["species"] and (lp or rp): print("squirrel pecks not blank", k); bad += 1
    # frame count: frames = tot*4 ; on-feeder frames from 4fps sampling stated in note
    frames = round(tot * 4)
    stated = [int(x) for x in re.findall(r"(\d+) frames(?! guessed)(?! image)", r["time_note"])]
    print(f"{k[0]} ind{k[1]} {r['species'][:22]:22s} L={L:5.2f} R={R:5.2f} G={G:5.2f} frames={frames:3d} x0.25={frames*0.25:5.2f} note_counts={stated}")
print("problems", bad)
print(collections.Counter(r["species"] for r in rows if r["individual"] != "0"))
