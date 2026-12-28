"""Re-derive on-feeder 4 fps frame counts for 2026-12-27 from the scored intervals and check the CSV."""
import csv, re
OUT = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work/scores/scores_2026-12-27.csv"
# (file suffix, individual): list of inclusive on-feeder intervals in seconds (4 fps frame times)
ON = {
 ("074333",1):[(0,29.0)], ("074506",1):[(0,11.25)], ("074648",1):[(0,29.75)], ("074848",1):[(0,8.25)],
 ("074958",1):[(0,9.0)], ("075113",1):[(0,26.25)], ("075244",1):[(0,29.75)], ("075421",1):[(0,28.75)],
 ("082223",1):[(0,2.5)], ("082223",2):[(7.25,7.5)], ("082434",1):[(0,4.75)], ("082724",1):[(0,2.0)],
 ("090003",1):[(0,4.5)], ("090153",1):[(0.25,3.5)], ("091949",1):[(0,3.5)], ("093948",1):[(0,9.25)],
 ("094100",1):[(0,13.25)], ("101015",1):[(0,1.25)], ("101625",1):[(0,16.0)],
 ("115846",1):[(0,2.25)], ("115846",2):[(4.25,4.75)], ("120057",1):[(0,4.5)], ("120057",2):[(7.0,9.0)],
 ("120230",1):[(0,2.75)], ("120425",1):[(0,1.75)], ("142605",1):[(0,1.5)], ("143834",1):[(0,22.25)],
 ("144307",1):[(0,18.0)], ("150658",1):[(0,7.0)], ("160620",1):[(0,4.75)], ("165835",1):[(0,26.25)],
 ("170214",1):[(0,29.75)], ("170428",1):[(0,29.75)], ("171838",1):[(0,29.75)], ("172343",1):[(0,29.75)],
 ("172851",1):[(0,29.5)], ("173029",1):[(0,1.0),(1.5,1.5)], ("173500",1):[(0,29.5)], ("173637",1):[(0,29.5)],
 ("174121",1):[(0,17.75)],
}
def nframes(iv): return sum(int(round((e-s)/0.25))+1 for s,e in iv)
bad = 0; seen = set()
for r in csv.DictReader(open(OUT, newline="")):
    key = (r["file"][11:17], int(r["individual"]))
    if key[1] == 0:
        assert all(r[c] == "" for c in ("left_time_s","right_time_s","left_pecks","right_pecks")), key
        continue
    seen.add(key)
    n = nframes(ON[key]); lt, rt, g = float(r["left_time_s"]), float(r["right_time_s"]), float(r["guessed_time_s"])
    ok = abs(lt + rt - n*0.25) < 1e-9 and g <= lt + rt + 1e-9
    pt = r["peck_times_s"]
    if "Squirrel" in r["species"]:
        ok &= r["left_pecks"] == r["right_pecks"] == pt == ""
    else:
        ok &= pt == "" or re.fullmatch(r"\d+(\.\d+)?(;\d+(\.\d+)?)*", pt) is not None
        ok &= int(r["left_pecks"]) + int(r["right_pecks"]) == (len(pt.split(";")) if pt else 0)
    print(f"{key[0]} #{key[1]} frames={n} x0.25={n*0.25:6.2f} L+R={lt+rt:6.2f} {'OK' if ok else 'MISMATCH'}")
    bad += not ok
missing = set(ON) - seen
print("individuals:", len(seen), "mismatches:", bad, "missing:", missing)
