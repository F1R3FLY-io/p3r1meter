"""Proposed AX-C01-R02 finite checker correction, symbolic Auth. No production admission claim.
Not a checker for the trace calculus, a rho VM, cryptography, or all COM-02 encodings.
"""
from dataclasses import dataclass, replace, field, astuple
from itertools import combinations,product
from types import MappingProxyType
import hashlib,json
I=tuple("ABCD"); Q=tuple(sorted(tuple(combinations(I,3))+(I,), key=lambda o:tuple(int(j in o) for j in I))); J3=tuple(o for o in Q if len(o)==3)
F,B,T=0,1,2
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":")).encode()).hexdigest()
@dataclass(frozen=True,slots=True)
class Body:
    author:str; parents:tuple; depth:int
def closure(D,x):
    return {x}|set().union(*(closure(D,p) for p in D[x].parents))
def valid(D):
    # Symbolic Auth only; actual authenticated evidence is outside this model.
    try:
        if type(D) not in (dict,MappingProxyType):return False
        for x,b in D.items():
            if type(x) is not str or not x or type(b) is not Body:return False
            if type(b.author) is not str or b.author not in I:return False
            if type(b.depth) is not int or b.depth<0 or type(b.parents) is not tuple:return False
            if any(type(p) is not str or not p for p in b.parents):return False
            if len(set(b.parents))!=len(b.parents):return False
        for x,b in D.items():
            if any(p not in D or D[p].depth>=b.depth for p in b.parents):return False
            if b.parents:
                if b.depth!=1+max(D[p].depth for p in b.parents):return False
                if len({D[p].author for p in b.parents if D[p].depth==b.depth-1})<3:return False
            elif b.depth!=0:return False
        for x,b in D.items():
            c=closure(D,x); own=[z for z in c if D[z].author==b.author]
            if any(u not in closure(D,v) and v not in closure(D,u) for u,v in combinations(own,2)):return False
        return True
    except (TypeError,ValueError,KeyError,RecursionError):return False
def path(D,x,z):
    if x==z:return (x,)
    for p in D[x].parents:
        if z in closure(D,p):return (x,)+path(D,p,z)
    raise ValueError("not in closure")
def checkpath(D,p,x,z):
    return type(p) is tuple and len(p)>0 and all(type(y) is str for y in p) and p[0]==x and p[-1]==z and all(y in D for y in p) and all(v in D[u].parents for u,v in zip(p,p[1:]))
def ap_truth(D,a,b):
    return b in closure(D,a) and all(z in closure(D,b) or b in closure(D,z) for z in closure(D,a) if D[z].author==D[b].author)
def make_ap(D,a,b,positive):
    ca=closure(D,a)
    if positive:
        if not ap_truth(D,a,b):raise ValueError("AP false")
        rows=[]
        for z in sorted(ca):
            if D[z].author==D[b].author:
                rows.append((z,0,path(D,b,z)) if z in closure(D,b) else (z,1,path(D,z,b)))
        return ("ap+",a,b,path(D,a,b),tuple(rows))
    if b not in ca:return ("absent",a,b)
    for z in sorted(ca):
        if D[z].author==D[b].author and z not in closure(D,b) and b not in closure(D,z):
            return ("fork",a,b,z)
    raise ValueError("AP true")
def check_ap(D,w,a,b,positive):
    try:
        if type(a) is not str or type(b) is not str or type(positive) is not bool:return False
        if not valid(D) or a not in D or b not in D or type(w) is not tuple or len(w)<3 or not typed_same(w[1:3],(a,b)):return False
        ca=closure(D,a)
        if positive:
            if len(w)!=5 or type(w[0]) is not str or w[0]!="ap+" or not checkpath(D,w[3],a,b):return False
            keys=tuple(z for z in sorted(ca) if D[z].author==D[b].author)
            if type(w[4]) is not tuple or any(type(r) is not tuple or len(r)!=3 or type(r[1]) is not int for r in w[4]):return False
            if not typed_same(tuple(r[0] for r in w[4]),keys):return False
            return all((direction==0 and checkpath(D,p,b,z)) or (direction==1 and checkpath(D,p,z,b)) for z,direction,p in w[4])
        if type(w[0]) is not str:return False
        if w[0]=="absent":return len(w)==3 and b not in ca
        if w[0]=="fork" and len(w)==4 and type(w[3]) is str:
            z=w[3]
            return z in ca and D[z].author==D[b].author and z not in closure(D,b) and b not in closure(D,z)
        return False
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,RecursionError):return False

def typed_same(a,b):
    # No Python bool/int/float or subclass equality coercions.
    if type(a) is not type(b):return False
    if type(a) is tuple:return len(a)==len(b) and all(typed_same(x,y) for x,y in zip(a,b))
    return type(a) in (str,int) and a==b

@dataclass(frozen=True,slots=True)
class Scope:
    profile:str;domain:str;run:str;stage:str;target:int;prior:str;generation:int;invocation:str
def scope_ok(s):
    return (type(s) is Scope and all(type(v) is str and v for v in (s.profile,s.domain,s.run,s.stage,s.prior,s.invocation))
            and type(s.target) is int and s.target>=0 and type(s.generation) is int and s.generation>=0)
def eqscope(a,b):return scope_ok(a) and scope_ok(b) and typed_same(astuple(a),astuple(b))

@dataclass(frozen=True,slots=True)
class Context:
    scope:Scope; D:dict; rows:dict
    id:str=field(init=False)
    def __post_init__(self):
        if not scope_ok(self.scope) or type(self.D) is not dict or type(self.rows) is not dict:raise ValueError("invalid context input shape")
        # Reject mutable/noncanonical nested bodies; copy and reconstruct all admitted records.
        ds=dict(self.D); rows=dict(self.rows)
        if not valid(ds):raise ValueError("invalid graph")
        names=set()
        for k,v in rows.items():
            if (type(k) is not tuple or len(k)!=3 or type(k[0]) is not str or k[0] not in I
                or not any(typed_same(k[1],o) for o in Q) or type(k[2]) is not str or not k[2]
                or type(v) is not int or v not in (F,B,T)):raise ValueError("invalid atomic row")
            names.add(k[2])
        if set(rows)!={(p,o,n) for p in I for o in Q for n in names}:raise ValueError("incomplete atomic rows")
        if any(rows[p,o,n]!=rows[p,I,n] for p in I for o in Q for n in names):raise ValueError("COM-02 open-dependent row")
        ds={x:Body(b.author,tuple(b.parents),b.depth) for x,b in ds.items()}
        ss=Scope(*astuple(self.scope))
        object.__setattr__(self,"scope",ss)
        object.__setattr__(self,"D",MappingProxyType(ds));object.__setattr__(self,"rows",MappingProxyType(rows))
        # Ordered canonical semantic rows; only one independent row per member/atom.
        object.__setattr__(self,"id",digest(["AX-C01-R02",astuple(ss),[(x,b.author,b.parents,b.depth) for x,b in sorted(ds.items())],
                                              [(p,n,rows[p,I,n]) for p in I for n in sorted(names)]]))
def val(h,p,o,a):
    op,*xs=a
    if op=="const":return xs[0]
    if op=="atom":return h.rows[p,o,xs[0]]
    if op=="apby":
        b=xs[0]
        if b not in h.D:raise ValueError("unknown anchor")
        return T if any(h.D[x].author==p and ap_truth(h.D,x,b) for x in h.D) else F
    if op=="neg":return 2-val(h,p,o,xs[0])
    if op in ("and","or"):return (min if op=="and" else max)(val(h,p,o,x) for x in xs)
    if op in ("box","diamond"):return (min if op=="box" else max)(val(h,j,o,xs[0]) for j in o)
    if op in ("allopen","existsopen"):return (min if op=="allopen" else max)(val(h,p,j,xs[0]) for j in Q)
    raise ValueError(op)
@dataclass(frozen=True,slots=True)
class Goal:
    h:str;p:str;o:tuple;s:str;k:int;a:tuple
@dataclass(frozen=True,slots=True)
class Proof:
    goal:Goal;rule:str;payload:object
def wf_formula(a,h):
    if type(a) is not tuple or not a or type(a[0]) is not str:return False
    op,*xs=a
    if op=="const":return len(xs)==1 and type(xs[0]) is int and xs[0] in (F,B,T)
    if op=="atom":return len(xs)==1 and type(xs[0]) is str and all((p,o,xs[0]) in h.rows for p in I for o in Q)
    if op=="apby":return len(xs)==1 and type(xs[0]) is str and xs[0] in h.D
    if op in ("neg","box","diamond","allopen","existsopen"):return len(xs)==1 and wf_formula(xs[0],h)
    if op in ("and","or"):return len(xs)==2 and all(wf_formula(x,h) for x in xs)
    return False
def wf(g,h):
    return (type(h) is Context and type(g) is Goal and type(g.h) is str and g.h==h.id and type(g.p) is str and g.p in I
            and any(typed_same(g.o,o) for o in Q) and type(g.s) is str and g.s in ("+","-")
            and type(g.k) is int and g.k in (B,T) and wf_formula(g.a,h))
def goal_same(a,b,h):
    return wf(a,h) and wf(b,h) and typed_same((a.h,a.p,a.o,a.s,a.k,a.a),(b.h,b.p,b.o,b.s,b.k,b.a))
def goal(h,p,o,s,k,a):return Goal(h.id,p,o,s,k,a)
def yes(v,s,k):return v>=k if s=="+" else v<k
# Pure syntax-directed premise schema; no semantic evaluation for composite checks.
def shape(g):
    op,*xs=g.a
    if op in ("const","atom","apby"):return op,()
    if op=="neg":return "wrap",((0,replace(g,s="-" if g.s=="+" else "+",k=3-g.k,a=xs[0])),)
    if op in ("and","or"):items=tuple((j,replace(g,a=a)) for j,a in enumerate(xs,1))
    elif op in ("box","diamond"):items=tuple((p,replace(g,p=p,a=xs[0])) for p in g.o)
    elif op in ("allopen","existsopen"):items=tuple((o,replace(g,o=o,a=xs[0])) for o in Q)
    else:raise ValueError(op)
    ismin=op in ("and","box","allopen")
    return ("all" if ismin==(g.s=="+") else "one"),items
def make_leaf(h,g):
    op,*xs=g.a
    if op=="atom":return ("row",xs[0],h.rows[g.p,g.o,xs[0]])
    if op=="apby":
        b=xs[0];D=h.D; author_bodies=sorted(x for x in D if D[x].author==g.p)
        if g.s=="+":
            a=next(x for x in author_bodies if ap_truth(D,x,b))
            return ("some",a,make_ap(D,a,b,True))
        return ("none",tuple((a,make_ap(D,a,b,False)) for a in author_bodies))
    if op=="const":return ()
    raise ValueError(op)
def check_leaf(h,g,d):
    op,*xs=g.a
    if type(d) is not tuple:return False
    if op=="const":return len(d)==0 and yes(xs[0],g.s,g.k)
    if op=="atom":return len(d)==3 and typed_same(d,("row",xs[0],h.rows[g.p,g.o,xs[0]])) and yes(d[2],g.s,g.k)
    if op=="apby":
        b=xs[0];D=h.D
        if b not in D:return False
        if g.s=="+":
            return len(d)==3 and typed_same(d[0],"some") and type(d[1]) is str and d[1] in D and D[d[1]].author==g.p and check_ap(D,d[2],d[1],b,True)
        if len(d)!=2 or not typed_same(d[0],"none") or type(d[1]) is not tuple:return False
        if any(type(r) is not tuple or len(r)!=2 for r in d[1]):return False
        expected=tuple(sorted(x for x in D if D[x].author==g.p))
        return typed_same(tuple(a for a,w in d[1]),expected) and all(check_ap(D,w,a,b,False) for a,w in d[1])
    return False
def build(h,g):
    if not wf(g,h) or not yes(val(h,g.p,g.o,g.a),g.s,g.k):raise ValueError("uninhabited")
    r,items=shape(g)
    if not items:return Proof(g,r,make_leaf(h,g))
    if r=="wrap":return Proof(g,r,build(h,items[0][1]))
    if r=="all":return Proof(g,r,tuple((j,build(h,c)) for j,c in items))
    j,c=next((j,c) for j,c in items if yes(val(h,c.p,c.o,c.a),c.s,c.k))
    return Proof(g,r,(j,build(h,c)))
def check(h,g,p):
    try:
        if type(p) is not Proof or not goal_same(p.goal,g,h):return False
        r,items=shape(g)
        if not typed_same(p.rule,r):return False
        if not items:return check_leaf(h,g,p.payload)
        if r=="wrap":return check(h,items[0][1],p.payload)
        if type(p.payload) is not tuple:return False
        if r=="all":
            if any(type(v) is not tuple or len(v)!=2 for v in p.payload):return False
            return typed_same(tuple(j for j,_ in p.payload),tuple(j for j,_ in items)) and all(check(h,c,w) for (_,c),(_,w) in zip(items,p.payload))
        if len(p.payload)!=2:return False
        j,w=p.payload
        return any(typed_same(j,jj) and check(h,c,w) for jj,c in items)
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,RecursionError):
        return False

@dataclass(frozen=True,slots=True)
class Manifest:
    scope:Scope; context_id:str; J:tuple; approvers:tuple; anchor:str; target:int; proof:Proof
def manifest_build(h,g,J,A,b):
    j,gbox=next((j,c) for j,c in shape(g)[1] if typed_same(j,J))
    ds=[]
    for (p,c),a in zip(shape(gbox)[1],A):
        ds.append((p,Proof(c,"apby",("some",a,make_ap(h.D,a,b,True)))))
    return Proof(g,"one",(J,Proof(gbox,"all",tuple(ds))))

def manifest_check(h,g,J,A,b,r,w,expected_scope):
    try:
        if type(h) is not Context or not eqscope(expected_scope,h.scope) or h.scope.profile!="C" or h.scope.target!=r:return False
        if type(r) is not int or r<0 or not any(typed_same(J,j) for j in J3):return False
        if type(A) is not tuple or len(A)!=3 or any(type(a) is not str for a in A):return False
        if type(b) is not str or b not in h.D or h.D[b].author!=min(J) or h.D[b].depth!=r:return False
        if any(a not in h.D or h.D[a].author!=j or h.D[a].depth<=r for j,a in zip(J,A)):return False
        if set(h.D)!=set().union(*(closure(h.D,a) for a in A)):return False
        exact=goal(h,min(J),I,"+",T,("existsopen",("box",("apby",b))))
        if not goal_same(g,exact,h) or not check(h,exact,w) or not typed_same(w.payload[0],J):return False
        return typed_same(tuple(v.payload[1] for _,v in w.payload[1].payload),A)
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,RecursionError):return False

def check_manifest(h,m,expected_scope,expected_claim):
    """Expected scope and expected (J,A,b,r) come from the independently checked caller.
    This is symbolic data validation, not authentication or a host authority."""
    try:
        if type(m) is not Manifest or not eqscope(m.scope,expected_scope) or not typed_same(m.context_id,h.id):return False
        if not typed_same((m.J,m.approvers,m.anchor,m.target),expected_claim):return False
        return manifest_check(h,m.proof.goal,m.J,m.approvers,m.anchor,m.target,m.proof,expected_scope)
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,RecursionError):return False
