#!/usr/bin/env python3
"""List the closest pairs of pieces by meaning-bearing words (TF-IDF cosine), across all writers."""
import math, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from library import load_all
kind, top = sys.argv[1], int(sys.argv[2])
P = [p for p in load_all() if p["kind"] == kind]
def toks(s): return [w[:-1] if w.endswith("s") else w for w in re.findall(r"[a-z]{3,}", s.lower())]
docs = [Counter(toks(" ".join([p["title"]] * 4 + [p["desc"]] * 2 + [p.get("input", ""), p.get("output", "")] + [p["body"]]))) for p in P]
df = Counter(w for d in docs for w in d)
vec, inv = [], defaultdict(list)
for i, d in enumerate(docs):
    v = {w: (1 + math.log(c)) * math.log(len(P) / df[w]) for w, c in d.items() if df[w] < len(P) * .2}
    n = math.sqrt(sum(x * x for x in v.values())); v = {w: x / n for w, x in v.items()}
    vec.append(v)
    for w, x in v.items(): inv[w].append((i, x))
pairs = []
for i, v in enumerate(vec):
    s = defaultdict(float)
    for w, x in v.items():
        for j, y in inv[w]:
            if j < i: s[j] += x * y
    pairs += [(c, i, j) for j, c in s.items() if c > .25]
for c, i, j in sorted(pairs, reverse=True)[:top]: print(f'{c:.2f} {P[i]["file"][:3]} {P[i]["slug"]} | {P[j]["file"][:3]} {P[j]["slug"]}')
print(len(P), "pieces")
