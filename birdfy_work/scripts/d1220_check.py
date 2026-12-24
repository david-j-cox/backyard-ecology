"""Check scores_2026-12-20.csv: every manifest clip present, columns, peck_times format/count,
and left+right time == on-feeder 4 fps frames x 0.25 re-derived from the recorded frame spans."""
import csv, json, re, collections
W = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
rows = list(csv.DictReader(open(W + "/scores/scores_2026-12-20.csv", newline="")))
man = [r["file"] for r in csv.DictReader(open(W + "/manifest.csv")) if r["date"] == "2026-12-20"]
fr = json.load(open(W + "/sheets/2026-12-20/d1220_frames.json"))
bad = []
files = {r["file"] for r in rows}
print("clips in manifest", len(man), "clips scored", len(files), "rows", len(rows))
for f in man:
    if f not in files: bad.append("missing " + f)
for f in files - set(man): bad.append("extra " + f)
dup = collections.Counter((r["file"], r["individual"]) for r in rows)
bad += [f"dup {k}" for k, v in dup.items() if v > 1]
tally = collections.Counter()
for r in rows:
    k = f'{r["file"]}#{r["individual"]}'
    if r["individual"] == "0":
        continue
    tally[r["species"]] += 1
    sp = fr[k]
    n = sum(round((b - a) * 4) + 1 for a, b in sp["on"])
    nL = sum(round((b - a) * 4) + 1 for a, b in sp["L"])
    # every L span must be inside an on span
    for a, b in sp["L"]:
        if not any(x <= a and b <= y for x, y in sp["on"]): bad.append(f"{k} L span outside on")
    lt, rt, g = float(r["left_time_s"]), float(r["right_time_s"]), float(r["guessed_time_s"])
    if abs(lt + rt - n * 0.25) > 1e-9: bad.append(f"{k} L+R {lt+rt} != {n}*0.25")
    if abs(lt - nL * 0.25) > 1e-9: bad.append(f"{k} left mismatch")
    if g > lt + rt + 1e-9: bad.append(f"{k} guessed > total")
    pt = r["peck_times_s"]
    if r["species"] == "Eastern Gray Squirrel":
        if r["left_pecks"] or r["right_pecks"] or pt: bad.append(f"{k} squirrel pecks not blank")
        continue
    if pt and not re.fullmatch(r"\d+(\.\d+)?(;\d+(\.\d+)?)*", pt): bad.append(f"{k} bad peck_times {pt}")
    np_ = len(pt.split(";")) if pt else 0
    if np_ != int(r["left_pecks"]) + int(r["right_pecks"]): bad.append(f"{k} peck count {np_} vs L{r['left_pecks']} R{r['right_pecks']}")
print("species rows:", dict(tally))
print("individual-0 rows:", sum(r["individual"] == "0" for r in rows))
print("problems:", bad or "none")
