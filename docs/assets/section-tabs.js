// Section tabs: show one group of cards at a time.
// Markup: links a[data-tab="name"] inside nav.section-tabs, and any number
// of elements with data-panel="name". The active tab is kept in the URL hash
// (so links can be shared) and remembered per page in localStorage.
(function () {
  const links = [...document.querySelectorAll(".section-tabs a[data-tab]")];
  if (!links.length) return;
  const names = links.map((a) => a.dataset.tab);
  const key = "by-tab:" + location.pathname.split("/").pop();

  function activate(name, { scroll = false } = {}) {
    links.forEach((a) => a.setAttribute("aria-selected", String(a.dataset.tab === name)));
    document.querySelectorAll("[data-panel]").forEach((el) => { el.hidden = el.dataset.panel !== name; });
    try { localStorage.setItem(key, name); } catch (e) { /* ignore */ }
    // Charts sized while hidden come out at minimum width; the dashboard
    // redraws everything on resize, so nudge it once the panel is visible.
    window.dispatchEvent(new Event("resize"));
    if (scroll) {
      const first = document.querySelector(`[data-panel="${name}"]`);
      const bar = document.querySelector(".control-bar, .section-tabs");
      if (first && bar && first.getBoundingClientRect().top < bar.getBoundingClientRect().bottom) {
        first.scrollIntoView({ block: "start" });
      }
    }
  }

  function fromHash() {
    const h = decodeURIComponent(location.hash.slice(1));
    if (names.includes(h)) { activate(h, { scroll: true }); return true; }
    const target = h && document.getElementById(h);
    const panel = target && target.closest("[data-panel]");
    if (panel) { activate(panel.dataset.panel); target.scrollIntoView({ block: "start" }); return true; }
    return false;
  }

  links.forEach((a) => a.addEventListener("click", (e) => {
    e.preventDefault();
    history.replaceState(null, "", "#" + a.dataset.tab);
    activate(a.dataset.tab, { scroll: true });
  }));
  window.addEventListener("hashchange", fromHash);

  if (!fromHash()) {
    let saved = null;
    try { saved = localStorage.getItem(key); } catch (e) { /* ignore */ }
    activate(names.includes(saved) ? saved : names[0]);
  }
})();
