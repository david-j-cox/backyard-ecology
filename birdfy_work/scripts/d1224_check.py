"""Check scores_2026-12-24.csv: manifest coverage, columns, peck_times format, and
left+right == on-feeder 4 fps frame count x 0.25 (frames re-derived from d1224_frames.json spans)."""
import csv, json, re, collections
B = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
COLS = ["file","individual","species","sex_if_known","left_pecks","right_pecks","peck_range","confidence",
        "peck_times_s","left_time_s","right_time_s","guessed_time_s","time_censored","time_note","seed_check",
        "notes","birdfy_label"]
rows = list(csv.DictReader(open(f"{B}/scores/scores_2026-12-24.csv", newline="")))
assert list(rows[0].keys()) == COLS, "column order"
man = [r for r in csv.DictReader(open(f"{B}/manifest.csv", newline="")) if r["date"] == "2026-12-24"]
mf = {r["file"] for r in man}; sf = {r["file"] for r in rows}
print("manifest clips", len(mf), "scored clips", len(sf), "missing", mf - sf, "extra", sf - mf)
fr = json.load(open(f"{B}/scripts/d1224_frames.json"))
bad = 0
for r in rows:
    k = f'{r["file"]}#{r["individual"]}'
    if r["individual"] == "0":
        continue
    spans = fr[k]
    n = sum(round((b - a) / 0.25) + 1 for a, b in spans)
    L, R, G = float(r["left_time_s"]), float(r["right_time_s"]), float(r["guessed_time_s"])
    ok = abs(L + R - n * 0.25) < 1e-9 and G <= L + R + 1e-9
    pt = r["peck_times_s"]
    fmt = pt == "" or re.fullmatch(r"\d+(\.\d+)?(;\d+(\.\d+)?)*", pt) is not None
    npk = len(pt.split(";")) if pt else 0
    lp = int(r["left_pecks"] or 0); rp = int(r["right_pecks"] or 0)
    pk_ok = npk == lp + rp
    mammal = "Squirrel" in r["species"]
    if mammal:
        pk_ok = pk_ok and r["left_pecks"] == "" and r["right_pecks"] == "" and pt == ""
    if not (ok and fmt and pk_ok):
        bad += 1
    print(f'{k:28s} frames={n:3d} x0.25={n*0.25:6.2f} L+R={L+R:6.2f} G={G:5.2f} time_ok={ok} times_fmt={fmt} pecks_ok={pk_ok}')
print("rows", len(rows), "problems", bad)
print(collections.Counter(r["species"] for r in rows if r["individual"] != "0"))
