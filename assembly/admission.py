"""Bounded product admission, not the C theorem or a distributed registry.

A local invocation has one active permission; validate all independent indices
and the actual immutable proof before consuming it. An Ok label is not authority.
The native process has its own private capability join, not this Python state.
"""
from dataclasses import dataclass, replace
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'adapters/dev1'))
from bridge import (load_fixture, positive, combine_all, combine_one, validate_goal,
                    bind_context, R, need)
from reference import Reject, typed_equal

@dataclass(frozen=True)
class Product:
    scope: object
    invocation: str
    role: str
    slot: str
    goal: object
    proof: tuple | None
    status: str

class Admission:
    def __init__(self, checker, expected, outer, selected, proof, one, invocation):
        self.c=checker
        self.goal=expected
        self.outer=outer
        self.selected=selected
        self.proof=proof
        self.one=one
        self.invocation=invocation
        self.active=True

    def retire(self):
        self.active=False

    def admit(self, product):
        if not self.active or product is None: return None
        need(type(product) is Product,'product envelope')
        need(type(product.invocation) is str and product.invocation==self.invocation,
             'inactive invocation')
        bind_context(self.c,product.scope)
        validate_goal(self.c,product.goal)
        need(product.scope==self.goal.ctx and product.goal==self.goal and
             typed_equal(product.goal.goal(),self.goal.goal()),'product scope and goal')
        need(type(product.role) is str and type(product.slot) is str and
             product.role=='All' and product.slot==self.selected,'product role and slot')
        need(type(product.status) is str and product.status in ('Ok','Refused','Retired'),'status')
        if product.status!='Ok':
            need(product.proof is None,'non-Ok proof')
            return None
        need(typed_equal(product.proof,self.proof),'exact independently expected proof reference')
        self.c.get(product.proof,'all')
        self.c.proof(product.proof,self.goal.goal())
        proof=combine_one(self.c,self.outer,self.selected,product.proof,self.one)
        self.active=False
        return proof

def controls():
    c,ids=load_fixture()
    m,results,outer,goal,children=positive(c,ids)
    status,ref=combine_all(c,goal,children,results,R(201))
    need(status=='Ok','actual product')
    good=Product(goal.ctx,'new','All','BCD',goal,ref,'Ok')
    def fresh(): return Admission(c,goal,outer,'BCD',R(201),R(202),'new')
    def rejected(p):
        try: fresh().admit(p)
        except Reject: return
        raise RuntimeError('bad product admitted')
    for bad in [
        replace(good,invocation='old'), replace(good,scope=replace(good.scope,stage=1)),
        replace(good,proof=R(158)),replace(good,proof=None),replace(good,role='One'),
        replace(good,slot='B'),replace(good,goal=outer),replace(good,status='Refused')]:
        rejected(bad)
    a=fresh();need(a.admit(good)==R(202),'actual positive')
    need(a.admit(good) is None,'duplicate inert')
    a=fresh();a.retire();need(a.admit(good) is None,'retired registry inert')
    for state in ('Refused','Retired'):
        need(fresh().admit(replace(good,status=state,proof=None)) is None,'no witness from non-Ok')
    need(fresh().admit(None) is None,'missing pending')
    print('PASS 14 exact product admission controls (8 rejection, 6 positive/inert/absence); external finite reference only')
if __name__=='__main__': controls()
