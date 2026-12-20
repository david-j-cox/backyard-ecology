"""Sanity checks on scores/scores_2026-12-17.csv. Re-derives on-feeder 4 fps frame counts from the saved
segments (sheets/2026-12-17/segs.json) and checks left_time_s + right_time_s == frames x 0.25."""
import csv, json, collections
W = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
rows = list(csv.DictReader(open(W + "/scores/scores_2026-12-17.csv", newline="")))
man = [r for r in csv.DictReader(open(W + "/manifest.csv", newline="")) if r["date"] == "2026-12-17"]
segs = json.load(open(W + "/sheets/2026-12-17/segs.json"))
dur = {m["file"]: float(m["dur_s"]) for m in man}
have = {r["file"] for r in rows}
print("manifest", len(man), "clips scored", len(have), "missing", {m["file"] for m in man} - have, "extra", have - set(dur))
print("rows", len(rows), "animal rows", sum(r["individual"] != "0" for r in rows))
bad = 0
keys = set()
for r in rows:
    k = f'{r["file"]}#{r["individual"]}'
    if k in keys: print("DUP", k); bad += 1
    keys.add(k)
    if r["individual"] == "0":
        continue
    frames = {}
    for part in [p.strip() for p in segs[k].split(";") if p.strip()]:
        rng, side = part.split()
        a, b = (rng.split("-") if "-" in rng else (rng, rng))
        for i in range(round(float(a) * 4), round(float(b) * 4) + 1):
            if i in frames: print("OVERLAP", k, i / 4); bad += 1
            frames[i] = side
    n = len(frames)
    L, R, G = float(r["left_time_s"]), float(r["right_time_s"]), float(r["guessed_time_s"])
    nl = sum(s.endswith("ir") for s in frames.values()); nr = sum(s.endswith("il") for s in frames.values())
    ng = sum(s.startswith("g") for s in frames.values())
    if abs(L + R - n * 0.25) > 1e-9 or abs(L - nl * 0.25) > 1e-9 or abs(R - nr * 0.25) > 1e-9 or abs(G - ng * 0.25) > 1e-9:
        print("TIME MISMATCH", k, L, R, G, n); bad += 1
    if max(frames) / 4 > dur[r["file"]]:
        print("PAST END", k, max(frames) / 4, dur[r["file"]]); bad += 1
    c = r["time_censored"]; st = 0 in frames; en = (max(frames) / 4) > dur[r["file"]] - 0.75
    exp = "both" if st and en else "start" if st else "end" if en else ""
    if c != exp: print("CENSOR?", k, c, exp, max(frames) / 4, dur[r["file"]])
    mammal = "Squirrel" in r["species"]
    if mammal:
        if r["left_pecks"] or r["right_pecks"] or r["peck_times_s"]: print("MAMMAL PECKS", k); bad += 1
        continue
    pt = r["peck_times_s"]
    if pt.startswith("L:"):
        l, rr = pt.split("|"); nlp = len([x for x in l[2:].split(";") if x.strip()]); nrp = len([x for x in rr.strip()[2:].split(";") if x.strip()])
    else:
        n_ = len([x for x in pt.split(";") if x.strip()])
        nlp, nrp = (n_, 0) if int(r["left_pecks"]) and not int(r["right_pecks"]) else (0, n_)
    if (nlp, nrp) != (int(r["left_pecks"]), int(r["right_pecks"])):
        print("PECK LIST vs COUNT", k, (nlp, nrp), r["left_pecks"], r["right_pecks"])
print("problems", bad)
print(collections.Counter(r["species"] for r in rows if r["individual"] != "0"))
