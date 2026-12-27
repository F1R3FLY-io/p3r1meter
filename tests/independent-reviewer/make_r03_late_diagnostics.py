#!/usr/bin/env python3
"""Extend independent late-resumption experiment, preserving original failure.
Input: exact generated independent manifest, raw log, actual Dev4 root, output dir.
"""
import sys,json,re
from pathlib import Path
from copy import deepcopy
manifest,log,root,out=map(lambda s:Path(s).resolve(),sys.argv[1:])
m=json.loads(manifest.read_text())
rows=[json.loads(l) for l in log.read_text().splitlines() if l.startswith("{")]
step=next(x for x in rows if x.get("step")==10 and "actual_log" in x)
raw=step["actual_log"]
hashes=set(re.findall(r"channel_hash: Blake2b256Hash\(([0-9a-f]{64})\)",raw))
for x in re.findall(r"channel_hashes: \[([^]]*)\]",raw):
    hashes.update(re.findall(r"Blake2b256Hash\(([0-9a-f]{64})\)",x))
m["label"]="ir-g-late-resume-hot"
m["steps"][-1]["inspect_hot_hashes"]=sorted(hashes)
(out/"ir-g-late-resume-hot.json").write_text(json.dumps(m,indent=2)+"\n")
m2=deepcopy(m);m2["label"]="ir-g-late-resume-second-check"
orig=deepcopy(m2["steps"][-1])
# Preserve original adverse test. Here known adverse is initial condition
# for a subsequent actual service request which is expected to recover W.
for obs in m2["steps"][-1]["observations"]:
    if obs["channel"]=="p3r1meter/assembly/observation":obs["expect"]=[]
extra=deepcopy(orig);extra["path"]=str(root/"assembly/generated/g-service-check.rho")
extra.pop("inspect_hot_hashes",None)
extra["observations"]=[o for o in extra["observations"] if not o["channel"].startswith("p3r1meter/g-boundary/ack/")]
m2["steps"].append(extra)
(out/"ir-g-late-resume-second-check.json").write_text(json.dumps(m2,indent=2)+"\n")
