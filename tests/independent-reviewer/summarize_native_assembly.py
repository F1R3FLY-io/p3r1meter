#!/usr/bin/env python3
"""Reconstruct only actual independent runner records, even on expectation failure."""
import sys,json,re,hashlib
from pathlib import Path
d=Path(sys.argv[1])
exact="5c59e26aaf0e307512fc8c5f950827163e3a9ab6a5a18e82903b491c4dc44702"
rows=[]
for line in (d/"exits.tsv").read_text().splitlines()[1:]:
    n,status=line.split("\t")
    x=[]
    for ln in (d/(n+".log")).read_text().splitlines():
        if ln.startswith("{"):
            try:x.append(json.loads(ln))
            except ValueError:pass
    def pick(step,key):
        return next((j for j in x if j.get("step")==step and key in j),{})
    i=pick(1,"actual_log");ir=pick(1,"replay");p=pick(2,"actual_log");r=pick(2,"replay")
    obs=pick(2,"channels")
    good_install=i.get("observed",[[[],[]]])[0][0]==[{"accepted":exact}]
    def total(k):return k["cost"]+k["ledger_booked"] if k else None
    def own(a,b):return bool(a and b and a["observed"]==b["observed"] and a["post_root"]==b["root"] and total(a)==total(b))
    guards=p.get("guard_charges","")
    row={"case":n,"exit":int(status),"exact_install":good_install,"install_own_replay":own(i,ir),"install_source_bytes":i.get("source_bytes"),"theory_bytes":i.get("input_bytes"),
           "step2_own_replay":own(p,r),"step2_bytes":p.get("source_bytes"),"step2_comms":p.get("comm_count"),"step2_events":p.get("log_count"),"step2_play_cost":p.get("cost"),"step2_play_booked":p.get("ledger_booked"),"step2_replay_cost":r.get("cost"),"step2_replay_booked":r.get("ledger_booked"),"step2_total":total(p),"guard_charges":guards,"post_root":p.get("post_root"),
           "observations":dict(zip(obs.get("channels",[]),p.get("observed",[]))),"evaluation_errors":obs.get("evaluation_errors"),"raw_sha256":hashlib.sha256((d/(n+".log")).read_bytes()).hexdigest()}
    rows.append(row)
print(json.dumps(rows,indent=2))
