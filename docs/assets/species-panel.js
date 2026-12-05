// Species guide: photos on the left, facts on the right, for whichever
// species the current tab is about. When a tab covers many species (pooled
// charts, the feeder chart, species heard), the left panel shows all of them
// as a grid and the right panel a summary. Above the facts, a small cartoon
// scene (assets/bird-stage.js) shows the birds moving the way they typically
// do. Wide screens get two side panels; narrower screens one card above the
// charts. Click any species name on a chart, or a bird in the grid, to focus
// the guide on it.
//
// Reads data/species_info.json (written by scripts_notebooks/species_info.py)
// plus the dashboard's own data through window.BY for the site stats.
(async function () {
  "use strict";

  const OFF_KEY = "by-species-guide-off";
  const GRID_MAX = 16;
  let info;
  try {
    info = (await fetch("data/species_info.json").then((r) => r.json())).species || {};
  } catch (e) {
    return; // no guide data yet; the dashboard works without it
  }
  let visits = null; // analyses.json visits, for the busiest hour
  fetch("data/analyses.json").then((r) => r.json()).then((a) => { visits = a; update(true); }).catch(() => {});

  const left = document.getElementById("sp-photos");
  const right = document.getElementById("sp-facts");
  const inline = document.getElementById("sp-inline");
  const reopen = document.getElementById("sp-reopen");
  const bar = document.getElementById("control-bar");
  const main = document.querySelector("main.wrap");
  const focus = {}; // tab -> species chosen by clicking
  let shownKey = null;
  let stages = [];
  let off = false;
  try { off = localStorage.getItem(OFF_KEY) === "1"; } catch (e) { /* ignore */ }

  const BYready = () => window.BY && window.BY.data;
  const activeTab = () => document.querySelector('.section-tabs a[aria-selected="true"]')?.dataset.tab;
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const known = (name) => !!name && Object.prototype.hasOwnProperty.call(info, name);
  const clean = (t) => (t || "").replace(/\s*\([\d,]+[^)]*\)\s*$/, "").replace(/\s+/g, " ").trim();
  const siteName = () => BY.data.sites[BY.state.site]?.name || "";

  // ---- data helpers --------------------------------------------------------
  function rowsOf(block) { return block.rows.map((r) => Object.fromEntries(block.cols.map((c, i) => [c, r[i]]))); }
  let feederRows = null;
  function feederAtSite() {
    if (!feederRows) feederRows = rowsOf(BY.data.feederDaily).map((r) => ({ ...r, d: BY.parse(r.date) }));
    return feederRows.filter((r) => r.site === BY.state.site);
  }
  function feederTotals() {
    const inR = feederAtSite().filter(BY.inRange(BY.domain()));
    return d3.rollups(inR, (v) => d3.sum(v, (r) => r.visits), (r) => r.species).filter(([s]) => known(s)).sort((a, b) => b[1] - a[1]);
  }
  function stationRows() {
    const sid = BY.stationsFor ? BY.stationsFor(BY.state.site)[0] : null;
    return sid ? rowsOf(BY.data.stationSpecies).filter((r) => String(r.station) === String(sid)) : [];
  }
  function heardTotals() {
    return stationRows().filter((r) => known(r.species) && r.last30 > 0).sort((a, b) => b.last30 - a.last30).map((r) => [r.species, r.last30]);
  }
  function selectValue(id) { const s = document.getElementById(id); return s && known(s.value) ? s.value : null; }

  // ---- which species is this tab about? ------------------------------------
  // { kind: "one", name } or { kind: "all", list: [[name, count]], unit, label }
  function viewFor(tab) {
    if (focus[tab] && known(focus[tab])) return { kind: "one", name: focus[tab], back: true };
    const feeder = () => ({ kind: "all", list: feederTotals(), unit: "visits", label: `Birds at the ${siteName()} feeder` });
    const heard = () => ({ kind: "all", list: heardTotals(), unit: "detections, last 30 days", label: `Heard by the ${siteName()} PUC` });
    switch (tab) {
      case "feeder": return feeder();
      case "sound": return heard();
      case "migration": return known(BY.state.trackSpecies) ? { kind: "one", name: BY.state.trackSpecies } : heard();
      case "visits-weather": { const v = selectValue("vw-species"); return v ? { kind: "one", name: v } : feeder(); }
      case "bouts": { const v = selectValue("bout-species"); return v ? { kind: "one", name: v } : feeder(); }
      case "seed": {
        const names = [...document.querySelectorAll("#seed-chart h4")].map((h) => clean(h.textContent)).filter(known);
        if (!names.length) return feeder();
        const counts = new Map(feederTotals());
        return { kind: "all", list: names.map((n) => [n, counts.get(n) || 0]).sort((a, b) => b[1] - a[1]), unit: "visits", label: "Birds in these charts" };
      }
      default: return null; // tabs without a species focus: no guide unless a name is clicked
    }
  }

  // ---- facts from our own data ---------------------------------------------
  function siteFacts(name) {
    const out = [];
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
    return out;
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
  function setFocus(name) { focus[activeTab()] = name; if (off) setOff(false); else update(); }
  function clearFocus() { delete focus[activeTab()]; update(); }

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

  function gridNode(view) {
    const grid = el("div", "sp-grid");
    for (const [name, n] of view.list.slice(0, GRID_MAX)) {
      const b = el("button", "sp-tile");
      b.type = "button"; b.title = `Show ${name}`;
      const p = info[name].photos[0];
      if (p) { const img = el("img"); img.src = p.src; img.alt = ""; img.loading = "lazy"; img.referrerPolicy = "no-referrer"; b.append(img); }
      else b.append(el("span", "sp-tile-blank"));
      b.append(el("span", "sp-tile-name", name));
      if (n) b.append(el("span", "sp-tile-n", BY.fmt(n)));
      b.addEventListener("click", () => setFocus(name));
      grid.append(b);
    }
    const frag = document.createDocumentFragment();
    frag.append(grid);
    if (view.list.length > GRID_MAX) frag.append(el("p", "sp-source", `Top ${GRID_MAX} of ${view.list.length} by ${view.unit.split(",")[0]}.`));
    return frag;
  }

  function headNode(title, sub) {
    const head = el("div", "sp-head");
    head.append(el("h3", null, title));
    if (sub) head.append(el("p", "sp-sci", sub));
    const close = el("button", "sp-close", "Hide");
    close.type = "button"; close.title = "Hide the species guide";
    close.addEventListener("click", () => setOff(true));
    head.append(close);
    return head;
  }

  function stageHolder(names) {
    const holder = el("div", "sp-stage");
    holder.dataset.names = JSON.stringify(names);
    return holder;
  }

  function factsOne(view) {
    const name = view.name, entry = info[name];
    const frag = document.createDocumentFragment();
    frag.append(headNode(name, entry.scientific));
    if (view.back) {
      const back = el("button", "sp-back", "All birds");
      back.type = "button"; back.addEventListener("click", clearFocus);
      frag.append(back);
    }
    frag.append(stageHolder([name]));
    const rows = siteFacts(name);
    if (rows.length) {
      frag.append(el("h4", null, `At ${siteName()}`));
      const dl = el("dl", "sp-facts-list");
      for (const [k, v] of rows) dl.append(el("dt", null, k), el("dd", null, v));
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

  function factsAll(view) {
    const frag = document.createDocumentFragment();
    const total = d3.sum(view.list, (d) => d[1]);
    frag.append(headNode(view.label, `${view.list.length} species`));
    frag.append(stageHolder(view.list.map((d) => d[0]).filter((n) => window.BirdStage && BirdStage.drawable(n)).slice(0, 6)));
    if (total) {
      frag.append(el("h4", null, `Most ${view.unit.split(",")[0]}`));
      const dl = el("dl", "sp-facts-list");
      for (const [n, c] of view.list.slice(0, 8)) {
        const dt = el("dt"); const b = el("button", "sp-link", n); b.type = "button"; b.addEventListener("click", () => setFocus(n)); dt.append(b);
        dl.append(dt, el("dd", null, `${BY.fmt(c)} (${Math.round((100 * c) / total)}%)`));
      }
      frag.append(dl);
    }
    frag.append(el("p", "sp-tip", "Pick a bird in the grid, or click a species name on a chart, to see its photos and facts."));
    return frag;
  }

  function mountStages() {
    stages.forEach((s) => s && s.destroy());
    stages = [];
    if (!window.BirdStage) return;
    for (const h of document.querySelectorAll(".sp-stage")) {
      h.replaceChildren();
      if (h.offsetParent === null) continue; // hidden copy (side panels vs card)
      const names = JSON.parse(h.dataset.names || "[]");
      const s = BirdStage.mount(h, names);
      if (s) stages.push(s);
    }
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
    let view = off ? null : viewFor(tab);
    if (view && view.kind === "all" && !view.list.length) view = null;
    const key = view ? JSON.stringify([tab, BY.state.site, BY.state.days, view]) : null;
    const was = document.body.classList.contains("sp-on");
    reopen.hidden = !off;
    if (key === shownKey && !force) { place(); return; }
    shownKey = key;
    if (!view) {
      document.body.classList.remove("sp-on");
      left.hidden = right.hidden = inline.hidden = true;
      stages.forEach((s) => s && s.destroy()); stages = [];
    } else {
      const one = view.kind === "one";
      const title = el("h3", "sp-title", one ? view.name : "All birds");
      left.replaceChildren(title, one ? photosNode(view.name, info[view.name]) : gridNode(view));
      right.replaceChildren(one ? factsOne(view) : factsAll(view));
      const wrapP = el("div", "sp-inline-photos"), wrapF = el("div", "sp-inline-facts");
      wrapP.append(one ? photosNode(view.name, info[view.name]) : gridNode(view));
      wrapF.append(one ? factsOne(view) : factsAll(view));
      inline.replaceChildren(wrapP, wrapF);
      inline.classList.toggle("sp-inline-all", !one);
      document.body.classList.add("sp-on");
      left.hidden = right.hidden = inline.hidden = false;
    }
    // Switching the side panels on or off changes the chart width: redraw
    if (was !== document.body.classList.contains("sp-on")) window.dispatchEvent(new Event("resize"));
    requestAnimationFrame(() => { place(); if (view) mountStages(); });
  }

  // Clicking a species name anywhere in the charts focuses the guide on it
  main.addEventListener("click", (e) => {
    const panel = e.target.closest("[data-panel]");
    if (!panel || e.target.closest("select, input, label")) return;
    let node = e.target;
    for (let i = 0; i < 3 && node && node !== panel; i++, node = node.parentElement) {
      const t = clean(node.textContent);
      if (t.length <= 60 && known(t)) { setFocus(t); return; }
    }
  });
  // A species menu choice replaces any clicked focus on that tab
  document.addEventListener("change", (e) => {
    if (e.target.id === "bout-species" || e.target.id === "vw-species") delete focus[activeTab()];
    setTimeout(update, 0);
  });
  document.addEventListener("click", () => setTimeout(update, 0));
  window.addEventListener("hashchange", () => setTimeout(update, 0));
  window.addEventListener("scroll", () => requestAnimationFrame(place), { passive: true });
  let resizeT, lastW = window.innerWidth;
  window.addEventListener("resize", () => {
    requestAnimationFrame(place);
    // the side panels and the card swap at 1280px; remount the scene in whichever shows
    if (Math.abs(window.innerWidth - lastW) < 2) return;
    lastW = window.innerWidth;
    clearTimeout(resizeT); resizeT = setTimeout(() => { if (shownKey) mountStages(); }, 250);
  });

  // The dashboard script builds window.BY asynchronously; wait for it
  (function wait() { if (BYready()) update(true); else setTimeout(wait, 200); })();
})();
