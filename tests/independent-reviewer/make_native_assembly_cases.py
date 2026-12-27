#!/usr/bin/env python3
"""Generate independent input mutations in a new directory, not candidate tree.
The assertions concern observations of a fresh isolated runner; not new protocol.
"""
import sys, subprocess, hashlib, json, copy
from pathlib import Path
root=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
if subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()!="f8a9d244d602b8560cba280953a27f692ca1cf8e":raise SystemExit("wrong SHA")
out.mkdir(parents=True,exist_ok=False)
base=root/"assembly/generated"
active="2f37d521038a3519030282a5c264cc7a66d3dd86fa4df5053c38b45f43c2d04b"
old="2041116d9b0453e2b1d6bf8b452f63243bbe76394a9c1d2e87eb21c86adc5068"

def change(s,orig,new):
    if s.count(orig)!=1:raise RuntimeError("nonunique mutation "+orig)
    return s.replace(orig,new,1)

def make(label,template,mutation,expect):
    m=json.loads((base/(template+".json")).read_text())
    m["label"]=label
    s=(base/m["steps"][1]["path"]).resolve().read_text()
    s=mutation(s)
    dest=out/(label+".rho");dest.write_text(s)
    m["steps"][0]["path"]=str((base/m["steps"][0]["path"]).resolve())
    m["steps"][1]["path"]=str(dest)
    expect(m["steps"][1])
    (out/(label+".json")).write_text(json.dumps(m,indent=2)+"\n")
    print(label,hashlib.sha256(s.encode()).hexdigest())

def none(s):s["expect"]=None
make("ir-wrong-outer-O","dev1-BCD-positive",lambda s:change(s,"go(ng(h0,B,ABCD,pos,t,B0)","go(ng(h0,B,ABC,pos,t,B0)"),none)
make("ir-wrong-leaf-C-coalition","dev1-BCD-positive",lambda s:change(s,"lf(ng(h0,C,BCD,pos,t,B0)","lf(ng(h0,C,ABD,pos,t,B0)"),none)
# Change only producer envelope scope; actual guard, registry and keyed record remain correct.
def badscope(s):
    return change(s,f'product!("ok","{active}","new","All","BCD",133,201)',f'product!("ok","{old}","new","All","BCD",133,201)')
def rejected(s):
    s["observations"][0]["expect"]=[]
    s["observations"][3]["expect"]=["product-rejected"]
make("ir-product-scope-only","positive",badscope,rejected)
# Positive guard and valid registration precede wrong envelope; the rejection
# branch delivers an exact new envelope and All, in the same isolated program.
# There is no second receiver. Marker records the test input, not an issued W.
def retry(s):
    return change(badscope(s),'@"p3r1meter/assembly/terminal"!("product-rejected")',
        f'@"p3r1meter/assembly/terminal"!("product-rejected") | @"p3r1meter/ir/retry-input"!("valid-envelope-released") | product!("ok","{active}","new","All","BCD",133,201) | allTerm!(CProofSlice:Rec`all(r(133),r(200))`)')
def retry_expected(s):
    rejected(s)
    s["observations"].append({"channel":"p3r1meter/ir/retry-input","expect":["valid-envelope-released"],"indexed":False})
make("ir-retry-after-reject","positive",retry,retry_expected)
