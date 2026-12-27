#!/usr/bin/env python3
"""Exact Dev1 old/new projection/API controls, separate processes for imports."""
import sys
from pathlib import Path
from dataclasses import replace
root=Path(sys.argv[1]).resolve(); mode=sys.argv[2]
sys.path.insert(0,str(root/"adapters/dev1"))
from bridge import load_fixture,context_ref,ExpectedGoal,leaf_result,native_leaf
from reference import R,Reject
c,ids=load_fixture()
fixedctx=context_ref(c,R(84)); later=context_ref(c,R(114))
fixed=ExpectedGoal(fixedctx,"C","BCD","pos","t",R(129))
foreign=ExpectedGoal(later,"C","BCD","pos","t",R(129))
a=leaf_result(c,fixed,"APBy","C",R(177)); b=leaf_result(c,foreign,"APBy","C",R(243))
if mode=="old":
 x=native_leaf(c,a); y=native_leaf(c,b)
 if x!=y:raise RuntimeError("old alias adverse not reproduced")
 print("OLD foreign valid scope/stage 114/1 and fixed scope 84/0 map to same literal",x)
else:
 from bridge import ProductPort,ProductBinding,ProductResult,fixed_native_plan
 x=native_leaf(c,a,fixed,R(177)); print("NEW exact fixture projection",x)
 def reject(label,f):
  try:f()
  except Reject as e:print("REJECT",label,e)
  else:raise RuntimeError("unexpected acceptance "+label)
 reject("foreign valid proof into fixed expected goal",lambda:native_leaf(c,b,fixed,R(177)))
 reject("foreign goal and proof both supplied",lambda:native_leaf(c,b,foreign,R(243)))
 reject("wrong status with genuine proof",lambda:native_leaf(c,replace(a,status="Refused"),fixed,R(177)))
 ctx,outer,allgoal,goals=fixed_native_plan(c)
 binding=ProductBinding(ctx,"All","BCD",allgoal,R(201)); port=ProductPort(c,binding,goals)
 factors=tuple(leaf_result(c,g,"APBy",g.point,R(v)) for g,v in zip(goals,(158,177,196)))
 reject("exact valid proof record without completion",lambda:port.one(outer,ctx,"BCD",ProductResult(binding,"Ok",R(201),factors),R(202)))
 p=port.complete(factors)
 reject("cloned exact registered value",lambda:port.one(outer,ctx,"BCD",replace(p),R(202)))
 assert port.one(outer,ctx,"BCD",p,R(202))==("Ok",R(202))
 print("PASS registered occurrence consumes once after both rejected inputs; ordinary API, not native")
