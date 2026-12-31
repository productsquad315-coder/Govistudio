#!/usr/bin/env python3
"""Turn this checkout into the one of the premium palettes below. Run it only in a separate copy:
git worktree add --detach /tmp/palette && cd /tmp/palette && python3 scripts/theme_palette.py NAME"""
import re, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parent.parent
# dark: hero, deep: road and footer, card: product cards and menu, road, mute: quiet text on dark,
# accent + hover, tint: pale section, tint2: its soft centre, paper: page background, label: small text on tint, glow: globe
P = {
    "midnight": dict(dark="#101b31", deep="#0a1222", card="#16233d", road="#24324d", mute="#aab4c6", accent="#dcc79c", hover="#cfb683", tint="#eee6d6", tint2="#f8f3e9", paper="#fbf9f4", ink="#0f1829", label="#5f5540", glow=(38, 56, 92)),
    "burgundy": dict(dark="#3d1020", deep="#260912", card="#481728", road="#532437", mute="#d3b3b8", accent="#ecc9bd", hover="#e2b5a6", tint="#f3e1da", tint2="#fbf1ec", paper="#fdf9f7", ink="#2c0c17", label="#7a4450", glow=(104, 38, 60)),
    "graphite": dict(dark="#15191f", deep="#0e1116", card="#1d232b", road="#2f3742", mute="#a5afbb", accent="#a9d3f0", hover="#8fc3e8", tint="#e1ecf4", tint2="#f3f8fb", paper="#fafbfc", ink="#12161c", label="#48596a", glow=(56, 70, 86)),
}[sys.argv[1]]
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
mix = lambda a, b, k: tuple(round(x + (y - x) * k) for x, y in zip(a, b))
js = lambda c: ", ".join(map(str, c))
MARK = "\n/* Palette variant */\n"
if MARK in (R / "_assets/site/home.css").read_text(): sys.exit("already themed")

# logos: deep purple for the white header, white with a pink arrow for the dark footer
a = np.array(Image.open(R / "_assets/site/logo.webp").convert("RGBA")).astype(int)
blue = (a[..., 2] - a[..., 0] > 40) & (a[..., 3] > 0)
ink, foot = a.copy(), a.copy()
ink[..., :3] = rgb(P["ink"]); foot[blue, :3] = rgb(P["accent"])
Image.fromarray(ink.astype("uint8")).save(R / "_assets/site/logo-dark.webp", quality=92)
Image.fromarray(foot.astype("uint8")).save(R / "_assets/site/logo-foot.webp", quality=92)

# globe: same animation, purple sphere, pink rim, light dots
h = next((R / "_assets").glob("HomeHero*.js")); t = h.read_text()
A, D, G = rgb(P["accent"]), rgb(P["dark"]), P["glow"]
for old, new in {
    'rgba(92, 92, 100, 0.98)': f'rgba({js(G)}, 0.9)', 'rgba(44, 44, 51, 0.97)': f'rgba({js(mix(D, G, .45))}, 0.9)', 'rgba(23, 23, 28, 0.98)': f'rgba({js(D)}, 0.95)',
    'cO="rgb(190, 190, 200)"': f'cO="rgb({js(rgb(P["mute"]))})"', 'rgb(216, 216, 222)': f'rgb({js(A)})',
    'rgba(154, 154, 166': f'rgba({js(mix(G, A, .6))}', 'rgba(120, 120, 130': f'rgba({js(mix(G, A, .6))}', 'rgba(230, 230, 235': f'rgba({js(mix(A, (255,) * 3, .3))}',
}.items():
    assert old in t, old
    t = t.replace(old, new)
h.write_text(t)

COMMON = MARK + """:root{--color-dot:#0b0b0f;--color-accent:@accent}
::selection{background:@accent;color:#0b0b0f}
.btn,.btn--secondary,.btn--md,.btn--primary,.btn--accent,.btn.btn--primary,.btn.btn--secondary,.site-footer .btn,.deck--products .deck-card__front .btn,.btn.floating-cta,.floating-cta{background:@accent!important;border-color:@accent!important;color:#0b0b0f!important}
.btn:hover,.btn.btn--primary:hover,.btn.btn--secondary:hover,.site-footer .btn:hover,.deck--products .deck-card__front .btn:hover,.floating-cta:hover{background:@hover!important;border-color:@hover!important;color:#0b0b0f!important}
.btn.floating-cta,.floating-cta{border:1px solid rgb(11 11 15/.55)!important}
.btn.btn--secondary{background:#fff!important;border-color:#0b0b0f!important}
.site-header .main-nav__link,.site-header .main-nav__link .roll__text,.site-header[data-astro-cid-eiyd7voq],.site-header__inner[data-astro-cid-eiyd7voq]{color:#0b0b0f!important}
.site-footer{background:@deep!important}.gm{background:@card;border-color:@dark}.gm small{color:@mute}
html,body,.rp,.rp--space,.rp--bg,.rp__shape,.rp__content{background-color:@paper!important}
html body .site-header[data-header] .gm-btn{color:#0b0b0f!important}
.gm-btn:hover{background:rgb(11 11 15/.08)}.gm-btn:focus-visible{outline-color:#0b0b0f}
html body .site-header[data-header] .gm a.gm-call{background:@accent;color:#0b0b0f!important}
.feed-section a,.feed-lead a,.pp-links a,.lib-count a,.feed-note a{text-decoration-color:@accent;text-decoration-thickness:.16em}
.feed-section blockquote{border-left-color:@accent;background:@tint2}.lib-table th{background:@tint}
"""
PILL = """.site-header__inner[data-astro-cid-eiyd7voq]{background:#fff!important;box-shadow:0 0 0 1px rgb(11 11 15/.08)!important}
"""
BAR = """.site-header[data-astro-cid-eiyd7voq],.site-header[data-scrolled="true"]{background:#fff!important;border-bottom-color:rgb(11 11 15/.12)!important}
"""
HERO = """.case-hero{padding-bottom:clamp(1.75rem,4vw,3rem)!important}
.case-hero,.pp-hero{background:linear-gradient(115deg,@tint2,@tint)}
.case-hero h1,.pp-hero h1{color:@ink}
.pp-hero .btn.btn--primary{background:@dark!important;border-color:@dark!important;color:#fff!important}
.case-hero .t-muted,.case-hero .t-label,.pp-hero .t-muted,.pp-hero .t-label{color:@label!important}
"""
HOME = """html,body{color:@ink!important}
.hero{--color-text:#fff!important;--color-text-muted:@mute!important;background:@dark!important;color:#fff}
.hero .hero__sticky{background:@dark!important}
.hero{--color-dot:@accent}.hero .dot,.hero .dot--lg{background:@accent!important}
.hero .hero__line,.hero .lines{color:#fff!important}
.hero .hero__line--b,.hero .hero__line--b .line__inner{color:@accent!important}
.road-journey-shell,.road-journey-shell .journey,.road-journey-shell .journey__sticky{background:@deep!important;color:#fff!important}
.road-journey-shell .journey__head h2,.road-journey-shell .journey__label,.road-journey-shell .journey__copy{color:#fff!important}
.road-journey-shell .journey__phases,.road-journey-shell .journey__phases .t-label,.road-journey-shell .section-label{color:@mute!important}
.journey__road-surface{fill:@road}
.road-journey-shell .journey__road-edges line{stroke:#fff!important}
.road-journey-shell .journey__road-lines line{stroke:rgb(255 255 255/.2)!important}
.road-journey-shell .journey__road-center{stroke:@accent!important}
.road-journey-shell .journey__click,.road-journey-shell .journey__fill,.road-journey-shell .journey__dot{background:@accent!important;border-color:@accent!important;color:@ink!important}
@media(max-width:899px){.road-journey-shell .journey__road-center{opacity:.35}}
.deck--products .deck-card__front{background:@card!important}
.deck--products .deck-card__front .fcase__label,.deck--products .deck-card__front .fcase__meta,.deck--products .deck-card__front .fcase__meta span{color:@mute}
.stance,.has-motion .stance__sticky[data-astro-cid-x2ze4kq6]{background-color:@tint!important}
.has-motion .stance__sticky[data-astro-cid-x2ze4kq6]{background-image:radial-gradient(60% 55% at 50% 50%,@tint2,@tint00)!important}
.stance .w,.stance .w--lead,.stance__sentence .w,.stance__sentence[data-astro-cid-x2ze4kq6] .w--lead[data-astro-cid-x2ze4kq6]{color:@ink!important}
"""
def paint(css):
    css = css.replace("@tint00", P["tint"] + "00")
    return re.sub(r"@(dark|deep|card|road|mute|accent|hover|tint2|tint|paper|ink|label)\b", lambda m: P[m[1]], css)
for n in ("home", "pages", "product", "work", "check"):
    f = R / f"_assets/site/{n}.css"
    f.write_text(f.read_text() + paint(COMMON + (PILL if n in ("home", "pages") else BAR) + (HOME if n == "home" else HERO)))
subprocess.run([sys.executable, "scripts/build_library.py"], cwd=R, check=True)
for f in R.rglob("index.html"):
    if "node_modules" in f.parts: continue
    s = f.read_text()
    n = re.sub(r'(class="brand__logo-image"[^>]*?src=")/_assets/site/logo\.webp', r"\1/_assets/site/logo-dark.webp", s)
    n = re.sub(r'(class="govistudio-footer-logo"[^>]*?src=")/_assets/site/logo\.webp', r"\1/_assets/site/logo-foot.webp", n)
    n = re.sub(r'(name="theme-color" content=")#\w+', r"\g<1>" + P["dark"], n)
    if n != s: f.write_text(n)
print("palette ready")
