"""Check scores_2026-12-11.csv against the manifest; optional fix of one row's right_pecks."""
import csv, sys, collections
OUT = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/scores/scores_2026-12-11.csv"
MAN = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/manifest.csv"
rows = list(csv.DictReader(open(OUT, newline="")))
if len(sys.argv) > 1 and sys.argv[1] == "fix":
    for r in rows:
        if r["file"] == "2026-12-11_121945.mp4":
            r["right_pecks"] = "11"
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
man = [r["file"] for r in csv.DictReader(open(MAN)) if r["date"] == "2026-12-11"]
files = {r["file"] for r in rows}
print("clips", len(man), "covered", len(files & set(man)), "missing", sorted(set(man) - files), "extra", sorted(files - set(man)))
print("rows", len(rows))
for r in rows:
    if r["individual"] == "0": continue
    lp = r["left_pecks"]; rp = r["right_pecks"]
    times = [t for t in r["peck_times_s"].split(";") if t]
    if lp != "" and int(lp) + int(rp) != len(times):
        print("peck mismatch", r["file"], r["individual"], lp, rp, len(times))
    for k in ("left_time_s", "right_time_s", "guessed_time_s"):
        v = float(r[k])
        if abs(v * 4 - round(v * 4)) > 1e-9: print("not 0.25 multiple", r["file"], k, v)
    if float(r["guessed_time_s"]) > float(r["left_time_s"]) + float(r["right_time_s"]) + 1e-9:
        print("guessed > total", r["file"])
print(collections.Counter(r["species"] for r in rows))
