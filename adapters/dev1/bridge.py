"""R02 independently checked application boundary (finite fixture, simulated auth).
Logical interface, not a production wire codec or proof of native authority.
"""
from dataclasses import dataclass, replace
from pathlib import Path
import json
from reference import Checker, need, typed_equal, tag, val, R, I, SCOPE, member, opened, FIXTURES

@dataclass(frozen=True, slots=True)
class ContextRef:
    table: str
    context: tuple
    scope: tuple
    stage: int

@dataclass(frozen=True, slots=True)
class BodyRef:
    ctx: ContextRef
    body: int

@dataclass(frozen=True, slots=True)
class APByProofRef:
    ctx: ContextRef
    record: tuple

@dataclass(frozen=True, slots=True)
class ExpectedGoal:
    ctx: ContextRef
    point: str
    open: str
    sign: str
    threshold: str
    formula: tuple
    def goal(self):
        return (self.ctx.context,self.point,self.open,self.sign,self.threshold,self.formula)

@dataclass(frozen=True, slots=True)
class CheckedResult:
    scope: ContextRef
    role: str
    slot: str
    goal: ExpectedGoal
    status: str
    proof: APByProofRef | None

@dataclass(frozen=True, slots=True)
class ProductBinding:
    scope: ContextRef
    role: str
    slot: str
    goal: ExpectedGoal
    proof: tuple

@dataclass(frozen=True, slots=True)
class ProductResult:
    binding: ProductBinding
    status: str
    proof: tuple | None
    factors: tuple

@dataclass(frozen=True, slots=True)
class Manifest:
    ctx: ContextRef
    target: int
    tag: str
    anchor: BodyRef
    approvers: tuple
    proof: tuple
    record: tuple
    bound: int

def context_ref(c, h):
    need(type(h) is tuple and len(h)==2 and h[0]=='r' and type(h[1]) is int,'context handle')
    c.graph(h)
    return ContextRef(c.digest,h,tuple(sorted(c.ext['scope'].items())),c.get(h,'ctx')[3])

def bind_context(c, x):
    need(type(x) is ContextRef and type(x.table) is str and type(x.stage) is int and x==context_ref(c,x.context) and typed_equal(x.scope,tuple(sorted(c.ext['scope'].items()))),'exact sealed context')

def validate_goal(c, expected):
    need(type(expected) is ExpectedGoal,'expected goal type')
    bind_context(c,expected.ctx)
    need(type(expected.point) is str and type(expected.open) is str and type(expected.sign) is str and type(expected.threshold) is str,'goal index types')
    c.get(expected.formula)
    need(expected.point in ("A","B","C","D") and expected.open in ("BCD","ACD","ABD","ABC","ABCD") and expected.sign in ("pos","neg") and expected.threshold in ("b","t"),"goal domain")
    # No trusting a result's own goal label: proof() compares to the independently supplied tuple.

def leaf_result(c, expected, role, slot, ref):
    validate_goal(c,expected)
    need(type(role) is str and type(slot) is str and role=='APBy' and slot==expected.point,'expected role/slot')
    c.get(ref,'apby')
    c.proof(ref,expected.goal())
    return CheckedResult(expected.ctx,role,slot,expected,'Ok',APByProofRef(expected.ctx,ref))

def combine_all(c, expected, children, results, all_ref):
    """Return scoped terminal or checked All reference, never signed negative W by failure.
    Results and expected children are independently supplied in canonical key order.
    """
    validate_goal(c,expected)
    need(type(children) is tuple and type(results) is tuple,'result tuple types')
    rule,premises=c.premises(expected.goal())
    need(rule=='all' and c.get(expected.formula,'boxF') and expected.sign=='pos','expected positive Box product')
    need(len(children)==len(expected.open) and all(type(g) is ExpectedGoal for g in children),'exact expected child types')
    for g,(key,goal) in zip(children,premises):
        validate_goal(c,g)
        need(g.ctx==expected.ctx and key==member(g.point) and typed_equal(g.goal(),goal),'exact independent child goal/key')
    need(len(results)<=len(children),'duplicate result')
    need(all(type(x) is CheckedResult and type(x.slot) is str for x in results),'result shape')
    actual_slots=tuple(x.slot for x in results)
    need(actual_slots==tuple(g.point for g in children if g.point in actual_slots),'duplicate/wrong/misordered result slots')
    expected_by_slot={g.point:g for g in children}
    for x in results:
        g=expected_by_slot[x.slot]
        validate_goal(c,g);need(type(x) is CheckedResult and type(x.slot) is str and type(x.role) is str and x.slot==g.point and x.role=='APBy','wrong scope/role/goal/slot')
        bind_context(c,x.scope);validate_goal(c,x.goal);need(x.scope==g.ctx and x.goal==g and typed_equal(x.goal.goal(),g.goal()),'wrong scope/role/goal/slot')
        need(type(x.status) is str and x.status in ('Ok','Refused','Retired'),'terminal status')
        if x.status=='Ok':
            need(type(x.proof) is APByProofRef and x.proof.ctx==g.ctx,'checked result proof binding')
            c.proof(x.proof.record,g.goal())
        else:need(x.proof is None,'non-Ok with proof')
    if len(results)!=len(children):return ('Pending',None)
    for x in results:
        if x.status!='Ok':return (x.status,None)
    n,g,refs=c.get(all_ref,'all')
    c.proof(all_ref,expected.goal())
    slots=c.seq(refs,'slot')
    need(slots==[(member(g.point),x.proof.record) for g,x in zip(children,results)],'All actual leaf references')
    return ('Ok',all_ref)

class ProductPort:
    """Local ordinary-API check / one-shot receipt model, NOT a native registry.

    One instance is provisioned by the caller for one independently specified
    invocation. The registered object identity models a private capability;
    rechecking its value also excludes trusting an Ok label. Thread safety,
    owner/registry races, transport, and native linearity remain Dev2/4 work.
    """
    def __init__(self,c,binding,children):
        need(type(binding) is ProductBinding,'expected product binding')
        bind_context(c,binding.scope);validate_goal(c,binding.goal)
        need(binding.scope==binding.goal.ctx and type(binding.role) is str
             and binding.role=='All' and type(binding.slot) is str
             and binding.slot==binding.goal.open,'expected product scope/role/slot')
        c.get(binding.proof,'all')
        # independently validate every caller-supplied child, even if absent
        combine_all(c,binding.goal,children,(),binding.proof)
        self._checker=c; self._binding=binding; self._children=children
        self._active=True; self._registered=None

    def complete(self,factors):
        need(self._active and self._registered is None,'inactive/already completed product')
        b=self._binding
        status,proof=combine_all(self._checker,b.goal,self._children,factors,b.proof)
        r=ProductResult(b,status,proof,factors)
        if status!='Pending':self._registered=r
        return r

    def retire(self):
        self._active=False

    def one(self,expected,active_scope,selected_tag,result,one_ref):
        """Return scoped status and checked One ref, or reject inert input."""
        c=self._checker; b=self._binding
        validate_goal(c,expected);bind_context(c,active_scope)
        need(self._active and expected.ctx==active_scope==b.scope,
             'inactive/stale expected product scope')
        need(type(selected_tag) is str and selected_tag==b.slot,'independent One slot')
        rule,alternatives=c.premises(expected.goal())
        need(rule=='one' and opened(selected_tag) in dict(alternatives)
             and typed_equal(dict(alternatives)[opened(selected_tag)],b.goal.goal()),
             'independent One product goal')
        if result is None:
            need(self._registered is None,'explicit completed result required')
            return ('Pending',None)
        need(type(result) is ProductResult and result is self._registered,
             'unregistered/stale/forged completed product')
        need(result.binding==b and result.binding.scope==active_scope,
             'product binding mismatch')
        status,proof=combine_all(c,b.goal,self._children,result.factors,b.proof)
        need(status==result.status and proof==result.proof,'product data recheck')
        if status!='Ok':
            self._active=False
            return (status,None)
        n,g,key,child=c.get(one_ref,'one')
        need(key==opened(selected_tag) and typed_equal(child,b.proof)
             and typed_equal(proof,b.proof),'One actual keyed child')
        c.proof(one_ref,expected.goal())
        self._active=False
        return ('Ok',one_ref)

def strict_manifest(c, expected, target, selected_tag, anchor, tuple_refs, proof, manifest_ref):
    validate_goal(c,expected)
    need(type(target) is int and type(selected_tag) is str and type(anchor) is BodyRef and anchor.ctx==expected.ctx and type(anchor.body) is int,'expected strict claim')
    need(type(tuple_refs) is tuple and all(type(b) is BodyRef and b.ctx==expected.ctx and type(b.body) is int for b in tuple_refs),'expected actual tuple bindings')
    c.proof(proof,expected.goal())
    h,b,M=c.manifest(manifest_ref,(expected.ctx.context,target,selected_tag,anchor.body))
    _,_,_,_,_,rs,w,_=c.get(manifest_ref,'manifest')
    need(w==proof and c.seq(rs,'item')==[z.body for z in tuple_refs],'actual strict proof/tuple')
    return Manifest(expected.ctx,target,selected_tag,anchor,tuple_refs,proof,manifest_ref,M)

def load_fixture():
    d=json.loads((FIXTURES/'fixture.json').read_text())
    def freeze(v):return tuple(map(freeze,v)) if type(v) is list else v
    ids={k:freeze(v) for k,v in json.loads((FIXTURES/'fixture-index.json').read_text()).items()}
    return Checker(d),ids

FIXED_TABLE_DIGEST='6bde446a0123039afe5b32ff9272764c0a646659c985265c820580cb11050a5c'
FIXED_PROOF_REFS=(R(158),R(177),R(196))
FIXED_BODIES=(10,11,12)

def fixed_native_plan(c):
    """The only admitted interpretation of h0 for the bounded native machine.

    Independent caller data; never infer the current context from a result,
    an arbitrary projected table, or an inhabitable DDL alias.
    """
    need(c.digest==FIXED_TABLE_DIGEST,'fixed native table identity')
    ctx=context_ref(c,R(84))
    need(ctx.stage==0 and typed_equal(ctx.scope,tuple(sorted(SCOPE.items()))),'fixed native scope/stage')
    # Formula refs fixed by the published fixture index/independently specified syntax.
    f=(R(129),R(130),R(131))
    need(c.get(f[0])==('apAtom',I(0)) and c.get(f[1])==('boxF',f[0]) and c.get(f[2])==('exF',f[1]),'expected formula identity')
    B,C=c.graph(ctx.context)
    need(B=={0:('B',0,()),1:('C',0,()),2:('D',0,()),10:('B',1,(0,1,2)),11:('C',1,(0,1,2)),12:('D',1,(0,1,2))},'fixed native view')
    outer=ExpectedGoal(ctx,'B','ABCD','pos','t',f[2])
    allgoal=ExpectedGoal(ctx,'B','BCD','pos','t',f[1])
    goals=tuple(ExpectedGoal(ctx,a,'BCD','pos','t',f[0]) for a in 'BCD')
    # Independently verify strict support and M rather than inferring them
    # from a proposed native terminal or member's asserted metadata.
    need(set(B)==set().union(*(C[z] for z in FIXED_BODIES)) and
         all(B[z][1]>0 for z in FIXED_BODIES) and max(B[z][1] for z in FIXED_BODIES)==1,
         'fixed strict support/bound')
    return ctx,outer,allgoal,goals

def positive(c,ids):
    need(typed_equal(ids['h'],R(84)),'independent fixed context reference')
    ctx,outer,allgoal,goals=fixed_native_plan(c)
    results=tuple(leaf_result(c,g,'APBy',g.point,r) for g,r in zip(goals,FIXED_PROOF_REFS))
    port=ProductPort(c,ProductBinding(ctx,'All','BCD',allgoal,R(201)),goals)
    prod=port.complete(results);need(prod.status=='Ok','expected All success')
    terminal,proof=port.one(outer,ctx,'BCD',prod,R(202))
    need(terminal=='Ok','expected One success')
    manifest=strict_manifest(c,outer,0,'BCD',BodyRef(ctx,0),tuple(BodyRef(ctx,n) for n in (10,11,12)),proof,R(207))
    return manifest,results,outer,allgoal,goals

NAMES={0:'B0',1:'C0',2:'D0',10:'B1',11:'C1',12:'D1'}
def native_goal(g, anchor):
    return f'ng(h0,{g.point},{g.open},{g.sign},{g.threshold},{NAMES[anchor]})'
def native_path(c,r,expected_ctx):
    _,h,a,b,rs=c.get(r,'path');p=c.seq(rs,'item')
    need(typed_equal(h,expected_ctx.context),'fixed path context')
    need(all(n in NAMES for n in p),'fixed path body domain')
    need((len(p)==1 and p[0]==val(a)==val(b)) or (len(p)==2 and p==[val(a),val(b)]),'fixed path shape')
    c.path(r,expected_ctx.context,val(a),val(b))
    return f'sf({NAMES[p[0]]})' if len(p)==1 else f'ed({NAMES[p[0]]},{NAMES[p[1]]})'

def native_leaf(c,result,expected,expected_ref):
    """Translate only an independently bound fixed-context Ok APBy leaf.

    This is structural proof-data translation, NOT native send authorization.
    The caller supplies its preallocated expected goal and proof reference;
    the expected slot is that goal's author and role is APBy. An unrelated
    valid derivation is not allowed to acquire the h0 alias.
    """
    ctx,_,_,goals=fixed_native_plan(c)
    validate_goal(c,expected)
    idx=next((i for i,g in enumerate(goals) if
              g.ctx==expected.ctx and typed_equal(g.goal(),expected.goal())),None)
    need(idx is not None and typed_equal(expected_ref,FIXED_PROOF_REFS[idx]),'independent fixed goal/proof/slot')
    need(type(result) is CheckedResult,'checked result shape')
    bind_context(c,result.scope);validate_goal(c,result.goal)
    need(result.scope==ctx and result.goal.ctx==ctx and typed_equal(result.goal.goal(),expected.goal())
         and type(result.role) is str and result.role=='APBy'
         and type(result.slot) is str and result.slot==expected.point
         and type(result.status) is str and result.status=='Ok','exact checked result scope/goal/role/slot/status')
    need(type(result.proof) is APByProofRef,'actual APBy proof required')
    bind_context(c,result.proof.ctx)
    need(result.proof.ctx==ctx and typed_equal(result.proof.record,expected_ref),'exact actual scope/proof reference')
    # Recheck complete AP derivation, including closure and exact comparisons.
    # Translate actual record data—not a truth label or independent literal.
    c.proof(result.proof.record,expected.goal())
    _,_,aid,pr=c.get(result.proof.record,'apby')
    _,h,a,b,closure,path,comps=c.get(pr,'ap')
    need(typed_equal(h,ctx.context) and val(aid)==val(a)==FIXED_BODIES[idx] and val(b)==0,'native leaf identity')
    c.closure(closure,h,val(a))
    cmp_paths=[native_path(c,c.get(q,'cmpL','cmpR')[-1],ctx) for q in c.seq(comps,'link')]
    need(len(cmp_paths)==(2 if idx==0 else 1),'fixed comparison count')
    return f'lf({native_goal(expected,0)},{NAMES[val(a)]},{native_path(c,path,ctx)},c{len(cmp_paths)}('+','.join(cmp_paths)+'))'
def cases(c,ids):
    manifest,results,outer,allgoal,goals=positive(c,ids)
    leaves=[native_leaf(c,x,g,r) for x,g,r in zip(results,goals,FIXED_PROOF_REFS)]
    first=f'go({native_goal(outer,0)},BCD,d0,d1,'+','.join(leaves)+')'
    rows=[
        ('BCD-positive','Holds',first),
        ('wrong-outer-index','DoesNotHold',first.replace('ng(h0,B,ABCD','ng(h0,C,ABCD',1)),
        ('wrong-context','DoesNotHold',first.replace('h0','hOther',1)),
        ('wrong-coalition','DoesNotHold',first.replace('),BCD,d0,d1,','),ACD,d0,d1,',1)),
        ('wrong-sign','DoesNotHold',first.replace('pos','neg',1)),
        ('wrong-bound','DoesNotHold',first.replace('d0,d1','d0,d0',1)),
        ('reflexive-not-strict','DoesNotHold',first.replace(leaves[0],f'lf({native_goal(goals[0],0)},B0,sf(B0),c1(sf(B0)))')),
        ('duplicate-B-factor','DoesNotHold',first.replace(leaves[1],leaves[0])),
        ('wrong-leaf-path','DoesNotHold',first.replace('ed(C1,B0)','ed(C1,C0)',1)),
        ('incomplete-comparison','DoesNotHold',first.replace('c2(sf(B0),ed(B1,B0))','c1(sf(B0))',1)),
        ('forged-terminal','DoesNotHold','done(h0,B0,BCD,B1,C1,D1)'),
        ('skipped-start','DoesNotHold','ckB('+','.join(leaves)+')'),
    ]
    need(all(len(body.encode())<=256 for _,_,body in rows),'native literal cap')
    return rows,manifest,results,outer,allgoal,goals

if __name__=='__main__':
    c,ids=load_fixture()
    rows,m,results,outer,ag,goals=cases(c,ids)
    need(combine_all(c,ag,goals,results[:-1],R(201))==('Pending',None),'missing pending')
    for status in ('Refused','Retired'):
        r=replace(results[1],status=status,proof=None)
        need(combine_all(c,ag,goals,(results[0],r,results[2]),R(201))==(status,None),'terminal propagation')
    for mutant in (replace(results[1],slot='B'),replace(results[1],role='One'),replace(results[1],goal=goals[0]),replace(results[1],proof=results[0].proof)):
        try:combine_all(c,ag,goals,(results[0],mutant,results[2]),R(201))
        except Exception as e:
            from reference import Reject
            if not isinstance(e,Reject):raise
        else:raise RuntimeError('bad result accepted')
    (FIXTURES/'native-cases.tsv').write_text(''.join(f'{name}\t{expected}\t{body}\n' for name,expected,body in rows))
    export={'scope':dict(m.ctx.scope),'tableDigest':m.ctx.table,'stage':m.ctx.stage,'context':val(m.ctx.context),
            'anchor':m.anchor.body,'tuple':[b.body for b in m.approvers],'tag':m.tag,'target':m.target,'M':m.bound,
            'witness':val(m.proof),'manifest':val(m.record),
            'leaves':[{'author':x.goal.point,'open':x.goal.open,'sign':x.goal.sign,'threshold':x.goal.threshold,
                       'formula':val(x.goal.formula),'role':x.role,'slot':x.slot,'proof':val(x.proof.record),
                       'body':val(c.get(x.proof.record,'apby')[2]),'nativeLeaf':native_leaf(c,x,g,r)} for x,g,r in zip(results,goals,FIXED_PROOF_REFS)],
            'all':201,'one':202,'nativeStart':rows[0][2]}
    (FIXTURES/'shared-bcd.json').write_text(json.dumps(export,indent=2)+'\n')
    print('PASS exact manifest/All/One and three leaves; 3 terminal/pending controls, 4 invalid terminal rejections')
    for name,expected,body in rows:print(name,expected,len(body.encode()))
