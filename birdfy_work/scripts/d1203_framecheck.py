"""d1203: for rows censored 'both', compare left+right time with the 4 fps frame count of the whole clip."""
import csv, math
dur = {r["file"]: float(r["dur_s"]) for r in csv.DictReader(open("manifest.csv"))}
for d in ("2026-12-02", "2026-12-03"):
    for r in csv.DictReader(open(f"scores/scores_{d}.csv")):
        if r["individual"] == "0": continue
        t = float(r["left_time_s"]) + float(r["right_time_s"]); g = float(r["guessed_time_s"])
        n = math.ceil(dur[r["file"]] * 4 - 1e-6) if dur[r["file"]] * 4 % 1 > 0.05 else int(dur[r["file"]] * 4)
        flag = "" if r["time_censored"] != "both" or abs(t - n * 0.25) < 0.01 else f"  <-- both-censored but frames={n}"
        if g > t: flag += "  guessed>total"
        print(r["file"], r["individual"], t, flag)
