"""Update fields of one row in scores_2026-12-16.csv. stdin JSON: {"file":..,"individual":..,"set":{col:val}}"""
import csv, json, sys
P = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/scores/scores_2026-12-16.csv"
req = json.load(sys.stdin)
rows = list(csv.DictReader(open(P, newline=""))); cols = list(rows[0].keys()); n = 0
for r in rows:
    if r["file"] == req["file"] and r["individual"] == str(req["individual"]):
        r.update({k: str(v) for k, v in req["set"].items()}); n += 1
assert n == 1, n
with open(P, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
print("fixed", n)
