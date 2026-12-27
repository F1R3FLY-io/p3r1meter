#!/usr/bin/env python3
"""Read actual Dev4 receipts. Source-correlated diagnostic, NOT scenario replay.
No raw event hash is treated as a C body identity, auth, proof or decision.
"""
import argparse, hashlib, json, re
from pathlib import Path

ASSEMBLY="f8a9d244d602b8560cba280953a27f692ca1cf8e"
STATE="3ca414f90c1e7e0c512027886645ad5339e5898151252ddf8d01605b29d6599a"
DELIVER="0100ada83ce6db1c92ef1f2c519c60926964cd6d99231acd4226853f1ebe381a"
ADVANCE="08db773086f0cf3599b926783185b6fd19286b648f8e1cdd91fc636db284c24f"
ACCEPT="2dcf0b6e9c" # prefix from observed same-channel produces; payload not recorded here
SRC={"g-positive":"a497cb06b5de1b259706f67dab008b047b5c4b9b7b4372999b538aa961db7d81",
     "g-delayed":"0feb7ab8b55194bf8918609f9889ef8c78f56ee986b904c42d40b2ec3306fd8b"}
def sha(data):return hashlib.sha256(data).hexdigest()
def need(t,msg):
    if not t:raise ValueError(msg)
def debug_events(s):
    # Debug is not serialized replay. Split only top-level entries, respecting
    # nested delimiters and escaped quoted text; fail closed on imbalance.
    need(s.startswith("[") and s.endswith("]"),"Debug outer list")
    stack=[]; string=False; esc=False; start=1; out=[]
    for i,c in enumerate(s[1:-1],1):
        if string:
            if esc:esc=False
            elif c=="\\":esc=True
            elif c=='"':string=False
            continue
        if c=='"':string=True
        elif c in "[{(":stack.append(c)
        elif c in "]})":
            need(stack and stack.pop()=={"]":"[","}":"{",")":"("}[c],"Debug bracket imbalance")
        elif c=="," and not stack:
            out.append(s[start:i].strip());start=i+1
    need(not stack and not string,"unclosed Debug entry")
    if s[start:-1].strip():out.append(s[start:-1].strip())
    return out
def annotate(raw,i):
    hashes=re.findall(r"Blake2b256Hash\(([0-9a-f]{64})\)",raw)
    kind="COMM" if raw.startswith("Comm(") else "PRODUCE" if raw.startswith("IoEvent(Produce(") else "CONSUME" if raw.startswith("IoEvent(Consume(") else "OTHER"
    need(kind!="OTHER" and len(hashes)>=2,"unhandled Debug occurrence")
    return dict(ordinal=i,kind=kind,channel=hashes[0],io_hash=hashes[1],all_hashes=hashes,
                raw_debug_sha256=sha(raw.encode()))
def analyze(assembly,evidence,case):
    log=evidence/("native-"+case+".log")
    source=assembly/"assembly/generated"/(case+".rho")
    need(sha(source.read_bytes())==SRC[case],"source changed")
    lines=log.read_text().splitlines()
    parsed=[json.loads(x) for x in lines if x.startswith("{")]
    step=next(x for x in parsed if x.get("step")==2 and "actual_log" in x)
    obs=next(x for x in parsed if x.get("step")==2 and "observed_values_and_par_bytes" in x)
    replay=next(x for x in parsed if x.get("step")==2 and "replay" in x)
    es=[annotate(x,i) for i,x in enumerate(debug_events(step["actual_log"]))]
    need(len(es)==step["log_count"]==32 and len([e for e in es if e["kind"]=="COMM"])==step["comm_count"]==9,"log count differs")
    by_chan=lambda kind,chan:[e for e in es if e["kind"]==kind and e["channel"]==chan]
    produces=by_chan("PRODUCE",STATE);consumes=by_chan("CONSUME",STATE);comms=by_chan("COMM",STATE)
    delivery=by_chan("COMM",DELIVER);advance=by_chan("COMM",ADVANCE)
    need([len(xs) for xs in (produces,consumes,comms,delivery,advance)]==[3,3,2,3,2],"not exact diagnosed trace")
    need(all(p["io_hash"] in c["all_hashes"] for p,c in zip(produces[:2],comms)),"first two state token matches differ")
    need(not any(produces[-1]["io_hash"] in c["all_hashes"] for c in comms),"third state token did match")
    need(produces[-1]["ordinal"]<delivery[-1]["ordinal"]<consumes[-1]["ordinal"],"unexpected capture sequence")
    values=dict(zip(obs["channels"],(v[0] for v in obs["observed_values_and_par_bytes"])))
    accepted=values["p3r1meter/cfl/g-accepted"]
    need([r[0] for r in accepted]==[1,13] and all(not v for k,v in values.items() if k!="p3r1meter/cfl/g-accepted"),"observation differs")
    need(replay["root"]==step["post_root"] and replay["observed"]==step["observed"] and replay["cost"]+replay["ledger_booked"]==step["cost"]+step["ledger_booked"],"recorded replay receipt differs")
    return dict(case=case,classification="SOURCE_CORRELATED_RAW_NATIVE_EVIDENCE_NOT_NORMALIZED",source_sha256=SRC[case],
                log_sha256=sha(log.read_bytes()),actual_observations=values,observed_play_root=step["post_root"],
                actual_logged_phlo=step["cost"]+step["ledger_booked"],reported_own_log_replay= replay["replay"],
                state_produces=produces,state_consumes=consumes,state_comms=comms,delivery_comms=delivery,advance_comms=advance,
                all_occurrences=es,
                limitation="Debug hashes/occurrences and output channel snapshot establish two accepted slots and unmatched third state produce/consume; no raw state payload, chronological C trace, proof of runtime defect or complete T-G/A/P/S/I.")
def main():
    p=argparse.ArgumentParser();p.add_argument("assembly",type=Path);p.add_argument("evidence",type=Path);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    out=dict(assembly=ASSEMBLY,cases=[analyze(a.assembly,a.evidence,n) for n in SRC])
    a.out.write_text(json.dumps(out,indent=2)+"\n")
    for c in out["cases"]:
        print(c["case"],"state produce", [x["ordinal"] for x in c["state_produces"]],"state COMM",[x["ordinal"] for x in c["state_comms"]],
              "deliver COMM",[x["ordinal"] for x in c["delivery_comms"]],"unmatched consume",c["state_consumes"][-1]["ordinal"],"accepted only indices 1,13; reported replay matches")
if __name__=="__main__":main()
