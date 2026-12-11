"""Check scores_2026-12-09.csv: every manifest clip present, columns, time sums, peck counts vs peck_times."""
import csv, collections
W = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
man = [r["file"] for r in csv.DictReader(open(f"{W}/manifest.csv")) if r["date"] == "2026-12-09"]
rows = list(csv.DictReader(open(f"{W}/scores/scores_2026-12-09.csv", newline="")))
files = {r["file"] for r in rows}
print("manifest clips", len(man), "scored clips", len(files), "rows", len(rows))
print("missing", set(man) - files, "extra", files - set(man))
dup = collections.Counter((r["file"], r["individual"]) for r in rows)
print("dup keys", [k for k, v in dup.items() if v > 1])
for r in rows:
    if r["individual"] == "0":
        continue
    L, R, G = float(r["left_time_s"]), float(r["right_time_s"]), float(r["guessed_time_s"])
    tot = L + R
    if abs(tot * 4 - round(tot * 4)) > 1e-9 or G > tot + 1e-9:
        print("TIME", r["file"], r["individual"], L, R, G)
    sq = r["species"] == "Eastern Gray Squirrel"
    if sq and (r["left_pecks"] or r["right_pecks"]):
        print("SQUIRREL PECKS", r["file"])
    if not sq:
        n = int(r["left_pecks"]) + int(r["right_pecks"])
        nt = len([t for t in r["peck_times_s"].split(";") if t])
        if n != nt:
            print("PECK/TIMES", r["file"], r["individual"], n, nt)
print(collections.Counter(r["species"] or "(none)" for r in rows))
