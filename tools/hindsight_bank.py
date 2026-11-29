#!/usr/bin/env python3
"""Create/update the team memory bank from bank/config.json (idempotent).

Applies missions + disposition, directives and mental models. Re-run after editing the file.
Usage: hindsight_bank.py [--config bank/config.json]
"""
import argparse, json
from _hs import ROOT, bank_id, client

ap = argparse.ArgumentParser()
ap.add_argument("--config", default=str(ROOT / "bank/config.json"))
a = ap.parse_args()
cfg = json.load(open(a.config))
bid = bank_id()
c = client()

d = cfg.get("disposition", {})
c.create_bank(bank_id=bid, name=cfg.get("name"), mission=None,
              disposition_skepticism=d.get("skepticism"),
              disposition_literalism=d.get("literalism"),
              disposition_empathy=d.get("empathy"))
c.update_bank_config(bid, reflect_mission=cfg.get("reflect_mission"),
                     retain_mission=cfg.get("retain_mission"),
                     observations_mission=cfg.get("observations_mission"),
                     enable_observations=True)
print(f"bank {bid}: config applied")

existing = {getattr(x, "name", None) for x in (getattr(c.list_directives(bid), "items", None) or [])}
for dr in cfg.get("directives", []):
    if dr["name"] in existing:
        print(f"directive {dr['name']}: exists (edit in control plane UI to change)")
        continue
    c.create_directive(bank_id=bid, name=dr["name"], content=dr["content"], priority=dr.get("priority", 0))
    print(f"directive {dr['name']}: created")

have = {getattr(x, "id", None) for x in (getattr(c.list_mental_models(bid), "items", None) or [])}
for mm in cfg.get("mental_models", []):
    if mm["id"] in have:
        print(f"mental model {mm['id']}: exists")
        continue
    c.create_mental_model(bank_id=bid, id=mm["id"], name=mm["name"],
                          source_query=mm["source_query"], trigger=mm.get("trigger"))
    print(f"mental model {mm['id']}: created")
