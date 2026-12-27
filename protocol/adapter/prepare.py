"""R02 bounded CFL component, not a host/production proof oracle.

Dev1 supplies the fixed immutable table and actual AP paths. This generator
translates input records only. Native consuming receives and generated OSLF
rule use are the sole source of product/One/strict observations.
Source shape starts from Dev4's tested f8a9d244 assembly/generate.py; new
registry capability/terminal/retry cases are separate, unexecuted candidates.
"""
from pathlib import Path
import argparse, hashlib, json, sys
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'r02'
PREFIX='p3r1meter/cfl-r02/'
THEORY_SHA='5f1697024ee803e63db6fc3cadab73e46cabb46dd85c78c9839b7c9537a81dd7'
MODULE_SHA='993277e6f799de7dc9f132eec4d01d3b475655f542524fe78dffa7799c867d59'
THEORY_ID='5c59e26aaf0e307512fc8c5f950827163e3a9ab6a5a18e82903b491c4dc44702'
TABLE='6bde446a0123039afe5b32ff9272764c0a646659c985265c820580cb11050a5c'
DEV1_HEAD='175a0ce988d21fb3ab00e6135e1548ecd034b608'
DEV4_HEAD='f8a9d244d602b8560cba280953a27f692ca1cf8e'
EXPECTED_INPUT_SHA={
    'theories/CProofSlice.theory':THEORY_SHA,
    'theories/CComponents.module':MODULE_SHA,
    'tests/dev1/fixture.json':'cdd98709819f68ccb852faaac81754fbf3ebf30b6ffe10b05c65fb8fe7106917',
    'tests/dev1/native-cases.tsv':'035f690fe7154031f2cf33b6c75bc4187b51aa0753f58baab0bbb96e03d65976',
    'adapters/dev1/bridge.py':'000bd43af84314c9a2a63e3dcbf67b5333b56800166bc66ef9a2360e61b2ac63',
    'adapters/dev1/reference.py':'7287ba737ca14d0c213f597b813ff977f02eada07989bfede41ebc3ed8eee8ae',
    'tests/dev1/shared-bcd.json':'ea11c0cd25192c27611da619d363bddff0f75bb6a498ac2b49c17c6229ee4f89',
    'tests/dev1/fixture-index.json':'24c6873330bb1dc76d9c438645453ebea2372f35fe4ee95a35078e8c13b02729',
}
def need(v,msg):
    if not v: raise RuntimeError(msg)
def q(x): return json.dumps(x,separators=(',',':'))
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def digest(x):return hashlib.sha256(canonical(x).encode()).hexdigest()
def typed(t,sort='Rec'):return f'CProofSlice:{sort}`{t}`'
def hole(x):return '${'+x+'}'
def emit(ch,v):return f'@"{PREFIX}{ch}"!({q(v)})'
def list_emit(ch,v):return f'@"{PREFIX}{ch}"!(['+','.join(v)+'])'
def load_plan(dev1):
    dev1=Path(dev1).resolve()
    # Known authoritative source bytes, never old protocol/fixtures/CProofSlice.
    for path,sha in EXPECTED_INPUT_SHA.items():
        need(hashlib.sha256((dev1/path).read_bytes()).hexdigest()==sha,'authoritative Dev1 input '+path)
    sys.path.insert(0,str(dev1/'adapters/dev1'))
    import bridge, reference
    need(Path(bridge.__file__).resolve().parent==dev1/'adapters/dev1','exact bridge import')
    need(Path(reference.__file__).resolve().parent==dev1/'adapters/dev1','exact reference import')
    c,ids=bridge.load_fixture()
    m,results,outer,ag,goals=bridge.positive(c,ids)
    shared=json.loads((dev1/'tests/dev1/shared-bcd.json').read_text())
    need(c.digest==shared['tableDigest']==TABLE,'exact common table')
    need((shared['context'],shared['stage'],shared['target'],shared['anchor'],shared['tag'],shared['tuple'],shared['M'])==(84,0,0,0,'BCD',[10,11,12],1),'independent fixed graph claim')
    leaves=[bridge.native_leaf(c,x) for x in results]
    need(leaves==[x['nativeLeaf'] for x in shared['leaves']],'actual paths and comparisons')
    need([reference.val(x.proof.record) for x in results]==[158,177,196],'actual APBy refs')
    need(c.raw['201']=='all(r(133),r(200))' and c.raw['202']=='one(r(132),keyOpen(BCD),r(201))','actual keyed product/witness')
    # The nearest genuine ordinary proof is preserved on its actual h128
    # (not aliased to native h0). Reflexive control below separately uses the
    # same well-formed B0 AP premise on the fixed h84 graph.
    c.proof(reference.R(330))
    try:c.manifest(reference.R(335),(reference.R(128),0,'BCD',0))
    except reference.Reject as e:need(str(e)=='strict later','genuine strict rejection')
    else:raise RuntimeError('reflexive manifest accepted')
    # Exact separate extended immutable table for genuine ordinary adverse W.
    # All refs below are new, and the table digest is recomputed, not aliased.
    changes={
      '2000':'cl(r(84),i(0),r(136))',
      '2001':'link(r(138),r(135))',
      '2002':'ap(r(84),i(0),i(0),r(2000),r(137),r(2001))',
      '2003':'apby(r(134),i(0),r(2002))',
      '2004':'slot(keyMember(B),r(2003),r(199))',
      '2005':'all(r(133),r(2004))',
      '2006':'one(r(132),keyOpen(BCD),r(2005))',
      '2007':'item(0,r(205))',
      '2008':'manifest(r(84),0,BCD,i(0),r(2007),r(2006),1)',
      '2010':'goal(r(84),C,ABCD,pos,t,r(131))',
      '2011':'goal(r(84),C,BCD,pos,t,r(130))',
      '2012':'all(r(2011),r(200))',
      '2013':'one(r(2010),keyOpen(BCD),r(2012))',
      '2014':'manifest(r(84),0,BCD,i(0),r(206),r(2013),1)',
      '2015':'goal(r(84),B,BCD,pos,t,r(131))',
      '2016':'one(r(2015),keyOpen(BCD),r(201))',
      '2017':'manifest(r(84),0,BCD,i(0),r(206),r(2016),1)',
    }
    extension=json.loads((dev1/'tests/dev1/fixture.json').read_text())
    need(not set(changes).intersection(extension['records']),'new local refs only')
    extension['records'].update(changes)
    a=reference.Checker(extension)
    ar=reference.R
    actual={}
    for name,w,m,p,o in [('reflexive',2006,2008,'B','ABCD'),('wrong_p',2013,2014,'C','ABCD'),('wrong_O',2016,2017,'B','BCD')]:
        need(a.proof(ar(w))==(ar(84),p,o,'pos','t',ar(131)),'genuine ordinary adverse W '+name)
        try:a.manifest(ar(m),(ar(84),0,'BCD',0))
        except reference.Reject as ex:reason=str(ex)
        else:raise RuntimeError('bad manifest accepted '+name)
        need(reason==('strict later' if name=='reflexive' else 'Co conclusion index'),'exact adverse reason '+name)
        actual[name]=dict(w=w,manifest=m,point=p,open=o,reason=reason)
    ctx=bridge.context_ref(a,ar(84))
    ext_leaves=[]
    for who,ref in zip('BCD',(158,177,196)):
        v=bridge.leaf_result(a,bridge.ExpectedGoal(ctx,who,'BCD','pos','t',ar(129)),'APBy',who,ar(ref))
        ext_leaves.append(bridge.native_leaf(a,v))
    need(ext_leaves==leaves,'same actual leaf projection after explicit extended-table recheck')
    for name,x in actual.items():
        goal=bridge.ExpectedGoal(ctx,x['point'],x['open'],'pos','t',ar(131))
        x['nativeGoal']=bridge.native_goal(goal,0)
    refl=bridge.leaf_result(a,bridge.ExpectedGoal(ctx,'B','BCD','pos','t',ar(129)),'APBy','B',ar(2003))
    refl_term=bridge.native_leaf(a,refl)
    need(refl_term=='lf(ng(h0,B,BCD,pos,t,B0),B0,sf(B0),c1(sf(B0)))','actual reflexive native leaf')
    need(a.digest!=TABLE,'new extended table identity')
    return dict(dev1=dev1,shared=shared,leaves=leaves,allterm=c.raw['201'],oneterm=c.raw['202'],manifest=c.raw['207'],slots=[c.raw[str(x)] for x in (200,199,198)],c=c,ids=ids,bridge=bridge,reference=reference,table=TABLE,
                adverse=dict(table=a.digest,records=changes,cases=actual,reflexiveLeaf=refl_term,strictLeaves=ext_leaves))
def case_plan(plan,case):
    # Explicit case-specific immutable extension, not an alias or changed
    # h0 graph: the same exact admitted six bodies, plus legitimate proof records.
    if case not in ('reflexive','wrong_p','wrong_O'):return plan
    d=dict(plan,table=plan['adverse']['table'],leaves=plan['adverse']['strictLeaves'])
    if case=='reflexive':d.update(leaves=[plan['adverse']['reflexiveLeaf'],*plan['leaves'][1:]],input_proofs=[2003,177,196],input_bodies=[0,11,12],input_depths=[0,1,1])
    return d


def logical_job(plan):
    # One required logical work identity; invocation is deliberately not part
    # of this identity. Distinct physical attempts cannot discharge it early.
    fields=dict(profile='C',table=plan['table'],theorySource=THEORY_SHA,theoryID=THEORY_ID,
                context=84,stage=0,target=0,prior='genesis',ownerGeneration=0,
                outerGoal=132,tag='BCD',anchor=0,approvers=[10,11,12],productGoal=133)
    # Streaming isolated runs independently bind the stable work to the run;
    # historical closed-case job IDs and source bytes stay unchanged.
    if 'run_id' in plan:fields['run']=plan['run_id']
    return digest(fields)
def scope(plan,inv):
    return digest(dict(sharedScope=plan['shared']['scope'],job=logical_job(plan),table=plan['table'],
                       installedTheoryID=THEORY_ID,context=84,stage=0,invocation=inv,
                       generation=0,role='All',slot='BCD',goal=133,proof=201,outer=132))

DONE='done(h0,B0,BCD,B1,C1,D1)'
PROOFS=[158,177,196]; GOALS=[134,159,178]; BODIES=[10,11,12]
NONOK={'refused':'Refused','retired':'Retired','budget-disposition':'Budget','cancelled':'Cancelled'}
# Distinct cases where input is malformed/scope-misbound, vs a well-formed
# native machine which fails the strict generated rule obligation.
MACHINE_CASES={'wrong-native-path','false_guard','reflexive','wrong_p','wrong_O',
               'wrong-context','wrong-sign','wrong-coalition','wrong-bound',
               'incomplete-comparison','forged-done','skipped-start','duplicate-native-B'}
ALL_CASES=['positive','reflexive','wrong_p','wrong_O','wrong_slot','wrong_scope',
    'refused','retired','missing_D','duplicate_missing_C','duplicate_full','stale_owner',
    'false_guard','wrong_factor_goal','reachback_true','reachback_false',
    'stale-completed-product','duplicate-stale-product','forged-product','forged-bad-proof',
    'forged-after-registration','duplicate-product','duplicate-B-old-invocation',
    'retired-owner','wrong-product-role','wrong-product-slot','wrong-product-goal',
    'wrong-native-path','forged-done','old-factor-on-active-slot','wrong-context',
    'wrong-sign','wrong-coalition','wrong-bound','incomplete-comparison','skipped-start',
    'duplicate-native-B','budget-disposition','cancelled','retry-refused',
    'wrong-manifest','stale-generation','wrong-owner-generation','seal-probe']
def native_start(case,plan):
    # Actual typed NLeaf captures, not constant positive machine. Mutants are
    # explicit candidates. Never represent h128 as h0: the reflexive specimen
    # tests a B0 premise in the fixed h84 machine independently of h128 proof.
    g='ng(h0,B,ABCD,pos,t,B0)'; j='BCD'; bound='d1'
    if case in ('wrong_p','wrong_O','reflexive'):g=plan['adverse']['cases'][case]['nativeGoal']
    if case=='wrong-context':g='ng(hOther,B,ABCD,pos,t,B0)'
    if case=='wrong-sign':g='ng(h0,B,ABCD,neg,t,B0)'
    if case=='wrong-coalition':j='ACD'
    if case=='wrong-bound':bound='d0'
    if case=='forged-done':return typed(DONE,'NMachine')
    captures=','.join(hole(a) for a in 'bcd')
    if case=='skipped-start':return typed('ckB('+captures+')','NMachine')
    return typed(f'go({g},{j},d0,{bound},{captures})','NMachine')

def attempt(plan,case,inv='new',retry=False,body_expressions=None,reject_retry=False,source_hooks=None):
    # R04 instrumentation/payload export only at named actual native joins.
    # Never provide an expected result or change the historical control path.
    source_hooks=source_hooks or {}
    need(not set(source_hooks)-{'allocation','guard','all_registered','all_consumed','final','reject_signal'},'unknown source hook')
    need(not source_hooks or case in ('positive','forged-after-registration'),'hooks only on exact bounded positive producer')
    def hook(name):
        return ' | '+source_hooks[name] if name in source_hooks else ''
    active=scope(plan,inv); old=scope(plan,'old')
    producer_scope=old if case in ('stale-completed-product','duplicate-stale-product') else active
    producer_inv='old' if producer_scope==old else inv
    j=logical_job(plan)
    input_proofs=plan.get('input_proofs',PROOFS);input_bodies=plan.get('input_bodies',BODIES);input_depths=plan.get('input_depths',[1,1,1])
    def diag(reason):return emit('diagnostic',[active,inv,reason])
    def scoped_terminal(status):return emit('terminal',[active,inv,'All','BCD',133,status])
    def fields(prefix):return ','.join('@'+prefix+n for n in ('phase','scope','inv','goal','role','slot','proof','generation','seal'))
    def raw(prefix):return ','.join(prefix+n for n in ('phase','scope','inv','goal','role','slot','proof','generation','seal'))
    # Registry holds an unforgeable private invocation name, never a self-labelled
    # proof. Rho name *seal is passed only by the actual guarded producer.
    empty=f'registry!("open",{q(producer_scope)},{q(producer_inv)},133,"All","BCD", -1, 0, *seal)'
    inp=[]
    for i,a in enumerate('BCD'):
        if case=='missing_D' and a=='D' or case=='duplicate_missing_C' and a=='C':continue
        st=NONOK[case] if case in NONOK and a=='C' else 'Ok'
        fscope=old if case in ('wrong_scope','old-factor-on-active-slot') and a=='B' else producer_scope
        slot='B' if case=='wrong_slot' and a=='C' else a
        goal=134 if case=='wrong_factor_goal' and a=='C' else GOALS[i]
        vals=[st,fscope,producer_inv,'APBy',slot,goal,input_proofs[i] if st=='Ok' else -1,input_bodies[i] if st=='Ok' else -1,input_depths[i] if st=='Ok' else -1,1 if case=='stale-generation' and a=='C' else 0]
        term=plan['leaves'][i]
        if case in ('wrong-native-path','false_guard') and a=='C':term=term.replace('ed(C1,B0)','ed(C1,C0)')
        if case=='incomplete-comparison' and a=='B':term=term.replace('c2(sf(B0),ed(B1,B0))','c1(sf(B0))')
        if case=='duplicate-native-B' and a=='C':term=plan['leaves'][0]
        # An actual captured G body id may supply the factor metadata. The
        # independent expected record/body/depth checks below remain fixed.
        args=list(map(q,vals))
        if body_expressions is not None and st=='Ok':
            args[7]=body_expressions[i]
        message=f'in{a}!('+','.join(args)+')'
        if st=='Ok':message+=f' | leaf{a}!({typed(term,"NLeaf")})'
        inp.append(message)
        if case in ('duplicate_missing_C','duplicate_full') and a=='B':inp.append(message)
        if case=='duplicate-B-old-invocation' and a=='B':inp.append(f'oldB!({q(old)},158)')
    inputs=' |\n  '.join(inp)
    bind=' &\n       '.join(f'@st{a},@sc{a},@iv{a},@role{a},@slot{a},@g{a},@pr{a},@id{a},@d{a},@gen{a} <- in{a}' for a in 'BCD')
    meta=' and '.join(f'sc{a} == {q(producer_scope)} and iv{a} == {q(producer_inv)} and role{a} == "APBy" and slot{a} == {q(a)} and g{a} == {GOALS[i]} and gen{a} == 0' for i,a in enumerate('BCD'))
    good=' and '.join(f'st{a} == "Ok"' for a in 'BCD')
    fields_ok=' and '.join(f'((st{a} == "Ok" and pr{a} == {input_proofs[i]} and id{a} == {input_bodies[i]} and d{a} == {input_depths[i]}) or ((st{a} == "Refused" or st{a} == "Retired" or st{a} == "Budget" or st{a} == "Cancelled") and pr{a} == -1 and id{a} == -1 and d{a} == -1))' for i,a in enumerate('BCD'))
    # Exact product offer (with actual private seal only after successful rule).
    role='One' if case=='wrong-product-role' else 'All'
    slot='B' if case=='wrong-product-slot' else 'BCD'
    goal=132 if case=='wrong-product-goal' else 133
    proof=158 if case=='forged-bad-proof' else 201
    fake=case in ('forged-product','forged-bad-proof','forged-after-registration')
    token='*fakeSeal' if fake else '*seal'
    offer=f'product!("Ok",{q(producer_scope)},{q(producer_inv)},"{role}","{slot}",{goal},{proof},{1 if case=="wrong-owner-generation" else 0},{token})'
    if case in ('duplicate-product','duplicate-stale-product'):offer=f'{offer} | {offer}'
    if case in ('stale_owner','retired-owner'):
        offer=f'''for ({fields('t')} <- registry) {{
          registry!("retired",tscope,tinv,tgoal,trole,tslot,tproof,tgeneration,tseal) |
          {emit('retirement',[producer_scope,producer_inv,'physical-attempt'])} | {offer}
        }}'''
    terminal='Nil'
    # In these deterministic case inputs there is at most one non-Ok factor;
    # retain the required *logical* work token, retire this physical attempt,
    # and explicitly scope its non-W terminal. Independent owner retry only
    # available for the explicit retry-refused case.
    for status in reversed(list(NONOK.values())):
        wake=f' | retrySignal!({q(j)},{q(inv)},"Refused")' if retry and status=='Refused' else ''
        branch=f'''for ({fields('t')} <- registry & @required <- needed) {{
              if (required == {q(j)} and tphase == "open" and tscope == {q(active)} and tinv == {q(inv)} and
                  tgoal == 133 and trole == "All" and tslot == "BCD" and tproof == -1 and tgeneration == 0) {{
                registry!("retired",tscope,tinv,tgoal,trole,tslot,tproof,tgeneration,tseal) |
                needed!(required) | {list_emit('retained',['required','tscope','tinv',q(status)])} |
                {scoped_terminal(status)}{wake}
              }} else {{ registry!({raw('t')}) | needed!(required) | {diag('non-ok-retirement-rejected')} }}
            }}'''
        terminal=f'if ('+' or '.join(f'st{a} == "{status}"' for a in 'BCD')+f') {{ {branch} }} else {{ {terminal} }}'
    allterm=typed(plan['allterm']); oneterm=typed(plan['oneterm'])
    manifest=typed(plan['manifest'] if case!='wrong-manifest' else plan['manifest'].replace(',1)',',0)'))
    if case in ('forged-product','forged-bad-proof'):
        producer=offer # no actual native guard, no All, no capability, never W
    else:
        slotfill=[typed(f'slot(keyMember({a}),r({hole("pr"+a)}),r({n}))') for a,n in zip('BCD',[199,198,197])]
        start=native_start(case,plan)
        producer=f'''{inputs} |
  for ({bind}) {{
    if ({meta} and {fields_ok}) {{
      if ({good}) {{
        for (@{typed(hole('b'),'NLeaf')} <- leafB &
             @{typed(hole('c'),'NLeaf')} <- leafC &
             @{typed(hole('d'),'NLeaf')} <- leafD) {{
          machine!({start}) |
          for (@{typed(hole('m'),'NMachine')} <- machine where
               m matches (<||> <||> <||> <||> {typed(DONE,'NMachine')})) {{
            {emit('guard',[producer_scope,producer_inv,'checked','h0','B0','BCD','B1','C1','D1'])} |
            checkedInput!(scB,ivB,prB,prC,prD,dB,dC,dD) |
            sB!({slotfill[0]}) | sC!({slotfill[1]}) | sD!({slotfill[2]}){hook('guard')}
          }}
        }}
      }} else {{ {terminal} }}
    }} else {{ {diag('misbound-factor')} }}
  }} |
  for (@{typed(plan['slots'][0])} <- sB &
       @{typed(plan['slots'][1])} <- sC &
       @{typed(plan['slots'][2])} <- sD &
       @checkedScope,@checkedInv,@pb,@pc,@pd,@db,@dc,@dd <- checkedInput &
       {fields('r')} <- registry) {{
    if (rphase == "open" and checkedScope == {q(producer_scope)} and checkedInv == {q(producer_inv)} and rscope == checkedScope and rinv == checkedInv and
         pb == 158 and pc == 177 and pd == 196 and db == 1 and dc == 1 and dd == 1 and
         rgeneration == 0 and rgoal == 133 and rrole == "All" and rslot == "BCD" and rproof == -1) {{
      registry!("completed",checkedScope,checkedInv,133,"All","BCD",201,0,rseal) |
      {emit('product-completed',[producer_scope,producer_inv,'All','BCD',133,201])} |
      allTerm!({allterm}) | {offer}{hook('all_registered')}
    }} else {{ registry!({raw('r')}) | {diag('product-completion-rejected')} }}
  }}'''
    # The R03 rejection-to-live-retry candidate must establish actual retained
    # work before signalling the separately serviced fresh attempt. It cannot
    # be enabled by an arbitrary rejected envelope or an open registry.
    # Keep historical R02 bytes identical when reject_retry is false.
    reject_branch=f'registry!("retired",rscope,rinv,rgoal,rrole,rslot,rproof,rgeneration,rseal) | {diag("product-rejected")}'
    if reject_retry:
        need(case=='forged-after-registration' or (case=='positive' and 'reject_signal' in source_hooks),'controlled genuine completed attempt only')
        reject_signal=source_hooks.get('reject_signal','retrySignal!(retainedJob,rscope,rinv,"Rejected")')
        reject_branch=f'''if (rphase == "completed" and rscope == {q(active)} and rinv == {q(inv)} and
          rgoal == 133 and rrole == "All" and rslot == "BCD" and rproof == 201 and rgeneration == 0) {{
        for (@retainedJob <- needed) {{
          if (retainedJob == {q(j)}) {{
            registry!("retired",rscope,rinv,rgoal,rrole,rslot,rproof,rgeneration,rseal) |
            needed!(retainedJob) | {list_emit('retained',['retainedJob','rscope','rinv','"Rejected"'])} |
            {reject_signal} | {diag('product-rejected')}
          }} else {{ needed!(retainedJob) | registry!({raw('r')}) | {diag('wrong-required-job')} }}
        }}
      }} else {{ registry!("retired",rscope,rinv,rgoal,rrole,rslot,rproof,rgeneration,rseal) | {diag('product-rejected')} }}'''
    # One independent expected acceptance, including phase, registry and the
    # name only actual guarded path may place in an offer. Invalid offers
    # never consume an actual All or permanently discharge logical work.
    return f'''// R02 physical attempt {inv}; fixed graph h84 and exact current installed theory.
new inB,inC,inD,oldB,product,registry,checkedInput,permit,finalPermit,seal,fakeSeal,
    leafB : CProofSlice, leafC : CProofSlice, leafD : CProofSlice,
    machine : CProofSlice, sB : CProofSlice, sC : CProofSlice, sD : CProofSlice,
    allTerm : CProofSlice, oneTerm : CProofSlice, manifestTerm : CProofSlice in {{
  {empty}{hook('allocation')} |
  {producer} |
  for (@status,@sc,@iv,@role,@slot,@g,@pr,@generation,@offeredSeal <- product &
       {fields('r')} <- registry) {{
    if (status == "Ok" and sc == {q(active)} and iv == {q(inv)} and role == "All" and slot == "BCD" and
        g == 133 and pr == 201 and generation == 0 and rphase == "completed" and
        rscope == sc and rinv == iv and rgoal == g and rrole == role and rslot == slot and
        rproof == pr and rgeneration == generation and rseal == offeredSeal) {{
      registry!("verified",rscope,rinv,rgoal,rrole,rslot,rproof,rgeneration,rseal) |
      permit!(sc,iv,offeredSeal)
    }} else {{ {reject_branch} }}
  }} |
  for (@{allterm} <- allTerm & @sc,@iv,@cap <- permit) {{
    oneTerm!({oneterm}) | manifestTerm!({manifest}) | finalPermit!(sc,iv,cap){hook('all_consumed')}
  }} |
  // The required logical token is consumed ONLY on exact strict terminal,
  // coupled to the same active registry and actual typed One/Manifest.
  for (@{oneterm} <- oneTerm &
       @{typed('manifest(r('+hole('h:Int')+'),'+hole('target:Int')+',BCD,i('+hole('anchor:Int')+'),r('+hole('tupleRef:Int')+'),r('+hole('wref:Int')+'),'+hole('mdepth:Int')+')')} <- manifestTerm &
       @sc,@iv,@cap <- finalPermit &
       {fields('r')} <- registry &
       @job <- needed) {{
    if (job == {q(j)} and sc == {q(active)} and iv == {q(inv)} and rphase == "verified" and
        rscope == sc and rinv == iv and rgoal == 133 and rrole == "All" and rslot == "BCD" and
        rproof == 201 and rgeneration == 0 and rseal == cap and
        h == 84 and target == 0 and anchor == 0 and tupleRef == 206 and wref == 202 and mdepth == 1) {{
      {list_emit('observation',['sc','h','target','"BCD"','anchor','tupleRef','wref','mdepth'])} |
      {list_emit('discharged',['job','sc','iv'])}{hook('final')}
    }} else {{ registry!("retired",rscope,rinv,rgoal,rrole,rslot,rproof,rgeneration,rseal) | needed!(job) | {list_emit('retained',['job','sc','iv','"InvalidStrict"'])} | {diag('strict-terminal-rejected')} }}
  }}
}}'''
def program(plan,case):
    plan=case_plan(plan,case)
    if case=='seal-probe':
        return f'''new seal,fakeSeal,same,different in {{
  same!(*seal,*seal) | different!(*seal,*fakeSeal) |
  for (@x,@y <- same) {{ if (x == y) {{ @"{PREFIX}seal-probe"!([0,true]) }} else {{ @"{PREFIX}seal-probe"!([0,false]) }} }} |
  for (@x,@y <- different) {{ if (x == y) {{ @"{PREFIX}seal-probe"!([1,true]) }} else {{ @"{PREFIX}seal-probe"!([1,false]) }} }}
}}
'''
    if case in ('reachback_true','reachback_false'):
        good=case=='reachback_true'
        return f'''new s : CProofSlice, t : CProofSlice in {{
 s!({typed('r(84)','Ref')}) | t!({typed('item(0,r(84))' if good else 'item(0,r(85))')}) |
 for (@{typed(hole('r'),'Ref')} <- s) {{
   for (@{typed(hole('term'))} <- t where term matches ({typed('item(0,'+hole('r')+')')})) {{
     @"{PREFIX}reachback"!(true)
   }}
 }}
}}'''
    j=logical_job(plan)
    body=attempt(plan,'refused','new',True) if case=='retry-refused' else attempt(plan,case)
    retry=''
    if case=='retry-refused':
        retry=f''' |
 for (@job,@oldInv,@status <- retrySignal) {{
   if (job == {q(j)} and oldInv == "new" and status == "Refused") {{
     {emit('retry',[j,'new','retry','Refused'])} |
     {attempt(plan,'positive','retry')}
   }}
 }}'''
    return f'''new needed,retrySignal in {{
 needed!({q(j)}) | {body}{retry}
}}
'''
def spec(ch,vals,indexed=False):return dict(channel=PREFIX+ch,expect=vals,indexed=indexed)
def expectations(plan,case):
    plan=case_plan(plan,case)
    inv='retry' if case=='retry-refused' else 'new'
    a=scope(plan,inv); old=scope(plan,'old'); j=logical_job(plan)
    accepted=case in ('positive','duplicate_full','duplicate-product','duplicate-B-old-invocation','retry-refused')
    sc=old if case in ('stale-completed-product','duplicate-stale-product') else a
    piv='old' if sc==old else inv
    guards=case not in MACHINE_CASES|set(NONOK)|{'missing_D','duplicate_missing_C','forged-product','forged-bad-proof','wrong_scope','wrong_slot','wrong_factor_goal','old-factor-on-active-slot','stale-generation','reachback_true','reachback_false','seal-probe'}
    diag='misbound-factor' if case in ('wrong_scope','wrong_slot','wrong_factor_goal','old-factor-on-active-slot','stale-generation') else (
        'product-rejected' if case in ('stale-completed-product','duplicate-stale-product','forged-product','forged-bad-proof','forged-after-registration','wrong-product-role','wrong-product-slot','wrong-product-goal','stale_owner','retired-owner','wrong-owner-generation') else (
        'strict-terminal-rejected' if case=='wrong-manifest' else None))
    term=NONOK.get(case) if case!='retry-refused' else 'Refused'
    terminal=[[scope(plan,'new'),'new','All','BCD',133,term]] if term else []
    return [spec('observation',[[a,84,0,'BCD',0,206,202,1]] if accepted else []),
            spec('guard',[[sc,piv,'checked','h0','B0','BCD','B1','C1','D1']] if guards else []),
            spec('product-completed',[[sc,piv,'All','BCD',133,201]] if guards else []),
            spec('terminal',terminal),
            spec('retained',[[j,scope(plan,'new'),'new',term or 'InvalidStrict']] if term or case=='wrong-manifest' else []),
            spec('diagnostic',[[scope(plan,'new'),'new',diag]] if diag else []),
            spec('retirement',[[sc,piv,'physical-attempt']] if case in ('stale_owner','retired-owner') else []),
            spec('discharged',[[j,a,inv]] if accepted else []),
            spec('retry',[[j,'new','retry','Refused']] if case=='retry-refused' else []),
            spec('reachback',[True] if case=='reachback_true' else []),
            spec('seal-probe',[[0,True],[1,False]] if case=='seal-probe' else [],indexed=True)]
def write_case(name,source,checks):
    DEST.mkdir(exist_ok=True)
    (DEST/(name+'.rho')).write_text(source)
    d={'label':'dev2-r02-'+name,'steps':[
        {'install':'CProofSlice','path':'../../theories/CProofSlice.theory','observation':PREFIX+'install','expect':{'accepted':THEORY_ID}},
        {'path':name+'.rho','observations':checks}]}
    (DEST/(name+'.json')).write_text(json.dumps(d,indent=2)+'\n')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--dev1-root',type=Path,default=ROOT.parent);args=ap.parse_args()
    plan=load_plan(args.dev1_root)
    for n in ALL_CASES:write_case(n,program(plan,n),expectations(plan,n))
    # Install source is generated from the exact authoritative theory, never
    # historical R01 fixture bytes. Runner manifests additionally demand exact ID.
    data=(plan['dev1']/'theories/CProofSlice.theory').read_bytes()
    (DEST/'install.rho').write_text(f'new install(`rho:f1r3lang:theory:install`), ack in {{ install!("CProofSlice","{data.hex()}".hexToBytes(), *ack) | for (@r <- ack) {{ @"{PREFIX}install"!(r) }} }}\n')
    (DEST/'adverse-records.json').write_text(json.dumps(plan['adverse'],indent=2)+'\n')
    (DEST/'binding.json').write_text(json.dumps(dict(Dev1=DEV1_HEAD,Dev4Reference=DEV4_HEAD,sourceSHA256=THEORY_SHA,theoryID=THEORY_ID,table=TABLE,job=logical_job(plan),scope={i:scope(plan,i) for i in ('new','old','retry')},fixture=plan['shared'],status='EXPECTED_ONLY'),indent=2)+'\n')
    print(len(ALL_CASES),'R02 CFL source/manifest candidates; native NOT RUN')
if __name__=='__main__':main()
