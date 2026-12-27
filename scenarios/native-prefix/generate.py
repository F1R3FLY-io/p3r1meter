#!/usr/bin/env python3
"""Generate actual CFL input/process candidates for Dev4's pinned runner.

No Python protocol transition or derived-event replay. Inputs are grants to
local workers or releases of already-produced private G envelopes. The finite
source unroll allocates one-shot continuation/state channels, not a progress
oracle. All statuses depend on actual consumed native state. Native execution
is required, and has NOT been performed by this generator.
"""
from pathlib import Path
import argparse, hashlib, json, os, subprocess

HERE=Path(__file__).resolve().parent
ASSEMBLY="f8a9d244d602b8560cba280953a27f692ca1cf8e"
FIXTURE_SHA="cdd98709819f68ccb852faaac81754fbf3ebf30b6ffe10b05c65fb8fe7106917"
SHARED_SHA="ea11c0cd25192c27611da619d363bddff0f75bb6a498ac2b49c17c6229ee4f89"
THEORY_SHA="5f1697024ee803e63db6fc3cadab73e46cabb46dd85c78c9839b7c9537a81dd7"
TABLE="6bde446a0123039afe5b32ff9272764c0a646659c985265c820580cb11050a5c"
PREFIX="p3r1meter/dev3/g-prefix/"
SLOTS=("b0","c0","d0","b1","c1","d1")
VARS=("head",)+SLOTS
PEERS="ABCD"

def q(x):return json.dumps(x,separators=(",",":"))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(test,msg):
    if not test:raise ValueError(msg)
def native_list(xs):return "["+",".join(xs)+"]"
def lit_list(xs):return q(xs)
def combine(xs):return " |\n       ".join(xs)
def emit(ch,*args):return f'@"{PREFIX}{ch}"!({native_list(args)})'
def send(ch,*args):return f"{ch}!({','.join(args)})"
def mkbind(vs,ch):return ",".join("@"+v for v in vs)+" <- "+ch

def fixture(root):
    f=root/"tests/dev1/fixture.json";shared=root/"tests/dev1/shared-bcd.json"; theory=root/"theories/CProofSlice.theory"
    need(sha(f)==FIXTURE_SHA and sha(shared)==SHARED_SHA and sha(theory)==THEORY_SHA,"component artifact digest mismatch")
    f=json.loads(f.read_text());s=json.loads(shared.read_text())
    need(s["tableDigest"]==TABLE and s["context"]==84 and s["tuple"]==[10,11,12] and s["anchor"]==0 and s["M"]==1,"expected independent goal changed")
    table={}
    for depth in (0,1):
        for i,a in enumerate("BCD"):
            body=10*depth+i
            auth=f["external_fixture"]["auth"][str(body)]
            need(auth["author"]==a and auth["depth"]==depth and auth["parents"]==([0,1,2] if depth else []),"fixture body/auth mismatch")
            # Record ref != body ID. Exact record constructor and domain verified by Dev1.
            matches=[int(k) for k,v in f["records"].items() if v.startswith(f"body(i({body}),{a},{depth},")]
            need(len(matches)==1,"ambiguous body record")
            table[a+str(depth)]=dict(body=body,author=a,depth=depth,parents=auth["parents"],record=matches[0],raw=f["records"][str(matches[0])])
    return table,s

def gen_program(steps,table,shared,external_run=None):
    # Each local state token is linear and private. Its next channel is assigned
    # by the finite worker unroll, but fields arise exclusively in native steps.
    # Distinct A capability, never scheduled (silent fixture).
    names={"silentA","readyB"}
    external=external_run is not None
    prefix=f"p3r1meter/dev3/actor/{external_run}/" if external else PREFIX
    state={a:0 for a in "BCD"}
    workers=[]; expected={}
    def emit(ch,*args):return f'@"{prefix}{ch}"!({native_list(args)})'
    def nm(x):names.add(x);return x
    def exp(ch,arr):
        if not external:expected.setdefault(ch,[]).append(arr)
    def channel(a,depth,b):return nm(f"queue{a}{depth}{b}")
    for a in "BCD":
        for d in (0,1):
            for b in PEERS:
                if b!=a:channel(a,d,b)
    def nextstate(a):
        before=nm(f"state{a}{state[a]}");state[a]+=1;return before,nm(f"state{a}{state[a]}")
    def stateput(ch,changes=None):
        changes=changes or {}
        return send(ch,*(changes.get(v,v) for v in VARS))
    def root_expr(a):
        item=table[a+"0"]; return native_list([a.lower()+"0",q(a),"0","[]",str(item["record"])])
    def body_expr(item,parents):
        return native_list([str(item["body"]),q(item["author"]),str(item["depth"]),parents,str(item["record"])])
    def body_value(item):return [item["body"],item["author"],item["depth"],item["parents"],item["record"]]
    def closure_value(item):
        return ([body_value(table[a+"0"]) for a in "BCD"] if item["depth"] else [])+[body_value(item)]
    def closure_expr(item,parents):
        return native_list(([root_expr(a) for a in "BCD"] if item["depth"] else [])+[body_expr(item,parents)])
    all_roots="b0 == 0 and c0 == 1 and d0 == 2"
    all_six=all_roots+" and b1 == 10 and c1 == 11 and d1 == 12"
    for a in "BCD":workers.append(send(nm(f"state{a}0"),*("-1" for _ in VARS)))
    if external:
        # Read-only synthetic observation capability descriptors; native
        # session resolves the actual Par, never injects to these queues.
        # Actor A has a private no-service capability, no sends.
        workers.append(send("silentA",q("A")))
        for a in PEERS:
            sc=["C",shared["scope"]["domain"],"lab-shard-C","genesis",0,
                shared["scope"]["prior"],0,external_run+"/"+a+"/graph","graph"]
            workers.append(emit("scope/"+a,*map(q,sc)))
        for a in "BCD":
            for d in (0,1):
                for dest in PEERS:
                    if a!=dest:
                        ch=channel(a,d,dest)
                        workers.append(f'@"{prefix}cap/{ch}"!(*{ch})')
        workers.append(f'@"{prefix}cap/readyB"!(*readyB)')
        workers.append(f'@"{prefix}cap/silentA"!(*silentA)')

    for i,step in enumerate(steps):
        # Only grant/release order is specified here, not G records or outcomes.
        gate=f'@"{prefix}grant/{i}"' if external else nm(f"gate{i}");ack=f'@"{prefix}ack/{i}"' if external else nm(f"ack{i}")
        kind=step["kind"];a=step.get("actor",step.get("dest"))
        need(a in "BCD","unsupported recipient")
        before,after=nextstate(a); statebind=mkbind(VARS,before)
        deny=combine([stateput(after),emit("refused",str(i),q(a),q(step.get("service",kind))),send(ack,"false")])
        if kind=="serve_local" and step["service"] in ("graph.init","graph.wake"):
            depth=0 if step["service"]=="graph.init" else 1
            item=table[a+str(depth)];var=a.lower()+str(depth)
            guard=f"head == -1 and {var} == -1" if depth==0 else f"head == 0 and {all_roots} and {var} == -1"
            par="[]" if depth==0 else "[b0,c0,d0]"
            body=body_expr(item,par);cl=closure_expr(item,par)
            actions=[emit("work",str(i),q(a),q(step["service"]), "head"),stateput(after,{"head":str(depth),var:str(item["body"])}),
                     emit("create",str(i),q(a),body)]
            for dest in PEERS:
                if dest==a:continue
                # Native sender constructs package from actual admitted roots;
                # no expected-result payload from the orchestration.
                actions.append(send(channel(a,depth,dest),str(item["body"]),q(a),str(depth),par,str(item["record"]),cl))
                if not external:actions.append(emit("send",str(10*i+PEERS.index(dest)),q(a),q(dest),body,cl))
                exp("send",[10*i+PEERS.index(dest),a,dest,body_value(item),closure_value(item)])
            actions.append(send(ack,"true"))
            worker=f"for (_ <- {gate} & {statebind}) {{ if ({guard}) {{ {combine(actions)} }} else {{ {deny} }} }}"
            exp("work",[i,a,step["service"],depth-1]);exp("create",[i,a,body_value(item)])
        elif kind=="deliver_pending" and step["lane"]=="G":
            src=step["source"];depth=step["selector"]["depth"];item=table[src+str(depth)];var=src.lower()+str(depth)
            inbox=nm(f"inbox{i}")
            # Native boundary releases ONLY a real already-emitted envelope.
            # The forwarding process does not have the fixture body value.
            fields=("rid","rauthor","rdepth","rparents","rrecord","rclosure")
            workers.append(f"for (_ <- {gate} & {mkbind(fields,channel(src,depth,a))}) {{ {send(inbox,*fields)} }}")
            # Native recipient verifies the exact complete fixture closure and
            # independent auth/role binding from a private source queue.
            body=body_value(item);cl=closure_value(item)
            guard=f'rid == {item["body"]} and rauthor == {q(src)} and rdepth == {depth} and rparents == {q(item["parents"])} and rrecord == {item["record"]} and rclosure == {q(cl)} and {var} == -1'
            if depth:guard+=" and "+all_roots
            observed=native_list(["rid","rauthor","rdepth","rparents","rrecord"])
            actions=[stateput(after,{var:"rid"}),emit("accept",str(i),q(a),observed),send(ack,"true")]
            arrival=emit("arrive",str(i),q(src),q(a),observed,"rclosure")
            worker=f"for ({mkbind(fields,inbox)} & {statebind}) {{ {arrival} | if ({guard}) {{ {combine(actions)} }} else {{ {deny} }} }}"
            exp("arrive",[i,src,a,body,cl]);exp("accept",[i,a,body])
        elif kind=="serve_local" and step["service"]=="acquire.scan":
            need(a=="B","first acquisition owner B")
            # Fixed six-body domain and strict BCD at target 0: no strict
            # BCD tuple if any actual depth-1 approver absent. Not generic D/K.
            snapshot=native_list(SLOTS)
            # Scope is the independently bound fixed fixture, not a signature or
            # dynamic proof invocation. Scan occurrence is the actual serviced
            # source step; the runner still supplies actual run/reduction ID.
            scope_fields=[q("C"),q(shared["scope"]["domain"]),q(TABLE),"84","0",q("genesis"),"0","0",str(i)]
            bound=emit("snapshot",str(i),q(a),*scope_fields,snapshot)
            complete=combine([emit("scan",str(i),q(a),q("checking"),snapshot),bound,
                              send("readyB",*scope_fields,"b0","b1","c1","d1",snapshot),stateput(after),send(ack,"true")])
            exhausted=combine([emit("scan",str(i),q(a),q("exhausted"),snapshot),stateput(after),send(ack,"true")])
            worker=f"for (_ <- {gate} & {statebind}) {{ {emit('work',str(i),q(a),q('acquire.scan'),'head')} | if ({all_six}) {{ {complete} }} else {{ {exhausted} }} }}"
            # Expected independently for the two fixed schedules, never
            # passed into the source or interpreted as actual observation.
            if not external:
                complete_expected=step.get("until")=="checking"
                expected_view=[0,1,2,10,11,12 if complete_expected else -1]
                exp("work",[i,a,"acquire.scan",1]);exp("scan",[i,a,"checking" if complete_expected else "exhausted",expected_view])
                if complete_expected:exp("snapshot",[i,a,"C",shared["scope"]["domain"],TABLE,84,0,"genesis",0,0,i,expected_view])
        else:raise ValueError("outside first G/A prefix: "+str(step))
        workers.append(worker)
    if external:
        for a in "BCD":
            for i in range(state[a]+1):
                ch=f"state{a}{i}"
                workers.append(f'@"{prefix}cap/{ch}"!(*{ch})')
    # Acknowledgements gate boundary release; only checked native workers send ack.
    # Stopping on refusal is an experimental scheduler policy, not a C abort.
    if not external:
        tail=emit("end",str(len(steps)),q("bounded-prefix-finished"))
        for i in reversed(range(len(steps))):
            tail=f"gate{i}!(true) | for (@ok <- ack{i}) {{ if (ok) {{ {tail} }} else {{ {emit('stop',str(i),q('refused'))} }} }}"
        workers.append(tail)
    exp("end",[len(steps),"bounded-prefix-finished"])
    # readyB has no consumer in this probe; no proof/commit claimed.
    source=("// Dev3 R03 external grants; no closed controller.\nnew " if external else "// Dev3 R02 finite actual G / scan candidate; one-shot continuation unroll.\nnew ")+",".join(sorted(names))+" in {\n  "+combine(workers)+"\n}\n"
    channels=["work","create","send","arrive","accept","scan","snapshot","refused","stop","end"]
    specs=[dict(channel=PREFIX+ch,expect=sorted(expected.get(ch,[]),key=lambda vals:vals[0]),indexed=True) for ch in channels]
    return source,([] if external else specs)

def probe(variant):
    """Minimize Dev4 G stalled trampoline: three repeated state/ack transitions.
    State includes seven rholang booleans exactly as the prior actor. No G
    acceptance fabricated: diagnostic outputs are actual received fields.
    """
    pre="p3r1meter/dev3/state-probe/"
    variables=["b0","c0","d0","b1","c1","d1","started"]
    vs=",".join(variables);bvs=",".join("@"+v for v in variables)
    def seen(ch,idx,values):
        return f'@"{pre}{ch}"!([{idx},{values}])'
    def nxt(k):
        vals=variables.copy();vals[k-1]="true";nv=",".join(vals)
        if variant=="persistent-advance":return f"advance!(idx,{nv},*reply)"
        return f"state!({nv}) | {seen('published','idx',nv)} | reply!(true)"
    branches="\n".join(f"      {i} => {{ {nxt(i)} }}" for i in (1,2,3))
    advance=f"contract advance(@idx,{bvs},reply) = {{ state!({vs}) | {seen('published','idx',vs)} | reply!(true) }} |" if variant=="persistent-advance" else ""
    src=f'''// Minimal native state token / persistent invocation / acknowledgement probe.
new deliver,advance,state,ack1,ack2,ack3,finish in {{
  state!(false,false,false,false,false,false,false) |
  contract deliver(@idx,reply) = {{
    for ({bvs} <- state) {{
      {seen('received','idx',vs)} |
      match idx {{
{branches}
      _ => {{ state!({vs}) | reply!(false) }}
      }}
    }}
  }} |
  {advance}
  deliver!(1,*ack1) | for (_ <- ack1) {{
    deliver!(2,*ack2) | for (_ <- ack2) {{
      deliver!(3,*ack3) | for (_ <- ack3) {{ finish!(true) }}
    }}
  }} |
  for (_ <- finish) {{ for ({bvs} <- state) {{ {seen('final','3',vs)} }} }}
}}
'''
    before=[[i]+[True if j<i-1 else False for j in range(7)] for i in (1,2,3)]
    after=[[i]+[True if j<i else False for j in range(7)] for i in (1,2,3)]
    specs=[dict(channel=pre+ch,expect=vals,indexed=True) for ch,vals in (("received",before),("published",after),("final",[after[-1]]))]
    return "\n".join(line.rstrip() for line in src.splitlines())+"\n",specs

def main():
    p=argparse.ArgumentParser();p.add_argument("--assembly",required=True,type=Path);p.add_argument("--out",required=True,type=Path);p.add_argument("--portable",action="store_true",help="manifest theory path for merged repo scenarios/native-prefix/generated");a=p.parse_args()
    root=a.assembly.resolve()
    head=subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()
    # Dev4 may integrate this branch into a later exact assembly; require
    # source ancestor and exact component bytes, not an arbitrary moving head.
    subprocess.run(["git","-C",str(root),"merge-base","--is-ancestor",ASSEMBLY,"HEAD"],check=True)
    table,shared=fixture(root);out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    all_steps=json.loads((HERE.parent/"schedules/bounded-BCD.json").read_text())["steps"]
    delayed=json.loads((HERE.parent/"schedules/delayed-no-S.json").read_text())["steps"]
    need(all_steps[:20]==delayed[:20] and all_steps[17]["until"]=="exhausted" and all_steps[19]["until"]=="checking","schedule prefix mismatch")
    historical=root/"protocol/generated/scenario-inputs.json"
    need(sha(historical)=="eacd38082993504ae5aa965dc39d9db579414d8415e133ae418fc230e5c05ee6","historical projection changed")
    history=json.loads(historical.read_text())
    for item in table.values():
        h=next((key for key,v in history["mapping"].items() if v==item["body"]),None)
        need(h is not None,"unmapped historical fixture")
        item["historical_symbolic_body_sha256"]=h
    mapping={"source_assembly":ASSEMBLY,"generation_root":head,"fixture_sha256":FIXTURE_SHA,"shared_sha256":SHARED_SHA,"table_digest":TABLE,
             "identity_note":"native fixed body IDs and distinct record refs; R01 hashes are symbolic source aliases, not crypto/native IDs",
             "body_map":table,"fixture_scope":shared["scope"],"context":84,"stage":0,"expected_goal":132,"expected_product_goal":133,
             "support_tuple_ref":206,"leaves":[158,177,196],"All":201,"One":202,"Manifest":207,
             "readyB_fields":["profile","domain","table_digest","context","target","prior","generation","stage","scan_source_step","anchor","B1","C1","D1","snapshot_body_ids"],
             "readyB_note":"actual scope/scan occurrence is fixed finite fixture; later proof invocation/active role/slot and raw runtime execution ID must be independently bound by receiving actor"}
    (out/"binding.json").write_text(json.dumps(mapping,indent=2)+"\n")
    # Negative early Wake uses exactly the same native worker generation; only
    # its independent expectation changes. No payload or negative proof.
    early,early_specs=gen_program([all_steps[0],all_steps[9]],table,shared)
    for spec in early_specs:
        ch=spec["channel"].removeprefix(PREFIX)
        if ch in ("work","create","send"):spec["expect"]=[x for x in spec["expect"] if x[0]< (10 if ch=="send" else 1)]
        elif ch=="end":spec["expect"]=[]
        elif ch=="refused":spec["expect"]=[[1,"B","graph.wake"]]
        elif ch=="stop":spec["expect"]=[[1,"refused"]]
    cases={"g-actual-prefix-complete":gen_program(all_steps[:20],table,shared),
           "g-actual-prefix-delayed":gen_program(all_steps[:18],table,shared),
           "g-early-wake-refused":(early,early_specs),
           "probe-persistent-advance":probe("persistent-advance"),
           "probe-inline-advance":probe("inline-advance")}
    for name,(src,specs) in cases.items():
        (out/(name+".rho")).write_text(src)
        steps=[dict(path=name+".rho",observations=specs)]
        # Install authoritative theory first in G cases, to share real runtime
        # context; G processes themselves use ordinary ground CFL only.
        if name.startswith("g-"):
            steps.insert(0,dict(install="CProofSlice",path="../../../theories/CProofSlice.theory" if a.portable else os.path.relpath(root/"theories/CProofSlice.theory",out),observation="p3r1meter/assembly/install",expect="accepted"))
        (out/(name+".json")).write_text(json.dumps(dict(label="dev3-"+name,steps=steps),indent=2)+"\n")
    print("Generated five NOT RUN native candidate manifests to",out)
    for name in cases:print(name,sha(out/(name+".rho")))
if __name__=="__main__":main()
