#!/usr/bin/env python3
"""Build /blog and /ai pages, hubs, sitemap, RSS, llms.txt and JSON feeds from library/*.md.

Run: python3 scripts/check_library.py && python3 scripts/build_library.py
Hand-made pages (no generator tag) are never overwritten, except the two index pages
and the list at the foot of the four clinic hubs.
"""
import hashlib, html, json, re, shutil, sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import os
import speed
from library import load_all  # noqa: E402

HOST = "https://www.govistudio.com"
TAG = '<meta name="generator" content="library">'
DAY = "2026-12-30"
ORG = {"@id": HOST + "/#organization"}
e = lambda s: html.escape(s, quote=True)
slugify = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
OLD_GROUPS = {"core": "How AI systems work", "use-cases": "AI systems by job", "industries": "AI by industry",
              "comparisons": "Planning and comparisons", "roi": "Costs and returns", "implementation": "Implementation"}


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: m[1] if m[2].strip("/") in HELD else f'<a href="{fix_link(m[2])}">{m[1]}</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", s)


def fix_link(u):
    m = re.fullmatch(r"/(blog|ai)/(.+?)/?", u)
    return f"/{m[1]}/{m[2]}" if m else u


def md(text):
    out, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        l = lines[i].rstrip()
        if not l.strip():
            i += 1; continue
        if m := re.match(r"(#{3,4}) (.+)", l):
            out.append(f"<h3>{inline(m[2])}</h3>"); i += 1; continue
        if l.lstrip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            body = [r for r in rows[1:] if not all(re.fullmatch(r":?-{2,}:?", c) for c in r if c)]
            out.append('<div class="lib-table"><table><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table></div>")
            continue
        for pat, tag in ((r"\s*[-*] (?:\[[ x]\] )?(.+)", "ul"), (r"\s*\d+[.)] (.+)", "ol")):
            if re.match(pat, l):
                items = []
                while i < len(lines):
                    if m := re.match(pat, lines[i]):
                        items.append(m[1]); i += 1
                    elif lines[i].startswith("  ") and lines[i].strip() and items:
                        items[-1] += " " + lines[i].strip(" -*"); i += 1
                    elif not lines[i].strip() and i + 1 < len(lines) and re.match(pat, lines[i + 1]):
                        i += 1
                    else: break
                start = re.match(r"\s*(\d+)", l) if tag == "ol" else None
                attr = f' start="{start[1]}"' if start and start[1] != "1" else ""
                out.append(f"<{tag}{attr}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
                break
        else:
            quote = l.startswith(">")
            buf = []
            while i < len(lines) and lines[i].strip() and not re.match(r"#{2,4} |\s*[-*] |\s*\d+[.)] |\s*\|", lines[i]) and lines[i].startswith(">") == quote:
                buf.append(lines[i].lstrip("> ").rstrip()); i += 1
            if not buf:
                buf = [l]; i += 1
            out.append(f"<blockquote>{'<br>'.join(inline(b) for b in buf)}</blockquote>" if quote else f"<p>{inline(' '.join(buf))}</p>")
    return "\n".join(out)


def split_body(body):
    parts = re.split(r"^## +(.+)$", body, flags=re.M)
    lead, secs, faq = parts[0].strip(), [], []
    for h, b in zip(parts[1::2], parts[2::2]):
        if h.strip().upper().startswith("FAQ"):
            q = re.split(r"^### +(.+)$", b, flags=re.M)
            faq = [(a.strip(), c.strip()) for a, c in zip(q[1::2], q[2::2])]
        else:
            secs.append((h.strip(), b.strip()))
    return lead, secs, faq


class Shell:
    def __init__(self, src):
        t = (ROOT / src).read_text()
        t = re.sub(r'<script type="application/ld\+json">(?=\{"@context": ?"https://schema.org", ?"@type": ?"(BreadcrumbList|Article|FAQPage|CollectionPage)").*?</script>\s*', "", t, flags=re.S)
        t = t.replace(TAG, "")
        self.pre, self.post = t[:t.index("<main")], t[t.index("</main>") + 7:]

    def page(self, path, title, desc, main, ld, kind="article"):
        url = f"{HOST}/{path}"
        p = self.pre
        p = re.sub(r"<title>.*?</title>", lambda m: f"<title>{e(title)}</title>", p, flags=re.S)
        for k, v in (('name="description"', desc), ('property="og:title"', title), ('property="og:description"', desc), ('property="og:url"', url), ('property="og:type"', kind)):
            p = re.sub(rf'({re.escape(k)} content=")[^"]*', lambda m: m[1] + e(v), p)
        p = re.sub(r'(rel="canonical" href=")[^"]*', lambda m: m[1] + url, p)
        lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False).replace("</", "<\\/")}</script>\n' for x in ld)
        p = p.replace("</head>", TAG + "\n" + lds + "</head>")
        f = ROOT / path / "index.html"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(p + main + self.post)


def crumbs(items):
    lis = "".join(f'<li><a href="{u}">{e(n)}</a></li>' if u else f'<li aria-current="page">{e(n)}</li>' for n, u in items)
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, **({"item": HOST + u} if u else {})} for i, (n, u) in enumerate(items)]}
    return f'<nav class="crumbs t-label" aria-label="Breadcrumb"><ol role="list">{lis}</ol></nav>', ld


def hero(items, label, h1, lead, tag=""):
    nav, ld = crumbs(items)
    t = f'<ul class="tag-list" role="list" aria-label="Category"><li><span class="tag">{e(tag)}</span></li></ul>' if tag else ""
    return (f'<main id="main" tabindex="-1">\n<section class="case-hero" aria-labelledby="page-title"><div class="container">{nav}'
            f'<div class="case-hero__head"><p class="t-label t-muted section-label">{e(label)}</p><h1 class="t-display-xl case-hero__title" id="page-title">{e(h1)}</h1></div>'
            f'<div class="case-hero__foot"><p class="t-body-l case-hero__lead">{e(lead)}</p>{t}</div></div></section>\n'), ld


def cards(items):
    return '<div class="feed-index-grid">' + "".join(f'<div class="feed-index-card"><a href="/{p["path"]}">{e(p["title"])}</a><p>{e(p["desc"])}</p></div>' for p in items) + "</div>"


def words(p):
    return set(re.findall(r"[a-z]{4,}", (p["title"] + " " + p["desc"]).lower())) - {"that", "with", "from", "your", "clinic", "clinics", "what", "when", "system", "before", "into"}


def old_pages(base):
    out = []
    for f in sorted((ROOT / base).rglob("index.html")):
        t = f.read_text()
        path = str(f.parent.relative_to(ROOT))
        if TAG in t or path == base:
            continue
        g = lambda pat: html.unescape(re.search(pat, t, re.S)[1]).strip()
        out.append({"path": path, "title": re.sub("<[^>]+>", "", g(r"<h1[^>]*>(.*?)</h1>")), "desc": g(r'name="description" content="([^"]*)'), "old": True, "body": ""})
    return out


HELD = set()


def main():
    pieces = load_all()
    # library/schedule.json holds the release date of each article published in batches; later ones stay out of the site
    sched = json.loads((ROOT / "library/schedule.json").read_text()) if (ROOT / "library/schedule.json").exists() else {}
    today = os.environ.get("RELEASE_DATE") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for p in pieces:
        p["day"] = sched.get(p["path"], DAY)
        if p["day"] > today: HELD.add(p["path"])
    pieces = [p for p in pieces if p["path"] not in HELD]
    arts = [p for p in pieces if p["kind"] == "articles"]
    feeds = [p for p in pieces if p["kind"] == "feeds"]
    old_a, old_f = old_pages("blog"), old_pages("ai")
    blog, ai = Shell("blog/ai-for-business-growth/index.html"), Shell("ai/dental/no-show-prevention-reminders/index.html")
    for base in ("blog", "ai"):  # remove generated pages whose source has gone
        for f in list((ROOT / base).rglob("index.html")):
            if TAG in f.read_text() and f.parent != ROOT / base:
                shutil.rmtree(f.parent) if not any(d.is_dir() for d in f.parent.iterdir()) else f.unlink()

    for p in old_a: p["topic"] = "AI basics for business"
    a_topics, f_groups, f_names = defaultdict(list), defaultdict(list), dict(OLD_GROUPS)
    for p in arts + old_a: a_topics[p["topic"]].append(p)
    names = defaultdict(Counter)
    for p in feeds: names[p["slug"].split("/")[0]][p["topic"]] += 1
    for g, c in names.items(): f_names[g] = c.most_common(1)[0][0]
    hubs = {}
    for p in old_f:
        s = p["path"].split("/")
        if len(s) == 2: hubs[s[1]] = p
        p["topic"] = f_names.get(s[1], s[1])
        f_groups[s[1]].append(p)
    for p in feeds: f_groups[p["slug"].split("/")[0]].append(p)

    def related(p, pool):
        w = p.setdefault("w", words(p))
        r = sorted((q for q in pool if q is not p), key=lambda q: -len(w & q.setdefault("w", words(q))) / (4 + len(q["w"])))[:4]
        return '<div class="feed-section"><h2 class="t-h2">Read next</h2><div class="feed-related">' + "".join(f'<a href="/{q["path"]}">{e(q["title"])}</a>' for q in r) + "</div></div>"

    NOTE = '<p class="feed-note">General information for running a business, not legal, tax or medical advice. Spotted a mistake? Write to <a href="mailto:hello@govistudio.com">hello@govistudio.com</a>.</p>'
    for p in arts + feeds:
        is_a = p["kind"] == "articles"
        lead, secs, faq = split_body(p["body"])
        if is_a:
            hub = f"/blog/topics/{slugify(p['topic'])}"
            trail = [("Home", "/"), ("Insights", "/blog/"), (p["topic"], hub), (p["title"], None)]
        else:
            g = p["slug"].split("/")[0]
            trail = [("Home", "/"), ("AI Systems", "/ai/"), (f_names[g], f"/ai/{g}"), (p["title"], None)]
        top, bc = hero(trail, "Insights" if is_a else "AI Systems", p["title"], p["desc"], p["topic"])
        b = [f'<div class="feed-body"><div class="container"><div class="feed-lead">{md(lead)}</div>']
        if not is_a:
            b.append('<div class="feed-section feed-io"><h2 class="t-h2">How it works</h2><dl>' + "".join(f"<dt>{k.capitalize()}</dt><dd>{inline(p[k])}</dd>" for k in ("input", "processing", "output")) + "</dl></div>")
        b += [f'<div class="feed-section"><h2 class="t-h2">{inline(h)}</h2>{md(x)}</div>' for h, x in secs]
        b.append('<div class="feed-section feed-faq"><h2 class="t-h2">FAQ</h2>' + "".join(f"<details><summary>{inline(q)}</summary>{md(a)}</details>" for q, a in faq) + "</div>")
        b.append(related(p, a_topics[p["topic"]] if is_a else f_groups[p["slug"].split("/")[0]]))
        b.append(NOTE + "</div></div>\n</main>")
        plain = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", md(s)))).strip()
        ld = [bc, {"@context": "https://schema.org", "@type": "Article", "headline": p["title"], "description": p["desc"], "url": f'{HOST}/{p["path"]}',
                   "datePublished": p["day"], "dateModified": p["day"], "articleSection": p["topic"], "inLanguage": "en", "author": ORG, "publisher": ORG},
              {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in faq]}]
        (blog if is_a else ai).page(p["path"], f'{p["title"]} | Govistudio', p["desc"], top + "\n".join(b), ld)

    pages = []
    coll = lambda t, d, u: {"@context": "https://schema.org", "@type": "CollectionPage", "name": t, "description": d, "url": HOST + u, "publisher": ORG}
    for t, items in a_topics.items():
        path, d = f"blog/topics/{slugify(t)}", f"{len(items)} practical guides from Govistudio on {t[0].lower() + t[1:] if t[:2] != 'AI' else t}."
        top, bc = hero([("Home", "/"), ("Insights", "/blog/"), (t, None)], "Insights", t, d)
        blog.page(path, f"{t} | Govistudio Insights", d, top + f'<div class="feed-body feed-index"><div class="container">{cards(items)}</div></div>\n</main>', [bc, coll(t, d, "/" + path)], "website")
        pages.append(path)
    for g, items in f_groups.items():
        t, new = f_names.get(g, g), [p for p in items if len(p["path"].split("/")) > 2]
        if g in hubs:  # hand-made hub: keep its text, refresh the list below it
            f = ROOT / "ai" / g / "index.html"
            s = re.sub(r"<!--lib-->.*?<!--/lib-->", "", f.read_text(), flags=re.S)
            block = f'<!--lib--><div class="feed-body feed-index"><div class="container"><h2 class="t-h2">Every system for {e(t[0].lower() + t[1:])}</h2>{cards(new)}</div></div><!--/lib-->'
            f.write_text(s.replace("</main>", block + "</main>")); continue
        d = f"{len(new)} explainers on AI systems: {t}. What goes in, what the system does and what a person still decides."
        top, bc = hero([("Home", "/"), ("AI Systems", "/ai/"), (t, None)], "AI Systems", t, d)
        ai.page(f"ai/{g}", f"{t}: AI systems explained | Govistudio", d, top + f'<div class="feed-body feed-index"><div class="container">{cards(new)}</div></div>\n</main>', [bc, coll(t, d, f"/ai/{g}")], "website")
        pages.append(f"ai/{g}")

    na, nf = len(arts) + len(old_a), len(feeds) + len(old_f)
    order = sorted(a_topics, key=lambda t: (t != "Clinic management", t != "Dental clinics", t))
    d = f"{na:,} plain-language guides on running a clinic, a plant, a shop or an office, and on where AI helps."
    top, bc = hero([("Home", "/"), ("Insights", None)], "Insights", "Govistudio Blog", d)
    body = "".join(f'<h2 class="t-h2 feed-group-title">{e(t)}</h2>{cards(a_topics[t][:8])}<p class="lib-count"><a href="/blog/topics/{slugify(t)}">All {len(a_topics[t])} guides on this topic</a></p>' for t in order)
    blog.page("blog", "Govistudio Blog: practical guides for growing businesses", d, top + f'<div class="feed-body feed-index"><div class="container">{body}</div></div>\n</main>', [bc, coll("Govistudio Blog", d, "/blog/")], "website")
    d = f"{nf:,} structured explainers, each on one AI system doing one job: what goes in, what it does, what comes out and what a person still decides."
    top, bc = hero([("Home", "/"), ("AI Systems", None)], "AI Systems", "AI Systems for Growing Businesses", d)
    lead_g = ["dental", "dermatology", "cosmetic", "physiotherapy"]
    clinic = lead_g + [g for g in ("clinic-front-desk", "clinic-billing", "clinic-records", "clinic-management", "family-medicine", "womens-health", "specialist-care", "eye-ent", "therapy", "diagnostics", "traditional-medicine", "veterinary") if g in f_groups]
    rest = [g for g in f_groups if g not in clinic and g not in OLD_GROUPS] + [g for g in OLD_GROUPS if g in f_groups]
    sec = lambda g: f'<h2 class="t-h2 feed-group-title">{e(f_names.get(g, g))}</h2>{cards(f_groups[g][:8])}<p class="lib-count"><a href="/ai/{g}">All {len(f_groups[g])} explainers</a></p>'
    body = '<p class="t-label t-muted section-label" style="margin-top:0">Clinics (lead focus)</p>' + "".join(map(sec, clinic)) + '<p class="t-label t-muted section-label" style="margin-top:4rem">Other businesses and teams</p>' + "".join(map(sec, rest))
    ai.page("ai", "AI Systems for Growing Businesses | Govistudio", d, top + f'<div class="feed-body feed-index"><div class="container">{body}</div></div>\n</main>', [bc, coll("AI Systems", d, "/ai/")], "website")

    # sitemap: keep the hand-made entries, add the rest
    sm = (ROOT / "sitemap.xml").read_text().replace("/products/govidental/", "/products/govihms/")
    keep = [l for l in re.findall(r"  <url>.*?</url>", sm, re.S) if "<!--lib-->" not in l]
    have = {re.search(r"<loc>(.*?)</loc>", l)[1].rstrip("/") for l in keep}
    add = ["products/govihms/practo-ray-alternative/", "products/govihms/kivihealth-alternative/"] + pages + [p["path"] for p in arts + feeds]
    days = {p["path"]: p["day"] for p in arts + feeds}
    new = [f'  <url><loc>{HOST}/{u}</loc><lastmod>{days.get(u, DAY)}</lastmod><!--lib--></url>' for u in add if f"{HOST}/{u}".rstrip("/") not in have]
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(keep + new) + "\n</urlset>\n")
    # RSS: newest first, 100 newest guides then the originals
    rss = (ROOT / "rss.xml").read_text()
    olditems = [i for i in re.findall(r"<item>.*?</item>", rss, re.S) if "<category>" not in i]
    date = datetime(2026, 12, 30, 9, tzinfo=timezone.utc).strftime("%a, %d %b %Y %H:%M:%S GMT")
    step = max(1, len(arts) // 100)
    items = [f'<item><title>{e(p["title"])}</title><link>{HOST}/{p["path"]}</link><guid>{HOST}/{p["path"]}</guid><category>{e(p["topic"])}</category><description>{e(p["desc"])}</description><pubDate>{date}</pubDate></item>' for p in (sorted(arts, key=lambda p: p["day"], reverse=True) if sched else arts[::step])[:100]]
    (ROOT / "rss.xml").write_text(rss[:rss.index("<item>")] + "".join(items + olditems) + "</channel></rss>\n")
    for name, title, home, lst in (("ai-feeds", "Govistudio AI Systems Index", "/ai/", old_f + feeds), ("feed", "Govistudio", "/", old_a + arts)):
        (ROOT / f"api/{name}.json").write_text(json.dumps({"version": "https://jsonfeed.org/version/1.1", "title": title, "home_page_url": HOST + home, "feed_url": f"{HOST}/api/{name}.json",
            "items": [{"id": f'{HOST}/{p["path"]}', "url": f'{HOST}/{p["path"]}', "title": p["title"], "summary": p["desc"], "tags": [p["topic"]]} for p in lst]}, ensure_ascii=False, indent=1) + "\n")
    ll = re.sub(r"\n## Library\n.*?(?=\n## |\nSitemap:)", "", (ROOT / "llms.txt").read_text(), flags=re.S)
    lib = "\n## Library\n" + f"- [All guides]({HOST}/blog/): {na} articles. Machine-readable list: {HOST}/api/feed.json\n" + "".join(f"  - [{t}]({HOST}/blog/topics/{slugify(t)}): {len(a_topics[t])}\n" for t in order) \
        + f"- [All AI system explainers]({HOST}/ai/): {nf} pages. Machine-readable list: {HOST}/api/ai-feeds.json\n" + "".join(f"  - [{f_names.get(g, g)}]({HOST}/ai/{g}): {len(f_groups[g])}\n" for g in clinic + rest)
    (ROOT / "llms.txt").write_text(ll.replace("\n## Contact", lib + "\n## Contact", 1))
    # css version stamps
    ver = {}
    def stamp(m):
        f = m[1]
        if f not in ver: ver[f] = hashlib.md5((ROOT / f.lstrip("/")).read_bytes()).hexdigest()[:8]
        return f"{f}?v={ver[f]}"
    for d_ in ("ai", "blog", "about", "terms", "privacy", "what-we-build", "products", "."):
        for f in (ROOT / d_).glob("index.html" if d_ == "." else "**/index.html"):
            t = f.read_text(); n = re.sub(r"(/_assets/(?:(?:site-bundle|site/\w+)\.css|HomeHero[\w.-]+?\.js))(?:\?v=\w+)?", stamp, t)
            n = speed.head(n, home=d_ == ".")
            if n != t: f.write_text(n)
    print(f"articles {na}, feeds {nf}, hubs {len(pages)}, held for later {len(HELD)}")


if __name__ == "__main__":
    main()
