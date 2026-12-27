#!/usr/bin/env python3
"""Independent symbolic audit of the exact Manager R02 reference; not a native app test."""
import hashlib
import sys
from dataclasses import replace
from itertools import product
from pathlib import Path

packet = Path(sys.argv[1]).resolve()
source = packet / "axiom_c_checker_r02.py"
expected_hash = "cbef56078ecb16c858de0ef6e090432096844842193eb4d125558269c96e592e"
if hashlib.sha256(source.read_bytes()).hexdigest() != expected_hash:
    raise SystemExit("Unexpected R02 candidate hash; do not silently review a new version")
sys.path.insert(0, str(packet))
import axiom_c_checker_r02 as m

I = tuple("ABCD")
Q = tuple(map(tuple, ("BCD", "ACD", "ABD", "ABC", "ABCD")))
counts = {"graph_sign": 0, "judgment": 0, "extra": 0}
inhabited = 0
refused = 0

def require(predicate, message, category="extra"):
    if not predicate:
        raise RuntimeError(message)
    counts[category] += 1

def rejects_context(scope, bodies, rows):
    try:
        m.Context(scope, bodies, rows)
    except ValueError:
        return True
    return False

def independent_closure(bodies, start):
    visited = set()
    frontier = [start]
    while frontier:
        x = frontier.pop()
        if x not in visited:
            visited.add(x)
            frontier.extend(bodies[x].parents)
    return visited

def graph_fixture(kind):
    if kind == "BCD":
        D = {p+"0":m.Body(p,(),0) for p in "BCD"}
        D.update({p+"1":m.Body(p,("B0","C0","D0"),1) for p in "BCD"})
    elif kind == "four":
        D = {p+"0":m.Body(p,(),0) for p in I}
        for ix,p in enumerate(I):
            D[p+"1"] = m.Body(p, tuple(I[(ix+j)%4]+"0" for j in (0,1,2)), 1)
        D["B2"] = m.Body("B",("B1","C1","D1"),2)
    elif kind == "fork":
        D = {p+"0":m.Body(p,(),0) for p in I}
        D["Aq0"] = m.Body("A",(),0)
        D.update({"B1":m.Body("B",("A0","B0","C0"),1),
                  "C1":m.Body("C",("Aq0","C0","D0"),1),
                  "D1":m.Body("D",("Aq0","B0","D0"),1),
                  "B2":m.Body("B",("B1","C1","D1","A0"),2)})
    else:
        raise ValueError(kind)
    return D

def scope(stage):
    return m.Scope("C","independent-domain","symbolic-run",stage,0,"genesis",0,"attempt-0")

for label in ("BCD","four","fork"):
    D=graph_fixture(label)
    C={x: independent_closure(D,x) for x in D}
    def approves(a,b):
        return b in C[a] and not any(D[z].author==D[b].author
                   and z not in C[b] and b not in C[z] for z in C[a])
    require(m.valid(D),f"valid independent graph {label}")
    h=m.Context(scope(label),D,{})
    for a,b in product(D,D):
        good=approves(a,b)
        w=m.make_ap(D,a,b,good)
        require(m.check_ap(D,w,a,b,good), f"missing AP witness {label} {a},{b}", "graph_sign")
        require(not m.check_ap(D,w,a,b,not good), f"opposite sign accepted {label} {a},{b}", "graph_sign")
    for b in D:
        values={p:2 if any(D[a].author==p and approves(a,b) for a in D) else 0 for p in I}
        co=max(min(values[j] for j in o) for o in Q)
        for p,o,s,k in product(I,Q,("+","-"),(1,2)):
            for a,v in [(("apby",b),values[p]),(("existsopen",("box",("apby",b))),co)]:
                g=m.goal(h,p,o,s,k,a)
                expect=(v>=k if s=="+" else v<k)
                try:
                    w=m.build(h,g)
                except ValueError:
                    require(not expect, f"inhabited goal refused {g}", "judgment")
                    refused+=1
                else:
                    require(expect and m.check(h,g,w), f"unsound goal {g}", "judgment")
                    inhabited+=1

class StrAlias(str):
    pass
class TupleAlias(tuple):
    pass

D=graph_fixture("four")
sc=scope("extra")
h=m.Context(sc,D,{})
require(rejects_context(replace(sc,run=StrAlias(sc.run)),D,{}),"scope subclass admitted")
require(rejects_context(replace(sc,generation=0.0),D,{}),"generation float admitted")
require(rejects_context(sc,D|{"X":m.Body("A",TupleAlias(()),0)},{}),"parent tuple subclass admitted")
rows={(p,o,"P"):0 for p in I for o in Q}
bad_rows={k:v for k,v in rows.items() if k!=("A",I,"P")}
bad_rows[("A",TupleAlias(I),"P")]=0
require(rejects_context(sc,D,bad_rows),"open tuple subclass admitted")
require(rejects_context(sc,D,rows|{("A",I,"P"):2}),"open-dependent row admitted")
require(rejects_context(sc,D,{k:v for k,v in rows.items() if k!=("A",I,"P")}),"missing row admitted")
require(m.Q==Q,"open order differs")
g=m.goal(h,"B",I,"+",2,("apby","B0"))
w=m.build(h,g)
require(not m.check(h,g,replace(w,goal=replace(g,p=StrAlias("B")))),"carried member subclass admitted")
require(not m.check(h,g,replace(w,goal=replace(g,a=("apby",StrAlias("B0"))))),"carried anchor subclass admitted")
ap=m.make_ap(D,"B2","B0",True)
require(m.check_ap(D,ap,"B2","B0",True),"actual indirect positive path rejected")
require(not m.check_ap(D,ap[:3]+(("B2","B0"),)+ap[4:],"B2","B0",True),"non-edge path accepted")
require(not m.check_ap(D,ap[:3]+(TupleAlias(ap[3]),)+ap[4:],"B2","B0",True),"path tuple subclass accepted")
require(not m.check_ap(D,ap[:4]+(ap[4][:-1],),"B2","B0",True),"missing author comparison accepted")
D=graph_fixture("BCD")
h=m.Context(sc,D,{})
ng=m.goal(h,"B",I,"-",1,("apby","D1")); nw=m.build(h,ng)
require(m.check(h,ng,nw),"exact negative author product rejected")
pairs=nw.payload[1]
require(not m.check(h,ng,replace(nw,payload=("none",pairs[:-1]))),"missing negative candidate accepted")
require(not m.check(h,ng,replace(nw,payload=("none",(pairs[0],pairs[0])))),"duplicate negative candidate accepted")
J=tuple("BCD"); A=("B1","C1","D1"); b="B0"; claim=(J,A,b,0)
def manifest(context):
    g=m.goal(context,"B",I,"+",2,("existsopen",("box",("apby",b))))
    return m.Manifest(sc,context.id,J,A,b,0,m.manifest_build(context,g,J,A,b))
h2=m.Context(sc,D,rows); ma,mb=manifest(h),manifest(h2)
require(m.check_manifest(h,ma,sc,claim),"canonical manifest rejected")
require(m.check_manifest(h2,mb,sc,claim),"second independently admitted context rejected")
require(not m.check_manifest(h,mb,sc,claim),"coherent wrong-context manifest admitted against independent context")
require(not m.check_manifest(h,ma,replace(sc,prior="other"),claim),"wrong expected prior accepted")
require(not m.check_manifest(h,ma,sc,(J,A,b,False)),"bool expected target accepted")
print(f"Independent symbolic AP signed controls: {counts['graph_sign']}")
print(f"Independent signed judgments: {counts['judgment']} = {inhabited} inhabited checked + {refused} uninhabited refused")
print(f"Additional canonical/graph/adverse controls: {counts['extra']}")
print("PASS: exact R02 checker (bounded ordinary API); no native or trace claim")
