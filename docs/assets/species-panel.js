// Species guide: photos on the left, facts on the right, for whichever
// species the current tab is about. Wide screens get two side panels; narrower
// screens get one card above the charts. Click any species name on a chart
// (legend, axis label, small-multiple title) to switch the guide to it.
//
// Reads data/species_info.json (written by scripts_notebooks/species_info.py)
// plus the dashboard's own data through window.BY for the site stats.
(async function () {
  "use strict";

  const OFF_KEY = "by-species-guide-off";
  let info;
  try {
    info = (await fetch("data/species_info.json").then((r) => r.json())).species || {};
  } catch (e) {
    return; // no guide data yet; the dashboard works without it
  }
  let visits = null; // analyses.json visits, for the busiest hour
  fetch("data/analyses.json").then((r) => r.json()).then((a) => { visits = a; update(); }).catch(() => {});

  const left = document.getElementById("sp-photos");
  const right = document.getElementById("sp-facts");
  const inline = document.getElementById("sp-inline");
  const reopen = document.getElementById("sp-reopen");
  const bar = document.getElementById("control-bar");
  const main = document.querySelector("main.wrap");
  const focus = {}; // tab -> species chosen by clicking
  let shown = null;
  let off = false;
  try { off = localStorage.getItem(OFF_KEY) === "1"; } catch (e) { /* ignore */ }

  const BYready = () => window.BY && window.BY.data;
  const activeTab = () => document.querySelector('.section-tabs a[aria-selected="true"]')?.dataset.tab;
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const known = (name) => name && Object.prototype.hasOwnProperty.call(info, name);
  const clean = (t) => (t || "").replace(/\s*\([\d,]+[^)]*\)\s*$/, "").replace(/\s+/g, " ").trim();

  // ---- which species is this tab about? ------------------------------------
  function rowsOf(block) { return block.rows.map((r) => Object.fromEntries(block.cols.map((c, i) => [c, r[i]]))); }
  let feederRows = null;
  function feederAtSite() {
    if (!feederRows) feederRows = rowsOf(BY.data.feederDaily).map((r) => ({ ...r, d: BY.parse(r.date) }));
    return feederRows.filter((r) => r.site === BY.state.site);
  }
  function topFeeder() {
    const inR = feederAtSite().filter(BY.inRange(BY.domain()));
    const t = d3.rollups(inR, (v) => d3.sum(v, (r) => r.visits), (r) => r.species).filter(([s]) => known(s)).sort((a, b) => b[1] - a[1]);
    return t[0]?.[0] || null;
  }
  function station() { return BY.stationsFor ? BY.stationsFor(BY.state.site)?.[0] : null; }
  function stationRows() {
    const sid = station();
    return sid ? rowsOf(BY.data.stationSpecies).filter((r) => String(r.station) === String(sid)) : [];
  }
  function topHeard() {
    const t = stationRows().filter((r) => known(r.species)).sort((a, b) => b.last30 - a.last30);
    return t[0]?.species || null;
  }
  function selectValue(id) { const s = document.getElementById(id); return s && known(s.value) ? s.value : null; }

  function speciesFor(tab) {
    if (focus[tab] && known(focus[tab])) return focus[tab];
    switch (tab) {
      case "feeder": return topFeeder();
      case "sound": return topHeard();
      case "migration": return known(BY.state.trackSpecies) ? BY.state.trackSpecies : topHeard();
      case "visits-weather": return selectValue("vw-species") || topFeeder();
      case "bouts": return selectValue("bout-species") || topFeeder();
      case "seed": {
        const h = document.querySelector("#seed-chart h4");
        return h && known(clean(h.textContent)) ? clean(h.textContent) : topFeeder();
      }
      default: return null; // tabs without a species focus: no guide unless a name is clicked
    }
  }

  // ---- facts from our own data ---------------------------------------------
  function siteFacts(name) {
    const out = [];
    const siteName = BY.data.sites[BY.state.site]?.name || "";
    const all = feederAtSite();
    const mine = all.filter((r) => r.species === name);
    if (mine.length) {
      const inR = mine.filter(BY.inRange(BY.domain()));
      const total = d3.sum(inR, (r) => r.visits);
      const allIn = d3.sum(all.filter(BY.inRange(BY.domain())), (r) => r.visits);
      const rangeLabel = BY.state.days ? `last ${BY.state.days} days` : "all time";
      out.push(["Feeder visits", `${BY.fmt(total)} (${rangeLabel})`]);
      if (allIn) out.push(["Share of visits", `${Math.round((100 * total) / allIn)}%`]);
      out.push(["Days at the feeder", BY.fmt(new Set(inR.map((r) => r.date)).size)]);
      out.push(["First seen", BY.fmtDate(d3.min(mine, (r) => r.d))]);
      out.push(["Last seen", BY.fmtDate(d3.max(mine, (r) => r.d))]);
      const hour = busiestHour(name);
      if (hour != null) out.push(["Busiest hour", d3.utcFormat("%-I %p")(new Date(Date.UTC(2000, 0, 1, hour)))]);
    }
    const heard = stationRows().find((r) => r.species === name);
    if (heard) {
      out.push(["Heard by the PUC", `${BY.fmt(heard.total)} detections`]);
      out.push(["Heard, last 30 days", BY.fmt(heard.last30)]);
      out.push(["First heard", BY.fmtDate(BY.parse(heard.first))]);
    }
    return { siteName, rows: out };
  }
  function busiestHour(name) {
    if (!visits) return null;
    const si = visits.sites.indexOf(BY.state.site), sp = visits.species.indexOf(name);
    if (si < 0 || sp < 0) return null;
    const counts = new Array(24).fill(0);
    for (const [s, k, m] of visits.visits.rows) if (s === si && k === sp) counts[Math.floor((m % 1440) / 60)]++;
    const max = Math.max(...counts);
    return max > 0 ? counts.indexOf(max) : null;
  }

  // ---- drawing -------------------------------------------------------------
  function photosNode(name, entry) {
    const frag = document.createDocumentFragment();
    if (!entry.photos.length) { frag.append(el("p", "sp-none", "No free-to-use photo found.")); return frag; }
    for (const p of entry.photos) {
      const fig = el("figure", "sp-photo");
      const img = el("img");
      img.src = p.src; img.alt = p.caption || name; img.loading = "lazy"; img.referrerPolicy = "no-referrer";
      const cap = el("figcaption");
      if (p.caption) cap.append(el("span", "sp-cap", p.caption));
      const credit = el("a", "sp-credit", `${p.artist}, ${p.license}`);
      credit.href = p.page; credit.target = "_blank"; credit.rel = "noopener";
      cap.append(credit);
      fig.append(img, cap);
      frag.append(fig);
    }
    return frag;
  }
  function factsNode(name, entry) {
    const frag = document.createDocumentFragment();
    const head = el("div", "sp-head");
    head.append(el("h3", null, name));
    if (entry.scientific) head.append(el("p", "sp-sci", entry.scientific));
    const close = el("button", "sp-close", "Hide");
    close.type = "button"; close.title = "Hide the species guide";
    close.addEventListener("click", () => setOff(true));
    head.append(close);
    frag.append(head);
    const f = siteFacts(name);
    if (f.rows.length) {
      frag.append(el("h4", null, `At ${f.siteName}`));
      const dl = el("dl", "sp-facts-list");
      for (const [k, v] of f.rows) dl.append(el("dt", null, k), el("dd", null, v));
      frag.append(dl);
    }
    if (entry.extract) {
      frag.append(el("h4", null, "About"));
      frag.append(el("p", "sp-about", entry.extract));
      const src = el("p", "sp-source");
      const a = el("a", null, "Wikipedia");
      a.href = entry.url; a.target = "_blank"; a.rel = "noopener";
      src.append("From ", a, " (CC BY-SA 4.0).");
      frag.append(src);
    }
    frag.append(el("p", "sp-tip", "Click a species name on any chart to see it here."));
    return frag;
  }

  function place() {
    if (left.hidden) return;
    const top = Math.max(bar.getBoundingClientRect().bottom, 0) + 12;
    const m = main.getBoundingClientRect();
    const w = left.offsetWidth;
    for (const side of [left, right]) side.style.top = `${top}px`;
    left.style.left = `${Math.max(8, m.left - w - 12)}px`;
    right.style.left = `${Math.min(window.innerWidth - w - 8, m.right + 12)}px`;
  }

  function setOff(v) {
    off = v;
    try { localStorage.setItem(OFF_KEY, v ? "1" : "0"); } catch (e) { /* ignore */ }
    update(true);
  }
  reopen.addEventListener("click", () => setOff(false));

  function update(force) {
    if (!BYready()) return;
    const tab = activeTab();
    const name = off ? null : speciesFor(tab);
    const was = document.body.classList.contains("sp-on");
    reopen.hidden = !off;
    if (name === shown && !force && was === !!name) { place(); return; }
    shown = name;
    if (!name) {
      document.body.classList.remove("sp-on");
      left.hidden = right.hidden = inline.hidden = true;
    } else {
      const entry = info[name];
      left.replaceChildren(el("h3", "sp-title", name), photosNode(name, entry));
      right.replaceChildren(factsNode(name, entry));
      const wrapP = el("div", "sp-inline-photos"), wrapF = el("div", "sp-inline-facts");
      wrapP.append(photosNode(name, entry)); wrapF.append(factsNode(name, entry));
      inline.replaceChildren(wrapP, wrapF);
      document.body.classList.add("sp-on");
      left.hidden = right.hidden = inline.hidden = false;
    }
    // Switching the side panels on or off changes the chart width: redraw
    if (was !== document.body.classList.contains("sp-on")) window.dispatchEvent(new Event("resize"));
    requestAnimationFrame(place);
  }

  // Clicking a species name anywhere in the charts focuses the guide on it
  main.addEventListener("click", (e) => {
    const panel = e.target.closest("[data-panel]");
    if (!panel || e.target.closest("select, input, label")) return;
    let node = e.target;
    for (let i = 0; i < 3 && node && node !== panel; i++, node = node.parentElement) {
      const t = clean(node.textContent);
      if (t.length <= 60 && known(t)) {
        focus[activeTab()] = t;
        if (off) setOff(false); else update();
        return;
      }
    }
  });
  document.addEventListener("change", () => setTimeout(update, 0));
  document.addEventListener("click", () => setTimeout(update, 0));
  window.addEventListener("hashchange", () => setTimeout(update, 0));
  window.addEventListener("scroll", () => requestAnimationFrame(place), { passive: true });
  window.addEventListener("resize", () => requestAnimationFrame(place));

  // The dashboard script builds window.BY asynchronously; wait for it
  (function wait() { if (BYready()) update(true); else setTimeout(wait, 200); })();
})();
