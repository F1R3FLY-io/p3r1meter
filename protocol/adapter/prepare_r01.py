"""Transitional finite checked adapter + source specializer, not native DDL proof verification.

Inputs are separate caller and candidate records. Dev1 checks AP and graph evidence independently;
CFL constructs record bodies and decides terminal/strict guards. No protocol scheduling in Python.
All emitted reference IDs are scoped to the exact immutable projected table, not global handles.
"""
from pathlib import Path
import copy, hashlib, json, sys, re
from dev1_reference import Checker, Reject, R, I, val, tag, enc, parse, need

ROOT=Path(__file__).resolve().parents[1]
F=ROOT/'fixtures'
GEN=ROOT/'generated'
ORIG=json.loads((F/'dev1-fixture-original.json').read_text())
def canonical(x): return json.dumps(x, sort_keys=True, separators=(',',':'))
def digest(x): return hashlib.sha256(canonical(x).encode()).hexdigest()
def load(ref): return tuple(ref)
def project(roots):
    """Retain only records reachable from AP-only witnesses. No R01 open-varying row admitted."""
    seen={}
    def visit(n):
        if str(n) in seen:return
        body=ORIG['records'][str(n)]
        seen[str(n)]=body
        for arg in parse(body)[1:]:
            if isinstance(arg,tuple) and tag(arg)=='r': visit(val(arg))
    for n in roots:visit(n)
    scope=copy.deepcopy(ORIG['external_fixture'])
    scope['rows']={}
    ids={val(parse(b)[1]) for b in seen.values() if tag(parse(b))=='body'}
    scope['auth']={k:v for k,v in scope['auth'].items() if int(k) in ids}
    result={'external_fixture':scope,'records':seen}
    Checker(result) # all DAG references and scope
    return result

def typed(term, category='Rec'):return f'CProofSlice:{category}`{term}`'
def q(x): return json.dumps(x,separators=(',',':'))
def ref_hole(x): return 'r(${'+x+'})'
def rho_text(x): return q(x)
# Explicit caller allocation/claim plan; published separately from the candidate.
# No expected goal, author, open, role or slot is inferred from a proposed manifest.
CALLERS = {
    207: dict(h=84, target=0, anchor=0, coalition='BCD', outer_goal=132,
              outer_term='goal(r(84),B,ABCD,pos,t,r(131))', box_goal=133,
              tuple_ref=206, w=202, product_ref=201, slots=[200,199,198], nil_ref=197,
              M=1, manifest=207, goals=[134,159,178], proofs=[158,177,196], bodies=[10,11,12]),
    335: dict(h=128, target=0, anchor=0, coalition='BCD', outer_goal=270,
              outer_term='goal(r(128),B,ABCD,pos,t,r(131))', box_goal=271,
              tuple_ref=334, w=330, product_ref=329, slots=[328,327,326], nil_ref=325,
              M=1, manifest=335, goals=[272,287,306], proofs=[286,305,324], bodies=[0,11,12]),
}
def extract(doc,m):
    expect=CALLERS[m]
    c=Checker(doc)
    _,h,target,J,anchor,tuple_ref,w,M=c.get(R(m),'manifest')
    outer=c.get(w,'one')
    allref=outer[3]; product=c.get(allref,'all')
    leaf_refs=[val(r) for _,r in c.seq(product[2],'slot')]
    slots=[]
    sr=product[2]
    for ar in 'BCD':
        node=c.get(sr,'slot');slots.append(val(sr));sr=node[-1]
    for key,actual in dict(h=val(h),target=target,anchor=val(anchor),coalition=tag(J),
                            outer_goal=val(outer[1]),outer_term=c.raw[str(val(outer[1]))],
                            box_goal=val(product[1]),tuple_ref=val(tuple_ref),w=val(w),
                            product_ref=val(allref),slots=slots,nil_ref=val(sr),M=M,
                            manifest=m,proofs=leaf_refs).items():
        need(actual==expect[key], 'independent caller '+key)
    B,C=c.graph(h)
    g=c.g(outer[1]); f=g[-1]
    gp=c.g(product[1])
    # Independently recompute actual graph, proof indices and exact support; never infer a signature from an event pointer.
    need(tag(J)=='BCD' and g[:5]==(h,'B','ABCD','pos','t'),'caller fixed goal')
    need(gp[:5]==(h,'B','BCD','pos','t'),'caller product goal')
    need(c.get(f,'exF')[1]==gp[-1],'outer formula box')
    atom=c.get(gp[-1],'boxF')[1]
    need(c.get(atom,'apAtom')[1]==anchor,'atom')
    a=c.seq(tuple_ref,'item')
    need(len(a)==3 and [B[z][0] for z in a]==list('BCD'),'caller approver tuple')
    need(B[val(anchor)]==('B',target,[]),'fixed root is eligible anchor')
    need(set(B)==set().union(*(C[z] for z in a)), 'exact support')
    need(M==max(B[z][1] for z in a),'computed M')
    factors=[]
    need(a==expect['bodies'],'caller actual tuple')
    for ar,z,p,goal in zip('BCD',a,leaf_refs,expect['goals']):
        leaf=c.get(R(p),'apby')
        expected=(h,ar,'BCD','pos','t',atom)
        need(val(leaf[1])==goal,'independent caller leaf goal ref')
        need(c.proof(R(p),expected)==expected and val(leaf[2])==z,'checked exact AP leaf')
        factors.append({'role':'APBy:'+ar,'slot':ar,'goal':val(leaf[1]),'proof':p,'body':z,'depth':B[z][1],'term':c.raw[str(p)]})
    return {'h':expect['h'],'target':target,'coalition':'BCD','anchor':val(anchor),'outer_goal':val(outer[1]),'outer_term':c.raw[str(val(outer[1]))], 'box_goal':val(product[1]),'tuple_ref':val(tuple_ref),'w':val(w),'product_ref':val(allref),'slots':slots,'nil_ref':val(sr),'M':M,'factors':factors,'manifest':m,'scope':digest({'record_scope':doc['external_fixture']['scope'],'table':digest(doc),'target':target,'stage':c.get(h,'ctx')[3],'role':'CFL-STRICT','claim':[val(h),'B','ABCD','pos','t',val(f)],'prior':'genesis','invocation':0,'generation':0})}

def cases():
    # Separate independently fixed caller expectations; their values are chosen before candidate mutation.
    for name,m in [('positive',207),('reflexive',335),('wrong_p',207),('wrong_O',207),('wrong_slot',207),('wrong_scope',207),('refused',207),('retired',207),('missing_D',207),('duplicate_missing_C',207),('duplicate_full',207),('stale_owner',207),('false_guard',207),('wrong_factor_goal',207)]:
        doc=project([m])
        # For adverse outer indices, build a genuine ordinary proof at the alternative index.
        if name in ('wrong_p','wrong_O'):
            original=extract(doc,m)
            r=doc['records']; g=parse(original['outer_term']); product=R(original['product_ref'])
            if name=='wrong_p':
                r['1101']=enc(('goal',g[1],('C',),g[3],g[4],g[5],g[6]))
                old=Checker(doc); bg=old.get(R(original['box_goal']),'goal')
                r['1102']=enc(('goal',bg[1],('C',),bg[3],bg[4],bg[5],bg[6]))
                r['1103']=enc(('all',R(1102),R(original['slots'][0])))
                product=R(1103)
            else:r['1101']=enc(('goal',g[1],g[2],('BCD',),g[4],g[5],g[6]))
            r['1104']=enc(('one',R(1101),0,product))
            cc=Checker(doc); cc.proof(R(1104))
            bad_outer=cc.raw['1101']
        else:bad_outer=None
        checked=extract(doc,m)
        incoming=copy.deepcopy(checked)
        incoming['outer_term']=bad_outer or checked['outer_term']
        incoming['generation']=1 if name=='stale_owner' else 0
        for x in incoming['factors']:x.update(status='ok',scope=checked['scope'])
        if name=='wrong_slot':incoming['factors'][1]['slot']='B'
        if name=='wrong_scope':incoming['factors'][1]['scope']='other-invocation'
        if name=='refused':incoming['factors'][1].update(status='refused',proof=-1,body=-1,depth=-1)
        if name=='retired':incoming['factors'][1].update(status='retired',proof=-1,body=-1,depth=-1)
        if name=='missing_D':incoming['factors'].pop()
        if name=='duplicate_missing_C':incoming['factors'][1]=copy.deepcopy(incoming['factors'][0])
        if name=='duplicate_full':incoming['factors'].append(copy.deepcopy(incoming['factors'][0]))
        if name=='false_guard':
            # Well-formed Rec atom, not proof; injected AFTER external checker as transport attack.
            incoming['factors'][2]['term']='apby(r(178),i(11),r(195))'
        if name=='wrong_factor_goal':incoming['factors'][1]['goal']=134
        c=Checker(doc)
        actual='ok'
        try:c.manifest(R(m))
        except Reject as e:actual=str(e)
        need(actual==('strict later' if name=='reflexive' else 'ok'),'reference manifest outcome')
        if name in ('wrong_p','wrong_O'):
            need(c.proof(R(1104))!=c.proof(R(checked['w'])),'genuine alternate proof')
        yield name,doc,checked,incoming

def specialize(e,candidate):
    """Render closed CFL source with parameters from caller and explicit test input.
    The result transport is private per invocation. All rule-result sends happen in CFL.
    Adapter status is NOT a DDL derivation and must only enter via trusted local acquisition.
    """
    scope=q(e['scope'])
    fs=e['factors']
    input_lines=[]
    for x in candidate['factors']:
        a=x['role'][-1]
        vals=[x['status'],x['scope'],x['role'],x['slot'],x['goal'],x['proof'],x['body'],x['depth']]
        input_lines.append(f'in{a}!('+','.join(map(q,vals))+')')
        if x['status']=='ok':input_lines.append(f'leaf{a}!({typed(x["term"])})')
    input_lines += [f'claim!({typed(candidate["outer_term"])})', f'owner!({candidate["generation"]})']
    inputs=' |\n  '.join(input_lines)
    binds=' &\n       '.join(','.join('@'+k+a for k in ('st','sc','role','sl','goal','pr','id','dep'))+f' <- in{a}' for a in 'BCD')
    metadata=' &&\n        '.join(f'sc{a} == {scope} && role{a} == {q(f["role"])} && sl{a} == {q(a)} && goal{a} == {f["goal"]}' for a,f in zip('BCD',fs))
    proof_fields=' && '.join(f'((st{a} == "ok" && pr{a} == {f["proof"]} && id{a} == {f["body"]} && dep{a} == {f["depth"]}) || ((st{a} == "refused" || st{a} == "retired") && pr{a} == -1 && id{a} == -1 && dep{a} == -1))' for a,f in zip('BCD',fs))
    exact=' && '.join(f'{typed("${"+a.lower()+"}")} == {typed(f["term"])}' for a,f in zip('BCD',fs))
    good=' && '.join(f'st{a} == "ok"' for a in 'BCD')
    refused=' || '.join(f'st{a} == "refused"' for a in 'BCD')
    retired=' || '.join(f'st{a} == "retired"' for a in 'BCD')
    # The reference DAG IDs are an allocation plan supplied by the caller.
    # Construct every slot/all/one/manifest body using the captured leaf handles.
    sb,sc,sd=e['slots']
    slotD=typed(f'slot(3,{ref_hole("prD")},r({e["nil_ref"]}))')
    slotC=typed(f'slot(2,{ref_hole("prC")},r({sd}))')
    slotB=typed(f'slot(1,{ref_hole("prB")},r({sc}))')
    p=typed(f'all(r({e["box_goal"]}),r({sb}))')
    w=typed(f'one(r({e["outer_goal"]}),0,r({e["product_ref"]}))')
    manifest=typed(f'manifest(r({e["h"]}),{e["target"]},BCD,i({e["anchor"]}),r({e["tuple_ref"]}),r({e["w"]}),${{computed}})')
    mpat=typed('manifest(r(${h:Int}),${target:Int},BCD,i(${anchor:Int}),r(${tupleRef:Int}),r(${wref:Int}),${mdepth:Int})')
    return f'''// Generated specialization of the checked BCD CFL application.
// Private input/result channels. An externally checked AP leaf is not a native DDL proof.
new inB,inC,inD, owner, needed, productReady, witnessReady, maxReady,
    leafB : CProofSlice, leafC : CProofSlice, leafD : CProofSlice,
    sB : CProofSlice, sC : CProofSlice, sD : CProofSlice,
    allTerm : CProofSlice, oneTerm : CProofSlice, manifestTerm : CProofSlice,
    claim : CProofSlice in {{
  needed!({scope}) |
  {inputs} |
  // Terminal combineAll: exactly one consuming result per role, same caller scope/goal/slot.
  // Missing remains pending; unavailable/invalid never becomes signed W.
  for ({binds}) {{
    if ({metadata} &&
        {proof_fields}) {{
      if ({good}) {{
        // Native typed, guarded, consuming join; D must satisfy exact independent expected term.
        for (@{typed("${b}")} <- leafB &
             @{typed("${c}")} <- leafC &
             @{typed("${d}")} <- leafD where d matches ({typed(fs[2]["term"])})) {{
          if ({exact}) {{
            sD!({slotD}) | sC!({slotC}) | sB!({slotB}) |
            productReady!(depB,depC,depD)
          }} else {{ @"p3r1meter/cfl/terminal"!("invalid-factor") }}
        }}
      }} else {{
        if ({retired}) {{ @"p3r1meter/cfl/terminal"!("retired") }}
        else {{ if ({refused}) {{ @"p3r1meter/cfl/terminal"!("refused") }}
               else {{ @"p3r1meter/cfl/terminal"!("invalid-status") }} }}
      }}
    }} else {{ @"p3r1meter/cfl/terminal"!("misbound-result") }}
  }} |
  // All introduction: exact ordered three slot bodies, then the product record.
  for (@{typed(e_slot(e,0))} <- sB &
       @{typed(e_slot(e,1))} <- sC &
       @{typed(e_slot(e,2))} <- sD &
       @db,@dc,@dd <- productReady) {{
    allTerm!({p}) | witnessReady!(db,dc,dd)
  }} |
  // One introduction is gated by independent outer expected W(h,min J,I;+t,...).
  for (@{typed(f'all(r({e["box_goal"]}),r({sb}))')} <- allTerm &
       @{typed("${og}")} <- claim &
       @dB,@dC,@dD <- witnessReady &
       @generation <- owner) {{
    if (generation == 0) {{
      if ({typed("${og}")} == {typed(e["outer_term"])}) {{
        oneTerm!({w}) |
        // Strict later is independent of AP (reflexive AP is legal). Max is computed in CFL.
        if (dB > {e["target"]} && dC > {e["target"]} && dD > {e["target"]}) {{
          if (dB >= dC && dB >= dD) {{ maxReady!(dB) }}
          else {{ if (dC >= dD) {{ maxReady!(dC) }} else {{ maxReady!(dD) }} }}
        }} else {{ @"p3r1meter/cfl/terminal"!("not-strict") }}
      }} else {{ @"p3r1meter/cfl/terminal"!("wrong-outer-goal") }}
    }} else {{ @"p3r1meter/cfl/terminal"!("retired-owner") }}
  }} |
  for (@computed <- maxReady) {{
    if (computed == {e["M"]}) {{ manifestTerm!({manifest}) }}
    else {{ @"p3r1meter/cfl/terminal"!("wrong-M") }}
  }} |
  // Checked terminal extraction consumes the actual assembled One and Manifest, and discharges
  // required work only at this accepted milestone. Proof observation is NOT a consensus decision.
  for (@{typed(f'one(r({e["outer_goal"]}),0,r({e["product_ref"]}))')} <- oneTerm &
       @{mpat} <- manifestTerm &
       @requiredScope <- needed) {{
    if (requiredScope == {scope} && h == {e["h"]} && target == {e["target"]} &&
        anchor == {e["anchor"]} && tupleRef == {e["tuple_ref"]} && wref == {e["w"]} && mdepth == {e["M"]}) {{
      @"p3r1meter/cfl/observation"!([requiredScope,h,target,"BCD",anchor,tupleRef,wref,mdepth])
    }} else {{ needed!(requiredScope) | @"p3r1meter/cfl/terminal"!("bad-manifest") }}
  }}
}}
'''

def e_slot(e,i):
    f=e['factors'][i]; next_ref=e['slots'][i+1] if i<2 else e['nil_ref']
    return f'slot({i+1},r({f["proof"]}),r({next_ref}))'

def install():
    theory=(F/'CProofSlice.theory').read_bytes()
    return f'''new install(`rho:f1r3lang:theory:install`), ack in {{
  install!("CProofSlice","{theory.hex()}".hexToBytes(), *ack) |
  for (@x <- ack) {{ @"p3r1meter/cfl/install"!(x) }}
}}
'''

def main():
    GEN.mkdir(exist_ok=True)
    (GEN/'install.rho').write_text(install())
    manifest={}
    for name,doc,e,c in cases():
        (GEN/f'{name}.rho').write_text(specialize(e,c))
        (GEN/f'{name}.json').write_text(json.dumps({'table':doc,'caller':e,'input':c},sort_keys=True,indent=2)+'\n')
        diag={'reflexive':'not-strict','wrong_p':'wrong-outer-goal','wrong_O':'wrong-outer-goal','wrong_slot':'misbound-result','wrong_scope':'misbound-result','refused':'refused','retired':'retired','stale_owner':'retired-owner','wrong_factor_goal':'misbound-result'}.get(name)
        obs=[e['scope'],e['h'],e['target'],'BCD',e['anchor'],e['tuple_ref'],e['w'],e['M']] if name in ('positive','duplicate_full') else None
        manifest[name]={'observation':obs,'terminal':diag,'status':'EXPECTED_ONLY','table_sha256':digest(doc),'max_record_bytes':max(map(len,doc['records'].values()))}
    for good in (True,False):
        name='reachback_true' if good else 'reachback_false'
        source=f'''new s : CProofSlice, t : CProofSlice in {{
  s!({typed('r(84)','Ref')}) |
  t!({typed('item(0,r(84))' if good else 'item(0,r(85))')}) |
  for (@{typed('${r}','Ref')} <- s) {{
    for (@{typed('${term}')} <- t where term matches ({typed('item(0,${r})')})) {{
      @"p3r1meter/cfl/reachback"!(true)
    }}
  }}
}}
'''
        (GEN/f'{name}.rho').write_text(source)
        manifest[name]={'observation':None,'terminal':None,'reachback':good,'status':'EXPECTED_ONLY'}
    (GEN/'expected.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print(f'{len(manifest)} closed CFL source cases; external AP checks performed; native results NOT RUN')
if __name__=='__main__':main()
