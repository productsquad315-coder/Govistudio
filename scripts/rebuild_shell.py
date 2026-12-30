#!/usr/bin/env python3
"""Wrap every static page in the shared Govistudio shell (header, footer, CSS).

Keeps each page's own <title>, meta, canonical, JSON-LD and <main> content.
The homepage body comes from scripts/home-main.html. Safe to re-run.

    python3 scripts/rebuild_shell.py
"""
import hashlib, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAL = "https://calendly.com/hello-govistudio/30min"
HOME_TITLE = "Govistudio- AI for Your Business"
SKIP = ("public/", "projekte/", "potenzial-check/", "scripts/")
TRADES = [
    ("dental-clinics", "Dental clinics"), ("healthcare", "Hospitals &amp; healthcare"),
    ("education", "Education &amp; training"), ("hvac-services", "HVAC services"),
    ("plumbing-services", "Home services"), ("salon-beauty", "Salons &amp; beauty"),
    ("auto-services", "Auto services"), ("real-estate", "Real estate"),
    ("concrete-plants", "Concrete plants"), ("hardware-building", "Hardware &amp; building"),
    ("manufacturing", "Manufacturing"), ("logistics", "Logistics"),
    ("retail", "Retail"), ("restaurants-cafes", "Restaurants &amp; cafés"),
    ("wholesale-distribution", "Wholesale &amp; distribution"), ("professional-services", "Professional services"),
]


def versioned(path):
    return f"/{path}?v={hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:8]}"


def nav(page):
    items = [("/#products", "Products"), ("/#industries", "Industries"), ("/ai/", "AI Systems"), ("/blog/", "Insights")]
    out = []
    for href, label in items:
        current = ' aria-current="true"' if page.startswith(href.strip("/") + "/") and "#" not in href else ""
        out.append(f'<li><a href="{href}"{current}>{label}</a></li>')
    return "".join(out)


def shell(page, head, main):
    home = page == "index.html"
    css = versioned("_assets/site/site.css")
    script = f'<script src="{versioned("_assets/site/home.js")}" defer></script>' if home else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
{head}
<link rel="stylesheet" href="{css}">
<script type="speculationrules">{{"prefetch":[{{"where":{{"href_matches":"/*"}},"eagerness":"moderate"}}]}}</script>
{script}
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="top on-ink"><div class="wrap">
<a class="top__logo" href="/"><img src="/_assets/site/logo.webp" alt="Govistudio" width="260" height="139"></a>
<nav aria-label="Main navigation"><ul role="list">{nav(page)}</ul></nav>
<a class="btn btn--primary" href="{CAL}">Let’s talk</a>
</div></header>
{main}
<footer class="foot"><div class="wrap">
<div class="foot__main"><h2>Let’s build AI that works for your business.</h2>
<div class="foot__contact"><a href="tel:+918072396986">+91 8072396986</a><a href="mailto:hello@govistudio.com">hello@govistudio.com</a></div></div>
<ul class="foot__links" role="list"><li><a href="/about/">About Us</a></li><li><a href="/what-we-build/">What We Build</a></li><li><a href="/ai/">AI Systems</a></li><li><a href="/blog/">Insights</a></li><li><a href="/privacy/">Privacy Policy</a></li><li><a href="/terms/">Terms</a></li></ul>
<p class="foot__legal">© 2026 Govistudio AI LLP</p>
</div></footer>
</body>
</html>
"""


def clean_head(page, html):
    src = html[: html.index("</head>")]
    src = re.sub(r"<style\b.*?</style>", "", src, flags=re.S)
    ld = re.findall(r'<script type="application/ld\+json">.*?</script>', src, re.S)
    tags = re.findall(r"<title>.*?</title>|<meta\b[^>]*>|<link\b[^>]*>", re.sub(r"<script\b.*?</script>", "", src, flags=re.S), re.S)
    head = "\n".join([t for t in tags if 'rel="stylesheet"' not in t] + ld)
    head = re.sub(r'(name="theme-color" content=")[^"]*', r"\g<1>#06222e", head)
    head = head.replace('property="og:site_name" content="govi"', 'property="og:site_name" content="Govistudio"')
    head = re.sub(r'("name":\s*)"govi"', r'\1"Govistudio"', head)
    head = re.sub(r"\| govi(?=</title>|\")", "| Govistudio", head)
    if page == "index.html":
        head = re.sub(r"<title>.*?</title>", f"<title>{HOME_TITLE}</title>", head)
        head = re.sub(r'(property="og:title" content=")[^"]*', rf"\g<1>{HOME_TITLE}", head)
        head = re.sub(r'(name="twitter:title" content=")[^"]*', rf"\g<1>{HOME_TITLE}", head)
    return head


def home_main():
    cards = "\n".join(
        f'<li><img src="/_assets/industries/thumbs/{slug}.webp" alt="" width="480" height="300" loading="lazy" decoding="async"><span>{label}</span></li>'
        for slug, label in TRADES)
    return (ROOT / "scripts/home-main.html").read_text().strip().replace("{{CAL}}", CAL).replace("{{TRADES}}", cards)


def main():
    pages = subprocess.check_output(["git", "ls-files", "*.html"], cwd=ROOT, text=True).split("\n")
    n = 0
    for page in filter(None, pages):
        if page.startswith(SKIP):
            continue
        path = ROOT / page
        html = path.read_text()
        body = home_main() if page == "index.html" else re.search(r"<main\b.*?</main>", html, re.S).group(0)
        path.write_text(shell(page, clean_head(page, html), body))
        n += 1
    print(f"{n} pages rebuilt")


if __name__ == "__main__":
    main()
