"""d1126: replace the peck fields of 2026-11-26_104743 after a 15 fps cropped recount; other rows untouched."""
import csv
P = "scores/scores_2026-11-26.csv"
rows = list(csv.DictReader(open(P, newline="")))
cols = list(rows[0].keys())
times = [0.07, 0.45, 0.67, 2.05, 2.4, 3.5, 3.95, 4.4, 4.7, 5.3, 5.9, 6.8, 7.2, 9.65, 10.0, 10.35, 10.7, 10.95, 11.75, 12.4]
new = dict(
    left_pecks=str(len(times)), right_pecks="0", peck_range="16-24", confidence="medium",
    peck_times_s=";".join(f"{t:g}" for t in times),
    notes=("Mourning Dove (grey-buff, pale blue-grey crown, black cheek spot, black wing spots), likely the same dove as 10:44 and 10:46. "
           "Already on the image-left near rim close to the lens at 0 s. 0-12.6 s feeds by reaching its head across the line and dipping into the "
           "image-right near tray (bill landing at source x about 1150-1500, a few dips within about 5% of the line). Pecks recounted at 15 fps with a "
           "crop on the image-right tray (source 900-2000) under the 2026-11-24 dip rule: 0.07 (already head-down at the seed in the first frame), "
           "0.45 and 0.67 (two strikes in one dip), 2.05, 2.4, 3.5, 3.95, 4.4, 4.7, 5.3, 5.9, 6.8 (bill down to the near rim edge, counted as a dip "
           "toward the seed), 7.2, 9.65, 10.0, 10.35, 10.7, 10.95, 11.75 and 12.4 s. Head up between dips at 0.8-1.4, 6.13-6.6 and 7.3-9.2 s. "
           "Not counted: 1.47-1.73 s and 3.0-3.27 s, where the head hangs with the bill pointing down but stops at rim level before the next real dip "
           "(possible extra strikes, in the range), and possible second strikes inside the 5.4-5.75 and 11.6-12.2 s digs. The 0.45/0.67, 9.65/10.0 "
           "and 10.7/10.95 pairs may each be one continuous dig, so the range runs 16-24. 12.75 s to the end it sits upright against the lens with the "
           "head above the frame; the head never comes back down into view, so no feeding after 12.6 s. Medium confidence: most dips are clear at "
           "15 fps, but the dove is very close to the lens and strikes within a dig are hard to separate. Still on feeder at end."))
n = 0
for r in rows:
    if r["file"] == "2026-11-26_104743.mp4":
        print("before:", r["left_pecks"], r["right_pecks"], r["peck_range"], r["confidence"]); r.update(new); n += 1
assert n == 1
with open(P, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
print("after:", new["left_pecks"], new["right_pecks"], new["peck_range"], new["confidence"])
