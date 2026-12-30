#!/usr/bin/env python3
"""Check library pieces. Usage: check_library.py [id-prefix] (no prefix: everything)."""
import re, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from library import load_all, existing_slugs  # noqa: E402

QUOTA = {"articles": 99, "feeds": 88}
WORDS = {"articles": (480, 1100), "feeds": (260, 650)}
BANNED = re.compile(r"\b(seamless(ly)?|robust|leverag\w+|unlock\w*|revolutioni[sz]\w+|game[- ]changer|cutting-edge|delv\w+|empower\w*|elevat(e|es|ing) your|in today's|in conclusion|fast-paced|GoviDental|KiwiHealth)\b|—", re.I)
PCT = re.compile(r"\b\d+(\.\d+)?\s?(%|per cent|percent)|\b(studies|research|surveys?) (show|suggest|found|indicate)", re.I)
MONEY = re.compile(r"[₹$£€]\s?\d")
EXAMPLE = re.compile(r"\b(say|suppose|imagine|example|assume|if|illustrat\w+|made-up|hypothetical|sample)\b", re.I)


def shingles(text, n=9):
    w = re.findall(r"[a-z0-9']+", text.lower())
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def main():
    want = sys.argv[1] if len(sys.argv) > 1 else ""
    pieces = load_all()
    problems = defaultdict(list)
    slugs = Counter(p["path"] for p in pieces)
    titles = Counter(p.get("title", "").lower() for p in pieces)
    old = existing_slugs()
    owner = defaultdict(list)
    for p in pieces:
        p["sh"] = shingles(p["body"])
        for s in p["sh"]:
            owner[s].append(p["path"])
    valid = old | set(slugs) | {"products/govihms", "products/concreteos", "ai", "blog", "about", "what-we-build"}
    mine = [p for p in pieces if p["file"].startswith(want)]
    heads = Counter(h for p in mine for h in re.findall(r"^## (.+)$", p["body"], re.M) if h != "FAQ")
    for p in mine:
        e = problems[f'{p["file"]}: {p["path"]}'].append
        for k in ("title", "desc", "topic") + (("input", "processing", "output") if p["kind"] == "feeds" else ()):
            if not p.get(k): e(f"missing {k}")
        if slugs[p["path"]] > 1 or p["path"] in old: e("slug already used")
        if titles[p.get("title", "").lower()] > 1: e("title already used")
        if not 20 <= len(p.get("title", "")) <= 80: e(f'title length {len(p.get("title",""))}')
        if not 90 <= len(p.get("desc", "")) <= 170: e(f'desc length {len(p.get("desc",""))}')
        if not re.fullmatch(r"[a-z0-9-]+(/[a-z0-9-]+)+", p["path"]): e("bad slug")
        n = len(p["body"].split()); lo, hi = WORDS[p["kind"]]
        if not lo <= n <= hi: e(f"{n} words, want {lo}-{hi}")
        full = " ".join([p.get("title", ""), p.get("desc", ""), p.get("input", ""), p.get("processing", ""), p.get("output", ""), p["body"]])
        for m in BANNED.finditer(full): e(f'banned: "{m.group(0)}"')
        for para in p["body"].split("\n"):
            if PCT.search(para) and not EXAMPLE.search(p["body"]): e("statistic without labelled example: " + para[:80])
            if MONEY.search(para) and not EXAMPLE.search(p["body"]): e("price without labelled example: " + para[:80])
        if "## FAQ" not in p["body"] or p["body"].count("\n### ") < 2: e("needs a FAQ with 2+ questions")
        if len(re.findall(r"^## ", p["body"], re.M)) < 3: e("needs 2+ sections before the FAQ")
        for l in re.findall(r"\]\(([^)]+)\)", p["body"]):
            if l.startswith("/") and l.split("#")[0].strip("/") not in valid: e(f"broken link {l}")
            elif not l.startswith(("/", "mailto:hello@govistudio.com", "https://govihms.com")): e(f"external link {l}")
        shared = Counter(o for s in p["sh"] for o in owner[s] if o != p["path"])
        for o, c in shared.most_common(1):
            if c > max(12, .06 * len(p["sh"])): e(f"repeats {c} nine-word runs from {o}")
    for h, c in heads.items():
        if c > 4: problems["headings"].append(f'"## {h}" used {c} times, vary it')
    bad = {k: v for k, v in problems.items() if v}
    for k, v in list(bad.items())[:60]:
        print(k, "->", "; ".join(v))
    kinds = Counter(p["kind"] for p in mine)
    ok = not bad
    if want:
        kind = "feeds" if want.startswith("f") else "articles"
        need = QUOTA[kind]
        print(f"{kinds[kind]}/{need} pieces, {len(bad)} with problems")
        ok = ok and kinds[kind] >= need
    else:
        print(dict(kinds), f"{len(bad)} with problems")
    print("PASS" if ok else "NOT DONE")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
