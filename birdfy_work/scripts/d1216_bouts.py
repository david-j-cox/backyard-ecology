"""Print evenly spaced peck-time estimates for bouts: args like 0.5-3.5:7 6.25-9.25:8 ..."""
import sys
out = []
for a in sys.argv[1:]:
    rng, n = a.split(":"); s, e = map(float, rng.split("-")); n = int(n)
    out += [round(s + (e - s) * (i + 0.5) / n, 2) for i in range(n)]
print(len(out)); print(";".join(f"{t:g}" for t in out))
