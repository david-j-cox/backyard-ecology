"""
Build docs/data/species_info.json: photos and a short description for every
species named on the dashboard, so the species panels can help people learn
the birds.

Sources (both free to reuse with credit, which the page shows):
  - Wikipedia page summary (text, CC BY-SA 4.0) and the page's media list
  - Wikimedia Commons file metadata (photographer and license per photo)
  - Wikidata taxon name (scientific name)
Photos are linked from Wikimedia, not copied into the repo.

Incremental: species already in the file are kept unless --refresh is given,
so the daily run only looks up names it has not seen. Network failures are
logged and skipped; the dashboard works without an entry.

usage: python species_info.py [--refresh] [--limit N]
"""
import argparse
import html
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import quote

import requests

UA = "backyard-ecology-dashboard/1.0 (https://github.com/david-j-cox/backyard-ecology)"
DOCS = Path(__file__).resolve().parent.parent / "docs"
OUT = DOCS / "data" / "species_info.json"
PHOTOS = 3

# Data names that need help finding the right Wikipedia page. None = no
# entry (ambiguous or not a species).
ALIASES = {
    "House FInch": "House finch",
    "Yellow Rumped Warbler": "Yellow-rumped warbler",
    "Brown Headed Cowbird": "Brown-headed cowbird",
    "Brown Headed Nuthatch": "Brown-headed nuthatch",
    "Red Winged Blackbird": "Red-winged blackbird",
    # Southampton, UK feeder names
    "Blue tit": "Eurasian blue tit",
    "Nuthatch": "Eurasian nuthatch",
    "Robin": "European robin",
    "Squirrel": "Eastern gray squirrel",
    "Brant": "Brant (goose)",
    "Merlin": "Merlin (bird)",
    "Sora": "Sora (bird)",
    "White Ibis": "American white ibis",
    "Rock Pigeon": "Rock dove",
    # Split species: use the one found at the US study sites
    "House Wren": "Northern house wren",
    "Whimbrel": "Hudsonian whimbrel",
    "Herring Gull": "American herring gull",
    "Cattle Egret": "Western cattle egret",
    "Pigeon": None,
    "Unidentified bird": None,
    "sparrow sp.": None,
}
SKIP_FILE = re.compile(r"(map|range|distribution|\.svg$|\.ogg$|\.mp3$|\.wav$|\.webm$|\.ogv$|egg|skull|skeleton|osteolog|specimen|museum|nest|feather|stamp|taxiderm|illustrat|drawing|plate|audubon|track)", re.I)

session = requests.Session()
session.headers["User-Agent"] = UA


def get(url, **params):
    for attempt in range(3):
        try:
            r = session.get(url, params=params or None, timeout=20)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return r.json()
        except requests.RequestException as e:
            if attempt == 2:
                print(f"    request failed: {e}")
                return None
            time.sleep(2 * (attempt + 1))


def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def dashboard_names():
    names = set()
    dash = json.loads((DOCS / "data" / "dashboard.json").read_text())
    fd = dash["feederDaily"]
    i = fd["cols"].index("species")
    names.update(r[i] for r in fd["rows"])
    names.update(dash.get("speciesNames", []))
    an_path = DOCS / "data" / "analyses.json"
    if an_path.exists():
        an = json.loads(an_path.read_text())
        for block in ("visits", "dailySummaries", "pecks"):
            b = an.get(block)
            if isinstance(b, dict) and "species" in b.get("cols", []):
                j = b["cols"].index("species")
                names.update(r[j] for r in b["rows"])
    return sorted(n for n in names if isinstance(n, str) and n.strip())


def photo_meta(file_title):
    """Thumbnail URL, photographer and license for one Commons file."""
    res = get("https://commons.wikimedia.org/w/api.php", action="query", format="json", prop="imageinfo",
              titles=file_title, iiprop="url|extmetadata", iiurlwidth=640)
    pages = (res or {}).get("query", {}).get("pages", {})
    for p in pages.values():
        info = (p.get("imageinfo") or [None])[0]
        if not info:
            return None
        meta = info.get("extmetadata", {})
        lic = strip_tags(meta.get("LicenseShortName", {}).get("value"))
        if not lic or "fair use" in lic.lower():
            return None
        return {
            "src": info.get("thumburl") or info.get("url"),
            "page": info.get("descriptionurl"),
            "artist": strip_tags(meta.get("Artist", {}).get("value"))[:120] or "Unknown",
            "license": lic,
        }
    return None


def summary(title):
    s = get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote(title.replace(' ', '_'))}")
    return s if s and s.get("type") == "standard" else None


def taxon_name(qid):
    wd = get("https://www.wikidata.org/w/api.php", action="wbgetclaims", format="json", entity=qid, property="P225")
    claims = (wd or {}).get("claims", {}).get("P225", [])
    return claims[0].get("mainsnak", {}).get("datavalue", {}).get("value") if claims else None


def lookup(name):
    title = ALIASES.get(name, name)
    if title is None:
        return None
    # Wikipedia names species pages in sentence case ("Wild turkey"); the
    # title-case form is often a disambiguation page or something else.
    sentence = title[:1].upper() + title[1:].lower()
    s = sci = None
    for t in dict.fromkeys([sentence, title]):
        cand = summary(t)
        sci = cand and cand.get("wikibase_item") and taxon_name(cand["wikibase_item"])
        if sci:
            s = cand
            break
    if not s:
        print(f"  {name}: no species page found")
        return None
    page_title = s["titles"]["canonical"]
    entry = {
        "title": s.get("title"),
        "scientific": sci,
        "description": s.get("description"),
        "extract": s.get("extract"),
        "url": s.get("content_urls", {}).get("desktop", {}).get("page"),
        "photos": [],
    }
    media = get(f"https://en.wikipedia.org/api/rest_v1/page/media-list/{quote(page_title)}") or {}
    for item in media.get("items", []):
        if len(entry["photos"]) >= PHOTOS:
            break
        ftitle = item.get("title", "")
        if item.get("type") != "image" or SKIP_FILE.search(ftitle):
            continue
        meta = photo_meta(ftitle)
        if not meta or not meta["src"]:
            continue
        cap = strip_tags((item.get("caption") or {}).get("text"))
        if cap and re.search(r"\b(map|range|skeleton|specimen|museum|nest|egg|track|brood|cell|comb|illustration|drawing|plate|painting|engraving)s?\b", cap, re.I):
            continue
        meta["caption"] = cap[:140]
        entry["photos"].append(meta)
        time.sleep(0.1)
    return entry


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="look up every name again")
    ap.add_argument("--limit", type=int, default=0, help="stop after N new lookups (testing)")
    a = ap.parse_args()
    existing = json.loads(OUT.read_text()) if OUT.exists() else {}
    species = existing.get("species", {})
    # Only names deliberately left out are remembered; failed lookups are
    # retried on the next run.
    skipped = {n for n, t in ALIASES.items() if t is None}
    names = dashboard_names()
    todo = [n for n in names if a.refresh or (n not in species and n not in skipped)]
    if a.limit:
        todo = todo[:a.limit]
    print(f"{len(names)} species names; looking up {len(todo)}")
    for n in todo:
        try:
            e = lookup(n)
        except Exception as ex:  # keep going; one bad page should not stop the rest
            print(f"  {n}: error {ex}")
            continue
        if e:
            species[n] = e
            skipped.discard(n)
            print(f"  {n}: {e['title']} ({len(e['photos'])} photos)")
        time.sleep(0.2)
    failed = [n for n in todo if n not in species and n not in skipped]
    if failed:
        print(f"not found this run (will retry): {failed}")
    out = {
        "note": "Text from Wikipedia (CC BY-SA 4.0); photos from Wikimedia Commons, credited per photo.",
        "species": dict(sorted(species.items())),
        "skipped": sorted(skipped),
    }
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(f"wrote {OUT} with {len(species)} species, {len(skipped)} skipped")


if __name__ == "__main__":
    sys.exit(main())
