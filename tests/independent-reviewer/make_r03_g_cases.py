#!/usr/bin/env python3
"""Independent exact Dev4 staged G controls. Never mutate Dev4 or runtime."""
import sys,json,copy,subprocess
from pathlib import Path
root=Path(sys.argv[1]).resolve(); out=Path(sys.argv[2]).resolve()
assert subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()=="4836b7f9f63c7e388b4cee9886626f91a93328cd"
out.mkdir(parents=True,exist_ok=False)
D=root/"assembly/generated"; P="p3r1meter/g-boundary/"
def get(n):
    m=json.loads((D/(n+".json")).read_text())
    for s in m["steps"]:s["path"]=str((D/s["path"]).resolve())
    return m
pos=get("g-service-positive"); delay=get("g-service-delayed")
proj=json.loads((root/"protocol/generated/scenario-inputs.json").read_text())["projection"]
assert [e["index"] for e in proj]==[1,13,19,25,37,50]
def q(x):return json.dumps(x,separators=(",",":"))
def make_step(n,base,event,accepted,refused,ack):
    s=copy.deepcopy(base); e=event.copy(); e["index"]=n
    s["observations"]=[x for x in s["observations"] if not x["channel"].startswith(P+"ack/")]
    for x in s["observations"]:
        if x["channel"]=="p3r1meter/cfl/g-accepted":x["expect"]=accepted
        if x["channel"]=="p3r1meter/cfl/g-refused":x["expect"]=refused
    s["observations"].append({"channel":P+"ack/"+str(n),"expect":[ack]})
    fields=",".join(q(e[k]) for k in ("index","kind","actor","body","author","depth","parents"))
    p=out/f"input-{n}.rho";p.write_text(f'@"{P}deliver"!({fields},{q(P+"ack/"+str(n))})\n')
    s["path"]=str(p);return s
def save(label,steps):
    m={"label":label,"steps":steps}; (out/(label+".json")).write_text(json.dumps(m,indent=2)+"\n")
def amend(m,refused):
    for s in m:
        for x in s.get("observations",[]):
            if x["channel"]=="p3r1meter/cfl/g-refused":x["expect"]=refused
    return m
# Duplicate credit is forbidden, duplicate ACK true; early child has correct
# identity but unavailable prerequisites. Then actual legitimate roots arrive.
a=pos["steps"][:3]
only_b=[[proj[0]["index"],proj[0]["body"]]]
dup=make_step(9001,a[-1],proj[0],only_b,[],True)
early=make_step(9002,a[-1],proj[3],only_b,[9002],False)
save("ir-g-duplicate-early-recover",a+[dup,early]+amend(copy.deepcopy(pos["steps"][3:]),[9002]))
# Independent bad author, depth and parents; separate runs avoid relying on
# storage enumeration order of multiple unindexed refusal records.
for label,n,idx,start,field,val in [
 ("ir-g-wrong-author",9003,1,3,"author","D"),
 ("ir-g-wrong-depth",9004,2,4,"depth",1),
 ("ir-g-wrong-parents",9005,4,6,"parents",[])]:
    a=copy.deepcopy(pos["steps"][:start]); b=copy.deepcopy(proj[idx]); b[field]=val
    accepted=[[e["index"],e["body"]] for e in proj[:idx]]
    s=make_step(n,a[-1],b,accepted,[n],False)
    save(label,a+[s]+amend(copy.deepcopy(pos["steps"][start:]),[n]))
# Delayed run already has a pending check. Actual D1 arrives afterwards.
# Historical finish is one-shot; status observation remains pending. Expect
# checked product and W after ready joins the already pending service request.
late=copy.deepcopy(pos["steps"][7])
for x in late["observations"]:
    if x["channel"]=="p3r1meter/cfl/g-status":x["expect"]=["pending"]
    elif x["channel"].startswith("p3r1meter/assembly/"):
        x["expect"]=next(y["expect"] for y in pos["steps"][-1]["observations"] if y["channel"]==x["channel"])
save("ir-g-late-resume",delay["steps"]+[late])
