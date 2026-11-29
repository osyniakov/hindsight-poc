#!/usr/bin/env python3
"""Naive ranked keyword search over wiki/*.md. Usage: search.py [-n N] query terms..."""
import re, sys
from pathlib import Path

WIKI = Path(__file__).resolve().parent.parent / "wiki"
args = sys.argv[1:]
limit = 10
if args[:1] == ["-n"]:
    limit, args = int(args[1]), args[2:]
terms = [t.lower() for t in re.findall(r"\w+", " ".join(args))]
if not terms:
    sys.exit("usage: search.py [-n N] query terms")

results = []
for p in WIKI.rglob("*.md"):
    text = p.read_text(encoding="utf-8")
    low = text.lower()
    title = p.stem.replace("-", " ")
    score = sum(low.count(t) + 5 * (t in title) for t in terms)
    if score:
        line = next((l.strip() for l in text.splitlines() if any(t in l.lower() for t in terms)), "")
        results.append((score, p.relative_to(WIKI), line[:120]))
for score, path, line in sorted(results, reverse=True)[:limit]:
    print(f"{score:4d}  {path}  — {line}")
