"""Fix one note and run sanity checks on scores/scores_2026-12-12.csv."""
import csv, collections
P = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/scores/scores_2026-12-12.csv"
M = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/manifest.csv"
rows = list(csv.DictReader(open(P, newline="")))
cols = list(rows[0].keys())
for r in rows:
    if r["file"] == "2026-12-12_170629.mp4":
        r["time_note"] = ("On the feeder the whole clip (0-27.25 s, 110 frames); fur fills the lens throughout and the head is never clearly visible. "
            "Guessed image-right (13 frames): 0-2.75 s (12 frames) and 18.0 s (1 frame), body moving across toward the image-right tray with the tray glimpsed at the bottom right. "
            "Guessed image-left (97 frames): the rest, body pressed flat against the lens (lens blocked; frame black, blown white or grey infrared fur), following the posture seen in the earlier daylight clips.")
with open(P, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
man = [r for r in csv.DictReader(open(M, newline="")) if r["date"] == "2026-12-12"]
have = {r["file"] for r in rows}
print("manifest", len(man), "clips in scores", len(have), "missing", {m["file"] for m in man} - have, "extra", have - {m["file"] for m in man})
dur = {m["file"]: float(m["dur_s"]) for m in man}
print("rows", len(rows))
bad = 0
for r in rows:
    if r["individual"] == "0":
        continue
    L, R, G = float(r["left_time_s"]), float(r["right_time_s"]), float(r["guessed_time_s"])
    tot = L + R
    if abs(tot / 0.25 - round(tot / 0.25)) > 1e-9 or G > tot + 1e-9 or tot > dur[r["file"]] + 0.25:
        print("TIME?", r["file"], r["individual"], L, R, G); bad += 1
    if "Squirrel" in r["species"] and (r["left_pecks"] or r["right_pecks"]):
        print("SQUIRREL PECKS", r["file"]); bad += 1
    if "Squirrel" not in r["species"]:
        pt = r["peck_times_s"]
        if pt.startswith("L:"):
            l, rr = pt.split("|"); nl = len([x for x in l[2:].split(";") if x.strip()]); nr = len([x for x in rr.strip()[2:].split(";") if x.strip()])
        else:
            nl, nr = 0, len([x for x in pt.split(";") if x.strip()])
            if int(r["left_pecks"]) and not int(r["right_pecks"]):
                nl, nr = nr, 0
        if (nl, nr) != (int(r["left_pecks"]), int(r["right_pecks"])):
            print("PECKS?", r["file"], r["individual"], nl, nr, r["left_pecks"], r["right_pecks"]); bad += 1
print("problems", bad)
print(collections.Counter(r["species"] or "(none)" for r in rows))
