"""Running interrater reliability (IOA) tally: Claude's first scoring vs David's review.

usage: python irr_tally.py

Reads every review record and writes
  ioa/irr_ledger.csv   one row per clip x individual x field (ours, david)
  ioa/irr_summary.md   agreement by field, overall and by peck-rule period

Review records: every ioa*/david_review_<date>*.csv, found automatically:
  - field-level exports from review.html (clip, date, individual, status,
    field, ours, david, comment); rows with status "pending" were not reviewed
  - clip-level "all confirmed" records (page, clip, date, status), where
    David agreed with every value; ours = david = the values in the score file

Measures (the usual behavior-analytic IOA):
  species             exact agreement
  pecks (counts)      exact agreement, and mean count-per-clip IOA
                      (smaller / larger; 1 when both are 0)
  side time (seconds) mean count-per-clip IOA, mean absolute difference,
                      share within 1 s
Peck rule period: clips before 2026-11-24 were scored under the original
peck rule; from 2026-11-24 on, every dip toward the tray counts.
"""
import csv
from pathlib import Path
from statistics import mean

W = Path(__file__).resolve().parent.parent
FIELDS = ["species", "left_pecks", "right_pecks", "left_time_s", "right_time_s"]
def find_reviews():
    """Every saved review: ioa*/david_review_<reviewed-on>[_suffix].csv, oldest first."""
    out = []
    for p in sorted(W.glob("ioa*/david_review_*.csv"), key=lambda p: p.stem.split("_")[2]):
        header = open(p).readline().strip().split(",")
        kind = "fields" if "field" in header else "confirmed"
        out.append((str(p.relative_to(W)), kind, p.stem.split("_")[2]))
    return out


REVIEWS = find_reviews()
RULE_CHANGE = "2026-11-24"


def score_rows():
    out = {}
    for p in (W / "scores").glob("scores_*.csv"):
        for r in csv.DictReader(open(p)):
            if r["individual"] not in ("", "0"):
                out.setdefault(r["file"], []).append(r)
    return out


def ledger():
    scores = score_rows()
    rows = []
    for path, kind, when in REVIEWS:
        p = W / path
        if not p.exists():
            raise SystemExit(f"missing review record {path}")
        recs = list(csv.DictReader(open(p)))
        if kind == "fields":
            for r in recs:
                if r["status"] == "pending":
                    continue
                david = r["david"] if r["david"] != "" else r["ours"]
                rows.append({"clip": r["clip"], "date": r["date"], "individual": r["individual"], "field": r["field"],
                             "ours": r["ours"], "david": david, "reviewed_on": when, "source": path})
        else:
            for r in recs:
                for s in scores.get(r["clip"], []):
                    for f in FIELDS:
                        rows.append({"clip": r["clip"], "date": r["date"], "individual": s["individual"], "field": f,
                                     "ours": s[f], "david": s[f], "reviewed_on": when, "source": path})
    return rows


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def ioa(a, b):
    return 1.0 if a == b == 0 else min(a, b) / max(a, b)


def summarize(rows):
    def block(sub):
        lines = []
        clips = {(r["clip"], r["individual"]) for r in sub}
        lines.append(f"{len({r['clip'] for r in sub})} clips, {len(clips)} animals")
        lines.append("")
        lines.append("| Field | N | Exact agreement | Mean IOA | Notes |")
        lines.append("|---|---|---|---|---|")
        for f in FIELDS:
            fr = [r for r in sub if r["field"] == f]
            if not fr:
                continue
            exact = mean(r["ours"].strip().lower() == r["david"].strip().lower() for r in fr)
            if f == "species":
                lines.append(f"| {f} | {len(fr)} | {exact:.1%} | | |")
                continue
            pairs = [(num(r["ours"]), num(r["david"])) for r in fr]
            pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
            if not pairs:
                lines.append(f"| {f} | {len(fr)} | {exact:.1%} | | squirrel rows, pecks blank |")
                continue
            m_ioa = mean(ioa(a, b) for a, b in pairs)
            if f.endswith("pecks"):
                so, sd = sum(a for a, _ in pairs), sum(b for _, b in pairs)
                note = f"totals ours {so:g}, David {sd:g} ({so / sd:.0%} of David's)" if sd else ""
            else:
                mad = mean(abs(a - b) for a, b in pairs)
                within = mean(abs(a - b) <= 1 for a, b in pairs)
                dp = [(0.0 if num(r["ours"]) is None and r["individual"].startswith("added") else num(r["ours"]),
                       num(r["david"])) for r in fr]
                dp = [(a, b) for a, b in dp if a is not None and b is not None]
                so, sd = sum(a for a, _ in dp), sum(b for _, b in dp)
                dur = (f"; total duration ours {so:g} s, David {sd:g} s ({so / sd:.0%} of David's, "
                       f"{min(so, sd) / max(so, sd):.1%} total-duration agreement)") if sd else ""
                note = f"mean abs diff {mad:.2f} s, {within:.0%} within 1 s{dur}"
            lines.append(f"| {f} | {len(pairs)} | {exact:.1%} | {m_ioa:.2f} | {note} |")
        return lines

    out = ["# Interrater reliability: Claude (first scorer) vs David", "",
           "Generated by scripts/irr_tally.py from the review records listed there. "
           "Mean IOA is count-per-clip agreement (smaller / larger, 1 when both are 0). "
           "Total-duration agreement compares total side time (smaller / larger), counting animals we missed as 0 s for us.", ""]
    out += ["## All reviewed clips", ""] + block(rows) + [""]
    before = [r for r in rows if r["date"] < RULE_CHANGE]
    after = [r for r in rows if r["date"] >= RULE_CHANGE]
    out += [f"## Before the peck rule change (clips before {RULE_CHANGE})", ""] + block(before) + [""]
    out += [f"## After the peck rule change (clips from {RULE_CHANGE})", ""] + block(after) + [""]
    out += ["## By review", "",
            "The 2026-12-05 record is a blanket confirmation (David agreed with every value but entered nothing "
            "field by field), so it is weaker evidence than the field-level reviews.", ""]
    for path, kind, when in REVIEWS:
        sub = [r for r in rows if r["source"] == path]
        if sub:
            out += [f"### {when} ({'field by field' if kind == 'fields' else 'blanket confirmation'}): {path}", ""] + block(sub) + [""]
    return "\n".join(out)


def main():
    rows = ledger()
    with open(W / "ioa" / "irr_ledger.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    text = summarize(rows)
    (W / "ioa" / "irr_summary.md").write_text(text + "\n")
    print(text)
    # Refresh the local IOA page (ioa/irr_dashboard.html) from the new ledger.
    import importlib.util
    spec = importlib.util.spec_from_file_location("irr_page", W / "scripts" / "irr_page.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); mod.main()


if __name__ == "__main__":
    main()
