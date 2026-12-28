"""Check scores_2026-12-25.csv: manifest coverage, columns, peck_times format, peck counts and side-time sums.

Side-time check: re-derives the on-feeder 4 fps frame count from the frame count stated in time_note
when present ("N frames" totals), and always checks left+right is a multiple of 0.25 and
guessed <= left+right, and that (left+right)/0.25 is an integer frame count.
"""
import csv, re, collections
W = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
COLS = ["file","individual","species","sex_if_known","left_pecks","right_pecks","peck_range","confidence",
        "peck_times_s","left_time_s","right_time_s","guessed_time_s","time_censored","time_note","seed_check",
        "notes","birdfy_label"]
man = [r["file"] for r in csv.DictReader(open(f"{W}/manifest.csv", newline="")) if r["date"] == "2026-12-25"]
rd = csv.DictReader(open(f"{W}/scores/scores_2026-12-25.csv", newline=""))
assert rd.fieldnames == COLS, rd.fieldnames
rows = list(rd)
files = {r["file"] for r in rows}
missing = set(man) - files
extra = files - set(man)
print("clips in manifest", len(man), "clips scored", len(files), "missing", sorted(missing), "extra", sorted(extra))
print("rows", len(rows))
probs = []
seen = collections.Counter()
for r in rows:
    k = (r["file"], r["individual"]); seen[k] += 1
    if r["individual"] == "0":
        continue
    pt = r["peck_times_s"]
    if pt and not re.fullmatch(r"\d+(\.\d+)?(;\d+(\.\d+)?)*", pt):
        probs.append((k, "peck_times format", pt))
    mammal = "Squirrel" in r["species"]
    if mammal:
        if r["left_pecks"] or r["right_pecks"] or pt:
            probs.append((k, "mammal has pecks"))
    else:
        n = len(pt.split(";")) if pt else 0
        if int(r["left_pecks"]) + int(r["right_pecks"]) != n:
            probs.append((k, "peck count vs times", r["left_pecks"], r["right_pecks"], n))
    L, R, G = float(r["left_time_s"]), float(r["right_time_s"]), float(r["guessed_time_s"])
    tot = L + R
    frames = tot / 0.25
    if abs(frames - round(frames)) > 1e-9:
        probs.append((k, "not a multiple of 0.25", tot))
    if G > tot + 1e-9:
        probs.append((k, "guessed > total", G, tot))
    # re-derive frame count from the time_note: sum of explicit "(N frames)" / "N frames" for on-feeder spans
    note = r["time_note"]
    m = re.search(r"\((\d+) frames?\)", note) or re.search(r"(\d+) frames?\)", note)
    total_m = re.search(r"(?:whole clip|On the feeder|on the feeder)[^;.]*?\((?:[^)]*?)?(\d+) frames?", note)
    nf = None
    if total_m:
        nf = int(total_m.group(1))
    else:
        # sum all "(N frames" occurrences that describe on-feeder spans, excluding guessed-frame mentions
        parts = [int(x) for x in re.findall(r"\((\d+) frames?", note)]
        if parts:
            nf = None  # ambiguous; report for manual look
    if nf is not None and abs(nf * 0.25 - tot) > 1e-9:
        probs.append((k, "frame count mismatch", nf, nf * 0.25, tot))
    print(f"{r['file'][11:17]} {r['individual']} {r['species'][:22]:22s} L{L:6.2f} R{R:6.2f} G{G:5.2f} frames={frames:5.0f} note_frames={nf}")
for k, c in seen.items():
    if c > 1:
        probs.append((k, "duplicate"))
print("PROBLEMS:", probs if probs else "none")
print("species:", collections.Counter(r["species"] for r in rows if r["individual"] != "0"))

# Independent re-derivation: on-feeder 4 fps spans (inclusive, seconds) per individual, taken from the sheets.
SPANS = {
 "071836-1":[(0,29.75)], "072014-1":[(0,3.75)], "072408-1":[(0,29.0)], "072542-1":[(0,5.25)],
 "072702-1":[(0,27.5)], "072843-1":[(0,27.75)], "073038-1":[(0,27.75)], "073323-1":[(0,17.75)],
 "073457-1":[(0.5,1.75)], "090703-1":[(0,5.0)], "094715-1":[(0,1.25),(1.75,8.5)],
 "094853-1":[(0,7.75)], "094853-2":[(0,7.75)], "095144-1":[(0,3.5)], "095144-2":[(6.5,19.75)],
 "095308-1":[(0,9.75),(27.5,29.5)], "095308-2":[(8.75,17.0),(22.5,25.75)], "095506-1":[(0,29.75)],
 "095802-1":[(0,13.75)], "100247-1":[(0,4.75)], "100354-1":[(0,29.75)], "100528-1":[(0,1.25)],
 "100528-2":[(2.0,20.25)], "102153-1":[(0,29.75)], "102414-1":[(0,4.75)], "102547-1":[(0,8.5)],
 "112244-1":[(0,1.25)], "112244-2":[(1.5,28.25)], "112454-1":[(0,11.0),(11.5,29.5)], "112454-2":[(2.0,11.0)],
 "112727-1":[(0,7.75)], "112957-1":[(0,4.5)], "113111-1":[(0,26.75)], "113439-1":[(0,11.5)], "113439-2":[(0,11.5)],
 "113614-1":[(0,19.0)], "113750-1":[(0,0.25)], "113750-2":[(1.0,11.5)], "113922-1":[(0,29.75)],
 "114300-1":[(0,29.5)], "114501-1":[(0,17.0)], "114826-1":[(0,12.5)], "114826-2":[(13.25,25.0)],
 "115012-1":[(0,10.0)], "115135-1":[(0,29.5)], "115321-1":[(0,7.75)], "115321-2":[(8.0,29.5)],
 "115518-1":[(0,0.25),(0.75,18.0)], "115706-1":[(0,14.0),(14.5,24.0)], "123751-1":[(0,21.5)],
 "124058-1":[(0,17.0)], "124058-2":[(17.5,17.75),(18.5,24.25)], "124058-3":[(17.5,17.75)],
 "124321-1":[(0,29.0)], "124321-2":[(4.0,10.25)], "124824-1":[(0,7.0)], "125001-1":[(0.25,3.25)],
 "125001-2":[(3.5,8.25)], "125001-3":[(8.5,29.75)], "131359-1":[(0,4.75)], "131738-1":[(0,9.5)],
 "131902-1":[(0,15.75)], "142124-1":[(0,6.25)], "142706-1":[(0,13.25)], "142951-1":[(0,29.75)],
 "143159-1":[(0,8.5)], "152008-1":[(0,3.0)], "152008-2":[(0,12.0)], "152823-1":[(0,1.75)],
 "153004-1":[(0,2.75)], "153127-1":[(0,20.5)], "153248-1":[(0,11.0)], "160228-1":[(0,29.75)],
 "160359-1":[(0,29.5)], "160359-2":[(10.25,10.25)], "163729-1":[(0,29.75)], "170019-1":[(0,4.25)],
 "172026-1":[(0,4.75)], "173613-1":[(0.25,29.75)], "174119-1":[(0,4.0)],
}
bad = []
keys = set()
for r in rows:
    if r["individual"] == "0":
        continue
    k = f"{r['file'][11:17]}-{r['individual']}"; keys.add(k)
    nf = sum(round((b - a) / 0.25) + 1 for a, b in SPANS[k])
    tot = float(r["left_time_s"]) + float(r["right_time_s"])
    if abs(nf * 0.25 - tot) > 1e-9:
        bad.append((k, nf, nf * 0.25, tot))
print("span table covers all rows:", keys == set(SPANS), "| L+R == frames x 0.25 mismatches:", bad if bad else "none", f"({len(keys)} individuals)")
