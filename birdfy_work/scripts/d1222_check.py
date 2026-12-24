"""Check scores_2026-12-22.csv: every manifest clip present, columns, peck_times format/count, and side-time = on-feeder 4 fps frames x 0.25 (re-derived from d1222_frames.json)."""
import csv, json, re, collections
W = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
COLS = ["file","individual","species","sex_if_known","left_pecks","right_pecks","peck_range","confidence","peck_times_s","left_time_s","right_time_s","guessed_time_s","time_censored","time_note","seed_check","notes","birdfy_label"]
rows = list(csv.DictReader(open(f"{W}/scores/scores_2026-12-22.csv", newline="")))
assert list(rows[0].keys()) == COLS
man = [m["file"] for m in csv.DictReader(open(f"{W}/manifest.csv")) if m["date"] == "2026-12-22"]
fr = json.load(open(f"{W}/scripts/d1222_frames.json"))
files = {r["file"] for r in rows}
print("manifest clips", len(man), "missing", set(man) - files, "extra", files - set(man))
bad = 0; sp = collections.Counter()
seen = set()
for r in rows:
    k = (r["file"], r["individual"]); assert k not in seen, k; seen.add(k)
    if r["individual"] == "0": continue
    sp[r["species"]] += 1
    f = fr[f'{r["file"]}|{r["individual"]}']
    n = len(set(f["L"]) | set(f["R"]))
    assert not set(f["L"]) & set(f["R"])
    lt, rt, gt = float(r["left_time_s"]), float(r["right_time_s"]), float(r["guessed_time_s"])
    ok = abs(lt + rt - n * 0.25) < 1e-9 and abs(lt - len(f["L"])*0.25) < 1e-9 and abs(rt - len(f["R"])*0.25) < 1e-9 and gt <= lt + rt
    # frame times must be on the 0.25 grid
    ok &= all(abs(t*4 - round(t*4)) < 1e-6 for t in f["L"] + f["R"])
    pt = r["peck_times_s"]
    if pt:
        ok &= bool(re.fullmatch(r"\d+(\.\d+)?(;\d+(\.\d+)?)*", pt))
    mammal = "Squirrel" in r["species"]
    if mammal:
        ok &= r["left_pecks"] == r["right_pecks"] == "" and pt == ""
    else:
        np_ = int(r["left_pecks"]) + int(r["right_pecks"])
        ok &= (len(pt.split(";")) if pt else 0) == np_
    if not ok:
        bad += 1; print("BAD", k, lt, rt, n, pt, r["left_pecks"], r["right_pecks"])
print("rows", len(rows), "individual rows", sum(sp.values()), "bad", bad)
print(dict(sp))
