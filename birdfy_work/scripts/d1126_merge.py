"""d1126: merge scores/parts/scores_2026-11-26_p1..p4.csv into scores/scores_2026-11-26.csv in manifest order,
fixing part 1's seed wording (the red-orange pieces are red-skinned peanuts, checked on a full-res crop)."""
import csv
COLS = open("scores/scores_2026-11-14.csv").readline().strip().split(",")
rows = []
for p in range(1, 5):
    rows += list(csv.DictReader(open(f"scores/parts/scores_2026-11-26_p{p}.csv", newline="")))
fix = [("with orange mealworms at the front", "with red-skinned peanuts and black-and-white striped sunflower at the front"),
       ("red-orange pieces (mealworms, as on Nov 25)", "red-skinned peanuts"),
       ("red-orange pieces (mealworms)", "red-skinned peanuts"),
       ("works the seed and mealworms", "works the seed")]
for r in rows:
    for k in ("seed_check", "notes"):
        for a, b in fix:
            r[k] = r[k].replace(a, b)
        assert "mealworm" not in r[k], (r["file"], k)
order = [r["file"] for r in csv.DictReader(open("manifest.csv")) if r["date"] == "2026-11-26"]
rows.sort(key=lambda r: (order.index(r["file"]), int(r["individual"])))
with open("scores/scores_2026-11-26.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
print(len(rows), "rows")
