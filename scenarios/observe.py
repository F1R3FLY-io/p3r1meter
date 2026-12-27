#!/usr/bin/env python3
"""Structural observation checks; never runs or decides the C protocol."""
import hashlib
import json
from pathlib import Path

PINNED_RUNTIME="946db6b7bd119a928300b1bce529093d4afa5234"
LABELS=json.loads((Path(__file__).parent/"projection.json").read_text())["events"]

class Reject(ValueError): pass
def need(test, msg):
    if not test: raise Reject(msg)
def canon(data):
    return json.dumps(data,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def digest(data): return hashlib.sha256(canon(data)).hexdigest()
def nonempty(s): return type(s) is str and bool(s)
def integer(n): return type(n) is int and n>=0

def validate(events, scenario, run_id):
    """Fail closed on missing selected evidence, not a full trace/proof checker.
    Each normalized observation must point to raw reducer evidence. The adapter
    must be independently audited: self-reported raw data cannot authenticate itself.
    """
    by_id={}; native=set(); work={}; attempts={}; slots={}; consumed=set(); marked=set()
    indexed={a:[] for a in "BCD"}
    def earlier(ref, label=None, actor=None):
        need(ref in by_id, f"unknown/non-earlier cause {ref}")
        e=by_id[ref]
        need(label is None or e["label"]==label,f"cause {ref} not {label}")
        need(actor is None or e["actor"]==actor,f"cause {ref} wrong actor")
        return e
    def data(e):return e["data"]
    def scope(e):return e["scope"]
    def same_scope(x,y):return canon(scope(x))==canon(scope(y))
    def scope_key(e):return canon([e["actor"],scope(e)])
    def actor_events(kind,actor=None):
        return [e for e in by_id.values() if e["label"]==kind and (actor is None or actor==e["actor"])]
    for i,e in enumerate(events):
        need(type(e) is dict and e["run_id"]==run_id and type(e["seq"]) is int and e["seq"]==i,
             "run identity or capture sequence")
        eid=e["id"]; label=e["label"]; actor=e["actor"]; d=data(e); s=scope(e)
        need(nonempty(eid) and eid not in by_id and label in LABELS and actor in "ABCD" and len(actor)==1,"event identity/label/actor")
        need(type(d) is dict and type(s) is dict and type(e["causes"]) is list and len(set(e["causes"]))==len(e["causes"]),"event shape")
        for c in e["causes"]: earlier(c)
        n=e["native"]; key=tuple(n[k] for k in ("execution","reducer_event","subevent"))
        need(all(nonempty(x) for x in key) and key not in native,"duplicate/missing native occurrence")
        need(n["source"]=="app-reducer" and n["raw_sha256"]==digest(n["raw"]),"non-reducer source or raw digest mismatch")
        need(nonempty(n["mapping_revision"]),"missing source-map revision")
        native.add(key)
        # Runtime observations must carry a full common envelope; different stages have typed projections.
        need(set(("profile","domain","shard","genesis","target","prior","generation","invocation","stage"))<=s.keys(),"missing scope fields")
        need(s["profile"]=="C" and all(integer(s[k]) for k in ("target","generation")) and
             all(nonempty(s[k]) for k in ("domain","shard","genesis","prior","invocation","stage")),"malformed scope")
        if label in ("OPEN1","OFFER","NONFIT","S_SEND","S_ARRIVE","S_DRAIN","STAGE_NEXT","STAGE_PHASE","ORIGIN_ACCEPT","RELAY_ACCEPT","S_INERT","SEAL1_OPEN2","SEAL2_OPEN3","WAIT","LOCK","OWN_VOTE","VOTE_ACCEPT","CHECKED_COMMIT","NEXT_POLL","SERVICE_BREACH"):
            need(integer(s.get("poll")),"selection event lacks exact poll scope")
        if label in ("G_ARRIVE","S_ARRIVE"):
            send=earlier(d["send"],"G_SEND" if label=="G_ARRIVE" else "S_SEND",d["source"])
            need(data(send)["dest"]==actor and data(send)["envelope_ref"]==d["envelope_ref"],"arrival without matching actual send")
        if label=="WORK_ADMIT":
            w=d["work"]; logical=canon([actor,s["domain"],s["shard"],s["genesis"],s["target"],s["prior"],s["generation"],d["kind"],d["guard_key"]])
            need(nonempty(w) and w not in work and not any(x["logical"]==logical and x["live"] for x in work.values()),"duplicate logical obligation")
            work[w]=dict(logical=logical,live=True,actor=actor,scope=s,kind=d["kind"],guard_key=d["guard_key"])
        if label in ("ATTEMPT_START","ATTEMPT_REFUSED","ATTEMPT_RETIRED","WORK_DISCHARGE"):
            w=d["work"]; need(w in work and work[w]["actor"]==actor and work[w]["live"],"unknown or discharged work")
            entry=work[w]
            need(all(canon(s[k])==canon(entry["scope"][k]) for k in ("domain","shard","genesis","target","prior","generation")) and
                 canon(d["guard_key"])==canon(entry["guard_key"]),"logical work scope/guard changed")
            if label=="ATTEMPT_START":
                a=d["attempt"];need(nonempty(a) and a not in attempts and not any(v==(w,"active") for v in attempts.values()),"duplicate/concurrent attempt")
                attempts[a]=(w,"active")
            elif label in ("ATTEMPT_REFUSED","ATTEMPT_RETIRED"):
                a=d["attempt"];need(attempts.get(a)==(w,"active"),"attempt not active")
                attempts[a]=(w,"closed")
                need(d["retained"] is True,"attempt closure abandoned required logical work")
            else:
                why=d["reason"];cause=earlier(d["cause"],actor=actor)
                need(d["cause"] in e["causes"],"discharge cause absent")
                allowed={"checked_advance":{"OWNER_ADVANCE"},"completion":{"G_CREATE_ACCEPT","SCAN_EXHAUSTED","PROOF_OK","PACKAGE_READY","ACCEPTED_PIN","ISSUE_ENTRY","INDEXED_EMIT"},
                         "checked_invalidity":{"SCAN_STEP"},"guard_discharged":{"G_CREATE_ACCEPT"}}
                need(why in allowed and cause["label"] in allowed[why],"unchecked logical discharge")
                if why=="checked_advance":
                    need(scope(cause)["target"]>s["target"] and data(cause)["old_generation"]==s["generation"],"advance not newer/old generation mismatch")
                if why=="checked_invalidity":need(data(cause)["outcome"]=="checked_invalid","refusal is not checked invalidity")
                entry["live"]=False
        if label=="PREALLOC_SLOTS":
            for slot,expected in d["slots"].items():
                k=(scope_key(e),slot)
                need(k not in slots and type(expected) is dict and {"goal","role","producer","context"}<=expected.keys(),"bad preallocated slot")
                slots[k]=(expected,None)
        if label=="SLOT_TERMINAL":
            k=(scope_key(e),d["slot"])
            need(k in slots and slots[k][1] is None,"duplicate or undeclared terminal")
            expected,_=slots[k]; result=d["result"]
            need(result in ("Ok","Refused","Retired") and canon(d["expected"])==canon(expected),"unexpected terminal binding")
            if result=="Ok":
                need(scope_key(e) not in marked and d["checked"] is True and nonempty(d["witness"]) and nonempty(d["check_ref"]),"unchecked/retired Ok")
            else:need(d.get("witness") is None,"Refused/Retired carried W")
            # Optional product/sum factors must be exact earlier consumed terminal occurrences.
            if "factors" in d:
                refs=d["factors"];need(type(refs) is list and len(set(refs))==len(refs),"duplicate factor")
                factors=[earlier(ref,"SLOT_TERMINAL",actor) for ref in refs]
                need(all(same_scope(e,f) and f["id"] in consumed for f in factors),"missing/stale/unconsumed factor")
                if result=="Ok":
                    need(bool(factors) and all(data(f)["result"]=="Ok" for f in factors),"non-Ok factor yielded W")
            slots[k]=(expected,eid)
        if label=="SLOT_CONSUME":
            k=(scope_key(e),d["slot"]); ref=d["terminal"]
            need(k in slots and slots[k][1]==ref and ref not in consumed,"missing or repeated terminal consumption")
            consumed.add(ref)
        if label=="REGISTRY_MARK": marked.add(scope_key(e))
        if label=="DEPENDENT_DISPATCH": need(scope_key(e) not in marked,"dispatch after registry mark")
        if label=="PROOF_OK":
            one=earlier(d["terminal"],"SLOT_TERMINAL",actor)
            need(same_scope(e,one) and data(one)["result"]=="Ok" and one["id"] in consumed,"proof without consumed exact Ok")
            need(canon(data(one)["expected"]["goal"])==canon(d["expected_goal"]) and d["context"]==data(one)["expected"]["context"],"wrong expected goal/context")
            need(data(one)["slot"]=="One" and len(data(one)["factors"])==1,"One needs exact All terminal")
            all_result=earlier(data(one)["factors"][0],"SLOT_TERMINAL",actor)
            leaf_results=[earlier(ref,"SLOT_TERMINAL",actor) for ref in data(all_result)["factors"]]
            need(data(all_result)["slot"]=="All" and [data(f)["slot"] for f in leaf_results]==list("BCD"),"All needs exact ordered BCD terminals")
            for tag,leaf,approver in zip("BCD",leaf_results,d["approvers"]):
                ld=data(leaf)
                need(ld["expected"]["goal"]=={"context":d["context"],"member":tag,"open":list("BCD"),"sign":"+","threshold":"t","formula":{"ApprBy":d["anchor"]}} and
                     ld["body_ref"]==approver,"AP leaf goal or body differs")
            need(data(all_result)["expected"]["goal"]=={"context":d["context"],"member":"B","open":list("BCD"),"sign":"+","threshold":"t","formula":{"BoxM":{"ApprBy":d["anchor"]}}},"All goal differs")
            need(d["check_kind"] in ("native-ddl","external-checked") and nonempty(d["check_ref"]),"proof-check boundary not identified")
        if label=="ACCEPTED_PIN":
            pin=earlier(d["persist"],"PERSIST_PIN",actor); lease=earlier(d["lease"],"LEASE",actor)
            need(data(pin)["pin"]==data(lease)["pin"]==d["pin"] and data(lease)["hold"]=="selector" and
                 data(pin)["manifest"]==d["manifest"] and data(pin)["size"]==d["size"] and integer(d["size"]) and d["size"]>0,
                 "pin missing persisted exact content or selector lease")
        if label=="OFFER":
            sample=earlier(d["sample"],"OPEN1",actor); pin=earlier(d["accepted_pin"],"ACCEPTED_PIN",actor)
            need(pin["seq"]<sample["seq"] and data(sample)["pin"]==data(pin)["pin"] and data(sample)["cap"]>=data(pin)["size"] and
                 data(pin)["manifest"]==d["manifest"] and same_scope(sample,e),"fit offer not strictly after actual pin/sample")
        if label=="WAIT":
            seal=earlier(d["seal"],"SEAL2_OPEN3",actor)
            need(same_scope(e,seal) and data(seal)["values"]==[],"WAIT requires empty actual seal")
        if label=="LOCK":
            seal=earlier(d["seal"],"SEAL2_OPEN3",actor)
            need(same_scope(e,seal) and bool(data(seal)["values"]) and d["manifest"]==min(v["manifest"] for v in data(seal)["values"]),"lock lacks canonical sealed content")
            need(not any(scope(x)["target"]==s["target"] for x in actor_events("LOCK",actor)),"second target lock")
        if label=="OWN_VOTE":
            lk=earlier(d["lock"],"LOCK",actor)
            need(same_scope(e,lk) and data(lk)["manifest"]==d["manifest"] and d["signer"]==actor,"own vote without matching lock")
        if label=="VOTE_ACCEPT":
            arrival=earlier(d["arrival"],actor=actor)
            need(arrival["label"] in ("S_ARRIVE","S_DRAIN") and data(arrival)["source"]==d["signer"] and same_scope(arrival,e) and
                 data(arrival)["manifest"]==d["manifest"] and data(arrival)["auth_ref"]==d["auth_ref"],"vote not tied to actual matching arrival")
        if label=="CHECKED_COMMIT":
            lk=earlier(d["lock"],"LOCK",actor)
            need(same_scope(lk,e) and data(lk)["manifest"]==d["manifest"] and not any(scope(x)["target"]==s["target"] for x in actor_events("CHECKED_COMMIT",actor)),"invalid/repeated commit")
            vs=[earlier(v,actor=actor) for v in d["votes"]]
            need(len(vs)==3 and len({data(v)["signer"] for v in vs})==3 and
                 all(v["label"] in ("OWN_VOTE","VOTE_ACCEPT") and same_scope(e,v) and data(v)["manifest"]==d["manifest"] and nonempty(data(v)["auth_ref"]) for v in vs),"receipt lacks distinct exact vote occurrences")
            need(nonempty(d["logical_prior"]) and nonempty(d["anchor"]) and nonempty(d["journal_ref"]),"missing actual journal identity")
        if label=="OWNER_ADVANCE":
            commit=earlier(d["commit"],"CHECKED_COMMIT",actor)
            need(s["target"]==scope(commit)["target"]+1 and s["prior"]==data(commit)["logical_prior"] and
                 s["generation"]==d["old_generation"]+1 and d["old_generation"]==scope(commit)["generation"],"owner advance not exact checked successor")
        if label=="ISSUE_ENTRY":
            commit=earlier(d["commit"],"CHECKED_COMMIT",actor)
            need(s["target"]==scope(commit)["target"] and s["prior"]==scope(commit)["prior"] and d["journal_ref"]==data(commit)["journal_ref"],"issue not actual checked next journal")
        if label=="INDEXED_EMIT":
            entry=earlier(d["entry"],"ISSUE_ENTRY",actor)
            need(integer(d["index"]) and d["index"]==len(indexed[actor]) and d["body"] not in indexed[actor] and scope(entry)["target"]==s["target"],"nonserial or duplicate indexed output")
            indexed[actor].append(d["body"])
        by_id[eid]=e
    # Finite scenario observations; not a theorem or independent proof checking.
    for a in "BCD":
        creation=actor_events("G_CREATE_ACCEPT",a)
        need([data(x)["depth"] for x in creation]==[0,1],f"{a}: expected root and one Wake")
        wake=creation[1]
        need(any(x["actor"]==a and data(x)["kind"]=="graph.wake" and x["seq"]<wake["seq"] for x in actor_events("WORK_ADMIT",a)),f"{a}: missing internal wake admission")
    failed=actor_events("SCAN_EXHAUSTED","B")
    arrives=[x for x in actor_events("G_ARRIVE","B") if data(x)["source"]=="D" and data(x)["depth"]==1]
    need(failed and arrives and failed[0]["seq"]<arrives[0]["seq"],"missing bounded failed scan before delayed D1")
    refusal=actor_events("ATTEMPT_REFUSED","B")
    need(len(refusal)>=2 and data(refusal[0])["work"]==data(refusal[1])["work"],"missing retained repeated refusal")
    fit=[x for x in actor_events("ATTEMPT_START","B") if data(x)["work"]==data(refusal[0])["work"] and x["seq"]>refusal[1]["seq"]]
    need(fit,"no later attempt of retained job")
    proof=actor_events("PROOF_OK","B");need(len(proof)==1 and proof[0]["seq"]>fit[0]["seq"],"no actual post-retry proof")
    p=data(proof[0])
    roots={a:data(actor_events("G_CREATE_ACCEPT",a)[0])["body"] for a in "BCD"}
    later={a:data(actor_events("G_CREATE_ACCEPT",a)[1])["body"] for a in "BCD"}
    need(p["coalition"]==list("BCD") and p["anchor"]==roots["B"] and p["approvers"]==list(later.values()) and
         set(p["support"])==set(roots.values())|set(later.values()) and len(p["support"])==6 and
         p["expected_goal"]=={"context":p["context"],"member":"B","open":list("ABCD"),"sign":"+","threshold":"t","formula":{"Co":{"ApprBy":roots["B"]}}},"strict BCD evidence/goal differs")
    pins=actor_events("ACCEPTED_PIN","B");need(len(pins)==1 and data(pins[0])["manifest"]==p["manifest"],"pin not checked proof manifest")
    offers=actor_events("OFFER","B");need(len(offers)==1 and data(offers[0])["manifest"]==p["manifest"],"missing exact fitting offer")
    if scenario=="bounded-BCD":
        need(all(len(actor_events("WAIT",a))==1 for a in "BCD") and actor_events("NONFIT","B"),"nonfit WAIT absent")
        need(all(actor_events("STAGE_NEXT",a) for a in "CD"),"missing prospective next-poll staging")
        need(not any(x["seq"]<offers[0]["seq"] and data(x).get("pin")==data(pins[0])["pin"] and data(x).get("hold")=="selector" for x in actor_events("RELEASE","B")),"selector lease lost before fit")
        commits=[actor_events("CHECKED_COMMIT",a) for a in "BCD"]
        need(all(len(x)==1 for x in commits),"missing unique actual C commits")
        need(len({data(x[0])["logical_prior"] for x in commits})==1 and all(data(x[0])["manifest"]==p["manifest"] and data(x[0])["anchor"]==roots["B"] for x in commits),"different C decision")
        need(all(indexed[a]==[roots["B"]] for a in "BCD"),"indexed causal output differs")
        need(all(actor_events("OWNER_ADVANCE",a) for a in "BCD") and actor_events("REGISTRY_MARK","C") and any(data(x)["reason"]=="checked_advance" for x in actor_events("WORK_DISCHARGE","C")),"missing checked advancement/old-work discharge")
        for a in "BCD":
            need(any(data(x)["kind"]=="issue" for x in actor_events("WORK_ADMIT",a)),"missing internal issue admission")
        need(not actor_events("SERVICE_BREACH"),"unexpected service breach")
    elif scenario=="delayed-no-S":
        need(not actor_events("CHECKED_COMMIT") and not actor_events("OWNER_ADVANCE") and not any(indexed.values()),"false commit/advance/output in stalled trace")
        need(len(actor_events("LOCK","B"))==1 and all(len(actor_events("WAIT",a))==1 for a in "CD") and actor_events("SERVICE_BREACH","B"),"missing stalled B lock / C,D WAIT")
        for a in "CD":
            seal=actor_events("SEAL2_OPEN3",a)
            need(seal and any(x["seq"]>seal[-1]["seq"] and data(x)["reason"]=="late_phase" for x in actor_events("S_INERT",a)),"late offer not observed inert")
    else: raise Reject("unknown scenario")
    return {"result":"PASS_STRUCTURAL_OBSERVATIONS_ONLY","events":len(events),"scenario":scenario,"indexed":indexed}
