#!/usr/bin/env python3
"""Query the team bank.  recall = ranked facts; reflect = synthesized answer.

  hindsight_ask.py recall  "who owns the billing service?"
  hindsight_ask.py reflect "why did we pick Postgres over Mongo?" --tags kind:decisions
"""
import argparse
from _hs import bank_id, client

ap = argparse.ArgumentParser()
ap.add_argument("mode", choices=["recall", "reflect"])
ap.add_argument("query")
ap.add_argument("--tags", nargs="*", help="e.g. kind:decisions topic:billing")
ap.add_argument("--match", default="any", choices=["any", "all", "any_strict", "all_strict", "exact"])
ap.add_argument("--budget", default="mid", choices=["low", "mid", "high"])
a = ap.parse_args()
c, bid = client(), bank_id()

if a.mode == "recall":
    r = c.recall(bid, a.query, budget=a.budget, tags=a.tags, tags_match=a.match)
    for x in r.results:
        md = getattr(x, "metadata", None) or {}
        print(f"- {x.text}\n    [{md.get('path') or getattr(x, 'document_id', '')}]")
else:
    r = c.reflect(bid, a.query, budget=a.budget, tags=a.tags, tags_match=a.match, include_facts=True)
    print(r.text)
