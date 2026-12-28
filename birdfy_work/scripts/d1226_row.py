"""Build 2026-12-26 rows from frame segments, log segments, then append via d1226_add.py.
stdin: JSON list of row dicts; each may have "segs": [[t0, t1, "IL"|"IR", guessed(0/1)], ...]
(times in s on the 4 fps grid, inclusive; IL = image-left = feeder RIGHT, IR = image-right = feeder LEFT).
"""
import json, sys, subprocess
W = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
LOG = W + "/sheets/2026-12-26/d1226_frames.jsonl"
rows = json.load(sys.stdin)
out = []
for r in rows:
    segs = r.pop("segs", None)
    if segs is not None:
        fr = {"IL": set(), "IR": set()}; g = set()
        for t0, t1, side, gu in segs:
            a, b = round(t0 * 4), round(t1 * 4)
            for k in range(a, b + 1):
                if k in fr["IL"] or k in fr["IR"]:
                    sys.exit(f"overlap at {k/4} in {r['file']} ind {r['individual']}")
                fr[side].add(k)
                if gu: g.add(k)
        r["right_time_s"] = len(fr["IL"]) * 0.25
        r["left_time_s"] = len(fr["IR"]) * 0.25
        r["guessed_time_s"] = len(g) * 0.25
        with open(LOG, "a") as f:
            f.write(json.dumps({"file": r["file"], "individual": r["individual"], "segs": segs}) + "\n")
    out.append(r)
p = subprocess.run(["/usr/local/bin/python3", "-I", W + "/scripts/d1226_add.py"], input=json.dumps(out), text=True)
for r in out:
    print(r["file"], r["individual"], r.get("species"), "L", r.get("left_time_s"), "R", r.get("right_time_s"), "G", r.get("guessed_time_s"))
sys.exit(p.returncode)
