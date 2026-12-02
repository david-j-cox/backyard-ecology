"""d1128: merge scores/parts/scores_2026-11-28_p*.csv into scores/scores_2026-11-28.csv in manifest order."""
import csv, glob
COLS = open("scores/scores_2026-11-14.csv").readline().strip().split(",")
rows = []
for p in sorted(glob.glob("scores/parts/scores_2026-11-28_p*.csv")):
    rows += list(csv.DictReader(open(p, newline="")))
order = [r["file"] for r in csv.DictReader(open("manifest.csv")) if r["date"] == "2026-11-28"]
rows.sort(key=lambda r: (order.index(r["file"]), int(r["individual"])))
with open("scores/scores_2026-11-28.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
print(len(rows), "rows")
