"""Build a local HTML page of all IOA (Claude first scorer vs David) collected so far.

usage: python irr_page.py        (irr_tally.py also runs it at the end)

Reads ioa/irr_ledger.csv (written by irr_tally.py) and writes ioa/irr_dashboard.html:
headline tiles, agreement by review (chart + table), field tables for all clips and
before/after the 2026-11-24 peck rule, and every value where the two scorers differed.
Same measures as irr_tally.py: species = exact agreement; pecks and side time = mean
count-per-clip IOA (smaller / larger, 1 when both are 0). The page is local only.
"""
import csv, json
from collections import OrderedDict
from datetime import date
from pathlib import Path
from statistics import mean

W = Path(__file__).resolve().parent.parent
FIELDS = ["species", "left_pecks", "right_pecks", "left_time_s", "right_time_s"]
LABEL = {"species": "Species", "left_pecks": "Left pecks", "right_pecks": "Right pecks",
         "left_time_s": "Left time (s)", "right_time_s": "Right time (s)"}
RULE_CHANGE = "2026-11-24"


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def ioa(a, b):
    return 1.0 if a == b == 0 else min(a, b) / max(a, b)


def same(r):
    return r["ours"].strip().lower() == r["david"].strip().lower()


def pooled_ioa(rows, suffix):
    pairs = [(num(r["ours"]), num(r["david"])) for r in rows if r["field"].endswith(suffix)]
    pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
    return (mean(ioa(a, b) for a, b in pairs), len(pairs)) if pairs else (None, 0)


def field_table(rows):
    out = []
    for f in FIELDS:
        fr = [r for r in rows if r["field"] == f]
        if not fr:
            continue
        row = {"field": LABEL[f], "n": len(fr), "exact": mean(same(r) for r in fr), "ioa": None, "note": ""}
        if f != "species":
            pairs = [(num(r["ours"]), num(r["david"])) for r in fr]
            pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
            if pairs:
                row["n"] = len(pairs)
                row["ioa"] = mean(ioa(a, b) for a, b in pairs)
                if f.endswith("pecks"):
                    so, sd = sum(a for a, _ in pairs), sum(b for _, b in pairs)
                    row["note"] = f"totals: ours {so:g}, David {sd:g}" + (f" ({so / sd:.0%} of David's)" if sd else "")
                else:
                    dp = [(dur_ours(r), num(r["david"])) for r in fr]
                    dp = [(a, b) for a, b in dp if a is not None and b is not None]
                    so, sd = sum(a for a, _ in dp), sum(b for _, b in dp)
                    row["dur"] = min(so, sd) / max(so, sd) if max(so, sd) else 1.0
                    row["note"] = (f"total duration: ours {so:g} s, David {sd:g} s"
                                   + (f" ({so / sd:.0%} of David's)" if sd else "")
                                   + f"; mean abs diff {mean(abs(a - b) for a, b in pairs):.2f} s; "
                                   f"{mean(abs(a - b) <= 1 for a, b in pairs):.0%} within 1 s")
        out.append(row)
    return out


def duration(rows):
    """Total side time (left + right) ours vs David: (agreement = smaller/larger total, ours, David)."""
    pairs = [(dur_ours(r), num(r["david"])) for r in rows if r["field"].endswith("time_s")]
    pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
    so, sd = sum(a for a, _ in pairs), sum(b for _, b in pairs)
    return ((min(so, sd) / max(so, sd) if max(so, sd) else None), so, sd)


def dur_ours(r):
    """Our side time for duration totals; an animal we missed (David's added row) counts as 0 s."""
    v = num(r["ours"])
    return 0.0 if v is None and r["individual"].startswith("added") else v


def counts(rows):
    return {"clips": len({r["clip"] for r in rows}), "animals": len({(r["clip"], r["individual"]) for r in rows})}


def main():
    rows = list(csv.DictReader(open(W / "ioa" / "irr_ledger.csv", newline="")))
    by_review = OrderedDict()
    for r in sorted(rows, key=lambda r: (r["reviewed_on"], r["source"])):
        by_review.setdefault(r["source"], []).append(r)
    reviews = []
    for src, sub in by_review.items():
        pk, _ = pooled_ioa(sub, "pecks")
        tm, _ = pooled_ioa(sub, "time_s")
        sp = [r for r in sub if r["field"] == "species"]
        dates = sorted({r["date"] for r in sub})
        reviews.append({"reviewed_on": sub[0]["reviewed_on"], "source": src,
                        "blanket": "all_confirmed" in src,
                        "clip_dates": f"{dates[0]} to {dates[-1]}" if len(dates) > 1 else dates[0],
                        **counts(sub),
                        "species": mean(same(r) for r in sp) if sp else None, "pecks": pk, "time": tm,
                        "dur": duration(sub)[0],
                        "changes": sum(not same(r) for r in sub)})
    pk, _ = pooled_ioa(rows, "pecks")
    tm, _ = pooled_ioa(rows, "time_s")
    sp = [r for r in rows if r["field"] == "species"]
    pairs = [(num(r["ours"]), num(r["david"])) for r in rows if r["field"].endswith("pecks")]
    pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
    so, sd = sum(a for a, _ in pairs), sum(b for _, b in pairs)
    data = {
        "built": date.today().isoformat(), "rule_change": RULE_CHANGE,
        "totals": {**counts(rows), "species": mean(same(r) for r in sp), "pecks": pk, "time": tm,
                   "peck_ratio": so / sd if sd else None, "peck_ours": so, "peck_david": sd,
                   "dur": duration(rows)[0], "dur_ours": duration(rows)[1], "dur_david": duration(rows)[2]},
        "reviews": reviews,
        "tables": {"all": {**counts(rows), "rows": field_table(rows)},
                   "before": {**counts([r for r in rows if r["date"] < RULE_CHANGE]),
                              "rows": field_table([r for r in rows if r["date"] < RULE_CHANGE])},
                   "after": {**counts([r for r in rows if r["date"] >= RULE_CHANGE]),
                             "rows": field_table([r for r in rows if r["date"] >= RULE_CHANGE])}},
        "diffs": [{"clip": r["clip"], "date": r["date"], "ind": r["individual"], "field": LABEL.get(r["field"], r["field"]),
                   "ours": r["ours"], "david": r["david"], "reviewed_on": r["reviewed_on"]}
                  for r in rows if not same(r)],
    }
    html = TEMPLATE.replace("__DATA__", json.dumps(data))
    out = W / "ioa" / "irr_dashboard.html"
    out.write_text(html)
    print(f"{len(reviews)} reviews, {data['totals']['clips']} clips, {len(data['diffs'])} differing values -> {out}")


TEMPLATE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Interobserver agreement: Birdfy feeder scoring</title>
<style>
.viz-root{color-scheme:light;--page:#f4f3f0;--surface-1:#fcfcfb;--border:#e2e1dc;--grid:#ecebe7;
 --text-primary:#0b0b0b;--text-secondary:#52514e;--text-muted:#77766f;
 --series-1:#2a78d6;--series-2:#eb6834;--series-3:#1baf7a;--warn-bg:#fbf5e2}
@media (prefers-color-scheme: dark){:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;--page:#121211;--surface-1:#1a1a19;
 --border:#33332f;--grid:#2a2a27;--text-primary:#f0efec;--text-secondary:#c3c2b7;--text-muted:#99988e;
 --series-1:#3987e5;--series-2:#d95926;--series-3:#199e70;--warn-bg:#3a3420}}
*{box-sizing:border-box}
body{margin:0}
.viz-root{min-height:100vh;background:var(--page);color:var(--text-primary);font:14px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Helvetica,Arial,sans-serif;padding:24px}
.wrap{max-width:1100px;margin:0 auto}
h1{font-size:22px;margin:0 0 4px}h2{font-size:16px;margin:0 0 4px}
.sub{color:var(--text-secondary);margin:0 0 18px;max-width:820px}
.tiles{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;margin-bottom:16px}
.tile,.card{background:var(--surface-1);border:1px solid var(--border);border-radius:10px;padding:14px 16px}
.tile .k{font-size:12px;color:var(--text-secondary)}.tile .v{font-size:28px;font-weight:600;margin:2px 0}.tile .d{font-size:12px;color:var(--text-muted)}
.card{margin-bottom:16px}.card .cap{color:var(--text-secondary);font-size:13px;margin:0 0 10px}
.legend{display:flex;gap:16px;font-size:12px;color:var(--text-secondary);margin:4px 0 6px;flex-wrap:wrap}
.legend i{display:inline-block;width:12px;height:2px;vertical-align:middle;margin-right:6px}
.legend .dot{display:inline-block;width:8px;height:8px;border-radius:50%;border:2px solid var(--text-muted);vertical-align:middle;margin-right:6px}
svg text{fill:var(--text-secondary);font-size:11px}
.tip{position:fixed;pointer-events:none;background:var(--surface-1);border:1px solid var(--border);border-radius:6px;padding:6px 8px;font-size:12px;box-shadow:0 2px 8px rgba(0,0,0,.12);display:none;z-index:5}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{text-align:left;padding:5px 8px;border-bottom:1px solid var(--grid)}th{color:var(--text-secondary);font-weight:600;font-size:12px}
td.num{text-align:right;font-variant-numeric:tabular-nums}
.three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.three .card{margin:0}
details summary{cursor:pointer;color:var(--text-secondary);font-size:13px;margin-top:8px}
.note{font-size:12px;color:var(--text-muted)}
@media (max-width:900px){.tiles{grid-template-columns:repeat(2,minmax(0,1fr))}.three{grid-template-columns:1fr}}
</style></head><body><div class="viz-root"><div class="wrap">
<h1>Interobserver agreement: Birdfy feeder scoring</h1>
<p class="sub" id="intro"></p>
<div class="tiles" id="tiles"></div>
<div class="card"><h2>Figure 1. IOA by session</h2>
<p class="cap">Pecks and side time: mean count-per-animal IOA, left and right pooled. Species: exact agreement. Open markers: blanket confirmation. Y axis truncated at 80%.</p>
<div class="legend" id="legend"></div>
<svg id="chart" width="100%" height="300" role="img" aria-label="Agreement by review"></svg>
<h2 style="margin-top:14px">Table 1. IOA by session</h2><div id="revtable"></div></div>
<div class="three" id="tables"></div>
<div class="card" style="margin-top:16px"><h2 id="diffh">Table 3. Disagreements</h2><p class="cap">"added": animal recorded by the reliability observer only.</p><details><summary>Show all</summary><div id="diffs"></div></details></div>
<div class="card"><h2>Method</h2><p class="cap" style="margin:0">
Primary observer: automated video scorer (Claude). Reliability observer: D. Cox, independent rescoring of a random sample of about 10 clips per day.<br>
Exact agreement: proportion of fields with identical values.<br>
Mean count-per-animal IOA: smaller / larger count per animal, averaged; 100% when both are 0.<br>
Total duration IOA: smaller / larger summed side time; animals recorded only by the reliability observer count as 0 s for the primary observer.<br>
Peck definition revised 2026-11-24 (every head-down dip toward the tray).</p></div>
<p class="note">Generated <span id="built"></span> from ioa/irr_ledger.csv (scripts/irr_page.py). Local file.</p>
</div><div class="tip" id="tip"></div></div>
<script>
const D=__DATA__;
const pct=v=>v==null?"":(v*100).toFixed(1)+"%", two=pct;
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const T=D.totals;
document.getElementById("built").textContent=D.built;
const first=D.reviews.map(r=>r.clip_dates.slice(0,10)).sort()[0], last=D.reviews.map(r=>r.clip_dates.slice(-10)).sort().pop();
document.getElementById("intro").textContent=`${T.clips} clips, ${T.animals} animals, ${D.reviews.length} sessions; clips recorded ${first} to ${last}.`;
const tiles=[["Clips",T.clips,`${T.animals} animals`],
 ["Species",pct(T.species),"exact agreement"],
 ["Pecks",pct(T.pecks),`mean count IOA; totals ${T.peck_ours} / ${T.peck_david}`],
 ["Side time",pct(T.time),"mean count IOA"],
 ["Duration",pct(T.dur),`total duration IOA; ${T.dur_ours.toFixed(0)} / ${T.dur_david.toFixed(0)} s`]];
document.getElementById("tiles").innerHTML=tiles.map(([k,v,d])=>`<div class="tile"><div class="k">${k}</div><div class="v">${v}</div><div class="d">${esc(d)}</div></div>`).join("");

// chart
const S=[{k:"pecks",name:"Pecks",short:"Pecks",c:"var(--series-1)"},{k:"time",name:"Side time",short:"Side time",c:"var(--series-2)"},{k:"species",name:"Species",short:"Species",c:"var(--series-3)"}];
document.getElementById("legend").innerHTML=S.map(s=>`<span><i style="background:${s.c}"></i>${s.name}</span>`).join("")+`<span><span class="dot"></span>blanket confirmation</span>`;
const svg=document.getElementById("chart"), tip=document.getElementById("tip");
function draw(){
 const Wd=svg.clientWidth, H=300, m={l:44,r:140,t:12,b:40}, iw=Wd-m.l-m.r, ih=H-m.t-m.b, R=D.reviews, n=R.length;
 const x=i=>m.l+(n<2?iw/2:i*iw/(n-1)), y=v=>m.t+ih-(Math.max(v,0.8)-0.8)/0.2*ih;
 let h="";
 [0.8,0.85,0.9,0.95,1].forEach(v=>{h+=`<line x1="${m.l}" x2="${m.l+iw}" y1="${y(v)}" y2="${y(v)}" stroke="var(--grid)" stroke-width="1"/><text x="${m.l-6}" y="${y(v)+4}" text-anchor="end">${Math.round(v*100)}%</text>`;});
 R.forEach((r,i)=>{h+=`<text x="${x(i)}" y="${H-m.b+16}" text-anchor="middle">${r.reviewed_on.slice(5)}</text>`;});
 h+=`<text x="${m.l+iw/2}" y="${H-6}" text-anchor="middle">Session date</text>`;
 S.forEach(s=>{const pts=R.map((r,i)=>r[s.k]==null?null:[x(i),y(r[s.k])]);
  const d=pts.filter(Boolean).map((p,j)=>(j?"L":"M")+p[0]+","+p[1]).join("");
  h+=`<path d="${d}" fill="none" stroke="${s.c}" stroke-width="2"/>`;
  pts.forEach((p,i)=>{if(!p)return;const hol=R[i].blanket;
   h+=`<circle cx="${p[0]}" cy="${p[1]}" r="4.5" fill="${hol?"var(--surface-1)":s.c}" stroke="${hol?s.c:"var(--surface-1)"}" stroke-width="2"/>`;});
  const li=pts.map((p,i)=>p?i:-1).filter(i=>i>=0).pop();
  if(li!=null) h+=`<text data-lab="${s.k}" x="${pts[li][0]+10}" y="${pts[li][1]+4}" style="fill:var(--text-primary)">${s.short} ${pct(R[li][s.k])}</text>`;});
 R.forEach((r,i)=>{h+=`<rect x="${x(i)-Math.max(12,iw/(2*Math.max(n-1,1)))}" y="${m.t}" width="${2*Math.max(12,iw/(2*Math.max(n-1,1)))}" height="${ih}" fill="transparent" data-i="${i}"/>`;});
 svg.innerHTML=h;
 // keep end labels from colliding
 const labs=[...svg.querySelectorAll("text[data-lab]")].sort((a,b)=>a.getAttribute("y")-b.getAttribute("y"));
 for(let k=1;k<labs.length;k++){const p=+labs[k-1].getAttribute("y"),c=+labs[k].getAttribute("y");if(c-p<14)labs[k].setAttribute("y",p+14);}
 svg.querySelectorAll("rect[data-i]").forEach(el=>{
  el.addEventListener("mousemove",ev=>{const r=R[+el.dataset.i];
   tip.innerHTML=`<b>${r.reviewed_on}</b>${r.blanket?" (blanket)":""}<br>clips ${r.clip_dates}<br>n = ${r.clips} clips, ${r.animals} animals<br>`+
    S.map(s=>`${s.name}: ${pct(r[s.k])}`).join("<br>")+`<br>Duration: ${pct(r.dur)}<br>Disagreements: ${r.changes}`;
   tip.style.display="block";tip.style.left=(ev.clientX+14)+"px";tip.style.top=(ev.clientY+10)+"px";});
  el.addEventListener("mouseleave",()=>tip.style.display="none");});
}
draw(); addEventListener("resize",draw);
document.getElementById("revtable").innerHTML=`<table><tr><th>Session</th><th>Clips recorded</th><th class="num">Clips</th><th class="num">Animals</th><th class="num">Species</th><th class="num">Pecks</th><th class="num">Side time</th><th class="num">Duration</th><th class="num">Disagreements</th><th>Type</th></tr>`+
 D.reviews.map(r=>`<tr><td>${r.reviewed_on}</td><td>${r.clip_dates}</td><td class="num">${r.clips}</td><td class="num">${r.animals}</td><td class="num">${pct(r.species)}</td><td class="num">${two(r.pecks)}</td><td class="num">${two(r.time)}</td><td class="num">${pct(r.dur)}</td><td class="num">${r.changes}</td><td>${r.blanket?"blanket":"field-level"}</td></tr>`).join("")+`</table>`;

// field tables
const TT=[["all","Table 2a. All sessions"],["before",`Table 2b. Before peck revision (< ${D.rule_change})`],["after",`Table 2c. After peck revision (≥ ${D.rule_change})`]];
document.getElementById("tables").innerHTML=TT.map(([k,t])=>{const b=D.tables[k];return `<div class="card"><h2>${t}</h2><p class="cap">${b.clips} clips, ${b.animals} animals</p><table><tr><th>Measure</th><th class="num">n</th><th class="num">Exact</th><th class="num">Mean IOA</th><th class="num">Total IOA</th></tr>`+
 b.rows.map(r=>`<tr title="${esc(r.note)}"><td>${r.field}</td><td class="num">${r.n}</td><td class="num">${pct(r.exact)}</td><td class="num">${two(r.ioa)}</td><td class="num">${pct(r.dur)}</td></tr>`).join("")+`</table></div>`;}).join("");

// differences
document.getElementById("diffh").textContent=`Table 3. Disagreements (n = ${D.diffs.length})`;
document.getElementById("diffs").innerHTML=`<table><tr><th>Clip</th><th>Animal</th><th>Measure</th><th class="num">Primary</th><th class="num">Reliability</th><th>Session</th></tr>`+
 D.diffs.map(d=>`<tr><td>${d.clip.replace(".mp4","")}</td><td>${esc(d.ind)}</td><td>${d.field}</td><td class="num">${esc(d.ours||"–")}</td><td class="num">${esc(d.david||"–")}</td><td>${d.reviewed_on}</td></tr>`).join("")+`</table>`;
</script></body></html>
"""

if __name__ == "__main__":
    main()
