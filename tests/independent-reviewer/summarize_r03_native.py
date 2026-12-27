#!/usr/bin/env python3
"""Evidence parser for actual multi-step R03 native run and own replay."""
import sys,json,hashlib
from pathlib import Path
p=Path(sys.argv[1]); rows=[]; valid_id="5c59e26aaf0e307512fc8c5f950827163e3a9ab6a5a18e82903b491c4dc44702"
for rec in (p/"exits.tsv").read_text().splitlines()[1:]:
 n,rc=rec.split("\t"); f=p/(n+".log")
 data=[]
 for l in f.read_text().splitlines():
  if l.startswith("{"):
   try:data.append(json.loads(l))
   except ValueError:pass
 steps=[]
 for x in data:
  if "actual_log" not in x: continue
  k=x["step"]
  o=next((j for j in data if j.get("step")==k and "channels" in j),{})
  r=next((j for j in data if j.get("step")==k and "replay" in j),{})
  total=x["cost"]+x["ledger_booked"]
  pair=bool(r and x["post_root"]==r["root"] and x["observed"]==r["observed"] and total==r["cost"]+r["ledger_booked"])
  steps.append(dict(step=k,path=x["path"],source_bytes=x["source_bytes"],input_bytes=x["input_bytes"],root=x["post_root"],comms=x["comm_count"],events=x["log_count"],play_cost=x["cost"],play_booked=x["ledger_booked"],total=total,replay_cost=r.get("cost"),replay_booked=r.get("ledger_booked"),replay_verified=pair,guard_charges=x["guard_charges"],guard_funds=x.get("guard_funds"),evaluation_errors=o.get("evaluation_errors"),actual=dict(zip(o.get("channels",[]),x["observed"])),expected=o.get("expected_specs")))
 install=bool(steps and any(vals[0]==[{"accepted":valid_id}] for vals in steps[0]["actual"].values()))
 rows.append(dict(case=n,exit=int(rc),exact_install=install,steps=steps,raw_sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
print(json.dumps(rows,indent=2))
