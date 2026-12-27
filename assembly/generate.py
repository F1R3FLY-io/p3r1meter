"""Smallest integrated C BCD native candidate. No host modifications.

Inputs: Dev1 exact checked fixture and typed leaf translation, Dev2 private
result/All/One/Manifest design, optional Dev2 projection of original Dev3
G input arrivals. Source generator does not implement reducer or emit results.
"""
from pathlib import Path
import hashlib, json, sys
from admission import load_fixture, positive, R, need
from bridge import native_leaf
from reference import val

APP=Path(__file__).resolve().parents[1]
DEST=APP/'assembly/generated'
PREFIX='p3r1meter/assembly/'
c,ids=load_fixture()
m,results,outer,allgoal,goals=positive(c,ids)
shared=json.loads((APP/'tests/dev1/shared-bcd.json').read_text())
need(shared['tableDigest']==c.digest,'exact Dev1 table')
leaves=[native_leaf(c,x) for x in results]
need(leaves==[x['nativeLeaf'] for x in shared['leaves']],'exact typed leaf translation')
need([val(x.proof.record) for x in results]==[158,177,196],'exact AP proof handles')
def q(x): return json.dumps(x,separators=(',',':'))
def typed(t,sort='Rec'): return f'CProofSlice:{sort}`{t}`'
def hole(x): return '${'+x+'}'
def scope(inv):
    x=dict(scope=shared['scope'], table=c.digest, context=84, stage=0,
           target=0, invocation=inv, generation=0, goal=133, role='All', slot='BCD', proof=201)
    return hashlib.sha256(q(x).encode()).hexdigest()
ACTIVE=scope('new')
OLD=scope('old')
done='done(h0,B0,BCD,B1,C1,D1)'
allterm=c.raw['201']; oneterm=c.raw['202']; manifest=c.raw['207']
proofs=[158,177,196]; goalrefs=[134,159,178]; bodies=[10,11,12]
slots=[c.raw[str(x)] for x in (200,199,198)]
expected_obs=[ACTIVE,84,0,'BCD',0,206,202,1]
def emit(ch,val): return f'@"{PREFIX}{ch}"!({q(val)})'
def program(case):
    producer_scope=OLD if case in ('stale-completed-product','duplicate-stale-product') else ACTIVE
    product_scope=producer_scope
    inv='old' if case in ('stale-completed-product','duplicate-stale-product') else 'new'
    role='One' if case=='wrong-product-role' else 'All'
    slot='B' if case=='wrong-product-slot' else 'BCD'
    goal=132 if case=='wrong-product-goal' else 133
    proof=158 if case=='forged-bad-proof' else 201
    inp=[]
    for i,a in enumerate('BCD'):
        if case=='missing-D' and a=='D':continue
        status=('refused' if case=='refused' else 'retired') if case in ('refused','retired') and a=='C' else 'ok'
        refs=[goalrefs[i],proofs[i],bodies[i],1] if status=='ok' else [goalrefs[i],-1,-1,-1]
        leaf=leaves[i]
        if case=='wrong-native-path' and a=='C':leaf=leaf.replace('ed(C1,B0)','ed(C1,C0)')
        # forged terminal is exercised as machine injection below.
        inp.append(f'in{a}!('+','.join(map(q,[status,OLD if case=='old-factor-on-active-slot' and a=='B' else producer_scope,a,'APBy',*refs]))+')')
        if status=='ok':inp.append(f'leaf{a}!({typed(leaf,"NLeaf")})')
        if case=='duplicate-B-old-invocation' and a=='B':
            # Old factor on its separate retired invocation channel, no capability to new slot.
            inp.append(f'oldB!({q(OLD)}, {proofs[i]})')
    inputs=' |\n  '.join(inp)
    meta=' && '.join(f'sc{a} == {q(producer_scope)} && who{a} == {q(a)} && role{a} == "APBy" && g{a} == {goalrefs[i]}' for i,a in enumerate('BCD'))
    prf=' && '.join(f'pr{a} == {proofs[i]} && id{a} == {bodies[i]} && d{a} == 1' for i,a in enumerate('BCD'))
    bind=' &\n       '.join(f'@st{a},@sc{a},@who{a},@role{a},@g{a},@pr{a},@id{a},@d{a} <- in{a}' for a in 'BCD')
    product=f'product!("ok",{q(product_scope)},{q(inv)},"{role}","{slot}",{goal},{proof}) | allTerm!({typed(allterm)})'
    if case in ('duplicate-product','duplicate-stale-product'):product=f'{product} | {product}'
    if case=='retired-owner':
        # Actual retirement consumes the same one-shot registry token before
        # releasing the already completed product; no simultaneous mutable state.
        product=f'''for (@active,@checkedScope,@checkedInv,@checkedGoal,@checkedRole,@checkedSlot,@checkedProof <- registry) {{
             registry!(false,checkedScope,checkedInv,checkedGoal,checkedRole,checkedSlot,checkedProof) |
             {emit("retirement","retired")} | {product}
           }}'''
    if case in ('forged-product','forged-bad-proof'):
        # Exact same scope/labels (and even valid record in forged-product) but
        # no native guard producer; independent registry remains unverified.
        producer=product
    else:
        start=typed('go(ng(h0,B,ABCD,pos,t,B0),BCD,d0,d1,'+','.join(hole(a.lower()) for a in 'BCD')+')','NMachine')
        if case=='forged-done': start=typed(done,'NMachine')
        slotfill=[typed(f'slot(keyMember({a}),r({hole("pr"+a)}),r({n}))') for a,n in zip('BCD',[199,198,197])]
        producer=f'''{inputs} |
  for ({bind}) {{
    if ({meta}) {{
      if (stB == "ok" && stC == "ok" && stD == "ok") {{
        if ({prf}) {{
          for (@{typed(hole("b"),"NLeaf")} <- leafB &
               @{typed(hole("c"),"NLeaf")} <- leafC &
               @{typed(hole("d"),"NLeaf")} <- leafD) {{
             machine!({start}) |
             for (@{typed(hole("m"),"NMachine")} <- machine where
                  m matches (<||> <||> <||> <||> {typed(done,"NMachine")})) {{
               {emit("guard",["checked","h0","B0","BCD","B1","C1","D1"])} |
               checkedInput!(scB,prB,prC,prD,dB,dC,dD) |
               sB!({slotfill[0]}) | sC!({slotfill[1]}) | sD!({slotfill[2]})
             }}
          }}
        }} else {{ {emit("terminal","wrong-factor-proof")} }}
      }} else {{
        if (stB == "retired" || stC == "retired" || stD == "retired") {{ {emit("terminal","retired")} }}
        else {{ {emit("terminal","refused")} }}
      }}
    }} else {{ {emit("terminal","misbound-factor")} }}
  }} |
  for (@{typed(slots[0])} <- sB & @{typed(slots[1])} <- sC & @{typed(slots[2])} <- sD &
       @checkedScope,@checkedB,@checkedC,@checkedD,@depthB,@depthC,@depthD <- checkedInput &
       @active,@oldScope,@oldInv,@oldGoal,@oldRole,@oldSlot,@oldProof <- registry) {{
    if (active && oldProof == -1 && checkedScope == {q(producer_scope)} &&
        checkedB == 158 && checkedC == 177 && checkedD == 196 &&
        depthB == 1 && depthC == 1 && depthD == 1) {{
      registry!(true,checkedScope,{q(inv)},133,"All","BCD",201) |
      {emit("product-completed",[producer_scope,inv,"All","BCD",133,201])} |
      {product}
    }} else {{ registry!(active,oldScope,oldInv,oldGoal,oldRole,oldSlot,oldProof) }}
  }}'''
    # Independently expected scope & goal checked against both actual envelope
    # and lock-protected proof registry, plus the actual typed All record.
    return f'''// Native bounded BCD proof/product/owner admission.
new inB,inC,inD,oldB,product,registry,needed,checkedInput,oneScope,
    leafB : CProofSlice, leafC : CProofSlice, leafD : CProofSlice,
    machine : CProofSlice, sB : CProofSlice, sC : CProofSlice, sD : CProofSlice,
    allTerm : CProofSlice, oneTerm : CProofSlice, manifestTerm : CProofSlice in {{
  registry!(true,"","",-1,"","",-1) |
  needed!({q(ACTIVE)}) |
  {producer} |
  for (@status,@sc,@inv,@role,@slot,@g,@pr <- product &
       @{typed(allterm)} <- allTerm &
       @active,@cs,@ci,@cg,@cr,@cl,@cp <- registry &
       @required <- needed) {{
    if (active && status == "ok" && required == {q(ACTIVE)} &&
        sc == {q(ACTIVE)} && inv == "new" && role == "All" && slot == "BCD" &&
        g == 133 && pr == 201 && cs == sc && ci == inv &&
        cg == g && cr == role && cl == slot && cp == pr) {{
      oneScope!(required) | oneTerm!({typed(oneterm)}) | manifestTerm!({typed(manifest)})
    }} else {{
      registry!(active,cs,ci,cg,cr,cl,cp) | needed!(required) |
      {emit("terminal","product-rejected")}
    }}
  }} |
  for (@{typed(oneterm)} <- oneTerm &
       @{typed("manifest(r("+hole("h:Int")+"),"+hole("target:Int")+",BCD,i("+hole("anchor:Int")+"),r("+hole("tupleRef:Int")+"),r("+hole("wref:Int")+"),"+hole("mdepth:Int")+")")} <- manifestTerm &
       @acceptedScope <- oneScope) {{
    if (acceptedScope == {q(ACTIVE)} && h == 84 && target == 0 &&
        anchor == 0 && tupleRef == 206 && wref == 202 && mdepth == 1) {{
      @"{PREFIX}observation"!([acceptedScope,h,target,"BCD",anchor,tupleRef,wref,mdepth])
    }}
  }}
}}
'''
# The final output is emitted exclusively by the consuming join of exact One
# and Manifest records. These fixed fixture IDs are not an arbitrary proof codec.
# Native guard checks d0,d1 (strict, max bound 1) within Dev1's finite machine.
# No arbitrary depth computation or general active registry is claimed.
def spec(ch,vals,indexed=False):
    return {'channel':PREFIX+ch,'expect':vals,'indexed':indexed}
def write_case(name, source, checks):
    # Pinned rholang-rs uses Rho boolean "and"/"or", not Rust-style &&/||.
    # Preserve the <||> guarded modality unchanged.
    source=source.replace('&&','and').replace(' || ',' or ')
    (DEST/(name+'.rho')).write_text(source)
    d={'label':name,'steps':[
        {'install':'CProofSlice','path':'../../../theories/CProofSlice.theory','observation':PREFIX+'install','expect':'accepted'},
        {'path':name+'.rho','observations':checks}]}
    # generated/ is two deep from APP; relative theory path is two levels.
    d['steps'][0]['path']='../../theories/CProofSlice.theory'
    (DEST/(name+'.json')).write_text(json.dumps(d,indent=2)+'\n')
def checks(name):
    guard=name not in ('forged-product','forged-bad-proof','missing-D','refused','retired','wrong-native-path','forged-done','old-factor-on-active-slot')
    accepted=name in ('positive','duplicate-product','duplicate-B-old-invocation')
    terminal=('product-rejected' if name in ('stale-completed-product','duplicate-stale-product','forged-product','forged-bad-proof','wrong-product-role','wrong-product-slot','wrong-product-goal','retired-owner')
              else name if name in ('refused','retired') else 'misbound-factor' if name=='old-factor-on-active-slot' else None)
    sc=OLD if name in ('stale-completed-product','duplicate-stale-product') else ACTIVE
    inv='old' if name in ('stale-completed-product','duplicate-stale-product') else 'new'
    return [spec('observation',[expected_obs] if accepted else []),
            spec('guard',[['checked','h0','B0','BCD','B1','C1','D1']] if guard else []),
            spec('product-completed',[[sc,inv,'All','BCD',133,201]] if guard else []),
            spec('terminal',[terminal] if terminal else []),
            spec('retirement',['retired'] if name=='retired-owner' else [])]
def main():
    DEST.mkdir(exist_ok=True)
    names=['positive','stale-completed-product','duplicate-stale-product','forged-product','forged-bad-proof',
           'duplicate-product','duplicate-B-old-invocation','retired-owner','refused','retired','missing-D',
           'wrong-product-role','wrong-product-slot','wrong-product-goal','wrong-native-path','forged-done','old-factor-on-active-slot']
    for name in names:write_case(name,program(name),checks(name))
    # Reuse Dev2's actual source projector and native G-prefix actor, not Dev3's
    # expected event outcomes. It is only the older R01 acquisition prefix,
    # not the current 67/37-step driver/schedule interface.
    sys.path.append(str(APP/'protocol/adapter'))
    import scenario
    for name,events in [('g-positive',scenario.events),('g-delayed',scenario.events[:-1])]:
        complete=len(events)==6
        extra=[{'channel':'p3r1meter/cfl/g-accepted','expect':[[x['index'],x['body']] for x in events],'indexed':True},
               {'channel':'p3r1meter/cfl/g-status','expect':['ready' if complete else 'pending']},
               {'channel':'p3r1meter/cfl/g-refused','expect':[]}]
        cs=checks('positive') if complete else [spec(ch,[]) for ch in ('observation','guard','product-completed','terminal','retirement')]
        write_case(name,scenario.build(events,program('positive')),cs+extra)
    for row in (APP/'tests/dev1/native-cases.tsv').read_text().splitlines():
        n,w,_=row.split('\t')
        exp=[n,'h0','B0','BCD','B1','C1','D1'] if w=='Holds' else None
        d={'label':'dev1-'+n,'steps':[
            {'install':'CProofSlice','path':'../../theories/CProofSlice.theory','observation':PREFIX+'install','expect':'accepted'},
            {'path':f'../../tests/dev1/rho/{n}.rho','observation':'p3r1meter-dev1-proof-observed','expect':exp,'min_guard_records':1}]}
        (DEST/('dev1-'+n+'.json')).write_text(json.dumps(d,indent=2)+'\n')
    print(f'{len(names)+2} assembled source candidates plus 12 exact Dev1 probe manifests; expected-only, native runner required')
if __name__=='__main__': main()
