"""Astra A3 regression control: model typed terminal-result combination, not native rho."""
from dataclasses import dataclass
from enum import Enum
class Kind(Enum):
    OK="Ok"; REFUSED="Refused"; RETIRED="Retired"
@dataclass(frozen=True)
class Result:
    kind:Kind; slot:str; scope:str; contents:str
def combine(slots,results,scope,active=True):
    if not active:return ("Retired",scope)
    if len(results)!=len(slots):return ("Pending",scope)
    if tuple(r.slot for r in results)!=slots or any(r.scope!=scope for r in results):
        return ("RejectedWrongScopeOrSlot",scope)
    for r in results: # canonical factor order; no invented W
        if r.kind is Kind.REFUSED:return ("Refused",scope,r.contents)
        if r.kind is Kind.RETIRED:return ("Retired",scope)
        if r.kind is not Kind.OK:return ("Rejected",scope)
    # contents supplied from independently checked fixture, never trusted by label alone
    if any(r.contents!="checked:"+r.slot for r in results):return ("RejectedUnverified",scope)
    return ("Ok",scope,tuple(r.contents for r in results))
def one(result,scope,active=True):
    if not active:return ("Retired",scope)
    if result[:2]==("Ok",scope):return ("Ok",scope,("BCD",result[2]))
    return result
def ensure(cond,name):
    if not cond:raise RuntimeError(name)
    print("PASS",name)
slots=tuple("BCD");sc="fixture"
rs=tuple(Result(Kind.OK,j,sc,"checked:"+j) for j in slots)
ok=combine(slots,rs,sc)
ensure(one(ok,sc)==("Ok",sc,("BCD",tuple("checked:"+j for j in slots))),"All/One unwrap only actual independently checked Ok factors")
ref=rs[:1]+(Result(Kind.REFUSED,"C",sc,"budget"),)+rs[2:]
ensure(one(combine(slots,ref,sc),sc)==("Refused",sc,"budget"),"refused factor terminates parent as Refused, not W")
ret=rs[:1]+(Result(Kind.RETIRED,"C",sc,""),)+rs[2:]
ensure(combine(slots,ret,sc)==("Retired",sc),"retired factor not W")
ensure(one(ok,sc,False)==("Retired",sc),"retirement before dependent One dispatch")
ensure(combine(slots,rs[:-1],sc)==("Pending",sc),"missing slot not false or terminal Ok")
ensure(combine(slots,(rs[0],rs[0],rs[2]),sc)==("RejectedWrongScopeOrSlot",sc),"duplicate slot")
bad=rs[:1]+(Result(Kind.OK,"C","old","checked:C"),)+rs[2:]
ensure(combine(slots,bad,sc)==("RejectedWrongScopeOrSlot",sc),"stale scope")
bad=rs[:1]+(Result(Kind.OK,"C",sc,"unverified"),)+rs[2:]
ensure(combine(slots,bad,sc)==("RejectedUnverified",sc),"Ok label alone not verified")
print("8 bounded terminal-result controls passed; no native execution or linearity proof.")
