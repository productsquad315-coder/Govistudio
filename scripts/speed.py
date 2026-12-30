#!/usr/bin/env python3
"""Page-speed step of the build: inline only the CSS the home page uses, preload shared scripts, prefetch links on intent.
The source of truth stays in _assets/site-bundle.css and _assets/site/home.css; edit those, then run build_library.py."""
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DYNAMIC = ("is-", "has-", "op-", "pt-", "rv-", "motion", "intro", "sound", "consent")  # classes scripts may build at run time

def purge(css, corpus):
    words = set(re.findall(r"[\w-]+", corpus))
    def used(sel):
        s = re.sub(r":(?:not|is|where|has)\((?:[^()]|\([^()]*\))*\)", "", sel)
        if any(c not in words for c in re.findall(r"data-astro-cid-\w+", s)): return False
        return all(c in words or c.startswith(DYNAMIC) for c in re.findall(r"\.(-?[A-Za-z_][\w-]*)", re.sub(r"\[[^\]]*\]", "", s)))
    def split(s):
        out, d, cur = [], 0, ""
        for ch in s:
            d += (ch in "([") - (ch in ")]")
            if ch == "," and d == 0: out.append(cur); cur = ""
            else: cur += ch
        return out + [cur]
    def parse(t):
        out, i, n = "", 0, len(t)
        while i < n:
            j = i
            while j < n and t[j] not in "{;}":
                if t[j] in "\"'":
                    q = t[j]; j += 1
                    while t[j] != q: j += 2 if t[j] == "\\" else 1
                j += 1
            if j >= n: out += t[i:]; break
            if t[j] in ";}": out += t[i:j + 1]; i = j + 1; continue
            d, k = 1, j + 1
            while d: d += (t[k] == "{") - (t[k] == "}"); k += 1
            pre, body = t[i:j].strip(), t[j + 1:k - 1]; i = k
            if re.match(r"@(media|supports|layer|container)", pre):
                b = parse(body)
                if b.strip(): out += f"{pre}{{{b}}}"
            elif pre.startswith("@font-face") and "data:font" in body: continue
            elif pre.startswith("@"): out += f"{pre}{{{body}}}"
            else:
                keep = [s for s in split(pre) if used(s)]
                if keep: out += ",".join(keep) + "{" + body + "}"
        return out
    css = parse(re.sub(r"/\*.*?\*/", "", css, flags=re.S))
    return re.sub(r"\n\s*", "\n", css).strip()

def home_css(html):
    js = "".join(f.read_text() for f in (ROOT / "_assets").glob("*.js")) + (ROOT / "smooth.js").read_text()
    body = re.sub(r"<style id=\"home-css\">.*?</style>", "", html, flags=re.S)
    css = (ROOT / "_assets/site-bundle.css").read_text() + "\n" + (ROOT / "_assets/site/home.css").read_text()
    return purge(css, body + js)

RULES = '<script type="speculationrules">{"prefetch":[{"source":"document","where":{"and":[{"href_matches":"/*"},{"not":{"selector_matches":"[download],[target=_blank]"}}]},"eagerness":"moderate"}]}</script>'
SHARED = ["core.uLv_FYvw.js", "lifecycle.BS0id_Ot.js", "sound.CtTvamBj.js", "track.BOp_tytL.js", "consent.DALC6YJm.js"]

def head(html, home=False):
    html = re.sub(r"<!--speed-->.*?<!--/speed-->", "", html, flags=re.S)
    pre = "".join(f'<link rel="modulepreload" href="/_assets/{f}">' for f in SHARED) if "/_assets/BaseLayout" in html else ""
    html = html.replace("</head>", f"<!--speed-->{pre}{RULES}<!--/speed--></head>", 1)
    if home:
        html = re.sub(r'<link rel="stylesheet" href="/_assets/site(?:-bundle|/home)\.css[^"]*">|<style id="home-css">.*?</style>', "", html, flags=re.S)
        css = home_css(html); assert "</" not in css and css.count("{") == css.count("}")
        html = html.replace("<!--speed-->", f'<style id="home-css">{css}</style><!--speed-->', 1)
    return html
