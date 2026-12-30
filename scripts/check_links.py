#!/usr/bin/env python3
"""Every internal href/src on the deployed pages must resolve, titles must be unique, JSON-LD must parse."""
import html, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
R = Path(__file__).resolve().parent.parent
pages = [R / "index.html"] + [f for d in "ai blog about terms privacy what-we-build products projekte potenzial-check".split() for f in (R / d).rglob("index.html")]
bad, titles = defaultdict(set), Counter()
seen = {}
def ok(u):
    p = html.unescape(u).split("#")[0].split("?")[0]
    if p not in seen:
        f = R / p.lstrip("/"); seen[p] = f.is_file() or (f / "index.html").is_file()
    return seen[p]
for f in pages:
    t = f.read_text(); rel = str(f.relative_to(R))
    titles[re.search(r"<title>(.*?)</title>", t, re.S)[1]] += 1
    for u in re.findall(r'(?:href|src|poster|data-video-src)="(/(?!/)[^"]*)"', t):
        if not ok(u): bad[u].add(rel)
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        try: json.loads(j)
        except ValueError as x: bad[f"bad JSON-LD: {x}"].add(rel)
    if "GoviDental" in t and "products/govihms/index" not in rel: bad["old name"].add(rel)
sm = re.findall(r"<loc>https://www.govistudio.com(.*?)</loc>", (R / "sitemap.xml").read_text())
for u in sm:
    if not ok(u): bad["sitemap " + u].add("sitemap.xml")
dup = [k for k, v in titles.items() if v > 1]
for k, v in bad.items(): print(k, len(v), sorted(v)[:3])
print(len(pages), "pages,", len(sm), "sitemap urls,", len(bad), "broken,", len(dup), "duplicate titles", dup[:5])
sys.exit(bool(bad or dup))
