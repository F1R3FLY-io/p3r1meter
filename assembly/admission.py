"""R04 external finite reference check only; not native occurrence authority.

The exact Dev1 ProductPort registers the actual checked result object from
independently expected children. No external label or reconstructed envelope
can stand in for the registered result; native sealed registry is separate.
"""
from dataclasses import replace
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'adapters/dev1'))
from bridge import (load_fixture, positive, R, need, ProductBinding, ProductPort)
from reference import Reject

def controls():
    c,ids=load_fixture()
    _,results,outer,goal,children=positive(c,ids)
    binding=ProductBinding(goal.ctx,'All','BCD',goal,R(201))
    def fresh():return ProductPort(c,binding,children)
    def one(port,result,goal=outer,scope=goal.ctx,tag='BCD'):
        return port.one(goal,scope,tag,result,R(202))
    def reject(fn):
        try:fn()
        except Reject:return
        raise RuntimeError('bad product admitted')
    a=fresh();good=a.complete(results)
    # Structural equality, label and even exact immutable proof not authority.
    reject(lambda:one(a,replace(good)))
    reject(lambda:one(fresh(),good))
    reject(lambda:one(a,replace(good,proof=R(158))))
    reject(lambda:one(a,replace(good,proof=None)))
    reject(lambda:one(a,good,scope=replace(goal.ctx,stage=1)))
    reject(lambda:one(a,good,tag='ABC'))
    reject(lambda:one(a,good,goal=goal))
    reject(lambda:fresh().complete((replace(results[0],role='One'),*results[1:])))
    need(one(a,good)==('Ok',R(202)),'registered actual positive')
    reject(lambda:one(a,good))
    b=fresh();br=b.complete(results);b.retire();reject(lambda:one(b,br))
    for status in ('Refused','Retired'):
        b=fresh();r=b.complete((replace(results[0],status=status,proof=None),*results[1:]))
        need(one(b,r)==(status,None),'non-Ok no witness')
    need(one(fresh(),None)==('Pending',None),'missing pending')
    print('PASS 14 strict ProductPort controls; external finite reference only')
if __name__=='__main__':controls()
