"""Read-only migration check for Dev2's exact R01 fixture, not a wire codec.
Usage: python tests/dev1/check_r01_intake.py /path/to/Dev2/protocol/fixtures/dev1-fixture-original.json
"""
import sys, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'adapters'/'dev1'))
from reference import parse,tag,val,Checker,need,R,Reject,FIXTURES
old=json.loads(Path(sys.argv[1]).read_text())
new=json.loads((FIXTURES/'fixture.json').read_text())
# Independently expected exact edits, not inferred from incoming factor keys.
edits={
  198:('slot(3,r(196),r(197))','slot(keyMember(D),r(196),r(197))'),
  199:('slot(2,r(177),r(198))','slot(keyMember(C),r(177),r(198))'),
  200:('slot(1,r(158),r(199))','slot(keyMember(B),r(158),r(199))'),
  202:('one(r(132),0,r(201))','one(r(132),keyOpen(BCD),r(201))'),
  326:('slot(3,r(324),r(325))','slot(keyMember(D),r(324),r(325))'),
  327:('slot(2,r(305),r(326))','slot(keyMember(C),r(305),r(326))'),
  328:('slot(1,r(286),r(327))','slot(keyMember(B),r(286),r(327))'),
  330:('one(r(270),0,r(329))','one(r(270),keyOpen(BCD),r(329))')
}
for root in (207,335):
    seen=set();changed=[]
    def visit(n):
        if n in seen:return
        seen.add(n)
        a,b=old['records'][str(n)],new['records'][str(n)]
        if n in edits:
            need((a,b)==edits[n],'R02 key migration mismatch '+str(n))
            changed.append(n)
        else:need(a==b,'non-key record differs '+str(n))
        for arg in parse(b)[1:]:
            if type(arg) is tuple and tag(arg)=='r':visit(val(arg))
    visit(root)
    need(len(changed)==4,'exact changed keys')
    print(f'root {root}: matched {len(seen)} reachable records, exact changed keys {sorted(changed)}')
    for i in sorted(changed): print(i,*edits[i],sep=' | ')
need(old['external_fixture']['scope']!=new['external_fixture']['scope'],'R01 and R02 scopes must not be aliased')
c=Checker(new)
need(c.manifest(R(207),(R(84),0,'BCD',0))==(R(84),0,1),'strict manifest')
need(c.proof(R(330))== (R(128),'B','ABCD','pos','t',R(131)),'reflexive ordinary W')
try:c.manifest(R(335),(R(128),0,'BCD',0))
except Reject as e:need(str(e)=='strict later','reflexive strict must fail')
else:raise RuntimeError('reflexive strict accepted')
print('PASS R02 strict manifest, ordinary reflexive W, strict reflexive rejected; no scope or identity alias.')
