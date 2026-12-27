#!/usr/bin/env python3
"""External app-input transport, not implementation. No fallback simulator."""
import argparse
import json
import os
import selectors
import subprocess
import sys
import time
import uuid
from pathlib import Path

from observe import PINNED_RUNTIME, Reject, canon, digest, need, validate
HERE=Path(__file__).resolve().parent
PROTOCOL="p3r1meter/scenario-adapter/v1"
RUNTIME_TREE="5450d0e17e7c39b7d4aa02cec7eb6af813eaab11"
LOCK_SHA="805ff5ed333f3b6f1c4a4d09c7dcff023cc78dd5cc7c74adbe982dedc26b0de5"

class Bridge:
    def __init__(self, command, timeout, err):
        self.p=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err)
        self.timeout=timeout;self.buf=b""
        self.sel=selectors.DefaultSelector();self.sel.register(self.p.stdout,selectors.EVENT_READ)
    def exchange(self, req):
        self.p.stdin.write(canon(req)+b"\n");self.p.stdin.flush()
        until=time.monotonic()+self.timeout
        while b"\n" not in self.buf:
            remaining=until-time.monotonic()
            need(remaining>0 and self.sel.select(remaining),"adapter response timed out")
            chunk=os.read(self.p.stdout.fileno(),65536)
            need(chunk,"adapter exited/closed stdout")
            self.buf+=chunk;need(len(self.buf)<=8*1024*1024,"adapter response exceeded 8 MiB")
        line,self.buf=self.buf.split(b"\n",1)
        response=json.loads(line)
        need(type(response) is dict and response.get("request_id")==req["request_id"],"adapter response identity mismatch")
        return response
    def close(self):
        if self.p.poll() is None:
            self.p.terminate()
            try:self.p.wait(timeout=3)
            except subprocess.TimeoutExpired:self.p.kill();self.p.wait()
        self.sel.close();self.p.stdin.close();self.p.stdout.close()

def handshake(reply):
    need(reply.get("protocol")==PROTOCOL and reply.get("evidence_source")=="native-reducer",
         "no native reducer adapter; symbolic fixtures are not eligible")
    need(reply.get("runtime_commit")==PINNED_RUNTIME and reply.get("runtime_tree")==RUNTIME_TREE and reply.get("cargo_lock_sha256")==LOCK_SHA,
         "adapter runtime pin mismatch")
    need(reply.get("topology") in ("isolated-in-process","isolated-local-node") and reply.get("disposable") is True and
         reply.get("synthetic_identities") is True and reply.get("public_peers") is False,
         "not authorized isolated synthetic topology")
    need(type(reply.get("app_commit")) is str and len(reply["app_commit"])==40 and
         type(reply.get("mapping_revision")) is str and bool(reply["mapping_revision"]),"missing app/mapping revision")
    need(reply.get("boundary_policy")=="explicit_delivery_and_local_service","adapter cannot implement requested service boundary")

def step_check(step, evs):
    # Only input-local observations are checked here. The full projection adds
    # causality/evidence links. No absence inference beyond the captured window.
    kind=step["kind"]; actor=step.get("actor")
    def hits(label,a=actor):
        return [e for e in evs if e["label"]==label and (a is None or e["actor"]==a)]
    if kind=="serve_local":
        need(not hits("G_ARRIVE",None) and not hits("S_ARRIVE",None),"local service secretly delivered further network input")
        service=step["service"]
        outcomes={"graph.init":"G_CREATE_ACCEPT","graph.wake":"G_CREATE_ACCEPT","issue":"INDEXED_EMIT",
                  "acquire.pack":"PACKAGE_READY","selector.pin":"ACCEPTED_PIN","registry.retire":"REGISTRY_MARK"}
        if service in outcomes:need(hits(outcomes[service]),"local service produced no required actual observation")
        if service=="graph.wake":need(any(e["data"]["depth"]==1 for e in hits("G_CREATE_ACCEPT")),"missing depth-one Wake")
        if service=="acquire.scan":
            need(hits("SCAN_EXHAUSTED" if step["until"]=="exhausted" else "CHECKING"),"no scan outcome")
        if service=="acquire.check":
            need(hits("ATTEMPT_REFUSED" if step["resource"]=="transient_refusal" else "PROOF_OK"),"no requested check observation")
    elif kind=="deliver_pending":
        expected="G_ARRIVE" if step["lane"]=="G" else "S_ARRIVE"
        need(any(e["data"].get("source")==step["source"] and
                 all(e["data"].get(k)==v for k,v in step["selector"].items())
                 for e in hits(expected,step["dest"])),"no actual matching arrival of pending envelope")
    elif kind=="phase_clock":
        labels={"open1":"OPEN1","close1_open2":"SEAL1_OPEN2","close2_open3":"SEAL2_OPEN3"}
        if step["action"] in labels:need(any(e["data"].get("poll")==step["poll"] and
                 ("cap" not in step or e["data"].get("cap")==step["cap"]) for e in hits(labels[step["action"]])),
                 "clock input had no matching phase/cap transition")
        elif step["action"]=="next_poll":need(hits("NEXT_POLL") or hits("SERVICE_BREACH"),"no next-poll disposition")
        else:raise Reject("unknown phase action")
    else:raise Reject("unknown boundary input")

def resolve(step,events):
    """Reference the measured pin size, never the Python fixture size."""
    cap=step.get("cap")
    if type(cap) is dict:
        pins=[e for e in events if e["label"]=="ACCEPTED_PIN" and e["actor"]==cap["actor"]]
        need(len(pins)==1,"cap references absent/ambiguous accepted pin")
        size=pins[0]["data"]["size"];need(type(size) is int and size>0,"invalid measured size")
        step=dict(step,cap=size+cap["offset"],cap_source=pins[0]["id"])
        need(step["cap"]>=0,"negative cap")
    return step

def run(scenario,command,out,timeout,stop_after=None):
    # Exclusive output dir prevents accidental overwrite/merging runs.
    out.mkdir(parents=True,exist_ok=False)
    run_id=str(uuid.uuid4());events=[];requests=0;bridge=None;start=time.monotonic();completed=0
    receipt=dict(run_id=run_id,scenario=scenario["name"],schedule_sha256=digest(scenario),
                 verdict="NOT_RUN_NATIVE",note="no validation of source/authentication/trace completeness by driver")
    status=1
    with (out/"exchange.jsonl").open("x") as transcript,(out/"adapter.stderr").open("xb") as stderr:
        def call(op,**kw):
            nonlocal requests
            request=dict(op=op,request_id=requests,run_id=run_id,**kw);requests+=1
            transcript.write(json.dumps({"request":request})+"\n");transcript.flush()
            reply=bridge.exchange(request)
            transcript.write(json.dumps({"response":reply})+"\n");transcript.flush()
            need(reply.get("status")=="ok",f"adapter refusal at {op}: {reply.get('error', 'unspecified')}")
            return reply
        try:
            bridge=Bridge(command,timeout,stderr)
            hello=call("hello",protocol=PROTOCOL,runtime_commit=PINNED_RUNTIME)
            handshake(hello);receipt["adapter_claims"]=hello;receipt["verdict"]="INCOMPLETE_CAPTURE"
            begin=call("start",scenario=scenario["name"],identities=scenario["identities"],
                       silent_fixture_identities=scenario["silent_fixture_identities"],boundary_policy=scenario["boundary_policy"])
            need(begin.get("events")==[],"start must establish fresh empty observation capture")
            for step in scenario["steps"][:stop_after]:
                actual=resolve(step,events)
                reply=call("input",input=actual)
                es=reply["events"];need(type(es) is list,"missing event collection")
                events.extend(es)
                step_check(actual,es);completed+=1
                need(all(e["native"]["mapping_revision"]==hello["mapping_revision"] for e in es),"mapping revision mismatch")
            if stop_after is not None:
                receipt["verdict"]="CAPTURED_PREFIX_ONLY"
                receipt["note"]="actual adapter responses captured for selected prefix; no finish, full structural verdict, adequacy or consensus claim"
                status=0
            else:
                end=call("finish")
                need(end.get("events")==[],"unexpected unbound events at capture end")
                need(end.get("quiesced") is True and end.get("capture_complete") is True,"adapter not claiming completed bounded observation window")
                receipt["checks"]=validate(events,scenario["name"],run_id)
                need(all(e["native"]["mapping_revision"]==hello["mapping_revision"] for e in events),"mapping revision mismatch")
                receipt["verdict"]="PASS_STRUCTURAL_OBSERVATIONS_ONLY"
                status=0
        except (OSError,KeyError,TypeError,ValueError,IndexError,AttributeError) as ex:
            receipt["error"]=f"{type(ex).__name__}: {ex}"
        finally:
            if bridge is not None:bridge.close()
            receipt.update(events_captured=len(events),requests=requests,completed_inputs=completed,requested_prefix=stop_after,elapsed_seconds=round(time.monotonic()-start,6))
            (out/"events.json").write_text(json.dumps(events,indent=2)+"\n")
            (out/"receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps(receipt,indent=2));return status

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scenario",choices=("bounded-BCD","delayed-no-S"))
    p.add_argument("--out",type=Path)
    p.add_argument("--timeout",type=float,default=30)
    p.add_argument("--stop-after",type=int,help="capture a strict input prefix only; never claim finish/full pass")
    p.add_argument("--adapter",nargs=argparse.REMAINDER,help="explicit local native adapter command and arguments (last option)")
    args=p.parse_args()
    s=json.loads((HERE/"schedules"/(args.scenario+".json")).read_text())
    if not args.adapter:
        print(json.dumps({"verdict":"NOT_RUN_NATIVE","reason":"native app adapter required","scenario":args.scenario,"input_steps":len(s["steps"])}))
        return 2
    if args.out is None or not 0<args.timeout<=300:p.error("--out (new directory) and timeout 0..300 required")
    if args.stop_after is not None and not 0<args.stop_after<len(s["steps"]):p.error("--stop-after requires a strict positive prefix")
    return run(s,args.adapter,args.out,args.timeout,args.stop_after)
if __name__=="__main__":sys.exit(main())
