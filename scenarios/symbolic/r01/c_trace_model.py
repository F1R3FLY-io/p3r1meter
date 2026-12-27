#!/usr/bin/env python3
"""Private deterministic AX-C01/W02 finite macro fixture, Python 3 stdlib only.
Symbolic actual authorization ledger; not crypto, network, native CFL/DDL or all traces.
Graph/selection stores separate. No H classification in any actor or proof checker.
"""
from dataclasses import dataclass, asdict
from itertools import combinations, product
from types import MappingProxyType
import hashlib, json, sys
I=tuple("ABCD"); TRIPLES=tuple(combinations(I,3)); Q=TRIPLES+(I,)
DOMAIN="C-DDL-R01:fixture:epoch0"
GENESIS="genesis"
def enc(x): return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()
def digest(x): return hashlib.sha256(enc(x)).hexdigest()
def need(b,why):
    if not b: raise ValueError(why)
class Run:
    def __init__(self,name):
        self.name=name; self.events=[]; self.signed={}; self.names={}; self.checks=[]
    def event(self,label,actor,**kw):
        e={"event":len(self.events),"kind":label,"actor":actor,**kw}; self.events.append(e);return e["event"]
    def sign(self,p,role,data):
        # External fixture authorization service. Protocol callers require own token;
        # fault driver can sign only as its configured adversarial identity.
        n=self.event("SIGN",p,role=role,data=data)
        token=digest([self.name,n,p,role,data])
        self.signed[token]=(p,role,enc(data),n)
        return token
    def verify(self,p,role,data,token):
        rec=self.signed.get(token); return rec is not None and rec[:3]==(p,role,enc(data))
    def ck(self,label,ok):
        assert ok,label
        self.checks.append(label)
    def body(self,p,name,parents):
        ps=tuple(sorted(parents))
        d=0 if not ps else 1+max(parents[x].d for x in ps)
        obj=(DOMAIN,p,name,ps,d)
        token=self.sign(p,"Body",obj); x=digest(obj)
        need(x not in self.names or self.names[x]==name,"collision")
        self.names[x]=name
        return Body(x,p,name,ps,d,token)
    def finish(self):
        return {"run":self.name,"events":self.events,"labels":self.names,"checks":self.checks}
@dataclass(frozen=True)
class Body:
    id:str; p:str; payload:str; parents:tuple; d:int; auth:str
    def unsigned(self): return (DOMAIN,self.p,self.payload,self.parents,self.d)
def cl(D,x):
    need(x in D,"missing-body")
    b=D[x]
    for p in b.parents: need(p in D and D[p].d<b.d,"missing-parent-or-depth")
    return {x}.union(*(cl(D,p) for p in b.parents))
def sub(D,ids): return {x:D[x] for x in ids}
def view(D): return digest([DOMAIN,[(x, D[x].unsigned()) for x in sorted(D)]])
def path(D,a,b):
    if a==b: return (a,)
    for x in D[a].parents:
        if b in cl(D,x): return (a,)+path(D,x,b)
    raise ValueError("no-path")
def pathok(D,pi,a,b):
    return len(pi)>0 and pi[0]==a and pi[-1]==b and all(x in D for x in pi) and all(y in D[x].parents for x,y in zip(pi,pi[1:]))
def valid(run,D):
    try:
        for x,b in D.items():
            need(x==b.id==digest(b.unsigned()) and b.p in I and run.verify(b.p,"Body",b.unsigned(),b.auth),"identity/auth")
            need(b.d>=0 and tuple(sorted(set(b.parents)))==b.parents,"shape")
            c=cl(D,x)
            if not b.parents: need(b.d==0,"root-depth")
            else:
                need(b.d==1+max(D[z].d for z in b.parents),"depth")
                need(len({D[z].p for z in b.parents if D[z].d==b.d-1})>=3,"Prev")
            own=[z for z in c if D[z].p==b.p]
            need(all(u in cl(D,v) or v in cl(D,u) for u,v in combinations(own,2)),"own-fork")
        return True
    except (ValueError,KeyError): return False
def ap(D,a,b):
    try:
        c=cl(D,a); rows=[]
        for z in sorted(c):
            if D[z].p!=D[b].p: continue
            rows.append((z,0,path(D,b,z)) if z in cl(D,b) else (z,1,path(D,z,b)))
        return (a,b,tuple(sorted(c)),path(D,a,b),tuple(rows))
    except (KeyError,ValueError): return None
def check_ap(D,w,a,b):
    try:
        aa,bb,C,pi,rows=w
        c=cl(D,a); expected=tuple(z for z in sorted(c) if D[z].p==D[b].p)
        return (aa,bb)==(a,b) and C==tuple(sorted(c)) and pathok(D,pi,a,b) and tuple(z for z,_,_ in rows)==expected and all((k==0 and pathok(D,p,b,z)) or (k==1 and pathok(D,p,z,b)) for z,k,p in rows)
    except (ValueError,KeyError,TypeError): return False
def hctx(D,kind,subject,b): return digest([DOMAIN,kind,subject,b,view(D),"ApprBy-v1"])
def W(D,kind,subject,b,p,J,aa):
    h=hctx(D,kind,subject,b); leaves=[]
    for j,a in zip(J,aa):
        w=ap(D,a,b);need(w is not None,"AP absent")
        leaves.append(("Leaf",(h,j,J,"+","t",("ApprBy",b)),a,w))
    return ("One",(h,p,I,"+","t",("Co",("ApprBy",b))),J,("All",(h,p,J,"+","t",("BoxM",("ApprBy",b))),tuple(leaves)))
def checkW(D,kind,subject,b,p,w):
    try:
        one,idx,J,allw=w; h=hctx(D,kind,subject,b)
        need(one=="One" and idx==(h,p,I,"+","t",("Co",("ApprBy",b))) and J in Q,"One/index")
        tag,ix,leaves=allw
        need(tag=="All" and ix==(h,p,J,"+","t",("BoxM",("ApprBy",b))) and len(leaves)==len(J),"All/index")
        for j,(kind2,ix2,a,d) in zip(J,leaves):
            need(kind2=="Leaf" and ix2==(h,j,J,"+","t",("ApprBy",b)) and D[a].p==j and check_ap(D,d,a,b),"leaf")
        return True
    except (ValueError,TypeError,KeyError): return False
@dataclass(frozen=True)
class Manifest:
    r:int; J:tuple; b:str; aa:tuple; E:tuple; w:tuple
    def data(self): return {x.id:x for x in self.E}
    def identity(self):
        return digest([DOMAIN,"C",self.r,self.J,self.b,self.aa,[(x.id,x.unsigned()) for x in self.E]])
    def size(self):
        # Declared usable budget for this encoding (proof plus auth envelopes), not a native size.
        return len(enc([self.r,self.J,self.b,self.aa,[asdict(x) for x in self.E],self.w]))
def checkM(run,m):
    try:
        D=m.data()
        need(len(D)==len(m.E) and tuple(sorted(D))==tuple(x.id for x in m.E) and valid(run,D),"E")
        need(m.J in TRIPLES and len(m.aa)==3 and D[m.b].p==min(m.J) and D[m.b].d==m.r,"target")
        need(all(D[a].p==j and D[a].d>m.r for j,a in zip(m.J,m.aa)),"strict")
        need(set(D)==set().union(*(cl(D,a) for a in m.aa)),"exact-E")
        need(checkW(D,"manifest",m.r,m.b,min(m.J),m.w) and m.w[2]==m.J and tuple(x[2] for x in m.w[3][2])==m.aa,"W")
        return True
    except (ValueError,KeyError,TypeError):return False
def mkM(run,D,r,J,b,aa):
    E=sub(D,set().union(*(cl(D,a) for a in aa)))
    w=W(E,"manifest",r,b,min(J),J,aa)
    return Manifest(r,J,b,aa,tuple(E[x] for x in sorted(E)),w)
def search(run,D,r):
    need(valid(run,D),"snapshot-invalid")
    examined=0
    for J in TRIPLES:
        for b in sorted(x for x in D if D[x].p==min(J) and D[x].d==r):
            lists=[sorted(x for x in D if D[x].p==j and D[x].d>r) for j in J]
            for aa in product(*lists):
                examined+=1
                try: m=mkM(run,D,r,J,b,aa)
                except ValueError: continue
                if checkM(run,m):return m,examined
    return None,examined
def child(run,m,D,y,minimum):
    need(checkM(run,m) and valid(run,D) and set(D)==cl(D,y),"child exact")
    M=max(m.data()[a].d for a in m.aa)
    need(D[y].d>=M+minimum and m.b in D,"bound/absence")
    for J in TRIPLES:
        for aa in product(*(sorted(x for x in D if D[x].p==j) for j in J)):
            if all(ap(D,a,m.b) is not None for a in aa):
                w=W(D,"child",y,m.b,D[y].p,J,aa)
                need(checkW(D,"child",y,m.b,D[y].p,w),"rebuilt")
                run.event("CHILD_CHECK",D[y].p,body=y,depth=D[y].d,M=M,closure=view(D),proof=w)
                return w
    return None
class Graph:
    def __init__(self,R,p):self.R=R;self.p=p;self.D={};self.head=None;self.jobs={}
    def create(self):
        R=self.R; d=-1 if self.head is None else self.D[self.head].d
        reps={}
        if d>=0:
            need(len({b.p for b in self.D.values() if b.d==d})>=3,"wake guard")
            for j in I:
                xs=sorted((x for x,b in self.D.items() if b.p==j and b.d<=d),key=lambda x:(-self.D[x].d,x))
                if xs:reps[j]=xs[0]
            need(reps[self.p]==self.head,"own head")
        b=R.body(self.p,self.p+str(d+1),sub(self.D,reps.values()))
        E={**self.D,b.id:b};need(valid(R,E),"invalid own")
        self.D=E;self.head=b.id
        package=sub(E,cl(E,b.id))
        R.event("G_CREATE_ACCEPT",self.p,body=b.id,depth=b.d,parents=b.parents,closure=view(package),prehead=d)
        for j in I:
            if j!=self.p:self.jobs[(b.id,j)]=package
        return b.id
    def send(self,x,j):
        E=self.jobs.pop((x,j)); n=self.R.event("G_SEND",self.p,dest=j,body=x,closure=view(E))
        return (n,self.p,j,x,dict(E))
    def recv(self,msg):
        n,origin,j,x,E=msg;need(j==self.p,"dest")
        self.R.event("G_ARRIVE",self.p,send=n,origin=origin,body=x,closure=view(E))
        try: ok=valid(self.R,E) and set(E)==cl(E,x)
        except ValueError: ok=False
        if not ok:
            self.R.event("G_REJECT",self.p,body=x);return False
        self.D.update(E)
        self.R.event("G_ACCEPT",self.p,body=x,closure=view(E),view=view(self.D));return True
    def snapshot(self,scope):
        D=MappingProxyType(dict(self.D));self.R.event("SNAPSHOT",self.p,scope=scope,view=view(D),ids=sorted(D));return D
def fanout(gs,created,exclude=()):
    for p,x in created:
        for j in gs:
            if j!=p and (p,j) not in exclude:need(gs[j].recv(gs[p].send(x,j)),"accept")
def layer(gs):
    made=[(p,g.create()) for p,g in gs.items()];fanout(gs,made);return dict(made)
class PinStore:
    def __init__(self,R,p):self.R=R;self.p=p;self.M={};self.holds={};self.desc={}
    def put(self,key,m):
        need(checkM(self.R,m) and key[-2:]==(m.identity(),m.size()),"pin checks")
        self.M[key]=m;self.desc[key]=(m.identity(),m.size());self.holds[key]={"scanner"};self.R.event("PERSIST_PIN",self.p,key=key,size=m.size(),manifest=m.identity(),hold="scanner")
    def hold(self,key,who):
        need(key in self.M,"missing pin");self.holds[key].add(who);self.R.event("LEASE",self.p,key=key,hold=who)
    def release(self,key,who):
        need(who in self.holds[key],"unowned lease");self.holds[key].remove(who);self.R.event("RELEASE",self.p,key=key,hold=who)
        if not self.holds[key]:
            del self.M[key];del self.desc[key];del self.holds[key];self.R.event("RECLAIM",self.p,key=key)
class Acquire:
    def __init__(self,R,p,graph,store):
        self.R=R;self.p=p;self.graph=graph;self.store=store
        self.g=0;self.r=0;self.a=GENESIS;self.mode="Idle";self.inv=0;self.key=None
    def scan(self):
        need(self.mode=="Idle","mode");self.inv+=1;req=(self.p,"C",self.r,self.a,self.g,self.inv)
        self.mode="Waiting";self.R.event("REQUEST",self.p,scope=req)
        D=self.graph.snapshot(req);self.mode="Scanning";self.R.event("SNAPSHOT_READY",self.p,scope=req,view=view(D))
        m,n=search(self.R,D,self.r);self.R.event("SCAN_RESULT",self.p,scope=req,examined=n,found=None if m is None else m.identity())
        if m is None:self.mode="Idle";return None
        self.inv+=1;k=(self.p,"C",self.r,self.a,self.g,self.inv)
        self.mode="Checking";self.R.event("CHECKING",self.p,scope=k,proof=m.w)
        # Actual preallocated slots and conditional consumption, before packaging.
        D=m.data()
        reg=Registry(self.R,self.p,self.g,k,tuple(m.J)+("All","One"))
        for j,leaf in zip(m.J,m.w[3][2]):
            need(reg.ok(j,k,leaf,lambda v,j=j: v[1][1]==j and check_ap(D,v[3],v[2],m.b)),"leaf")
        self.R.ck("duplicate factor refused "+self.p+str(self.r),not reg.ok(m.J[0],k,m.w[3][2][0],lambda _:True))
        leaves=tuple(reg.consume(j)[1] for j in m.J)
        need(reg.dispatch("All"),"all admission")
        need(reg.ok("All",k,("All",m.w[3][1],leaves),lambda v:v==m.w[3]),"All")
        av=reg.consume("All")[1]
        need(reg.dispatch("One"),"One admission")
        need(reg.ok("One",k,("One",m.w[1],m.J,av),lambda v:checkW(D,"manifest",m.r,m.b,min(m.J),v)),"One")
        result=reg.consume("One")[1]
        self.R.ck("actual scoped joined result before packaging "+self.p+str(self.r),result==m.w and checkM(self.R,m))
        self.R.event("PROOF_OK",self.p,scope=k,context=m.w[1][0])
        self.inv+=1;pack=(self.p,"C",self.r,self.a,self.g,self.inv)
        self.mode="Packaging";self.R.event("PACKAGING",self.p,scope=pack,manifest=m.identity())
        self.key=pack+(m.identity(),m.size());self.store.put(self.key,m);self.mode="PinPending"
        self.R.event("PACKAGE_READY",self.p,scope=pack,key=self.key);return self.key
    def ack(self,key):
        if self.mode!="PinPending" or self.key!=key or "selector" not in self.store.holds.get(key,set()):
            self.R.event("ACK_IGNORED",self.p,key=key,mode=self.mode);return False
        self.mode="Pinned";self.store.release(key,"scanner");self.R.event("ACCEPTED_PIN",self.p,key=key);return True
    def advance(self,r,a):
        need(r>self.r,"old target");old=self.g;self.r=r;self.a=a;self.g+=1;self.mode="Idle"
        self.R.event("OWNER_ADVANCE",self.p,oldgen=old,newgen=self.g,target=r,prior=a)
@dataclass(frozen=True)
class Msg:
    phase:int; scope:tuple; signer:str; data:tuple; auth:str
def msig(R,p,phase,scope,data):
    return Msg(phase,scope,p,data,R.sign(p,"S"+str(phase),(scope,data)))
def verifymsg(R,m):return R.verify(m.signer,"S"+str(m.phase),(m.scope,m.data),m.auth)
class Selector:
    def __init__(self,R,p,store,scan):
        self.R=R;self.p=p;self.store=store;self.scan=scan;self.scope=("C",0,0,GENESIS);self.phase=0
        self.pin=None;self.cap=0;self.first={};self.vals={};self.votes={};self.locks={};self.early={};self.journal={}
        self.completed=None;self.chosen=None;self.manifests={};self.frozen=None
    def latch(self,key):
        need(self.pin is None and key[:5]==(self.p,"C",self.scope[2],self.scope[3],self.scan.g),"pin scope")
        self.store.hold(key,"selector");self.pin=key;return self.scan.ack(key)
    def prospective(self):
        if self.completed=="WAIT":return ("C",self.scope[1]+1,self.scope[2],self.scope[3])
        if isinstance(self.completed,tuple):return ("C",self.scope[1]+1,self.scope[2]+1,self.completed[1])
        return None
    def drain(self):
        for msg,payload,send,lane in self.early.pop((self.scope,self.phase),[]): self.recv(msg,payload,send,lane,drain=True)
    def open1(self,cap):
        need(self.phase==0,"open1");self.cap=cap;self.phase=1
        self.R.event("OPEN1",self.p,scope=self.scope,cap=cap,pin=self.pin)
        offer=None
        if self.pin is not None:
            k=self.pin;self.frozen=k;self.store.hold(k,"poll"+str(self.scope[1]));mid,size=self.store.desc[k]
            if size<=cap:
                m=self.store.M[k];need(checkM(self.R,m) and (m.identity(),m.size())==(mid,size),"cap-admitted fetch");self.manifests[mid]=m
                offer=msig(self.R,self.p,1,self.scope,(mid,));self.first[self.p]=offer
                self.R.event("OFFER",self.p,scope=self.scope,manifest=mid,size=m.size(),auth=offer.auth)
            else:self.R.event("NONFIT",self.p,scope=self.scope,size=size,cap=cap)
        self.drain();return offer
    def next2(self):
        need(self.phase==1,"open2");self.phase=2
        self.vals={(p,m.data[0]):m for p,m in self.first.items()}
        batch=tuple(sorted((p,m.data[0],m.auth) for p,m in self.first.items() if p!=self.p))
        self.R.event("SEAL1_OPEN2",self.p,scope=self.scope,first=sorted(self.vals),bundle=batch)
        self.drain()
        return msig(self.R,self.p,2,self.scope,batch) if batch else None
    def next3(self):
        need(self.phase==2,"open3");self.phase=3
        self.R.event("SEAL2_OPEN3",self.p,scope=self.scope,values=sorted(self.vals))
        if not self.vals:
            self.completed="WAIT";self.R.event("WAIT",self.p,scope=self.scope);self.drain();return None
        mid=min(x[1] for x in self.vals);self.chosen=mid
        r=self.scope[2];need(r not in self.locks,"target locked")
        self.locks[r]=(self.scope,mid)
        self.R.event("LOCK",self.p,scope=self.scope,manifest=mid)
        v=msig(self.R,self.p,3,self.scope,(mid,))
        self.votes[self.p]=v;self.R.event("OWN_VOTE",self.p,scope=self.scope,auth=v.auth);self.guard()
        self.drain();return v
    def guard(self):
        if self.chosen is None or self.completed is not None or len(self.votes)<3:return
        mid=self.chosen;r=self.scope[2];m=self.manifests[mid]
        seq=tuple(self.votes[j] for j in sorted(self.votes)[:3])
        need(checkM(self.R,m) and all(verifymsg(self.R,v) and v.scope==self.scope and v.phase==3 and v.data==(mid,) for v in seq) and len({v.signer for v in seq})==3,"receiptGuard")
        need(r not in self.journal,"duplicate commit")
        prior=digest([DOMAIN,"C",r,self.scope[3],mid])
        self.journal[r]=(self.scope[3],prior,m,seq);self.completed=("COMMIT",prior)
        self.R.event("CHECKED_COMMIT",self.p,scope=self.scope,manifest=mid,prior=prior,receipts=[(v.signer,v.auth) for v in seq],anchor=m.b)
    def recv(self,msg,pack,send,lane,drain=False):
        R=self.R
        R.event("S_DRAIN" if drain else "S_ARRIVE",self.p,scope=msg.scope,phase=msg.phase,signer=msg.signer,lane=lane,auth=msg.auth,send=send)
        def ignore(why):R.event("S_INERT",self.p,reason=why,auth=msg.auth);return False
        if lane!=msg.signer or not verifymsg(R,msg):return ignore("auth/lane")
        if msg.scope!=self.scope:
            if msg.scope==self.prospective() and msg.phase==1 and not drain:
                # B4: stage bounded authenticated candidate, not checked positive record;
                # full manifest/usable cap checked against correct local poll on drain.
                k=(msg.scope,msg.phase);xs=self.early.setdefault(k,[])
                if any(z[0].signer==msg.signer for z in xs):return ignore("stage-lane-used")
                xs.append((msg,pack,send,lane));R.event("STAGE_NEXT",self.p,scope=msg.scope,auth=msg.auth);return True
            return ignore("scope")
        if msg.phase>self.phase:
            k=(msg.scope,msg.phase);xs=self.early.setdefault(k,[])
            if any(z[0].signer==msg.signer for z in xs):return ignore("stage-lane-used")
            xs.append((msg,pack,send,lane));R.event("STAGE_PHASE",self.p,scope=msg.scope,phase=msg.phase,auth=msg.auth);return True
        if msg.phase!=self.phase:return ignore("phase")
        def get(mid):
            m=pack.get(mid)
            if m is None or m.identity()!=mid or m.r!=self.scope[2] or m.size()>self.cap or not checkM(R,m):return None
            return m
        if msg.phase==1:
            if msg.signer in self.first:return ignore("duplicate origin")
            mid,=msg.data;m=get(mid)
            if m is None:return ignore("manifest/cap")
            self.manifests[mid]=m;self.first[msg.signer]=msg
            R.event("ORIGIN_ACCEPT",self.p,origin=msg.signer,scope=self.scope,manifest=mid)
        elif msg.phase==2:
            if len(msg.data)>3 or len({z[0] for z in msg.data})!=len(msg.data):return ignore("bundle lanes")
            for origin,mid,auth in msg.data:
                m=get(mid)
                if origin==msg.signer or m is None or not R.verify(origin,"S1",(self.scope,(mid,)),auth):return ignore("relay check")
            for origin,mid,auth in msg.data:
                self.manifests[mid]=get(mid);self.vals[(origin,mid)]=auth
            R.event("RELAY_ACCEPT",self.p,relay=msg.signer,scope=self.scope,values=sorted(self.vals))
        elif msg.phase==3:
            if self.chosen is None or msg.data!=(self.chosen,) or msg.signer in self.votes:return ignore("vote mismatch/dup")
            self.votes[msg.signer]=msg;R.event("VOTE_ACCEPT",self.p,scope=self.scope,signer=msg.signer,auth=msg.auth);self.guard()
        else:return ignore("phase")
        return True
    def next(self):
        s=self.prospective()
        if s is None:
            self.R.event("SERVICE_BREACH",self.p,scope=self.scope);return False
        if self.frozen is not None:self.store.release(self.frozen,"poll"+str(self.scope[1]));self.frozen=None
        if self.completed!="WAIT":
            k=self.pin
            if k is not None:self.store.release(k,"selector");self.pin=None
            self.scan.advance(s[2],s[3])
        self.R.event("NEXT_POLL",self.p,old=self.scope,new=s)
        self.scope=s;self.phase=0;self.first={};self.vals={};self.votes={};self.chosen=None;self.completed=None
        return True
def snd(R,ss,msg,pack,ds,transport=None):
    if msg is None:return
    for j in ds:
        lane=transport or msg.signer
        n=R.event("S_SEND",lane,dest=j,scope=msg.scope,phase=msg.phase,auth=msg.auth)
        ss[j].recv(msg,pack,n,lane)
class Issue:
    def __init__(self,R,p):self.R=R;self.p=p;self.r=0;self.prior=GENESIS;self.ids=set();self.out=[]
    def entry(self,entry):
        a,z,m,seq=entry;R=self.R
        need(a==self.prior and m.r==self.r and checkM(R,m) and len({v.signer for v in seq})==3 and len(seq)==3 and all(verifymsg(R,v) and v.phase==3 and v.scope==seq[0].scope and v.scope[2:]==(self.r,a) and v.data==(m.identity(),) for v in seq),"journal")
        need(z==digest([DOMAIN,"C",self.r,a,m.identity()]),"prior")
        D=m.data();E=cl(D,m.b);order=sorted(E-self.ids,key=lambda x:(D[x].d,x))
        R.event("ISSUE_ENTRY",self.p,target=self.r,prior=a,logical=z,anchor=m.b,diff=order)
        for x in order:
            need(cl(D,x)-{x}<=self.ids,"ancestor before")
            R.event("INDEXED_EMIT",self.p,target=self.r,index=len(self.out),body=x,depth=D[x].d,logical=z)
            self.ids.add(x);self.out.append(x)
        self.r+=1;self.prior=z
class Registry:
    def __init__(self,R,p,g,scope,slots):
        self.R=R;self.p=p;self.g=g;self.scope=scope;self.slots={x:None for x in slots};self.producers={x:(p,scope,x) for x in slots};self.marked=False;self.consumed=set()
        R.event("PREALLOC_SLOTS",p,scope=scope,slots=slots)
    def ok(self,x,scope,datum,verify,producer=None):
        producer=(self.p,scope,x) if producer is None else producer
        if self.marked or scope!=self.scope or x not in self.slots or producer!=self.producers[x] or self.slots[x] is not None or not verify(datum):
            self.R.event("SLOT_INERT",self.p,slot=x,scope=scope);return False
        self.slots[x]=("Ok",datum);self.R.event("SLOT_OK",self.p,slot=x,scope=scope,producer=producer,result=digest(datum));return True
    def consume(self,x):
        need(x in self.slots and self.slots[x] is not None and x not in self.consumed,"single consumer")
        self.consumed.add(x);self.R.event("SLOT_CONSUME",self.p,slot=x,scope=self.scope);return self.slots[x]
    def dispatch(self,x):
        ok=not self.marked and self.slots.get(x) is None and x in self.slots
        self.R.event("DEPENDENT_DISPATCH" if ok else "DEPENDENT_DENIED",self.p,slot=x,scope=self.scope);return ok
    def retire(self):
        if self.marked:return
        self.marked=True;self.R.event("REGISTRY_MARK",self.p,scope=self.scope)
        for x in self.slots:
            if self.slots[x] is None:self.slots[x]=("Retired",None);self.R.event("SLOT_RETIRED",self.p,slot=x,scope=self.scope)
def positive():
    R=Run("positive");gs={p:Graph(R,p) for p in "BCD"};roots=layer(gs)
    # Delay D1 publication to B until a failed finite scan, while actual graph jobs retained.
    made={p:g.create() for p,g in gs.items()}
    fanout(gs,list(made.items()),exclude=(("D","B"),))
    stores={p:PinStore(R,p) for p in gs}
    ac={p:Acquire(R,p,gs[p],stores[p]) for p in gs};ss={p:Selector(R,p,stores[p],ac[p]) for p in gs}
    R.ck("missing D1: finite search no strict pack, not false about global graph",ac["B"].scan() is None)
    gs["B"].recv(gs["D"].send(made["D"],"B"))
    key=ac["B"].scan();need(key is not None,"strict pack")
    m=stores["B"].M[key];R.ck("strict BCD actual tuple",m.aa==tuple(made[j] for j in "BCD") and m.b==roots["B"])
    D=m.data()
    R.ck("pin requires selector lease",not ac["B"].ack(key))
    R.ck("actual selector latch",ss["B"].latch(key))
    R.ck("duplicate ack inert",not ac["B"].ack(key))
    size=m.size();pack={m.identity():m}
    for p in gs:ss[p].open1(size-1)
    for p in gs:ss[p].next2()
    for p in gs:ss[p].next3()
    R.ck("under-cap WAIT all",all(s.completed=="WAIT" for s in ss.values()))
    R.ck("B lease across WAIT","selector" in stores["B"].holds[key])
    ss["B"].next()
    v=ss["B"].open1(size)
    # C,D have completed WAIT but not entered the next poll: genuine prospective staging.
    snd(R,ss,v,pack,("C","D"))
    R.ck("early next poll staged",all((ss[p].prospective(),1) in ss[p].early for p in "CD"))
    for p in "CD": ss[p].next();ss[p].open1(size)
    R.ck("no extra G insertion from S",all(view(gs[p].D)==view(D) for p in gs))
    # Bad auth and wrong-scope, duplicate legitimate origin.
    from dataclasses import replace
    bad=replace(v,auth="invalid")
    snd(R,ss,bad,pack,("C",),transport="A")
    wrong=msig(R,"A",1,("C",99,0,GENESIS),(m.identity(),));snd(R,ss,wrong,pack,("D",))
    snd(R,ss,v,pack,("C",))
    bundles={p:ss[p].next2() for p in gs}
    for p,vv in bundles.items():snd(R,ss,vv,pack,tuple(j for j in gs if p!=j))
    R.ck("common exact sealed set",all(set(s.vals)=={("B",m.identity())} for s in ss.values()))
    vb=ss["B"].next3();snd(R,ss,vb,pack,("C","D"))
    vc=ss["C"].next3();snd(R,ss,vc,pack,("B","D"))
    vd=ss["D"].next3();snd(R,ss,vd,pack,("B","C"))
    R.ck("actual commits all",all(len(s.journal)==1 for s in ss.values()))
    R.ck("same logical prior",len({s.journal[0][1] for s in ss.values()})==1)
    # C has not pinned: start a genuine finite acquisition job in old current
    # generation before its checked NextPoll, delay inner result until after advance.
    ca=ac["C"];need(ca.mode=="Idle","C idle")
    ca.inv+=1;req=("C","C",0,GENESIS,0,ca.inv);ca.mode="Waiting"
    R.event("REQUEST","C",scope=req)
    DD=gs["C"].snapshot(req);ca.mode="Scanning";R.event("SNAPSHOT_READY","C",scope=req,view=view(DD))
    cm,cn=search(R,DD,0);need(cm is not None,"C tuple")
    R.event("SCAN_RESULT","C",scope=req,examined=cn,found=cm.identity())
    ca.inv+=1;old=("C","C",0,GENESIS,0,ca.inv);ca.mode="Checking"
    R.event("CHECKING","C",scope=old,proof=cm.w)
    rr=Registry(R,"C",0,old,("inner","dep","final"));need(rr.dispatch("inner"),"active before advance")
    outs={}
    for p,s in ss.items():
        issue=Issue(R,p);issue.entry(s.journal[0]);outs[p]=issue.out
        s.next()
    R.ck("all indexed logs exactly B0",all(xs==[roots["B"]] for xs in outs.values()))
    R.ck("pin reclaimed only after target+poll leases",key not in stores["B"].M)
    # Hold a graph snapshot immutable while graph advances to depths 2,3,4.
    base=gs["B"].snapshot(("audit",0))
    for d in range(2,5):
        y=layer(gs)["B"]
        if d in (3,4):
            Y=sub(gs["B"].D,cl(gs["B"].D,y))
            w=child(R,m,Y,y,2 if d==3 else 3)
            R.ck("child exact proof d"+str(d),w is not None and not checkW(Y,"child",y,m.b,"B",m.w))
    R.ck("old snapshot retained",set(base)==set(D))
    # reflexive witness works at object level but cannot satisfy strict Q
    reflex=mkM(R,D,0,tuple("BCD"),m.b,(m.b,m.aa[1],m.aa[2]))
    R.ck("reflexive object proof not strict Q",checkW(reflex.data(),"manifest",0,m.b,"B",reflex.w) and not checkM(R,reflex))
    # stale completion race: owner advanced while registry unmarked.
    leaf=cm.w[3][2][0]
    R.ck("old actual deposit before physical mark",rr.ok("inner",old,leaf,lambda x:check_ap(cm.data(),x[3],x[2],cm.b)))
    rr.consume("inner")
    R.ck("wrong producer refused",not rr.ok("dep",old,"bad",lambda _:True,producer=("A",old,"dep")))
    R.ck("old owner generation/mode invalid",ca.g!=old[4] and ca.mode!="Checking")
    R.event("PROOF_STALE","C",scope=old,currentgen=ca.g,mode=ca.mode)
    rr.retire();R.ck("no dependent dispatch after mark",not rr.dispatch("dep"))
    R.ck("no late Ok after mark",not rr.ok("final",old,"late",lambda _:True))
    R.ck("retirement slot exactly once",rr.consume("dep")==("Retired",None) and rr.consume("final")==("Retired",None))
    rr.retire()
    R.summary={"m":m.identity(),"size":size,"E":view(D),"anchor":m.b,"proof":m.w,"prior":ss["B"].journal[0][1],"outputs":outs,"M":1}
    return R
def adverse():
    R=Run("adverse");gs={p:Graph(R,p) for p in "BCD"};roots=layer(gs)
    # Fault driver signs only A, both valid incomparable roots.
    a=R.body("A","A0",{});af=R.body("A","A'0",{})
    allD={**gs["B"].D,a.id:a,af.id:af}
    def deliver(p,b,E):
        n=R.event("G_SEND","A",dest=p,body=b.id,closure=view(E));need(gs[p].recv((n,"A",p,b.id,E)),"fault package")
    deliver("B",a,{a.id:a});deliver("C",a,{a.id:a});deliver("D",af,{af.id:af})
    # B,C see A0 only, D sees both forks? W02 D1 observes fork (both? A'0 only is sufficient).
    bs={p:g.create() for p,g in gs.items()};fanout(gs,list(bs.items()))
    D=dict(gs["B"].D);need(a.id in D and af.id in D,"fork transit")
    # A1 only S, own consistency, direct same-depth quorum {A0,B0,C0}.
    a1=R.body("A","A1",sub(D,(a.id,roots["B"],roots["C"])))
    Ds={**D,a1.id:a1}
    m=mkM(R,Ds,0,tuple("ABC"),a.id,(a1.id,bs["B"],bs["C"]))
    R.ck("S-only strict faulty C manifest valid",checkM(R,m))
    R.event("S_ONLY_MANIFEST","A",manifest=m.identity(),support=view(m.data()),proof=m.w)
    # S offer from faulty A received by B only; B relays to C,D; actual common selection.
    stores={p:PinStore(R,p) for p in gs};ac={p:Acquire(R,p,gs[p],stores[p]) for p in gs}
    ss={p:Selector(R,p,stores[p],ac[p]) for p in gs}
    for s in ss.values():s.open1(m.size())
    v=msig(R,"A",1,ss["B"].scope,(m.identity(),));pack={m.identity():m};snd(R,ss,v,pack,("B",))
    bundles={p:s.next2() for p,s in ss.items()}
    for p,v in bundles.items():snd(R,ss,v,pack,tuple(j for j in gs if j!=p))
    R.ck("fault origin value relayed to common set",all(set(s.vals)=={("A",m.identity())} for s in ss.values()))
    votes={p:s.next3() for p,s in ss.items()}
    for p,v in votes.items():snd(R,ss,v,pack,tuple(j for j in gs if j!=p))
    R.ck("S-only manifest committed, A1 still absent in G",all(0 in s.journal and a1.id not in gs[p].D for p,s in ss.items()))
    # Issue exact r0, advance checked scope; r1 and r2 select actual B manifests
    # when later honest approvals appear. This realizes the raw-log fork control.
    ii={p:Issue(R,p) for p in gs}
    for p,t in ss.items():ii[p].entry(t.journal[0]);t.next()
    for d in range(2,5):
        y=layer(gs)["B"]
        if d==2:
            Y=sub(gs["B"].D,cl(gs["B"].D,y))
            R.ck("honest B2 raw ancestry contains both incomparable A roots",a.id in Y and af.id in Y and a.id not in cl(Y,af.id) and af.id not in cl(Y,a.id))
        if d in (2,3):
            target=d-1
            k=ac["B"].scan();need(k is not None,"positive later C")
            later=stores["B"].M[k];need(later.r==target and ss["B"].latch(k),"fit pin")
            pck={later.identity():later}
            offers={p:t.open1(later.size()) for p,t in ss.items()}
            for p,v in offers.items():snd(R,ss,v,pck,tuple(j for j in gs if j!=p))
            bs2={p:t.next2() for p,t in ss.items()}
            for p,v in bs2.items():snd(R,ss,v,pck,tuple(j for j in gs if j!=p))
            vs={p:t.next3() for p,t in ss.items()}
            for p,v in vs.items():snd(R,ss,v,pck,tuple(j for j in gs if j!=p))
            R.ck("actual later commit target "+str(target),all(target in t.journal for t in ss.values()))
            for p,t in ss.items():ii[p].entry(t.journal[target]);t.next()
        if d==4:
            Y=sub(gs["B"].D,cl(gs["B"].D,y));w=child(R,m,Y,y,3)
            R.ck("faulty selected anchor M+3 new proof",w is not None and a1.id not in Y and not checkW(Y,"child",y,m.b,"B",m.w))
    raw=ii["B"].out
    R.ck("actual raw logs equal and both A roots precede B2",all(t.out==raw for t in ii.values()) and a.id in raw and af.id in raw and any(R.names[x]=="B2" for x in raw) and max(raw.index(a.id),raw.index(af.id))<next(i for i,x in enumerate(raw) if R.names[x]=="B2"))
    for p,g in gs.items():
        approving={b.p for x,b in g.D.items() if b.d>0 and ap(g.D,x,a.id) is not None}
        reflex={b.p for x,b in g.D.items() if ap(g.D,x,a.id) is not None}
        R.ck("G-only strict approvals "+p,approving=={"B","C"} and reflex=={"A","B","C"} and a1.id not in g.D)
    # G-only strict pack for this specific A0, not search for any target anchor.
    R.ck("no G strict pack for A0",not any(all(any(b.p==j and b.d>0 and ap(gs["B"].D,x,a.id) is not None for x,b in gs["B"].D.items()) for j in J) for J in TRIPLES if min(J)=="A"))
    R.summary={"S_only_A1":a1.id,"manifest":m.identity(),"E":view(m.data()),"anchor":a.id,"competing_root":af.id,"strict_G_authors":["B","C"],"reflexive_G_authors":["A","B","C"],"M":1,"raw_log":raw}
    return R
def noS():
    # Distinct alternative trace, no resetting an existing authority or combining signatures.
    R=Run("no_aligned_S");gs={p:Graph(R,p) for p in "BCD"};layer(gs);layer(gs)
    stores={p:PinStore(R,p) for p in gs};ac={p:Acquire(R,p,gs[p],stores[p]) for p in gs}
    ss={p:Selector(R,p,stores[p],ac[p]) for p in gs}
    key=ac["B"].scan();need(key is not None and ss["B"].latch(key),"pin")
    m=stores["B"].M[key];offers={p:s.open1(m.size()) for p,s in ss.items()};vo=offers["B"];need(vo is not None,"actual offer")
    # Actual sends eventually may arrive, but no bounded aligned delivery/check.
    pending={p:R.event("S_SEND","B",dest=p,scope=vo.scope,phase=1,auth=vo.auth,delivery="delayed past seal") for p in "CD"}
    for s in ss.values():s.next2()
    for s in ss.values():s.next3()
    for p,n in pending.items():
        R.ck("late single addition inert "+p,not ss[p].recv(vo,{m.identity():m},n,"B"))
    b=ss["B"]
    R.ck("missing S1 delivery: differing sealed sets, no B commit",b.completed is None and ss["C"].completed=="WAIT" and ss["D"].completed=="WAIT")
    R.ck("no automatic boundary commit",not b.next())
    R.summary={"manifest":m.identity(),"E":view(m.data()),"target":0,"prior":GENESIS,"B_locked":b.locks[0],"B_commit":False,"C_D_WAIT":True}
    return R
def main():
    runs=[positive(),adverse(),noS()]
    output={r.name:{**r.finish(),"summary":r.summary} for r in runs}
    name=sys.argv[1] if len(sys.argv)>1 else "c_trace_events.json"
    with open(name,"w") as f:json.dump(output,f,indent=2,sort_keys=True)
    for r in runs:
        print(r.name, "events",len(r.events),"named checks",len(r.checks))
        print("  summary",json.dumps({k:v for k,v in r.summary.items() if k not in ("proof",)},sort_keys=True))
        for x in r.checks:print("  PASS",x)
    print("TOTAL",sum(len(r.checks) for r in runs),"named checks; symbolic finite fixture only")
if __name__=="__main__":main()
