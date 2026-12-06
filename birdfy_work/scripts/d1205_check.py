import csv, subprocess
W = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
man = [r for r in csv.DictReader(open(W + "/manifest.csv")) if r["date"] == "2026-12-05"]
rows = list(csv.DictReader(open(W + "/scores/scores_2026-12-05.csv", newline="")))
hdr_ref = next(csv.reader(open(W + "/scores/scores_2026-12-04.csv")))
hdr = next(csv.reader(open(W + "/scores/scores_2026-12-05.csv")))
print("header match:", hdr == hdr_ref)
files = {r["file"] for r in rows}
print("missing:", [m["file"] for m in man if m["file"] not in files])
mammals = {"Eastern Gray Squirrel"}
for r in rows:
    if r["individual"] == "0":
        continue
    tot = float(r["left_time_s"]) + float(r["right_time_s"])
    times = [t for t in r["peck_times_s"].split(";") if t]
    np = int(r["left_pecks"] or 0) + int(r["right_pecks"] or 0)
    lo, hi = map(int, r["peck_range"].split("-")) if r["peck_range"] else (None, None)
    ok_rng = lo is None or lo <= np <= hi
    mam = r["species"] in mammals and (r["left_pecks"] or r["right_pecks"])
    print(r["file"], r["individual"], r["species"], "time", tot, "frames", tot / 0.25,
          "pecks", np, "times", len(times), "OK" if len(times) == np and ok_rng and not mam else "BAD",
          "guessed<=tot", float(r["guessed_time_s"]) <= tot)
