"""Read library/*.md pieces and the hand-made pages that predate them."""
import re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEYS = ("title", "desc", "topic", "input", "processing", "output")


def load_all():
    out = []
    for kind, base in (("articles", "blog"), ("feeds", "ai")):
        for f in sorted((ROOT / "library" / kind).glob("*.md")):
            for chunk in re.split(r"^=== *", f.read_text(), flags=re.M)[1:]:
                slug, _, rest = chunk.partition("\n")
                p = {"kind": kind, "file": f.name, "slug": slug.strip(), "path": f"{base}/{slug.strip()}"}
                lines = rest.split("\n")
                while lines and (m := re.match(r"(\w+): *(.*)", lines[0])) and m.group(1) in KEYS:
                    p[m.group(1)] = m.group(2).strip(); lines.pop(0)
                p["body"] = "\n".join(lines).strip()
                out.append(p)
    return out


def existing_slugs():
    """Pages committed before the library existed (they carry no generator tag)."""
    out = set()
    for base in ("ai", "blog"):
        for f in (ROOT / base).rglob("index.html"):
            if 'name="generator" content="library"' not in f.read_text():
                out.add(str(f.parent.relative_to(ROOT)))
    return out
