"""Normalize peck_times_s written as 'L:a;b | R:c' to a plain sorted 'a;b;c' list.
Side counts stay in left_pecks/right_pecks. Usage: norm_peck_times.py scores/scores_DATE.csv ..."""
import csv, re, sys
for f in sys.argv[1:]:
    rows = list(csv.DictReader(open(f, newline='')))
    hdr = open(f).readline().strip().split(',')
    n = 0
    for r in rows:
        p = r['peck_times_s']
        if re.search(r'[LR]:|\|', p):
            vals = [float(x) for x in re.findall(r'\d+(?:\.\d+)?', p)]
            cnt = int(r['left_pecks'] or 0) + int(r['right_pecks'] or 0)
            assert len(vals) == cnt, (f, r['file'], r['individual'], len(vals), cnt)
            r['peck_times_s'] = ';'.join(f'{v:g}' if v != int(v) else f'{v:.1f}' for v in sorted(vals))
            n += 1
    with open(f, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=hdr); w.writeheader(); w.writerows(rows)
    print(f, 'normalized', n)
