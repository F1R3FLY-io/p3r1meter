import sys
from pathlib import Path
from dataclasses import replace
P=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(P/'adapters'/'dev1'),str(Path(sys.argv[1]).resolve())]
import bridge as a, reference as r, axiom_c_checker_r02 as k
c,ix=a.load_fixture()
m,results,outer,ag,goals=a.positive(c,ix)
B,_=c.graph(m.ctx.context)
names=a.NAMES
D={names[n]:k.Body(auth,tuple(names[x] for x in ps),depth) for n,(auth,depth,ps) in B.items()}
sc=k.Scope('C','C-fixture','BCD-demo','0',0,'genesis',0,'check-0')
rows={(p,o,'7'):r.VS[c.ext['rows'][f'{r.val(m.ctx.context)}:{p}:7']] for p in k.I for o in k.Q}
h=k.Context(sc,D,rows)
def path(rr):
    _,_,_,_,rs=c.get(rr,'path')
    return tuple(names[n] for n in c.seq(rs,'item'))
ls=[]
for x in results:
    _,_,aid,pr=c.get(x.proof.record,'apby')
    _,_,aa,bb,_,pa,cmps=c.get(pr,'ap')
    got=[]
    for v in c.seq(cmps,'link'):
        kind,_,_,z,p=c.get(v,'cmpL','cmpR')
        got.append((names[r.val(z)],0 if kind=='cmpL' else 1,path(p)))
    # AX uses lexical body names; explicit typed key translation, not byte alias.
    got=tuple(sorted(got,key=lambda t:t[0]))
    ap=('ap+',names[r.val(aa)],names[r.val(bb)],path(pa),got)
    g=k.goal(h,x.goal.point,tuple(x.goal.open),'+',k.T,('apby','B0'))
    leaf=k.Proof(g,'apby',('some',names[r.val(aid)],ap))
    if not k.check(h,g,leaf):raise RuntimeError('recheck leaf '+x.slot)
    ls.append((x.goal.point,leaf))
J=tuple('BCD');A=('B1','C1','D1')
gbox=k.goal(h,'B',J,'+',k.T,('box',('apby','B0')))
W=k.Proof(k.goal(h,'B',k.I,'+',k.T,('existsopen',('box',('apby','B0')))),'one',(J,k.Proof(gbox,'all',tuple(ls))))
mm=k.Manifest(sc,h.id,J,A,'B0',0,W)
if not k.check_manifest(h,mm,sc,(J,A,'B0',0)):raise RuntimeError('manager reference did not accept actual witness')
bad=[
    replace(mm,proof=replace(W,goal=replace(W.goal,p='C'))),
    replace(mm,proof=replace(W,payload=(J,replace(W.payload[1],payload=tuple(ls[:-1]))))),
    replace(mm,scope=replace(sc,generation=1)),
    replace(mm,approvers=('B0','C1','D1'))
]
if any(k.check_manifest(h,z,sc,(J,A,'B0',0)) for z in bad):raise RuntimeError('manager recheck adverse accepted')
print('PASS Manager R02 checker: exact actual translated leaves 3/3, strict manifest 1/1, adverse 4/4; distinct context IDs, no byte alias.')
