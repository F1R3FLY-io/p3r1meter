"""IR-R02-07 support controls of Dev1's ordinary reference API, NOT native."""
import sys
from dataclasses import replace
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'adapters'/'dev1'))
from bridge import (ProductBinding, ProductResult, ProductPort, ExpectedGoal,
                    context_ref, leaf_result, load_fixture, positive)
from reference import R, Reject, need

c,ix=load_fixture()
manifest,leaves,outer,allgoal,goals=positive(c,ix)
scope=outer.ctx
binding=ProductBinding(scope,'All','BCD',allgoal,R(201))
def new():return ProductPort(c,binding,goals)
def complete():
    port=new()
    return port,port.complete(leaves)
def one(port,result,expected=outer,active=scope,tag='BCD',proof=R(202)):
    return port.one(expected,active,tag,result,proof)
def reject(name, action):
    try: action()
    except Reject as ex: print(f'REJECT {name}: {ex}')
    else: raise RuntimeError('unexpected admission: '+name)
def passed(name, condition):
    need(condition,name);print('PASS',name)

port,result=complete()
passed('actual complete product -> One',one(port,result)==('Ok',R(202)))
reject('duplicate consumption',lambda:one(port,result))
reject('duplicate completion',lambda:port.complete(leaves))

# Actual independent checked stage-1 product and One, not fake old labels.
newctx=context_ref(c,R(114))
outer1=ExpectedGoal(newctx,'B','ABCD','pos','t',R(131))
all1=ExpectedGoal(newctx,'B','BCD','pos','t',R(130))
goals1=tuple(ExpectedGoal(newctx,a,'BCD','pos','t',R(129)) for a in 'BCD')
leaves1=tuple(leaf_result(c,g,'APBy',g.point,R(p)) for g,p in zip(goals1,(224,243,262)))
binding1=ProductBinding(newctx,'All','BCD',all1,R(267))
old,oldresult=complete()
current=ProductPort(c,binding1,goals1);currentresult=current.complete(leaves1)
reject('actual completed old context -> current One',
       lambda:current.one(outer1,newctx,'BCD',oldresult,R(268)))
reject('old owner tries active new context',
       lambda:old.one(outer1,newctx,'BCD',oldresult,R(268)))
passed('current independently checked product survives stale attempt',
       current.one(outer1,newctx,'BCD',currentresult,R(268))==('Ok',R(268)))
reject('same-scope forged Ok with invalid proof',
       lambda:one(old,ProductResult(binding,'Ok',R(158),())))
reject('same-scope forged exact value without registration',
       lambda:one(old,replace(oldresult)))
other,otherresult=complete()
reject('separate old invocation/capability with identical scope data',
       lambda:one(other,oldresult))
reject('forged generation not admitted',
       lambda:one(old,oldresult,active=replace(scope,scope=tuple((k,1 if k=='generation' else v) for k,v in scope.scope))))
reject('wrong independent slot',lambda:one(old,oldresult,tag='ACD'))
reject('wrong independent outer goal',lambda:one(old,oldresult,expected=replace(outer,point='C')))
reject('wrong One proof',lambda:one(old,oldresult,proof=R(268)))
passed('valid proof not consumed by rejected inputs',one(old,oldresult)==('Ok',R(202)))
other.retire()
reject('retired owner with valid completed product',lambda:one(other,otherresult))

port=new()
partial=port.complete(leaves[:2])
passed('missing factor Pending, no proof',partial.status=='Pending' and partial.proof is None)
passed('missing registered product remains Pending',one(port,None)==('Pending',None))
reject('unregistered Pending label is not a completed product',lambda:one(port,partial))
passed('missing work can later complete with actual factors',one(port,port.complete(leaves))==('Ok',R(202)))
for terminal in ('Refused','Retired'):
    port=new()
    result=port.complete((leaves[0],replace(leaves[1],status=terminal,proof=None),leaves[2]))
    passed(terminal+' scoped non-Ok, no W',result.proof is None and one(port,result)==(terminal,None))
    reject(terminal+' replay',lambda:one(port,result))
reject('wrong product role',lambda:ProductPort(c,replace(binding,role='APBy'),goals))
reject('wrong product slot',lambda:ProductPort(c,replace(binding,slot='ACD'),goals))
reject('genuine All at wrong expected product context',lambda:ProductPort(c,replace(binding,proof=R(267)),goals).complete(leaves))
reject('wrong independently expected child even when missing',
       lambda:ProductPort(c,binding,(replace(goals[0],open='ABCD'),*goals[1:])))
print('PASS 27 ordinary-API product-port controls; no native admission/owner-race claim.')
