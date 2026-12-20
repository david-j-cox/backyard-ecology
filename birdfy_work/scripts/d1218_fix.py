"""Edit fields of one row in scores_2026-12-18.csv: d1218_fix.py FILE INDIVIDUAL < JSON-dict-of-fields"""
import csv, json, sys
OUT = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/scores/scores_2026-12-18.csv"
f, ind = sys.argv[1], sys.argv[2]
upd = json.load(sys.stdin)
rows = list(csv.DictReader(open(OUT, newline="")))
cols = list(rows[0].keys())
n = 0
for r in rows:
    if r["file"] == f and r["individual"] == ind:
        r.update({k: str(v) for k, v in upd.items()}); n += 1
assert n == 1, n
with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(rows)
print("fixed", f, ind, list(upd))
