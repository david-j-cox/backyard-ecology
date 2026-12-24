"""Record one clip: JSON list of rows on stdin. Each row may have L/R/G interval lists [[a,b],...] (inclusive 4 fps frame times).
Side times are derived from the intervals; intervals saved to d1222_frames.json; rows appended via d1222_add.py logic."""
import json, sys, subprocess, os
FR = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/scripts/d1222_frames.json"
def frames(iv):
    s = set()
    for a, b in iv:
        n = round((b - a) / 0.25)
        s |= {round(a + 0.25 * k, 2) for k in range(n + 1)}
    return s
rows = json.load(sys.stdin)
store = json.load(open(FR)) if os.path.exists(FR) else {}
out = []
for r in rows:
    if r.get("individual", 0) != 0:
        L, R, G = frames(r.pop("L", [])), frames(r.pop("R", [])), frames(r.pop("G", []))
        assert not (L & R), "overlap"
        assert G <= (L | R), "guessed outside"
        r["left_time_s"] = f"{len(L)*0.25:.2f}"; r["right_time_s"] = f"{len(R)*0.25:.2f}"; r["guessed_time_s"] = f"{len(G)*0.25:.2f}"
        store[f'{r["file"]}|{r["individual"]}'] = {"L": sorted(L), "R": sorted(R), "G": sorted(G)}
    if "birdfy_label" not in r:
        import csv
        for m in csv.DictReader(open("/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/manifest.csv")):
            if m["file"] == r["file"]: r["birdfy_label"] = m["birdfy_label"]
    out.append(r)
p = subprocess.run(["/usr/local/bin/python3", "-I", os.path.join(os.path.dirname(FR), "d1222_add.py")], input=json.dumps(out), text=True, capture_output=True)
print(p.stdout, p.stderr)
if p.returncode == 0:
    json.dump(store, open(FR, "w"), indent=0)
