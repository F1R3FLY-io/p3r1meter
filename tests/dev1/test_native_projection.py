"""Finite checked-reference -> native NLeaf identity boundary; no node run."""
from dataclasses import replace
from pathlib import Path
import copy,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'adapters'/'dev1'))
from bridge import (load_fixture,positive,native_leaf,ExpectedGoal,APByProofRef,
                    context_ref,leaf_result,FIXED_PROOF_REFS,fixed_native_plan)
from reference import Checker,Reject,need,R,FIXTURES

c,ids=load_fixture()
manifest,leaves,outer,allgoal,goals=positive(c,ids)
known=json.loads((FIXTURES/'shared-bcd.json').read_text())
tally=[0,0]
def passed(name,condition):
    need(condition,name);tally[0]+=1;print('PASS',name)
def reject(name,action):
    try:action()
    except Reject as e:tally[1]+=1;print('REJECT',name+':',e)
    else:raise RuntimeError('unexpected projection: '+name)
def project(result=leaves[1],expected=goals[1],ref=R(177),checker=c):
    return native_leaf(checker,result,expected,ref)

for i,a in enumerate('BCD'):
    passed('actual '+a+' proof => exact NLeaf',project(leaves[i],goals[i],FIXED_PROOF_REFS[i])==known['leaves'][i]['nativeLeaf'])

# Same visible C1 path/comparison, different legitimate context/derivation.
for context,proof in ((114,243),(128,305)):
    ctx=context_ref(c,R(context));g=ExpectedGoal(ctx,'C','BCD','pos','t',R(129))
    other=leaf_result(c,g,'APBy','C',R(proof))
    passed('actual ordinary AP proof at different context '+str(context),
           c.proof(other.proof.record,g.goal())==g.goal())
    reject('different-context leaf cannot acquire h0 '+str(context),lambda:project(other))
    reject('different-context caller plan cannot acquire h0 '+str(context),
           lambda:project(other,g,R(proof)))
    reject('old actual proof context on current result '+str(context),
           lambda:project(replace(leaves[1],proof=APByProofRef(ctx,R(proof)))))
reject('valid B factor presented for C slot',lambda:project(leaves[0]))
reject('caller-supplied alternative goal point',lambda:project(expected=replace(goals[1],point='B')))
reject('wrong caller proof reference',lambda:project(ref=R(196)))
reject('wrong outer/leaf open',lambda:project(expected=replace(goals[1],open='ABCD')))
reject('opposite sign',lambda:project(expected=replace(goals[1],sign='neg')))
reject('wrong threshold',lambda:project(expected=replace(goals[1],threshold='b')))
reject('wrong labelled role',lambda:project(replace(leaves[1],role='One')))
reject('wrong labelled slot',lambda:project(replace(leaves[1],slot='B')))
reject('misbound result scope',lambda:project(replace(leaves[1],scope=context_ref(c,R(114)))))
reject('result goal label different',lambda:project(replace(leaves[1],goal=goals[0])))
reject('forged generation',lambda:project(replace(leaves[1],scope=replace(leaves[1].scope,
        scope=tuple((k,1 if k=='generation' else v) for k,v in leaves[1].scope.scope)))))
for status in ('Refused','Retired','Pending'):
    reject(status+' label even with actual proof',lambda:project(replace(leaves[1],status=status)))
    reject(status+' with no proof',lambda:project(replace(leaves[1],status=status,proof=None)))
reject('Ok without proof',lambda:project(replace(leaves[1],proof=None)))
reject('wrong actual proof record',lambda:project(replace(leaves[1],proof=APByProofRef(leaves[1].scope,R(158)))))
reject('untyped Boolean reference',lambda:project(ref=R(True)))
reject('wrong independent context ref',lambda:positive(c,{**ids,'h':R(128)}))

doc=json.loads((FIXTURES/'fixture.json').read_text())
# Distinct table even when old claim still independently checks.
d=copy.deepcopy(doc);d['records'][str(max(map(int,d['records']))+1)]='nil'
other=Checker(d)
passed('same ordinary judgment on distinct immutable table',other.proof(R(177),goals[1].goal())==goals[1].goal())
reject('distinct table must not silently alias h0',lambda:fixed_native_plan(other))

# Underlying D/K tests: remove actual comparison, substitute path or closure.
# These are independently rejected by the reference proof checker; identity
# check ALSO excludes them from the fixed native machine alias.
for name,index,old,new,ref,goal in (
  ('incomplete comparison',157,'r(156)','r(155)',R(158),goals[0]),
  ('wrong path',176,'r(173)','r(153)',R(177),goals[1]),
  ('incomplete/wrong closure support',176,'r(169)','r(149)',R(177),goals[1])):
    d=copy.deepcopy(doc);s=d['records'][str(index)]
    need(old in s,'mutation source');d['records'][str(index)]=s.replace(old,new,1)
    changed=Checker(d)
    reject(name+' actual reference proof',lambda:changed.proof(ref,goal.goal()))
    reject(name+' changed table projection',lambda:fixed_native_plan(changed))

passed('reflexive ordinary W remains valid',c.proof(R(330))==(R(128),'B','ABCD','pos','t',R(131)))
reject('reflexive strict manifest',lambda:c.manifest(R(335),(R(128),0,'BCD',0)))
print('PASS',sum(tally),'projection controls:',tally[0],'positive,',tally[1],'expected rejections; no native registry claim.')
