"""R02 external finite reference adapter. Not native DDL or a trust root."""
import hashlib, json, re, itertools, pathlib, copy
from types import MappingProxyType
ROOT=pathlib.Path(__file__).resolve().parents[2]
THEORIES=ROOT/'theories'
FIXTURES=ROOT/'tests'/'dev1'
SCOPE={'domain':'C-fixture','profile':'C','run':'BCD-demo','observer':'fixture','target':0,'prior':'genesis','generation':0,'invocation':'check-0','theory':'CProofSlice-R02','rules':'AX-C01-R02/COM-02','frame':'I=ABCD;Q=5','dictionary':'finite-id-v1','valuation':'fixture-v1'}
# Native carrier syntax, not dependent sorts. Every reference is table-local.
# (component, result carrier, argument carriers)
S={}
def sig(c,out,names,types=''):
    for name in names.split(): S[name]=(c,out,types.split())
sig('D','Author','A B C D')
sig('K','Open','ABC ABD ACD BCD ABCD')
sig('K','Sign','pos neg')
sig('K','Val','f b t')
sig('D','Ref','r','Int')
sig('D','Id','i','Int')
sig('D','Rec','nil')
sig('D','Rec','item','Int Ref')
sig('D','Rec','link','Ref Ref')
sig('D','Key','keyMember','Author')
sig('D','Key','keyChild','Int')
sig('K','Key','keyOpen','Open')
sig('D','Rec','slot','Key Ref Ref')
sig('D','Rec','body','Id Author Int Ref Int')
sig('D','Rec','auth','Id Int')
sig('D','Rec','view','Ref Ref')
sig('D','Rec','ctx','Int Ref Int')
sig('D','Rec','cl','Ref Id Ref')
sig('D','Rec','path','Ref Id Id Ref')
sig('D','Rec','cmpL cmpR','Ref Id Id Ref')
sig('D','Rec','abs','Ref Id Id Ref')
sig('D','Rec','fork','Ref Id Id Ref Ref')
sig('D','Rec','ap','Ref Id Id Ref Ref Ref')
sig('D','Rec','apAbsent','Ref Id Id Ref')
sig('D','Rec','apFork','Ref Id Id Ref Ref')
sig('K','Rec','constant','Val')
sig('K','Rec','atom','Int')
sig('K','Rec','apAtom','Id')
sig('K','Rec','notF boxF diaF allF exF','Ref')
sig('K','Rec','andF orF','Ref Ref')
sig('K','Rec','goal','Ref Author Open Sign Val Ref')
sig('K','Rec','unit','Ref')
sig('K','Rec','row','Ref Int')
sig('K','Rec','apby','Ref Id Ref')
sig('K','Rec','apbyn','Ref Ref')
sig('K','Rec','wrap','Ref Ref')
sig('K','Rec','all','Ref Ref')
sig('K','Rec','one','Ref Key Ref')
sig('K','Rec','weak','Ref Ref')
sig('C','Rec','manifest','Ref Int Open Id Ref Ref Int')
sig('C','Rec','child','Ref Ref Id Ref')
AUTH='ABCD'
# Logical obligation order is COM-02 incidence bit lex. AX lists same set differently.
OPENS=('BCD','ACD','ABD','ABC','ABCD')
VS={'f':0,'b':1,'t':2}
def ddl_part(c):
    sorts={'D':['Author','Ref','Id','Rec','Key'],'K':['Open','Sign','Val'],'C':[]}[c]
    lines=[]
    if sorts: lines+=['  Types { '+' '.join(s+';' for s in sorts)+' }','  Exports { '+' '.join(s+';' for s in sorts)+' }']
    lines+=['  Terms {']
    for n,(part,res,args) in S.items():
        if part!=c: continue
        names=[f'x{i}' for i in range(len(args))]
        grammar='"'+n+('("' if args else '"')
        if args: grammar+=' '+ ' "," '.join(names)+' ")"'
        lines+=['    '+(c+'Ctor'+n[0].upper()+n[1:])+' . '+', '.join(x+':'+s for x,s in zip(names,args))+' |- '+grammar+' : '+res+';']
    return '\n'.join(lines+['  }'])
def write_ddl():
    # Flattened form puts all carriers before terms, avoiding forward reference.
    sorts='Author Ref Id Rec Key Open Sign Val'.split()
    flat='Theory CProofSlice() {\n  Types { '+' '.join(x+';' for x in sorts)+' }\n  Exports { '+' '.join(x+';' for x in sorts)+' }\n'
    for c in 'DKC': flat+=ddl_part(c)[ddl_part(c).index('  Terms {'):]+'\n'
    native=(THEORIES/'native-bcd.fragment').read_text()
    (THEORIES/'CProofSlice.theory').write_text(flat+native+'}\n')
    module='Module CComponents {\n'
    for c,decl,inherit in [('D','DGraph()',''),('K','KProof(d:DGraph)','  d\n'),('C','CPolicy(k:KProof)','  k\n')]:
        module+=' Theory '+decl+' {\n'+inherit+ddl_part(c)+'\n'+(native if c=='C' else '')+' }\n'
    module+=' Theory Complete() { CPolicy(KProof(DGraph())) }\n theory Complete()\n}\n'
    (THEORIES/'CComponents.module').write_text(module)
class Reject(Exception): pass
def need(x,msg):
    if not x: raise Reject(msg)
def parse(s):
    need(len(s.encode())<=256,'body byte cap')
    ts=re.findall(r'[A-Za-z][A-Za-z0-9]*|-?[0-9]+|[(),]',s)
    need(''.join(ts)==''.join(s.split()),'syntax token')
    idx=0
    def go(sort):
        nonlocal idx
        need(idx<len(ts),'truncated')
        n=ts[idx]; idx+=1
        if sort=='Int':
            need(re.fullmatch(r'-?[0-9]+',n) is not None,'Int')
            v=int(n); need(0<=v<2**31,'bounded research Int'); return v
        need(n in S and S[n][1]==sort,'carrier '+sort)
        args=S[n][2]; vals=[]
        if args:
            need(idx<len(ts) and ts[idx]=='(','open'); idx+=1
            for j,a in enumerate(args):
                if j: need(idx<len(ts) and ts[idx]==',','comma'); idx+=1
                vals.append(go(a))
            need(idx<len(ts) and ts[idx]==')','close'); idx+=1
        return (n,*vals)
    v=go('Rec'); need(idx==len(ts) and enc(v)==s,'noncanonical term'); return v
def val(x): return x[1]
def tag(x): return x[0]
def enc(x):
    if type(x) is int: return str(x)
    return x[0]+('('+','.join(map(enc,x[1:]))+')' if len(x)>1 else '')
def member(a):return ('keyMember',(a,))
def opened(o):return ('keyOpen',(o,))
def binary(n):return ('keyChild',n)
def typed_equal(a,b):
    if type(a) is not type(b):return False
    if type(a) is dict:return a.keys()==b.keys() and all(typed_equal(a[k],b[k]) for k in a)
    if type(a) in (list,tuple):return len(a)==len(b) and all(typed_equal(x,y) for x,y in zip(a,b))
    return type(a) in (str,int) and a==b
def R(n):return ('r',n)
def I(n):return ('i',n)
class Builder:
    def __init__(self):self.t={}; self.ext={'scope':dict(SCOPE),'auth':{},'rows':{}}
    def add(self,n,*args):
        a=len(self.t); self.t[str(a)]=enc((n,*args));return R(a)
    def seq(self,vals,typ='item'):
        r=self.add('nil')
        for v in reversed(list(vals)):
            r=self.add(typ,*(v if typ=='slot' else (v,)),r)
        return r
    def body(self,n,a,d,parents):
        b=self.add('body',I(n),(a,),d,self.seq(parents),n)
        self.ext['auth'][str(n)]={'domain':'C-fixture','role':'body','id':n,'author':a,'depth':d,'parents':list(parents),'payload':n}
        return b,self.add('auth',I(n),n)
    def doc(self):return {'external_fixture':self.ext,'records':self.t}
class Checker:
    def __init__(self,doc):
        need(type(doc) is dict and set(doc)=={'external_fixture','records'},'table envelope')
        need(type(doc['external_fixture']) is dict and type(doc['records']) is dict,'table envelope types')
        self._ext=copy.deepcopy(doc['external_fixture']); self.raw=dict(doc['records'])
        need(set(self._ext)=={'scope','auth','rows'} and all(type(self._ext[k]) is dict for k in self._ext),'external envelope')
        need(all(type(k) is str and re.fullmatch(r'0|[1-9][0-9]*',k) and type(v) is str for k,v in self.raw.items()),'canonical record keys/values')
        self.digest=hashlib.sha256(json.dumps({'external_fixture':self._ext,'records':self.raw},sort_keys=True,separators=(',',':')).encode()).hexdigest()
        need(typed_equal(self._ext['scope'],SCOPE),'scope')
        self.t=MappingProxyType({int(k):parse(v) for k,v in self.raw.items()})
        self.raw=MappingProxyType(self.raw)
        need(len(self.t)==len(self.raw) and len(self.t)<=10000,'record table cap/unique')
        # Every handle resolves in the same immutable table, and every reference DAG is finite.
        seen=set(); active=set()
        def walk(k):
            need(k in self.t,'dangling ref'); need(k not in active,'reference cycle')
            if k in seen:return
            active.add(k)
            for a in self.t[k][1:]:
                if isinstance(a,tuple) and tag(a)=='r':walk(val(a))
            active.remove(k);seen.add(k)
        for k in self.t:walk(k)
        self.graphs={}
        # O is not a row coordinate. Enforce complete independently supplied families at admission.
        families=set()
        for key,v in self._ext['rows'].items():
            need(type(key) is str and re.fullmatch(r'(0|[1-9][0-9]*):[ABCD]:(0|[1-9][0-9]*)',key) is not None,'COM-02 row key')
            h,p,n=key.split(':');need(int(h) in self.t and tag(self.t[int(h)])=='ctx' and type(v) is str and v in VS,'row type/context');families.add((h,n))
        for h,n in families:need(all(f'{h}:{p}:{n}' in self._ext['rows'] for p in AUTH),'incomplete pointwise family')
    @property
    def ext(self):return copy.deepcopy(self._ext)
    def get(self,r,*tags):
        need(type(r) is tuple and len(r)==2 and r[0]=='r' and type(r[1]) is int and r[1] in self.t,'exact canonical reference')
        t=self.t[val(r)];need(not tags or tag(t) in tags,'record kind '+str(tags));return t
    def seq(self,r,typ):
        ans=[]
        while True:
            x=self.get(r,'nil',typ)
            if tag(x)=='nil':return ans
            ans.append(x[1:-1] if typ=='slot' else x[1]);r=x[-1]
    def graph(self,h):
        if h in self.graphs:return self.graphs[h]
        _,m,v,stage=self.get(h,'ctx');need(m==0 and stage>=0,'metadata/stage')
        _,bs,au=self.get(v,'view'); B={}; receipts={}
        for r in self.seq(au,'link'):
            _,i,e=self.get(r,'auth');need(val(i) not in receipts,'duplicate auth');receipts[val(i)]=e
        for r in self.seq(bs,'link'):
            _,i,a,d,ps,payload=self.get(r,'body');n=val(i)
            need(n not in B,'duplicate body')
            parents=self.seq(ps,'item')
            canonical={'domain':'C-fixture','role':'body','id':n,'author':tag(a),'depth':d,'parents':parents,'payload':payload}
            need(n in receipts and receipts[n]==n and typed_equal(self._ext['auth'].get(str(n)),canonical),'independent auth fixture')
            B[n]=(tag(a),d,tuple(parents))
        need(set(receipts)==set(B),'exact auth domain')
        C={}
        for n,(a,d,ps) in sorted(B.items(),key=lambda x:x[1][1]):
            need(len(ps)==len(set(ps)) and all(p in C and B[p][1]<d for p in ps),'closed preceding parents')
            need((d==0 and not ps) or (d>0 and ps and max(B[p][1] for p in ps)==d-1 and len({B[p][0] for p in ps if B[p][1]==d-1})>=3),'Prev')
            C[n]={n}.union(*(C[p] for p in ps))
            own=[p for p in C[n] if B[p][0]==a]
            need(all(x==n or y==n or x in C[y] or y in C[x] for x,y in itertools.combinations(own,2)),'own consistency')
        B=MappingProxyType(B);C=MappingProxyType({n:frozenset(xs) for n,xs in C.items()})
        self.graphs[h]=(B,C);return B,C
    def closure(self,r,h,a):
        _,j,x,ids=self.get(r,'cl');_,C=self.graph(h)
        xs=self.seq(ids,'item');need(j==h and val(x)==a and a in C and len(xs)==len(set(xs)) and set(xs)==C[a],'exact closure')
    def path(self,r,h,a,b):
        _,j,x,y,ps=self.get(r,'path');B,C=self.graph(h)
        p=self.seq(ps,'item')
        need(j==h and val(x)==a and val(y)==b and p and p[0]==a and p[-1]==b and all(x in B for x in p) and all(y in B[x][2] for x,y in zip(p,p[1:])),'actual path')
    def absence(self,r,h,a,b):
        _,j,x,y,cl=self.get(r,'abs')
        need((j,val(x),val(y))==(h,a,b),'absence index')
        B,C=self.graph(h);self.closure(cl,h,a);need(b in B and b not in C[a],'closed absence')
    def fork(self,r,h,a,b):
        _,j,x,y,l,rr=self.get(r,'fork'); B,C=self.graph(h)
        need((j,val(x),val(y))==(h,a,b) and a in B and b in B and B[a][0]==B[b][0],'fork index/author')
        self.absence(l,h,a,b);self.absence(rr,h,b,a)
    def ap_truth(self,h,a,b):
        B,C=self.graph(h);need(a in B and b in B,'AP domain')
        return b in C[a] and all(z in C[b] or b in C[z] for z in C[a] if B[z][0]==B[b][0])
    def ap_check(self,r,h,a,b,positive):
        B,C=self.graph(h);need(a in B and b in B,'AP domain')
        x=self.get(r,*(['ap'] if positive else ['apAbsent','apFork']))
        need((x[1],val(x[2]),val(x[3]))==(h,a,b),'AP index')
        if tag(x)=='ap':
            self.closure(x[4],h,a);self.path(x[5],h,a,b)
            got=[]
            for cmp in self.seq(x[6],'link'):
                k,j,u,v,p=self.get(cmp,'cmpL','cmpR');z=val(v)
                need(j==h and val(u)==b,'comparison index');got.append(z)
                self.path(p,h,*((b,z) if k=='cmpL' else (z,b)))
            need(got==sorted(z for z in C[a] if B[z][0]==B[b][0]),'complete comparable factors')
        elif tag(x)=='apAbsent': self.absence(x[4],h,a,b)
        else:
            self.closure(x[4],h,a); z=val(self.get(x[5],'fork')[3]);need(z in C[a],'fork witness absent');self.fork(x[5],h,b,z)
    def g(self,r):
        _,h,p,o,s,k,f=self.get(r,'goal')
        self.graph(h);need(tag(k) in ('b','t'),'threshold')
        return (h,tag(p),tag(o),tag(s),tag(k),f)
    def sat(self,v,s,k):return v>=VS[k] if s=='pos' else v<VS[k]
    def row(self,h,p,o,n):
        key=f'{val(h)}:{p}:{n}'
        need(key in self._ext['rows'],'unadmitted row')
        # Full family for this h and atom; no extrapolation across indices.
        need(all(f'{val(h)}:{a}:{n}' in self._ext['rows'] for a in AUTH),'incomplete valuation family')
        v=self._ext['rows'][key];need(v in VS,'row value');return VS[v]
    def evaluate(self,g):
        h,p,o,s,k,f=g
        def ev(h,p,o,f):
            x=self.get(f); n=tag(x)
            if n=='constant':return VS[tag(x[1])]
            if n=='atom':return self.row(h,p,o,x[1])
            if n=='apAtom':
                B,C=self.graph(h);b=val(x[1]);need(b in B,'atom anchor')
                return 2 if any(self.ap_truth(h,a,b) for a in B if B[a][0]==p) else 0
            if n=='notF':return 2-ev(h,p,o,x[1])
            if n in ('andF','orF'):return (min if n=='andF' else max)(ev(h,p,o,x[1]),ev(h,p,o,x[2]))
            need(n in ('boxF','diaF','allF','exF'),'formula sort')
            fn=min if n in ('boxF','allF') else max
            return fn(ev(h,a,o,x[1]) for a in o) if n in ('boxF','diaF') else fn(ev(h,p,q,x[1]) for q in OPENS)
        return ev(h,p,o,f)
    def premises(self,g):
        h,p,o,s,k,f=g;x=self.get(f);n=tag(x)
        if n=='notF':return 'wrap',[(0,(h,p,o,'neg' if s=='pos' else 'pos','t' if k=='b' else 'b',x[1]))]
        if n in ('andF','orF'):
            qs=[(binary(t),(h,p,o,s,k,z)) for t,z in enumerate(x[1:],1)]
        elif n in ('boxF','diaF'):
            qs=[(member(a),(h,a,o,s,k,x[1])) for a in o]
        elif n in ('allF','exF'):
            qs=[(opened(q),(h,p,q,s,k,x[1])) for q in OPENS]
        else:return n,[]
        return ('all' if ((n in ('andF','boxF','allF'))==(s=='pos')) else 'one'),qs
    def proof(self,r,expected=None):
        x=self.get(r,'unit','row','apby','apbyn','wrap','all','one','weak')
        n=tag(x);g=self.g(x[1]);h,p,o,s,k,f=g
        need(expected is None or typed_equal(g,expected),'proof judgment index')
        rule,qs=self.premises(g); fq=self.get(f)
        if n=='weak':
            expect= (h,p,o,s,'t' if s=='pos' else 'b',f)
            need((s,k) in (('pos','b'),('neg','t')),'weakening direction');self.proof(x[2],expect)
        elif rule=='constant':
            need(n=='unit' and self.sat(VS[tag(fq[1])],s,k),'constant threshold')
        elif rule=='atom':
            need(n=='row' and x[2]==fq[1] and self.sat(self.row(h,p,o,x[2]),s,k),'row threshold/index')
        elif rule=='apAtom':
            B,C=self.graph(h);b=val(fq[1]);need(b in B,'AP anchor')
            if s=='pos':
                need(n=='apby' and val(x[2]) in B and B[val(x[2])][0]==p,'actual distinct-author AP candidate')
                self.ap_check(x[3],h,val(x[2]),b,True)
            else:
                need(n=='apbyn','negative AP product')
                got=[]
                for a in self.seq(x[2],'link'):
                    z=val(self.get(a,'apAbsent','apFork')[2]);got.append(z);self.ap_check(a,h,z,b,False)
                need(got==sorted(a for a in B if B[a][0]==p),'exact negative AP candidate product')
        else:
            need(n==rule,'wrong proof constructor')
            if n=='wrap':self.proof(x[2],qs[0][1])
            elif n=='one':
                need(x[2] in dict(qs),'wrong tag');self.proof(x[3],dict(qs)[x[2]])
            else:
                factors=self.seq(x[2],'slot')
                need([z for z,_ in factors]==[z for z,_ in qs],'exact ordered factors')
                for (_,rp),(_,q) in zip(factors,qs):self.proof(rp,q)
        return g
    def co(self,w,h,p,b):
        g=self.proof(w);need(g[:5]==(h,p,'ABCD','pos','t'),'Co conclusion index')
        ex=self.get(g[5],'exF'); box=self.get(ex[1],'boxF'); a=self.get(box[1],'apAtom')
        need(val(a[1])==b,'Co anchor');return g
    def manifest(self,m,expected):
        _,h,r,q,i,ars,w,M=self.get(m,'manifest'); B,C=self.graph(h); b=val(i);J=tag(q)
        a=self.seq(ars,'item')
        need(typed_equal((h,r,J,b),expected),'independent expected manifest binding')
        need(J in OPENS[:-1] and b in B and B[b][:2]==(min(J),r),'strict anchor')
        need(len(a)==3 and all(z in B for z in a) and [B[z][0] for z in a]==list(J),'actual exact approver tags')
        need(all(B[z][1]>r for z in a),'strict later')
        need(set(B)==set().union(*(C[z] for z in a)),'exact support')
        need(M==max(B[z][1] for z in a),'computed M')
        self.co(w,h,min(J),b)
        one=self.get(w,'one'); need(one[2]==opened(J),'manifest coalition tag')
        allp=self.get(one[3],'all'); leaves=self.seq(allp[2],'slot')
        need([val(self.get(p,'apby')[2]) for _,p in leaves]==a,'manifest actual tuple binding')
        return h,b,M
    def child(self,r,expected):
        _,m,h,y,w=self.get(r,'child'); old,b,M=self.manifest(m,expected)
        B,C=self.graph(h);oldB,_=self.graph(old); yy=val(y)
        need(h!=old and self.get(h,'ctx')[3]>self.get(old,'ctx')[3],'new context stage')
        need(yy in B and b in B and B[b]==oldB[b] and set(B)==C[yy] and B[yy][1]>=M+3,'actual child closure and depth')
        self.co(w,h,B[yy][0],b)
        return True
def make_fixture():
    b=Builder(); bodies={}; auths={}
    for d in range(5):
        for p,a in enumerate('BCD'):
            if d==4 and p: continue
            n=10*d+p
            bodies[n],auths[n]=b.body(n,a,d,[] if not d else [10*(d-1)+i for i in range(3)])
    def context(ids,stage):
        return b.add('ctx',0,b.add('view',b.seq([bodies[x] for x in ids],'link'),b.seq([auths[x] for x in ids],'link')),stage)
    h=context([0,1,2,10,11,12],0)
    hc=context(list(bodies),1)
    hw=context([0,1,2,11,12],2)
    def ck():return Checker(b.doc())
    def cl(h,a):
        _,C=ck().graph(h);return b.add('cl',h,I(a),b.seq(sorted(C[a])))
    def path(h,a,z):
        B,C=ck().graph(h)
        def go(a):return [a] if a==z else [a]+go(next(p for p in B[a][2] if z in C[p]))
        return b.add('path',h,I(a),I(z),b.seq(go(a)))
    def absence(h,a,z):return b.add('abs',h,I(a),I(z),cl(h,a))
    def ap(h,a,z,positive):
        B,C=ck().graph(h)
        if not positive:
            if z not in C[a]:return b.add('apAbsent',h,I(a),I(z),absence(h,a,z))
            v=next(v for v in C[a] if B[v][0]==B[z][0] and z not in C[v] and v not in C[z])
            fk=b.add('fork',h,I(z),I(v),absence(h,z,v),absence(h,v,z))
            return b.add('apFork',h,I(a),I(z),cl(h,a),fk)
        cps=[]
        for v in sorted(C[a]):
            if B[v][0]!=B[z][0]:continue
            direction='cmpL' if v in C[z] else 'cmpR'
            cps.append(b.add(direction,h,I(z),I(v),path(h,*((z,v) if direction=='cmpL' else (v,z)))))
        return b.add('ap',h,I(a),I(z),cl(h,a),path(h,a,z),b.seq(cps,'link'))
    def goal(g):
        h,p,o,s,k,f=g;return b.add('goal',h,(p,),(o,),(s,),(k,),f)
    def build(g,chosen=None):
        checker=ck(); h,p,o,s,k,f=g; gr=goal(g); rule,qs=checker.premises(g); form=checker.get(f)
        if rule=='constant':return b.add('unit',gr)
        if rule=='atom':return b.add('row',gr,form[1])
        if rule=='apAtom':
            B,C=checker.graph(h);z=val(form[1]);candidates=sorted(a for a in B if B[a][0]==p)
            if s=='pos':
                a=chosen[p] if chosen else next(a for a in candidates if checker.ap_truth(h,a,z))
                return b.add('apby',gr,I(a),ap(h,a,z,True))
            return b.add('apbyn',gr,b.seq([ap(h,a,z,False) for a in candidates],'link'))
        if rule=='wrap':return b.add('wrap',gr,build(qs[0][1],chosen))
        if rule=='all':return b.add('all',gr,b.seq([(j,build(q,chosen)) for j,q in qs],'slot'))
        if chosen and tag(form)=='exF' and s=='pos' and set(chosen)==set('BCD'): j,q=qs[0]
        else:j,q=next((j,q) for j,q in qs if checker.sat(checker.evaluate(q),q[3],q[4]))
        return b.add('one',gr,j,build(q,chosen))
    atom=b.add('apAtom',I(0)); co=b.add('exF',b.add('boxF',atom))
    g=(h,'B','ABCD','pos','t',co); w=build(g,dict(zip('BCD',[10,11,12])))
    ars=b.seq([10,11,12]); m=b.add('manifest',h,0,('BCD',),I(0),ars,w,1)
    wc=build((hc,'B','ABCD','pos','t',co)) # search, may use reflexive root
    ch=b.add('child',m,hc,I(40),wc)
    ww=build((hw,'B','ABCD','pos','t',co),dict(zip('BCD',[0,11,12])))
    mw=b.add('manifest',hw,0,('BCD',),I(0),b.seq([0,11,12]),ww,1)
    # All signed forms at every threshold. Complete registered synthetic table, independent fixture rows.
    row=b.add('atom',7)
    for p in AUTH:b.ext['rows'][f'{val(h)}:{p}:7']=('f','b','t')[AUTH.index(p)%3]
    const=[b.add('constant',(v,)) for v in VS]
    fs=[*const,row,atom,b.add('notF',row),b.add('andF',row,atom),b.add('orF',row,atom),
        *[b.add(n,row) for n in ('boxF','diaF','allF','exF')]]
    # Frozen finite test family: all p/O/sign/k for 12 formula instances.
    cases=[]
    for f,p,o,k in itertools.product(fs,AUTH,OPENS,('b','t')):
        if (p,o) not in [('A','ABC'),('B','BCD'),('C','ABCD'),('D','ACD')]:continue
        g0=(h,p,o,'pos',k,f);cx=ck();v=cx.evaluate(g0);s='pos' if cx.sat(v,'pos',k) else 'neg'
        g1=(h,p,o,s,k,f); cases.append([build(g1),g1])
    # Negative Co on synthetic f atom, explicitly exercises five-factor product.
    nc=b.add('exF',b.add('boxF',const[0])); nw=build((h,'B','ABCD','neg','b',nc))
    weak=b.add('weak',goal((h,'B','ABCD','pos','b',co)),w)
    # Independent fork control: two valid A roots, honest continuations merge.
    for n,a,d,parents in [(100,'A',0,[]),(101,'A',0,[]),(110,'B',1,[100,0,1]),(111,'C',1,[101,0,1]),(112,'D',1,[0,1,2]),(120,'B',2,[110,111,112])]:
        bodies[n],auths[n]=b.body(n,a,d,parents)
    hf=context([0,1,2,100,101,110,111,112,120],3)
    forkneg=ap(hf,120,100,False)
    absentneg=ap(hf,111,100,False)
    # Exact negative candidate product at C, whose C0 and C1 both lack anchor A0.
    fa=b.add('apAtom',I(100)); np=build((hf,'C','ABCD','neg','b',fa))
    # False constant goal as an explicit malformed proposed derivation.
    fg=goal((h,'B','ABCD','pos','t',const[0]))
    return b.doc(),{'m':m,'w':w,'child':ch,'childW':wc,'weakStrict':mw,'weakW':ww,'negativeCo':nw,'weak':weak,'cases':cases,'h':h,'hc':hc,'hw':hw,'ars':ars,'hf':hf,'forkNeg':forkneg,'absentNeg':absentneg,'negativeProduct':np,'falseGoal':fg}
def replace(doc,r,*x):
    d=copy.deepcopy(doc);d['records'][str(val(r))]=enc(x);return d
def run():
    write_ddl();doc,ids=make_fixture();c=Checker(doc)
    (FIXTURES/'fixture.json').write_text(json.dumps(doc,indent=2)+'\n')
    (FIXTURES/'fixture-index.json').write_text(json.dumps(ids,indent=2)+'\n')
    positives=[]; negatives=[]
    def ok(name,f):
        f();positives.append(name)
    def bad(name,d,f,msg):
        try:f(Checker(d))
        except Reject as e:
            need(msg in str(e),name+': unexpected rejection '+str(e));negatives.append((name,str(e)));return
        raise AssertionError(name+' accepted')
    m,w,h,hc=map(ids.get,['m','w','h','hc'])
    expected=(h,0,'BCD',0); weakExpected=(ids['hw'],0,'BCD',0)
    ok('BCD strict manifest',lambda:c.manifest(m,expected));ok('new M+3 child witness',lambda:c.child(ids['child'],expected))
    ok('reflexive object proof',lambda:c.proof(ids['weakW']))
    ok('signed weakening',lambda:c.proof(ids['weak']))
    ok('negative Co all five',lambda:c.proof(ids['negativeCo']))
    ok('actual fork AP negative',lambda:c.ap_check(ids['forkNeg'],ids['hf'],120,100,False))
    ok('closed absence AP negative',lambda:c.ap_check(ids['absentNeg'],ids['hf'],111,100,False))
    ok('full negative candidate product',lambda:c.proof(ids['negativeProduct']))
    for j,(rp,g) in enumerate(ids['cases']):ok(f'K truth/derivation {j}',lambda:c.proof(rp,g))
    _,_,_,_,_,ars,_,_=c.get(m); _,wg,t,aw=c.get(w)
    _,ag,factors=c.get(aw); slots=c.seq(factors,'slot')
    leaf=slots[0][1];_,lg,aid,ap=c.get(leaf); _,ah,aa,ab,cl,pa,cp=c.get(ap)
    _,_,_,ls=c.get(cl); _,v,tail=c.get(ls)
    bad('missing author factor',replace(doc,aw,'all',ag,c.get(factors)[-1]),lambda x:x.manifest(m,expected),'exact ordered factors')
    bad('duplicate author factor',replace(doc,factors,'slot',member('C'),leaf,c.get(factors)[-1]),lambda x:x.manifest(m,expected),'exact ordered factors')
    bad('wrong coalition tag',replace(doc,w,'one',wg,opened('ACD'),aw),lambda x:x.manifest(m,expected),'proof judgment index')
    bad('wrong context',replace(doc,lg,'goal',hc,('B',),('BCD',),('pos',),('t',),c.g(lg)[5]),lambda x:x.manifest(m,expected),'proof judgment index')
    bad('opposite sign',replace(doc,lg,'goal',h,('B',),('BCD',),('neg',),('t',),c.g(lg)[5]),lambda x:x.manifest(m,expected),'proof judgment index')
    bad('incomplete closure',replace(doc,cl,'cl',ah,aa,tail),lambda x:x.manifest(m,expected),'exact closure')
    bad('reflexive not strict',doc,lambda x:x.manifest(ids['weakStrict'],weakExpected),'strict later')
    nw=ids['negativeCo'];_,ng,nf=c.get(nw)
    bad('negative Co omitted open',replace(doc,nw,'all',ng,c.get(nf)[-1]),lambda x:x.proof(nw),'exact ordered factors')
    bad('cyclic record',replace(doc,factors,'slot',member('B'),leaf,factors),lambda x:x.manifest(m,expected),'reference cycle')
    d=copy.deepcopy(doc);d['external_fixture']['auth'].pop('10')
    bad('missing authentication',d,lambda x:x.manifest(m,expected),'independent auth fixture')
    bad('old witness cast as child',replace(doc,ids['child'],'child',m,hc,I(40),w),lambda x:x.child(ids['child'],expected),'Co conclusion index')
    bad('wrong M',replace(doc,m,*c.get(m)[:-1],0),lambda x:x.manifest(m,expected),'computed M')
    # A syntactically well-formed false constant introduction cannot pass.
    bad('false positive constant',replace(doc,w,'unit',ids['falseGoal']),lambda x:x.proof(w),'constant threshold')
    np=ids['negativeProduct'];_,npg,nps=c.get(np)
    bad('negative AP missing candidate',replace(doc,np,'apbyn',npg,c.get(nps)[-1]),lambda x:x.proof(np),'exact negative AP candidate product')
    fn=ids['forkNeg'];_,fh,fa,fb,fcl,fk=c.get(fn)
    bad('fork replaced by wrong absence',replace(doc,fn,'apAbsent',fh,fa,fb,c.get(fk)[-1]),lambda x:x.ap_check(fn,fh,120,100,False),'absence index')
    bad('missing dependency not negative',replace(doc,cl,'cl',ah,aa,R(999999)),lambda x:x.manifest(m,expected),'dangling ref')
    bad('independent wrong expected claim',doc,lambda x:x.manifest(m,(h,1,'BCD',0)),'independent expected manifest binding')
    d=copy.deepcopy(doc); d['external_fixture']['rows'][f'{val(h)}:B:BCD:7']='t'
    bad('open-dependent row',d,lambda x:x.manifest(m,expected),'COM-02 row key')
    d=copy.deepcopy(doc);d['external_fixture']['rows'].pop(f'{val(h)}:A:7')
    bad('missing row',d,lambda x:x.manifest(m,expected),'incomplete pointwise family')
    d=copy.deepcopy(doc);d['external_fixture']['scope']['target']=False
    bad('bool target alias',d,lambda x:x.manifest(m,expected),'scope')
    d=copy.deepcopy(doc);d['external_fixture']['auth']['10']['depth']=True
    bad('bool depth alias',d,lambda x:x.manifest(m,expected),'independent auth fixture')
    print('Accepted',len(positives),'including',len(ids['cases']),'K judgment controls; rejected',len(negatives))
    for name,msg in negatives:print('REJECT',name,':',msg)
    print('records',len(doc['records']),'max term UTF-8 bytes',max(map(lambda x:len(x.encode()),doc['records'].values())))
    print('fixture SHA256',hashlib.sha256((FIXTURES/'fixture.json').read_bytes()).hexdigest())
    print('canonical table SHA256 (research identity)',c.digest)
    print('manifest, W, child, child W, reduced reflexive W IDs',*[val(ids[k]) for k in ('m','w','child','childW','weakW')])
if __name__=='__main__':run()
