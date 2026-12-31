#!/usr/bin/env python3
"""Turn this checkout into the purple and pink palette variant. Run it only in a separate copy:
git worktree add --detach /tmp/purple && cd /tmp/purple && python3 scripts/theme_purple.py"""
import re, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parent.parent
MARK = "\n/* Purple variant */\n"
if MARK in (R / "_assets/site/home.css").read_text(): sys.exit("already purple")

# logos: deep purple for the white header, white with a pink arrow for the dark footer
a = np.array(Image.open(R / "_assets/site/logo.webp").convert("RGBA")).astype(int)
blue = (a[..., 2] - a[..., 0] > 40) & (a[..., 3] > 0)
ink, foot = a.copy(), a.copy()
ink[..., :3] = (42, 20, 84); foot[blue, :3] = (244, 180, 212)
Image.fromarray(ink.astype("uint8")).save(R / "_assets/site/logo-dark.webp", quality=92)
Image.fromarray(foot.astype("uint8")).save(R / "_assets/site/logo-pink.webp", quality=92)

# globe: same animation, purple sphere, pink rim, light dots
h = next((R / "_assets").glob("HomeHero*.js")); t = h.read_text()
for old, new in {
    'rgba(92, 92, 100, 0.98)': 'rgba(104, 66, 160, 0.9)', 'rgba(44, 44, 51, 0.97)': 'rgba(80, 44, 136, 0.9)', 'rgba(23, 23, 28, 0.98)': 'rgba(66, 33, 116, 0.95)',
    'cO="rgb(190, 190, 200)"': 'cO="rgb(206, 176, 232)"', 'rgb(216, 216, 222)': 'rgb(244, 180, 212)',
    'rgba(154, 154, 166': 'rgba(206, 150, 214', 'rgba(120, 120, 130': 'rgba(206, 150, 214', 'rgba(230, 230, 235': 'rgba(244, 196, 222',
}.items():
    assert old in t, old
    t = t.replace(old, new)
h.write_text(t)

COMMON = MARK + """:root{--color-dot:#0b0b0f;--color-accent:#f4b4d4}
::selection{background:#f4b4d4;color:#0b0b0f}
.btn,.btn--secondary,.btn--md,.btn--primary,.btn--accent,.btn.btn--primary,.btn.btn--secondary,.site-footer .btn,.deck--products .deck-card__front .btn,.btn.floating-cta,.floating-cta{background:#f4b4d4!important;border-color:#f4b4d4!important;color:#0b0b0f!important}
.btn:hover,.btn.btn--primary:hover,.btn.btn--secondary:hover,.site-footer .btn:hover,.deck--products .deck-card__front .btn:hover,.floating-cta:hover{background:#ee9dc6!important;border-color:#ee9dc6!important;color:#0b0b0f!important}
.btn.floating-cta,.floating-cta{border:1px solid rgb(11 11 15/.55)!important}
.btn.btn--secondary{background:#fff!important;border-color:#0b0b0f!important}
.site-header .main-nav__link,.site-header .main-nav__link .roll__text,.site-header[data-astro-cid-eiyd7voq],.site-header__inner[data-astro-cid-eiyd7voq]{color:#0b0b0f!important}
.site-footer{background:#1c0e38!important}.gm{background:#2a1454;border-color:#4a2580}.gm small{color:#cdb6e6}
html body .site-header[data-header] .gm-btn{color:#0b0b0f!important}
.gm-btn:hover{background:rgb(11 11 15/.08)}.gm-btn:focus-visible{outline-color:#0b0b0f}
html body .site-header[data-header] .gm a.gm-call{background:#f4b4d4;color:#0b0b0f!important}
.feed-section a,.feed-lead a,.pp-links a,.lib-count a,.feed-note a{text-decoration-color:#f4b4d4;text-decoration-thickness:.16em}
.feed-section blockquote{border-left-color:#f4b4d4;background:#fdf3f8}.lib-table th{background:#fae3ee}
"""
PILL = """.site-header__inner[data-astro-cid-eiyd7voq]{background:#fff!important;box-shadow:0 0 0 1px rgb(11 11 15/.08)!important}
"""
BAR = """.site-header[data-astro-cid-eiyd7voq],.site-header[data-scrolled="true"]{background:#fff!important;border-bottom-color:rgb(11 11 15/.12)!important}
"""
HERO = """.case-hero{padding-bottom:clamp(1.75rem,4vw,3rem)!important}
.case-hero,.pp-hero{background:linear-gradient(115deg,#ead9f8,#fbdcea)}
.case-hero h1,.pp-hero h1{color:#2a1454}
.pp-hero .btn.btn--primary{background:#4a2580!important;border-color:#4a2580!important;color:#fff!important}
.case-hero .t-muted,.case-hero .t-label,.pp-hero .t-muted,.pp-hero .t-label{color:#5a3a86!important}
"""
HOME = """html,body{color:#1f1140!important}
.hero{--color-text:#fff!important;--color-text-muted:#dcc6f0!important;background:#422174!important;color:#fff}
.hero .hero__sticky{background:#422174!important}
.hero{--color-dot:#f4b4d4}.hero .dot,.hero .dot--lg{background:#f4b4d4!important}
.hero .hero__line,.hero .lines{color:#fff!important}
.hero .hero__line--b,.hero .hero__line--b .line__inner{color:#f4b4d4!important}
.road-journey-shell,.road-journey-shell .journey,.road-journey-shell .journey__sticky{background:#1c0e38!important;color:#fff!important}
.road-journey-shell .journey__head h2,.road-journey-shell .journey__label,.road-journey-shell .journey__copy{color:#fff!important}
.road-journey-shell .journey__phases,.road-journey-shell .journey__phases .t-label,.road-journey-shell .section-label{color:#cdb6e6!important}
.journey__road-surface{fill:#3a2464}
.road-journey-shell .journey__road-edges line{stroke:#fff!important}
.road-journey-shell .journey__road-lines line{stroke:rgb(255 255 255/.2)!important}
.road-journey-shell .journey__road-center{stroke:#f4b4d4!important}
.road-journey-shell .journey__click,.road-journey-shell .journey__fill,.road-journey-shell .journey__dot{background:#f4b4d4!important;border-color:#f4b4d4!important;color:#1f1140!important}
@media(max-width:899px){.road-journey-shell .journey__road-center{opacity:.35}}
.deck--products .deck-card__front{background:#2a1454!important}
.deck--products .deck-card__front .fcase__label,.deck--products .deck-card__front .fcase__meta,.deck--products .deck-card__front .fcase__meta span{color:#cdb6e6}
.stance,.has-motion .stance__sticky[data-astro-cid-x2ze4kq6]{background-color:#f8d3e4!important}
.has-motion .stance__sticky[data-astro-cid-x2ze4kq6]{background-image:radial-gradient(60% 55% at 50% 50%,#ead9f8,#f8d3e400)!important}
.stance .w,.stance .w--lead,.stance__sentence .w,.stance__sentence[data-astro-cid-x2ze4kq6] .w--lead[data-astro-cid-x2ze4kq6]{color:#2a1454!important}
"""
for n in ("home", "pages", "product", "work", "check"):
    f = R / f"_assets/site/{n}.css"
    f.write_text(f.read_text() + COMMON + (PILL if n in ("home", "pages") else BAR) + (HOME if n == "home" else HERO))
subprocess.run([sys.executable, "scripts/build_library.py"], cwd=R, check=True)
for f in R.rglob("index.html"):
    if "node_modules" in f.parts: continue
    s = f.read_text()
    n = re.sub(r'(class="brand__logo-image"[^>]*?src=")/_assets/site/logo\.webp', r"\1/_assets/site/logo-dark.webp", s)
    n = re.sub(r'(class="govistudio-footer-logo"[^>]*?src=")/_assets/site/logo\.webp', r"\1/_assets/site/logo-pink.webp", n)
    n = re.sub(r'(name="theme-color" content=")#\w+', r"\1#422174", n)
    if n != s: f.write_text(n)
print("purple variant ready")
