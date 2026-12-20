"""Checks for scores_2026-12-16.csv: coverage, side time re-derived from on-feeder 4 fps intervals, peck counts."""
import csv, collections, subprocess, re
W = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/"
rows = list(csv.DictReader(open(W + "scores/scores_2026-12-16.csv", newline="")))
man = [r for r in csv.DictReader(open(W + "manifest.csv", newline="")) if r["date"] == "2026-12-16"]
dur = {m["file"]: float(m["dur_s"]) for m in man}
def nframes(f):  # number of 4 fps samples ffmpeg produces (same sampling as sheet.py)
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", W + "raw_clips/" + f, "-vf", "fps=4", "-f", "null", "-", "-progress", "pipe:1"], capture_output=True, text=True).stdout
    return int(re.findall(r"^frame=(\d+)", out, re.M)[-1])
lastf = {f: (nframes(f) - 1) / 4 for f in dur}
# On-feeder intervals per individual, from the frame sheets (inclusive 4 fps frame times).
I = {
"065726":{1:[(0,3)],2:[(3.25,29.75)]}, "070413":{1:[(0,29.75)]}, "075118":{1:[(0,13)]}, "082241":{1:[(0,2.25)]},
"084303":{1:[(0,8.5)]}, "084439":{1:[(0,3.25)],2:[(3.5,5),(5.5,29.5)]},
"084621":{1:[(0,25.25),(25.75,29.5)],2:[(0,0.75),(1.25,1.75),(24.25,25.25)]}, "090023":{1:[(0,1.5)]},
"090128":{1:[(0,3.75)],2:[(8.5,9.25)]}, "090654":{1:[(0,2.5)]}, "091130":{1:[(0,0.25),(0.5,9)]}, "091253":{1:[(0,25)]},
"091447":{1:[(0,9.5)],2:[(10,15.5)]}, "091633":{1:[(0,29.75)]}, "092209":{1:[(0,7.75)]},
"092334":{1:[(0,0.25)],2:[(0,4.5)]}, "092500":{1:[(0,1.5)]}, "092708":{1:[(0,4.75)]},
"093624":{1:[(0,11.75)],2:[(7.25,11.75),(12.5,17.5),(17.75,29.5)]}, "093829":{1:[(0,12.5)]},
"094050":{1:[(0,0.75),(1,2),(2.5,2.5)],2:[(2.5,15.25)]}, "094622":{1:[(0,8.25)],2:[(11.5,22.25)]},
"095051":{1:[(0,7.75)]}, "095222":{1:[(0,14)]}, "095339":{1:[(0.25,10.25)],2:[(12.25,16.5),(21.25,21.75)]},
"095525":{1:[(0,3.5)]}, "095635":{1:[(0,0.25),(0.75,1.5)]}, "095818":{1:[(0,2.25)],2:[(4.75,4.75)]},
"100140":{1:[(0,29.75)]}, "100415":{1:[(0,3.25)],2:[(5.75,8.75)]},
"100554":{1:[(0,13)],2:[(13.25,19.25)],3:[(19.25,29.75)]},
"100737":{1:[(0,1.25),(1.75,8),(8.5,9)],2:[(0,1.5)],3:[(6,9.75),(10.25,11.5)]},
"100937":{1:[(0,4.75)],2:[(6.75,9)]}, "101207":{1:[(0,2.25)]}, "101604":{1:[(0,27)]}, "101952":{1:[(0,2.75)]},
"104352":{1:[(0,4.75)]}, "104616":{1:[(0,11.75)]}, "105032":{1:[(0,9),(9.5,29.75)]},
"105337":{1:[(0,9)],2:[(0,20)]}, "105504":{1:[(0,3)]}, "105942":{1:[(0,7.5)]}, "115509":{1:[(0,4.75)]},
"120155":{1:[(0,5.75),(6.75,13.25)]}, "120634":{1:[(0,23.25)]}, "121850":{1:[(0,2.75)]}, "123018":{1:[(0,6.75)]},
"123218":{1:[(0,29.75)],2:[(1.5,10),(10.5,29.75)]}, "125401":{1:[(0,1.25)]},
"125537":{1:[(0,0.25),(0.5,1.25),(1.5,1.75)]}, "125830":{1:[(0,20)]}, "130329":{1:[(0,29.75)]},
"131135":{1:[(0,1.5)]}, "131439":{1:[(0.5,1),(1.5,10.25)],2:[(0,0.25),(12,19.75)]},
"132128":{1:[(0,12.75)]}, "132245":{1:[(0,10.5)]}, "132432":{1:[(0,0),(0.5,2.5)]}, "144435":{1:[(0,2.75)]},
"144548":{1:[(0,29.5)]}, "145617":{1:[(0,29.5)]}, "150000":{1:[(0,29.75)]}, "150551":{1:[(0,4.75)]},
"152556":{1:[(0,4.75)]}, "154337":{1:[(0,19)],2:[(20,29.5)]}, "154540":{1:[(0,29.5)]}, "154713":{1:[(0,29.5)]},
"154845":{1:[(0,29.5)],2:[(3.75,5.25)]}, "155131":{1:[(0,20.5)]}, "160106":{1:[(0,15.5),(16,29.75)]},
"160306":{1:[(0,17.75)]}, "161401":{1:[(0,12.25)]}, "161649":{1:[(0,0.25)]}, "165548":{1:[(0,8.75),(9.25,29.75)]},
"170221":{1:[(0,29.5)]}, "170356":{1:[(0,29.75)]}, "170527":{1:[(0,11)]}, "170704":{1:[(0,29.75)]},
"170858":{1:[(0,10.5)]}, "171031":{1:[(0,1.25)]}, "173900":{1:[(0,8.5)]}, "174051":{1:[(0,29.75)]},
"174327":{1:[(0,11)]}, "174455":{1:[(0,29.75)]},
}
have = {r["file"] for r in rows}
print("manifest", len(man), "scored clips", len(have), "missing", sorted(set(dur) - have), "extra", sorted(have - set(dur)))
print("rows", len(rows), "individual rows", sum(r["individual"] != "0" for r in rows))
bad = 0; seen = set()
for r in rows:
    f, k = r["file"], r["individual"]
    if (f, k) in seen: print("DUP", f, k); bad += 1
    seen.add((f, k))
    if k == "0": continue
    key = f[11:17]; iv = I[key][int(k)]
    frames = set()
    for a, b in iv:
        n = round((b - a) / 0.25)
        frames |= {round(a + 0.25 * i, 2) for i in range(n + 1)}
    if max(frames) > lastf[f] + 1e-9: print("FRAME PAST END", f, k, max(frames), lastf[f]); bad += 1
    L, R, G = float(r["left_time_s"]), float(r["right_time_s"]), float(r["guessed_time_s"])
    if abs(L + R - 0.25 * len(frames)) > 1e-9:
        print("TIME MISMATCH", f, k, L, R, "frames", len(frames)); bad += 1
    if G > L + R + 1e-9: print("GUESSED > TOTAL", f, k); bad += 1
    last = lastf[f]
    cen = ("start" if 0 in frames else ""), ("end" if abs(max(frames) - last) < 1e-9 else "")
    exp = {("start","end"):"both",("start",""):"start",("","end"):"end",("",""):""}[cen]
    if exp != r["time_censored"]: print("CENSOR?", f, k, r["time_censored"], "expected", exp); bad += 1
    if "Squirrel" in r["species"]:
        if r["left_pecks"] or r["right_pecks"]: print("SQUIRREL PECKS", f); bad += 1
        continue
    pt = r["peck_times_s"]
    if pt.startswith("L:"):
        l, rr = pt.split("|")
        nl = len([x for x in l[2:].split(";") if x.strip()]); nr = len([x for x in rr.strip()[2:].split(";") if x.strip()])
    else:
        n = len([x for x in pt.split(";") if x.strip()])
        nl, nr = (n, 0) if int(r["left_pecks"]) and not int(r["right_pecks"]) else (0, n)
    if (nl, nr) != (int(r["left_pecks"]), int(r["right_pecks"])):
        print("PECK TIMES vs COUNT", f, k, (nl, nr), (r["left_pecks"], r["right_pecks"])); bad += 1
print("problems", bad)
print(collections.Counter(r["species"] or "(none)" for r in rows if r["individual"] != "0"))
