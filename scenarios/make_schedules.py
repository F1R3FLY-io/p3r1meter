#!/usr/bin/env python3
"""Build *input* schedules only; never a graph, manifest, vote, or protocol result."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent

def schedule(stall=False):
    steps=[]
    def op(kind, **kw): steps.append(dict(id=f"s{len(steps):03}",kind=kind,**kw))
    def local(actor, service, **kw): op("serve_local",actor=actor,service=service,**kw)
    def delivery(lane,source,dest,**selector):
        op("deliver_pending",lane=lane,source=source,dest=dest,selector=selector)
    def fanout(lane, **selector):
        for a in "BCD":
            for b in "BCD":
                if a!=b: delivery(lane,a,b,**selector)
    def phase(action,poll,cap=None):
        for a in "BCD":
            op("phase_clock",actor=a,action=action,poll=poll,**({"cap":cap} if cap else {}))
    # Test harness holds all boundary deliveries/work service until requested.
    # B,C,D start; A is silent (fixture identity, not a classifier inside actors).
    for a in "BCD": local(a,"graph.init")
    fanout("G",depth=0)
    for a in "BCD": local(a,"graph.wake") # no later network input needed
    for a in "BCD":
        for b in "BCD":
            if a!=b and (a,b)!=("D","B"): delivery("G",a,b,depth=1)
    local("B","acquire.scan",until="exhausted")
    delivery("G","D","B",depth=1)
    # Snapshot/cursor bound by application; inject only service refusal, not proof data.
    local("B","acquire.scan",until="checking")
    for _ in range(2):
        local("B","acquire.check",resource="transient_refusal")
    local("B","acquire.check",resource="fit",until="proof_ok")
    local("B","acquire.pack",until="package_ready")
    local("B","selector.pin",until="accepted_pin")
    cap={"source":"accepted_pin","actor":"B","field":"size","offset":-1}
    if not stall:
        phase("open1",0,cap); phase("close1_open2",0); phase("close2_open3",0)
        # Stage B's actual next-poll offer at C/D, after WAIT but before
        # their own entry. No future scope is chosen by an incoming packet.
        op("phase_clock",actor="B",action="next_poll",poll=0)
    poll=0 if stall else 1
    if stall:
        phase("open1",poll,dict(cap,offset=0))
    else:
        op("phase_clock",actor="B",action="open1",poll=poll,cap=dict(cap,offset=0))
        for b in "CD": delivery("S","B",b,phase=1,poll=poll)
        for b in "CD":
            op("phase_clock",actor=b,action="next_poll",poll=0)
            op("phase_clock",actor=b,action="open1",poll=poll,cap=dict(cap,offset=0))
    phase("close1_open2",poll)
    if not stall:
        for a in "CD":
            for b in "BCD":
                if a!=b: delivery("S",a,b,phase=2,poll=poll)
    phase("close2_open3",poll)
    if stall:
        for b in "CD": delivery("S","B",b,phase=1,poll=poll)
        op("phase_clock",actor="B",action="next_poll",poll=poll)
    else:
        fanout("S",phase=3,poll=poll)
        # C keeps live old-generation check outstanding through actual checked advance.
        local("C","acquire.scan",until="checking")
        local("C","acquire.check",resource="transient_refusal")
        phase("next_poll",poll)
        local("C","registry.retire",until="marked")
        for a in "BCD": local(a,"issue",until="entry_complete")
    return {"schema":"p3r1meter/scenario-input/v1","name":"delayed-no-S" if stall else "bounded-BCD",
            "identities":["A","B","C","D"],"silent_fixture_identities":["A"],
            "fresh_disposable_run":True,"boundary_policy":"explicit_delivery_and_local_service",
            "steps":steps}

if __name__=="__main__":
    for stall in (False,True):
        s=schedule(stall)
        (HERE/"schedules"/(s["name"]+".json")).write_text(json.dumps(s,indent=2)+"\n")
