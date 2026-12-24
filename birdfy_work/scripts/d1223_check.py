"""Check scores_2026-12-23.csv: manifest coverage, peck_times format/count, and side time vs on-feeder 4 fps frame counts."""
import csv, re
W = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
rows = list(csv.DictReader(open(f"{W}/scores/scores_2026-12-23.csv", newline="")))
man = [r["file"] for r in csv.DictReader(open(f"{W}/manifest.csv", newline="")) if r["date"] == "2026-12-23"]
# on-feeder intervals (inclusive, seconds on the 4 fps grid) per (clip, individual), from the 4 fps sheets
IV = {
 ("075454",1):[(0,1.25)], ("095705",1):[(0,17)], ("095705",2):[(17.25,17.5),(19.25,22.75),(24.75,27.25)],
 ("095855",1):[(0,1.75),(2,2.25)], ("103052",1):[(0,19.75)], ("103222",1):[(0,4.75)],
 ("111121",1):[(0,1.5)], ("111121",2):[(4,5.25),(8.25,9)], ("111548",1):[(0,4.5)], ("111548",2):[(7,9),(12.75,15.75)],
 ("111823",1):[(0,10.75)], ("111934",1):[(0,2.5),(2.75,3)], ("113349",1):[(0,29.5)],
 ("113540",1):[(0,29.75)], ("113540",2):[(0,29.75)], ("122638",1):[(0,26.5)],
 ("123310",1):[(0,19.75)], ("123310",2):[(10.25,10.25)], ("123502",1):[(0,15)],
 ("123644",1):[(0,23),(23.5,23.5)], ("123644",2):[(23.25,23.5),(24,28)], ("132615",1):[(0,4.75)],
 ("132723",1):[(0,18),(18.75,19)], ("132723",2):[(20.75,22.25),(25,27.5)], ("132920",1):[(0,16.75)],
 ("133053",1):[(0,8.75)], ("133327",1):[(0,7.75)], ("133327",2):[(8,11.75)], ("133327",3):[(16,16.5)],
 ("134333",1):[(0,24.25)], ("142948",1):[(0,12.5)], ("145244",1):[(0,29.25)], ("145449",1):[(0,29.5)],
 ("145623",1):[(0,29.5)], ("145805",1):[(0,1.5)], ("150458",1):[(0.25,3.5),(4,5)], ("150735",1):[(0,2.75),(3,6.5)],
 ("154530",1):[(0,16.25)], ("154852",1):[(0,1.75),(2,8)], ("155323",1):[(0,10.75)],
 ("173141",1):[(0,9.25)], ("173301",1):[(0,13)], ("173524",1):[(0,10.5)], ("173636",1):[(0,29.75)],
 ("173825",1):[(0,20.75)], ("174000",1):[(0,12.75)], ("174114",1):[(0,4.75)],
}
bad = 0
files = {r["file"] for r in rows}
miss = [f for f in man if f not in files]; extra = files - set(man)
print("manifest clips", len(man), "scored clips", len(files), "rows", len(rows), "missing", miss, "extra", extra)
for r in rows:
    k = (r["file"].split("_")[1][:6], int(r["individual"]))
    if k[1] == 0: continue
    n = sum(int(round((b - a) * 4)) + 1 for a, b in IV[k])
    tot = float(r["left_time_s"]) + float(r["right_time_s"])
    g = float(r["guessed_time_s"])
    pt = r["peck_times_s"]
    if pt and not re.fullmatch(r"\d+(\.\d+)?(;\d+(\.\d+)?)*", pt): print("BAD peck_times", k, pt); bad += 1
    mammal = "Squirrel" in r["species"]
    if mammal:
        if r["left_pecks"] or r["right_pecks"] or pt: print("mammal pecks not blank", k); bad += 1
    else:
        npk = int(r["left_pecks"]) + int(r["right_pecks"])
        if npk != (len(pt.split(";")) if pt else 0): print("peck count mismatch", k, npk, pt); bad += 1
    if abs(tot - n * 0.25) > 1e-9 or g > tot + 1e-9: print("TIME MISMATCH", k, tot, n * 0.25, g); bad += 1
print("problems:", bad)
