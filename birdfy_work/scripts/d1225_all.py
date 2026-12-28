"""Make 4 fps overview sheets (10 s chunks) for every 2026-12-25 clip in the manifest."""
import csv, subprocess, os
W = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
for r in csv.DictReader(open(f"{W}/manifest.csv", newline="")):
    if r["date"] != "2026-12-25":
        continue
    c = r["file"][len("2026-12-25_"):-4]
    d = float(r["dur_s"])
    for s in (0, 10, 20):
        if s < d - 0.1:
            out = f"{W}/sheets/2026-12-25/{c}_a{s}.jpg"
            if os.path.exists(out):
                continue
            subprocess.run(["/usr/local/bin/python3", "-I", f"{W}/scripts/sheet.py", f"{W}/raw_clips/{r['file']}",
                            out, "--start", str(s), "--end", str(s + 10), "--fps", "4", "--cols", "8",
                            "--width", "288"], check=True, capture_output=True)
print("done")
