#!/usr/bin/env python3
"""Remove pieces from the library by slug and unlink references to them. Usage: drop_pieces.py feeds|articles slug..."""
import re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent / "library"
kind, slugs = sys.argv[1], sys.argv[2:]
base = "blog" if kind == "articles" else "ai"
for f in (R / kind).glob("*.md"):
    t = f.read_text(); parts = re.split(r"(?m)^(?==== )", t)
    keep = [p for p in parts if not any(p.startswith(f"=== {s}\n") for s in slugs)]
    if len(keep) != len(parts): f.write_text("".join(keep)); print("dropped", len(parts) - len(keep), "from", f.name)
for f in R.glob("*/*.md"):
    t = n = f.read_text()
    for s in slugs: n = re.sub(rf"\[([^\]]+)\]\(/{base}/{re.escape(s)}/?\)", r"\1", n)
    if n != t: f.write_text(n); print("unlinked in", f.name)
