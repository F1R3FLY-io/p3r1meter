#!/usr/bin/env python3
"""IR boundary controls for the exact f8a9d24 assembly. No candidate writes.
The valid-proof/no-issued-product control is about occurrence, not truth.
"""
import sys, hashlib, subprocess
from dataclasses import replace
from pathlib import Path

root=Path(sys.argv[1]).resolve()
head=subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()
if head!="f8a9d244d602b8560cba280953a27f692ca1cf8e":
    raise SystemExit("Wrong assembly SHA")
sys.path.insert(0,str(root/"assembly"))
import admission as a
from bridge import load_fixture, context_ref, ExpectedGoal, R
from reference import Reject

def need(x,msg):
    if not x: raise RuntimeError(msg)

# Construct independently expected goal and exact proof handle from the table.
# No positive(), leaf_result(), or combine_all() calls before admit.
c,ids=load_fixture()
ctx=context_ref(c,R(84))
outer=ExpectedGoal(ctx,'B','ABCD','pos','t',R(131))
goal=ExpectedGoal(ctx,'B','BCD','pos','t',R(130))
p=a.Product(ctx,'new','All','BCD',goal,R(201),'Ok')
def fresh():return a.Admission(c,goal,outer,'BCD',R(201),R(202),'new')

x=fresh()
for bad in (replace(p,invocation='old'),replace(p,proof=None),replace(p,proof=R(158)),replace(p,scope=replace(ctx,stage=1)),replace(p,slot='B')):
    try: x.admit(bad)
    except Reject: need(x.active,'refusal consumed work')
    else: raise RuntimeError('bad product admitted')
for bad in (None,replace(p,status='Refused',proof=None),replace(p,status='Retired',proof=None)):
    need(x.admit(bad) is None and x.active,'missing/refused consumed work')
print("PASS: old scope/invocation, wrong proof/slot, missing/refused/retired rejected or pending; active retained")
result=x.admit(p)
need(result==R(202) and not x.active,'unexpected exact table proof admission behavior')
print("OBSERVED: exact valid immutable All proof, without a producer occurrence, admitted ->",result)
print("OCCURRENCE BOUNDARY: helper revalidates mathematical proof; it is not an authenticated product registry.")
need(x.admit(p) is None,'duplicate consumption')
