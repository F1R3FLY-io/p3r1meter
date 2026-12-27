#!/usr/bin/env python3
"""Native JSONL actor-boundary candidate. No fallback simulator.

Only real pending native queues and per-call observation datums are projected.
The external driver cannot supply bodies, derivations, or native source text.
"""
import argparse, hashlib, importlib.util, json, os, re, subprocess, sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from observe import PINNED_RUNTIME, canon, digest, need
from drive import PROTOCOL,RUNTIME_TREE,LOCK_SHA
spec=importlib.util.spec_from_file_location("actor_source",HERE.parent/"native-prefix/generate.py")
gen=importlib.util.module_from_spec(spec);spec.loader.exec_module(gen)
REV="dev4/r04/private-queue-produce-comm-funded-v1"
ASSEMBLY="4836b7f9f63c7e388b4cee9886626f91a93328cd"
SCOPE_KEYS=["profile","domain","shard","genesis","target","prior","generation","invocation","stage"]
MARKERS=("work","create","arrive","accept","scan","snapshot","refused","stop","end")

def git(root,*args):
    return subprocess.check_output(["git","-C",str(root),*args],text=True).strip()

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def verify_runtime(root):
    need(git(root,"rev-parse","HEAD")==PINNED_RUNTIME and git(root,"rev-parse","HEAD^{tree}")==RUNTIME_TREE,
         "exact locked runtime checkout required")
    need(sha(root/"Cargo.lock")==LOCK_SHA and not git(root,"status","--porcelain"),
         "locked runtime bytes/worktree mismatch")
    need(subprocess.run(["git","-C",str(root),"symbolic-ref","-q","HEAD"],stdout=subprocess.DEVNULL).returncode!=0,
         "locked runtime checkout must be detached")

def one(xs,what):
    need(len(xs)==1,f"expected one actual {what}, got {len(xs)}")
    return xs[0]

def get_row(rows,key):
    return one([r for r in rows if r["name"]==key],f"row {key}")

def data(rows,key):
    return get_row(rows,key)["data"]

def raw_produce(result,datum):
    return one([e for e in result["events"] if e["kind"]=="produce"
                and e["producer_hash"]==datum["producer_hash"]
                and e["channel_hash"]==datum["channel_hash"]],"current IO Produce matching observed datum")

def raw_comm(result,datum):
    return one([e for e in result["events"] if e["kind"]=="comm" and
                any(p["producer_hash"]==datum["producer_hash"] and p["channel_hash"]==datum["channel_hash"]
                    for p in e["produces"])],"COMM consuming exact pending Produce")

def actor_for(step):return step.get("actor",step.get("dest"))

class Native:
    def __init__(self,binary,evidence,wallet_funds=1000000000,guard_funds=1000000000):
        self.evidence=evidence
        self.wallet_funds=wallet_funds;self.guard_funds=guard_funds
        need(all(type(x) is int and 0<=x<=20000000000 for x in (wallet_funds,guard_funds)),"bounded explicit lab capacities")
        seed=os.urandom(32).hex()
        env=dict(os.environ,P3_SESSION_SEED=seed)
        self.p=subprocess.Popen([str(binary)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1,env=env)
        self.ready=self.read()
        need(self.ready.get("synthetic_seed")==seed,"session did not bind fresh synthetic randomness")
        need(self.ready.get("kind")=="ready" and self.ready.get("protocol")=="p3r1meter/native-session/v1"
             and self.ready.get("topology")=="isolated-in-process","native session handshake missing")
        self.count=0;self.root=self.ready["initial_root"]
    def record(self,entry):
        self.evidence.write(json.dumps(entry,separators=(",",":"))+"\n");self.evidence.flush()
    def read(self):
        line=self.p.stdout.readline()
        need(bool(line),"native session exited before reply")
        try:reply=json.loads(line)
        except ValueError:
            self.record({"invalid_native_stdout":line});raise
        self.record({"native_response":reply});return reply
    def eval(self,source,reads):
        req={"op":"eval","source":source,"read":reads,"lab_wallet_funds":self.wallet_funds,"guard_funds":self.guard_funds};self.record({"native_request":req})
        self.p.stdin.write(json.dumps(req)+"\n");self.p.stdin.flush()
        res=self.read()
        if res.get("kind")=="play_trace":res=self.read()
        self.count+=1
        need(res.get("kind")=="evaluated" and res.get("replay",{}).get("matches") is True,
             f"native play/replay failed at evaluator step {self.count}; see raw native transcript")
        need(res["execution"]==self.count and res["pre_root"]==self.root,
             "native execution continuity/root mismatch")
        self.root=res["post_root"];return res
    def close(self):
        if self.p.poll() is None:
            self.p.terminate()
            try:self.p.wait(timeout=3)
            except subprocess.TimeoutExpired:self.p.kill();self.p.wait()
        self.p.stdin.close();self.p.stdout.close()

class Adapter:
    def __init__(self,args,evidence):
        self.args=args;self.evidence=evidence;self.native=None;self.run=None;self.step=0
        self.events=[];self.pending={};self.prev=None;self.started=False;self.mapping_revision=REV
    def hello(self,r):
        need(self.native is None and r["protocol"]==PROTOCOL and r["runtime_commit"]==PINNED_RUNTIME,"hello mismatch or repeated hello")
        need(re.fullmatch(r"[a-zA-Z0-9-]{1,64}",r["run_id"]) is not None,"unsafe run identifier")
        self.run=r["run_id"]
        need(self.args.binary.is_file() and os.access(self.args.binary,os.X_OK),
             "MISSING_NATIVE_SESSION_BINARY: link session-tail against Dev4 verified cached build first")
        verify_runtime(self.args.runtime)
        self.app=git(self.args.assembly,"rev-parse","HEAD")
        subprocess.run(["git","-C",str(self.args.assembly),"merge-base","--is-ancestor",ASSEMBLY,"HEAD"],check=True)
        need(not git(self.args.assembly,"status","--porcelain","--untracked-files=no"),"assembly dirty")
        # App commit must actually contain the adapter under test, not merely
        # identify the historical comparison runner.
        for rel in ("scenarios/native-adapter/adapter.py","scenarios/native-adapter/session-tail.rs",
                    "scenarios/native-adapter/build_session.py","scenarios/native-prefix/generate.py",
                    "scenarios/drive.py"):
            local=HERE.parent.parent/rel
            need((self.args.assembly/rel).is_file() and sha(self.args.assembly/rel)==sha(local),
                 "application commit does not contain exact adapter source: "+rel)
            git(self.args.assembly,"ls-files","--error-unmatch",rel)
        self.table,self.shared=gen.fixture(self.args.assembly)
        self.native=Native(self.args.binary,self.evidence,self.args.wallet_funds,self.args.guard_funds)
        return dict(protocol=PROTOCOL,evidence_source="native-reducer",runtime_commit=PINNED_RUNTIME,
                    runtime_tree=RUNTIME_TREE,cargo_lock_sha256=LOCK_SHA,app_commit=self.app,
                    mapping_revision=self.mapping_revision,topology="isolated-in-process",disposable=True,synthetic_identities=True,
                    public_peers=False,boundary_policy="explicit_delivery_and_local_service",
                    native_binary_sha256=sha(self.args.binary),initial_root=self.native.root,
                    lab_wallet_funds=self.native.wallet_funds,guard_funds=self.native.guard_funds,
                    qualification="finite external grant candidate G and fixed B scan only; independent build provenance required")
    def extend_start(self,body):
        return body
    def start(self,r):
        need(self.native is not None and not self.started and r["run_id"]==self.run,"start lifecycle")
        need(r["scenario"] in ("bounded-BCD","delayed-no-S") and r["identities"]==list("ABCD") and
             r["silent_fixture_identities"]==["A"] and r["boundary_policy"]=="explicit_delivery_and_local_service","unsupported run fixture")
        schedule=json.loads((HERE.parent/"schedules"/(r["scenario"]+".json")).read_text())
        self.steps=schedule["steps"];self.prefix=f"p3r1meter/dev3/actor/{self.run}/"
        body,no_expect=gen.gen_program(self.steps[:20],self.table,self.shared,external_run=self.run)
        need(no_expect==[],"native source must not supply expectations")
        self.states={a:0 for a in "BCD"};counts={a:0 for a in "BCD"}
        for step in self.steps[:20]:counts[actor_for(step)]+=1
        self.queues=[f"queue{a}{d}{b}" for a in "BCD" for d in (0,1) for b in "ABCD" if b!=a]
        self.private=self.queues+["readyB","silentA"]+[f"state{a}{i}" for a in "BCD" for i in range(counts[a]+1)]
        self.reads=[{"name":x,"capability":self.prefix+"cap/"+x} for x in self.private]
        self.reads += [{"name":x,"public":self.prefix+x} for x in MARKERS+tuple("scope/"+a for a in "ABCD")+tuple(f"ack/{i}" for i in range(20))+tuple(f"grant/{i}" for i in range(20))]
        # Start only installs workers, initial private capabilities and fixed scope. No graph inputs.
        body=self.extend_start(body)
        result=self.native.eval(body,self.reads);self.prev=result["rows"];self.started=True
        hashes=[get_row(self.prev,k)["channel_hash"] for k in self.private]
        need(len(hashes)==len(set(hashes)),"private name alias")
        need(all(get_row(self.prev,k)["descriptor"] is not None for k in self.private),"missing private descriptor")
        for a in "BCD":
            need(len(data(self.prev,"state"+a+"0"))==1,"missing native initial state for "+a)
        need(len(data(self.prev,"silentA"))==1,"missing silent A private fixture capability")
        need(all(not data(self.prev,x) for x in self.queues+list(MARKERS)+["readyB"]),"bootstrap unexpectedly produced graph observations")
        for a in "ABCD":self.scope(a,self.prev)
        return {"events":[],"native_execution":result["execution"],"root":result["post_root"],
                "actor_capabilities":{a:get_row(self.prev,"silentA" if a=="A" else "state"+a+"0")["channel_hash"] for a in "ABCD"}}
    def scope(self,actor,rows):
        x=one(data(rows,"scope/"+actor),"native scope datum")
        s=dict(zip(SCOPE_KEYS,one(x["payload"],"scope list"),strict=True))
        need(s["profile"]=="C" and s["invocation"]==self.run+"/"+actor+"/graph","native scope mismatch")
        return s,x
    def event(self,res,rows,actor,label,d,datum,causes=(),extra=None):
        produce=raw_produce(res,datum);scope,scope_datum=self.scope(actor,rows)
        raw={"observed_datum":datum,"produce":produce,"scope_datum":scope_datum,
             "pre_root":res["pre_root"],"post_root":res["post_root"],"replay":res["replay"]}
        if extra:raw.update(extra)
        eid=self.run+":"+str(res["execution"])+":"+datum["producer_hash"]
        need(not any(e["id"]==eid for e in self.events),"duplicate mapped native Produce")
        e=dict(run_id=self.run,seq=len(self.events),id=eid,label=label,actor=actor,scope=scope,data=d,causes=list(causes),
               native=dict(source="app-reducer",execution=self.run+"/eval/"+str(res["execution"]),
                           reducer_event=str(produce["index"])+":"+datum["producer_hash"],subevent="produce",raw=raw,
                           raw_sha256=digest(raw),mapping_revision=self.mapping_revision))
        self.events.append(e);return e
    def new_datums(self,rows,key):
        before={d["producer_hash"] for d in data(self.prev,key)}
        return [d for d in data(rows,key) if d["producer_hash"] not in before]
    def marker(self,res,rows,key,i):
        d=one(self.new_datums(rows,key),key+" marker")
        payload=one(d["payload"],"marker list")
        need(payload[0]==i,"marker source step mismatch")
        raw_produce(res,d)
        return d,payload
    def input(self,r):
        need(self.started and r["run_id"]==self.run,"input lifecycle")
        x=r["input"];i=self.step
        need(i<len(self.steps) and x==self.steps[i],"input differs from fixed external schedule")
        need(i<20,f"UNSUPPORTED_NATIVE_CALL {x['id']} {x.get('service',x['kind'])}: no scoped check request binding from this actor's readyB to registered native proof; A/P/S/I not wired")
        a=actor_for(x);k=x["kind"];before=f"state{a}{self.states[a]}";after=f"state{a}{self.states[a]+1}"
        oldstate=one(data(self.prev,before),"actor prior private state")
        held=None
        if k=="deliver_pending":
            q=f"queue{x['source']}{x['selector']['depth']}{a}"
            held=one(data(self.prev,q),"already emitted pending envelope")
            need(q in self.pending and self.pending[q][0]["producer_hash"]==held["producer_hash"],"pending envelope lacks recorded actual send")
        # Sole native input is a grant to the run-specific protected local worker
        # or boundary-release receiver. No body, expected state, or result.
        grant=self.prefix+"grant/"+str(i)
        result=self.native.eval("@"+json.dumps(grant)+"!(true)",self.reads)
        rows=result["rows"]
        need(not data(rows,before),"prior actor state did not consume")
        state=one(data(rows,after),"next actor private state")
        state_comm=raw_comm(result,oldstate)
        raw_produce(result,state)
        actual_grant=get_row(rows,f"grant/{i}")
        need(not actual_grant["data"],"protected grant not consumed")
        grant_produce=one([e for e in result["events"] if e["kind"]=="produce" and
                           e["channel_hash"]==actual_grant["channel_hash"]],"actual grant Produce")
        grant_comm=raw_comm(result,grant_produce)
        for other in [x for x in self.private if x.startswith("state") or x=="silentA"]:
            if other not in (before,after):
                need(data(rows,other)==data(self.prev,other),"unrelated actor state changed at boundary")
        if k!="deliver_pending":need(state_comm["index"]==grant_comm["index"],"local grant did not consume private state in one join")
        ack=one(self.new_datums(rows,f"ack/{i}"),"acknowledgement")
        need(ack["payload"]==[True],"native worker refused")
        raw_produce(result,ack)
        need(not self.new_datums(rows,"refused"),"native admission refused")
        # Raw state COMM, post-state and acknowledged producer are distinct
        # evidence, not three invented macro transitions.
        extra={"state_before":oldstate,"state_comm":state_comm,"state_after":state,"ack":ack,"grant_produce":grant_produce,"grant_comm":grant_comm}
        start=len(self.events)
        if k=="deliver_pending":
            need(not data(rows,q),"pending queue did not consume")
            comm=raw_comm(result,held)
            need(comm["index"]==grant_comm["index"],"delivery grant did not consume exact private queue")
            rawsent,send=self.pending.pop(q)
            ar,payload=self.marker(result,rows,"arrive",i)
            need(payload[1:3]==[x["source"],a] and payload[3:]==[held["payload"][:5],held["payload"][5]],"arrival marker does not match released envelope")
            body=payload[3];facts=dict(body=body[0],author=body[1],depth=body[2],parents=body[3],record=body[4])
            arrival=self.event(result,rows,a,"G_ARRIVE",dict(facts,source=body[1],dest=a,envelope_ref=held["producer_hash"],send=send["id"]),ar,[send["id"]],
                              dict(extra,queue_comm=comm,held_datum=held))
            ac,p=self.marker(result,rows,"accept",i)
            need(p[1:]==[a,body],"actual accept marker mismatch")
            self.event(result,rows,a,"G_ACCEPT",dict(facts,arrival=arrival["id"],auth_boundary="synthetic private sender and fixed fixture equality"),ac,[arrival["id"]],extra)
        elif x["service"] in ("graph.init","graph.wake"):
            d,p=self.marker(result,rows,"create",i);body=p[2]
            need(p[1]==a and body[1]==a,"native creation identity mismatch")
            facts=dict(body=body[0],author=body[1],depth=body[2],parents=body[3],record=body[4])
            e=self.event(result,rows,a,"G_CREATE_ACCEPT",dict(facts,auth_boundary="synthetic private actor state"),d,extra=extra)
            for dest in "ABCD":
                if dest==a:continue
                q=f"queue{a}{body[2]}{dest}"
                actual=one(self.new_datums(rows,q),"actual native pending send")
                need(actual["payload"][:5]==body and len(actual["payload"])==6,"actual queue payload mismatch")
                pe=self.event(result,rows,a,"G_SEND",dict(facts,source=a,dest=dest,envelope_ref=actual["producer_hash"],closure=actual["payload"][5],creation_observation=e["id"]),actual,
                              extra={"private_queue_descriptor":get_row(rows,q)["descriptor"],"actor_state":state,"state_comm":state_comm})
                self.pending[q]=(actual,pe)
        elif x["service"]=="acquire.scan":
            d,p=self.marker(result,rows,"scan",i)
            need(p[1]==a and p[2] in ("exhausted","checking"),"unknown native scan disposition")
            label="SCAN_EXHAUSTED" if p[2]=="exhausted" else "CHECKING"
            scope_extra=dict(extra,finite_unique_tuple=True)
            if p[2]=="checking":
                ready=one(data(rows,"readyB"),"actual private ready token")
                raw_produce(result,ready)
                scope_extra["private_ready"]=ready
            self.event(result,rows,a,label,dict(snapshot=p[3],bounded_fixture="unique fixed BCD tuple; no native proof yet"),d,extra=scope_extra)
        else:raise ValueError("unexpected supported-prefix service")
        # Retain all raw evidence; reject unexplained application markers.
        relevant={"arrive","accept"} if k=="deliver_pending" else ({"work","create"} if x["service"] in ("graph.init","graph.wake") else {"work","scan","snapshot"})
        for marker in MARKERS:
            if marker not in relevant:need(not self.new_datums(rows,marker),"unexpected native marker: "+marker)
        # No other envelope may be released implicitly. No undeclared new sends.
        actual_pending={q:one(data(rows,q),"pending queue")["producer_hash"] for q in self.queues if data(rows,q)}
        need(actual_pending=={q:h[0]["producer_hash"] for q,h in self.pending.items()},"native pending boundary discrepancy")
        self.prev=rows;self.step+=1;self.states[a]+=1
        return {"events":self.events[start:],"native_execution":result["execution"],"root":result["post_root"],"pending_envelopes":len(self.pending)}
    def dispatch(self,r):
        if r["op"]=="hello":return self.hello(r)
        if r["op"]=="start":return self.start(r)
        if r["op"]=="input":return self.input(r)
        if r["op"]=="finish":raise ValueError("INCOMPLETE_CAPTURE: G/A/P/S/I beyond prefix unimplemented; not claiming quiescence")
        raise ValueError("unknown operation")
    def close(self):
        if self.native is not None:self.native.close()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--assembly",required=True,type=Path);p.add_argument("--runtime",required=True,type=Path)
    p.add_argument("--binary",required=True,type=Path);p.add_argument("--evidence",required=True,type=Path)
    p.add_argument("--wallet-funds",type=int,default=1000000000)
    p.add_argument("--guard-funds",type=int,default=1000000000)
    p.add_argument("--handoff-mode",choices=("direct","retry","wrong-context","delayed","named-starved"))
    p.add_argument("--admission-mode",choices=("official","early-fit","forged-retry","invalid","exhausted","duplicate","missing-ready","wrong-context","typed-probe"))
    a=p.parse_args()
    need(not (a.admission_mode and a.handoff_mode),"select one native service mode")
    for k in ("assembly","runtime","binary"):setattr(a,k,getattr(a,k).resolve())
    with a.evidence.open("x") as evidence:
        if a.admission_mode:
            from admission import AdmissionAdapter
            adapter=AdmissionAdapter(a,evidence)
        elif a.handoff_mode:
            from handoff import HandoffAdapter
            adapter=HandoffAdapter(a,evidence)
        else:adapter=Adapter(a,evidence)
        try:
            for line in sys.stdin:
                r=json.loads(line);reply={"request_id":r["request_id"]}
                try:reply.update(status="ok",**adapter.dispatch(r))
                except (OSError,ValueError,KeyError,TypeError,IndexError,subprocess.SubprocessError) as ex:
                    reply.update(status="error",error=f"{type(ex).__name__}: {ex}")
                evidence.write(json.dumps({"adapter_response":reply})+"\n");evidence.flush()
                print(json.dumps(reply,separators=(",",":")),flush=True)
                if reply["status"]!="ok":return 2
        finally:adapter.close()
    return 0
if __name__=="__main__":
    sys.modules["adapter"]=sys.modules[__name__]
    sys.exit(main())
