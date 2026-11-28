#!/usr/bin/env python3
"""Structural wiki lint: broken wikilinks, orphans, pages missing from index, missing frontmatter."""
import re, sys
from pathlib import Path

WIKI = Path(__file__).resolve().parent.parent / "wiki"
LINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
pages = {p.stem: p for p in WIKI.rglob("*.md")}
inbound = {s: set() for s in pages}
problems = []

for stem, p in pages.items():
    text = p.read_text(encoding="utf-8")
    if stem not in ("index", "log") and not text.startswith("---"):
        problems.append(f"{p.relative_to(WIKI)}: missing frontmatter")
    for m in LINK.finditer(text):
        t = m.group(1).strip()
        if t not in pages:
            problems.append(f"{p.relative_to(WIKI)}: broken link [[{t}]]")
        elif t != stem:
            inbound[t].add(stem)

index_text = pages["index"].read_text(encoding="utf-8") if "index" in pages else ""
for stem in pages:
    if stem in ("index", "log"):
        continue
    if stem != "overview" and not inbound[stem] - {"index"}:
        problems.append(f"{pages[stem].relative_to(WIKI)}: orphan (no inbound links besides index)")
    if f"[[{stem}]]" not in index_text:
        problems.append(f"{pages[stem].relative_to(WIKI)}: not listed in index.md")

print("\n".join(problems) if problems else "OK: no problems found")
sys.exit(1 if problems else 0)
