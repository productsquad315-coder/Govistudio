#!/usr/bin/env python3
"""Turn this checkout into the yellow palette variant (yellow, near-black, white). Run it only in a separate copy:
git worktree add --detach /tmp/yellow && cd /tmp/yellow && python3 scripts/theme_yellow.py"""
import re, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parent.parent
MARK = "\n/* Yellow variant */\n"
if MARK in (R / "_assets/site/home.css").read_text(): sys.exit("already yellow")

# logos: near-black for the white header, white with a yellow arrow for the dark footer
a = np.array(Image.open(R / "_assets/site/logo.webp").convert("RGBA")).astype(int)
blue = (a[..., 2] - a[..., 0] > 40) & (a[..., 3] > 0)
ink, foot = a.copy(), a.copy()
ink[..., :3] = (11, 11, 15); foot[blue, :3] = (255, 212, 0)
Image.fromarray(ink.astype("uint8")).save(R / "_assets/site/logo-dark.webp", quality=92)
Image.fromarray(foot.astype("uint8")).save(R / "_assets/site/logo-yellow.webp", quality=92)

# globe: same animation, soft light on yellow with dark dots
h = next((R / "_assets").glob("HomeHero*.js")); t = h.read_text()
for old, new in {
    'rgba(92, 92, 100, 0.98)': 'rgba(255, 240, 150, 0.98)', 'rgba(44, 44, 51, 0.97)': 'rgba(255, 224, 60, 0.97)', 'rgba(23, 23, 28, 0.98)': 'rgba(255, 212, 0, 0.98)',
    'BA="255, 255, 255"': 'BA="11, 11, 15"', 'cB="rgb(255, 255, 255)",cL="rgb(255, 255, 255)",cO="rgb(190, 190, 200)"': 'cB="rgb(11, 11, 15)",cL="rgb(11, 11, 15)",cO="rgb(110, 90, 0)"',
    'rgb(216, 216, 222)': 'rgb(11, 11, 15)', 'rgba(154, 154, 166': 'rgba(255, 244, 170', 'rgba(120, 120, 130': 'rgba(255, 240, 150', 'rgba(230, 230, 235': 'rgba(255, 255, 255',
}.items():
    assert old in t, old
    t = t.replace(old, new)
h.write_text(t)

COMMON = MARK + """:root{--color-dot:#0b0b0f;--color-accent:#ffd400}
::selection{background:#ffd400;color:#0b0b0f}
.btn,.btn--secondary,.btn--md,.btn--primary,.btn--accent,.btn.btn--primary,.btn.btn--secondary,.site-footer .btn,.deck--products .deck-card__front .btn,.btn.floating-cta,.floating-cta{background:#ffd400!important;border-color:#ffd400!important;color:#0b0b0f!important}
.btn:hover,.btn.btn--primary:hover,.btn.btn--secondary:hover,.site-footer .btn:hover,.deck--products .deck-card__front .btn:hover,.floating-cta:hover{background:#ffe45c!important;border-color:#ffe45c!important;color:#0b0b0f!important}
.btn.floating-cta,.floating-cta{border:1px solid rgb(11 11 15/.55)!important}
.btn.btn--secondary{background:#fff!important;border-color:#0b0b0f!important}
.site-header .main-nav__link,.site-header .main-nav__link .roll__text,.site-header[data-astro-cid-eiyd7voq],.site-header__inner[data-astro-cid-eiyd7voq]{color:#0b0b0f!important}
html body .site-header[data-header] .gm-btn{color:#0b0b0f!important}
.gm-btn:hover{background:rgb(11 11 15/.08)}.gm-btn:focus-visible{outline-color:#0b0b0f}
html body .site-header[data-header] .gm a.gm-call{background:#ffd400;color:#0b0b0f!important}
.feed-section a,.feed-lead a,.pp-links a,.lib-count a,.feed-note a{text-decoration-color:#ffd400;text-decoration-thickness:.16em}
.feed-section blockquote{border-left-color:#ffd400;background:#fffbe0}.lib-table th{background:#fff3b0}
"""
PILL = """.site-header__inner[data-astro-cid-eiyd7voq]{background:#fff!important;box-shadow:0 0 0 1px rgb(11 11 15/.08)!important}
"""
BAR = """.site-header[data-astro-cid-eiyd7voq],.site-header[data-scrolled="true"]{background:#fff!important;border-bottom-color:rgb(11 11 15/.12)!important}
"""
HERO = """.case-hero{padding-bottom:clamp(1.75rem,4vw,3rem)!important}
.case-hero,.pp-hero{background:radial-gradient(90% 60% at 60% 0,#ffee94,#ffd40000),#ffd400}
.pp-hero .btn.btn--primary{background:#0b0b0f!important;border-color:#0b0b0f!important;color:#fff!important}
.case-hero .t-muted,.case-hero .t-label,.pp-hero .t-muted,.pp-hero .t-label{color:#3d3300!important}
"""
HOME = """.hero{--color-text:#0b0b0f!important;--color-text-muted:#3d3300!important;background:#ffd400!important;color:#0b0b0f}
.hero .hero__sticky{background:#ffd400!important}
.hero .hero__line,.hero .lines,.hero .hero__line--b,.hero .hero__line--b .line__inner{color:#0b0b0f!important}
.road-journey-shell,.road-journey-shell .journey,.road-journey-shell .journey__sticky{background:#0b0b0f!important;color:#fff!important}
.road-journey-shell .journey__head h2,.road-journey-shell .journey__label,.road-journey-shell .journey__copy{color:#fff!important}
.road-journey-shell .journey__phases,.road-journey-shell .journey__phases .t-label,.road-journey-shell .section-label{color:#b4b4be!important}
.journey__road-surface{fill:#2e2e36}
.road-journey-shell .journey__road-edges line{stroke:#fff!important}
.road-journey-shell .journey__road-lines line{stroke:rgb(255 255 255/.2)!important}
.road-journey-shell .journey__road-center{stroke:#ffd400!important}
.road-journey-shell .journey__click,.road-journey-shell .journey__fill,.road-journey-shell .journey__dot{background:#ffd400!important;border-color:#ffd400!important;color:#0b0b0f!important}
@media(max-width:899px){.road-journey-shell .journey__road-center{opacity:.35}}
.stance,.has-motion .stance__sticky[data-astro-cid-x2ze4kq6]{background-color:#ffd400!important}
.has-motion .stance__sticky[data-astro-cid-x2ze4kq6]{background-image:radial-gradient(48% 42% at 50% 50%,#ffee94,#ffd40000)!important}
.stance .w,.stance .w--lead,.stance__sentence .w,.stance__sentence[data-astro-cid-x2ze4kq6] .w--lead[data-astro-cid-x2ze4kq6]{color:#0b0b0f!important}
"""
for n in ("home", "pages", "product", "work", "check"):
    f = R / f"_assets/site/{n}.css"
    f.write_text(f.read_text() + COMMON + (PILL if n in ("home", "pages") else BAR) + (HOME if n == "home" else HERO))
subprocess.run([sys.executable, "scripts/build_library.py"], cwd=R, check=True)
for f in R.rglob("index.html"):
    if "node_modules" in f.parts: continue
    s = f.read_text()
    n = re.sub(r'(class="brand__logo-image"[^>]*?src=")/_assets/site/logo\.webp', r"\1/_assets/site/logo-dark.webp", s)
    n = re.sub(r'(class="govistudio-footer-logo"[^>]*?src=")/_assets/site/logo\.webp', r"\1/_assets/site/logo-yellow.webp", n)
    n = re.sub(r'(name="theme-color" content=")#\w+', r"\1#ffd400", n)
    if n != s: f.write_text(n)
print("yellow variant ready")
