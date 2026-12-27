"""R03 focused native source/manifest candidates. No native execution here.

Only exact latest Dev1 fixed projection, Dev3 prefix producer and Dev4 staged
service baseline are admitted. All previous R02 artifacts remain unchanged.
The driver supplies grants/real input delivery only, never derived observations.
"""
from pathlib import Path
import argparse, copy, hashlib, json, sys
import prepare as p

DEST=p.ROOT/'r03'
D1='00b03d28bdf8abc384348f4dc460871ff80c92a1'
D3='ed70cd25051392e14eeb42bdd226e08ff0a96e3f'
D4='4836b7f9f63c7e388b4cee9886626f91a93328cd'
R03='p3r1meter/cfl-r03/'
CHECK=R03+'check'
RETRY=R03+'retry-service'
D4_PATH='../../assembly/generated/'
D3_PATH='../../scenarios/native-prefix/generated/'
RHO_HASH={
  'complete':'1f180a90d82dc7b326d5007a65d1d0f3c70c49d743497eed3208203e4013b98a',
  'delayed':'8f81734ea8bd889735750a49fee90073c2a66e863fcbf55f8b19ec0b20b0caef',
}
JSON_HASH={
  'complete':'69ee83c84902061581fc717e74821ec77c507095a020775eff307b56d7df77a3',
  'delayed':'e8823285271b6d2ce00c6d1a09dc2c4ea6ff76e31ee097e006795b80229b4f62'
}
D4_HASH={'positive.rho':'9099d70fbe0f4c4f7b402593bc7aea0062b21277b552ea5116dbd68ec296f8c4',
         'g-service-init.rho':'9d2a931c3d2c0c1efb3bbff369f47e809b130dff26a28d3d48c0629ec6950898',
         'g-service-positive.json':'21f75fea738ffac82d08c912ecbe3bf687c46b29af568cfa649cdc999e34bb89',
         'g-service-delayed.json':'5c866ca751fb4f94739c64da9557363693f56fb49581c8125fa5f9d3c6015dd6'}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read_exact(path,digest):
    p.need(sha(path)==digest,'input identity '+str(path))
    return path.read_text()
def q(x):return p.q(x)
def load_plan(dev1):
    dev1=Path(dev1).resolve()
    pins=dict(p.EXPECTED_INPUT_SHA,**{'adapters/dev1/bridge.py':'eb54b49163e81ced5f0e40d97f3f00d0e26d945536f5d4b7761826ad0964c1a3'})
    for name,dig in pins.items():read_exact(dev1/name,dig)
    sys.path.insert(0,str(dev1/'adapters/dev1'))
    import bridge,reference
    p.need(Path(bridge.__file__).resolve().parent==dev1/'adapters/dev1','strict projection import')
    p.need(Path(reference.__file__).resolve().parent==dev1/'adapters/dev1','reference import')
    c,ids=bridge.load_fixture()
    manifest,results,outer,allgoal,goals=bridge.positive(c,ids)
    shared=json.loads((dev1/'tests/dev1/shared-bcd.json').read_text())
    leaves=[bridge.native_leaf(c,x,g,r) for x,g,r in zip(results,goals,bridge.FIXED_PROOF_REFS)]
    p.need(c.digest==shared['tableDigest']==p.TABLE and leaves==[x['nativeLeaf'] for x in shared['leaves']],'exact strict projection')
    p.need([reference.val(x.proof.record) for x in results]==p.PROOFS,'actual fixed proof refs')
    return dict(dev1=dev1,shared=shared,leaves=leaves,allterm=c.raw['201'],oneterm=c.raw['202'],manifest=c.raw['207'],
        slots=[c.raw[str(x)] for x in (200,199,198)],c=c,ids=ids,bridge=bridge,reference=reference,table=p.TABLE)
def save(name,text,out):
    out.mkdir(exist_ok=True,parents=True)
    (out/name).write_text(text)
def write(name,steps,out):save(name+'.json',json.dumps({'label':'dev2-r03-'+name,'steps':steps},indent=2)+'\n',out)
def install():
    return {'install':'CProofSlice','path':'../../theories/CProofSlice.theory','observation':R03+'install','expect':{'accepted':p.THEORY_ID}}
def spec(ch,vals,indexed=False):return dict(channel=ch,expect=vals,indexed=indexed)
def step(path,checks,prior=()):
    return dict(path=path,observations=checks,snapshot_observations=list(prior))
def qualify(source,tag):return source.replace(p.PREFIX,R03+tag+'/')
def remap(checks,tag):return [dict(o,channel=R03+tag+'/'+o['channel'].removeprefix(p.PREFIX)) for o in checks]
def attempt_specs(plan,inv,tag,success,completed,diagnostic=None,retained=False):
    sc=p.scope(plan,inv);job=p.logical_job(plan)
    vals={
        'observation':[[sc,84,0,'BCD',0,206,202,1]] if success else [],
        'guard':[[sc,inv,'checked','h0','B0','BCD','B1','C1','D1']] if completed else [],
        'product-completed':[[sc,inv,'All','BCD',133,201]] if completed else [],
        'terminal':[], 'retained':[[job,sc,inv,'Rejected']] if retained else [],
        'diagnostic':[[sc,inv,diagnostic]] if diagnostic else [],
        'retirement':[], 'discharged':[[job,sc,inv]] if success else [],
    }
    return [spec(R03+tag+'/'+k,v) for k,v in vals.items()]
def empty(checks):return [dict(x,expect=[]) for x in checks]
def service_bind(plan):
    # Independent expected scope + the actual Dev3 readyB fourteen captured
    # fields and separate local service. None of them provided by the service.
    # Projection is a finite lookup of prechecked AP paths only AFTER native
    # validation of actual B's admitted graph IDs/scan. Not arbitrary AP search.
    fields=['profile','domain','tableId','context','targetId','prior','gen','stageId','scan','anchorId','provedB','provedC','provedD','snapshot']
    bound=','.join('@'+x for x in fields)
    domain=plan['shared']['scope']['domain']
    conditions=f'profile == "C" and domain == {q(domain)} and tableId == {q(p.TABLE)} and context == 84 and targetId == 0 and prior == "genesis" and gen == 0 and stageId == 0 and scan == 19 and anchorId == 0 and provedB == 10 and provedC == 11 and provedD == 12 and snapshot == [0,1,2,10,11,12]'
    inv='B.scan19.check0'
    sc=p.scope(plan,inv);job=p.logical_job(plan)
    proof=qualify(p.attempt(plan,'positive',inv,body_expressions=['provedB','provedC','provedD']),'G-proof')
    return f'''  for ({bound} <- readyB & @owner,@kind,@sourceScan <- @"{CHECK}") {{
    if (owner == "B" and kind == "acquire.check" and sourceScan == 19 and {conditions}) {{
      @"{R03}snapshot-consumed"!([profile,domain,tableId,context,targetId,prior,gen,stageId,scan,anchorId,provedB,provedC,provedD,snapshot,{q(sc)},{q(inv)},{q(p.THEORY_ID)}]) |
      new needed,retrySignal in {{
        needed!({q(job)}) |
        {proof}
      }}
    }} else {{ @"{R03}snapshot-rejected"!([owner,sourceScan,scan]) }}
  }}'''
def g_bridge(plan,dev3,out):
    base=Path(dev3)/'scenarios/native-prefix/generated'
    save('check-service.rho',f'@"{CHECK}"!("B","acquire.check",19)\n',out)
    for name in ('complete','delayed'):
        label='g-actual-prefix-'+name
        src=read_exact(base/(label+'.rho'),RHO_HASH[name])
        original=json.loads(read_exact(base/(label+'.json'),JSON_HASH[name]))
        p.need(src.endswith('\n}\n') and src.count('send')>0 and src.count('readyB!(')==(2 if name=='complete' else 1),'exact bounded producer shape')
        # Same Dev3 literal byte sequence, only append consumer in the same
        # lexical scope. Their original graph messages remain unmodified.
        src=src[:-3]+' |\n'+service_bind(plan)+'\n}\n'
        path='readyB-'+name+'.rho';save(path,src,out)
        previous=original['steps'][1]['observations']
        proof=attempt_specs(plan,'B.scan19.check0','G-proof',True,True)
        snap=['C',plan['shared']['scope']['domain'],p.TABLE,84,0,'genesis',0,0,19,0,10,11,12,[0,1,2,10,11,12],p.scope(plan,'B.scan19.check0'),'B.scan19.check0',p.THEORY_ID]
        extras=[spec(R03+'snapshot-consumed',[snap]),spec(R03+'snapshot-rejected',[])]+proof
        initial=previous+empty(extras)
        after=previous+(extras if name=='complete' else empty(extras))
        steps=[install(),step(path,initial),step('check-service.rho',after,[x['channel'] for x in initial])]
        write('readyB-'+name,steps,out)
        if name=='complete':
            # A duplicate grant after one actual terminal must not create
            # another proof observation or discharge.
            write('readyB-duplicate-service',steps+[step('check-service.rho',after,[x['channel'] for x in after])],out)
    # Malformed private ready producer test: mutate ONLY the actual scan's
    # emitted scope context. Never inject a substitute snapshot directly.
    base_src=(out/'readyB-complete.rho').read_text()
    marker='readyB!("C",'+q(plan['shared']['scope']['domain'])+','+q(p.TABLE)+',84,0,"genesis",0,0,19,'
    p.need(base_src.count(marker)==1,'actual complete producer marker')
    mutated=base_src.replace(marker,marker.replace(',84,0,',',128,0,'),1)
    save('readyB-wrong-context.rho',mutated,out)
    base_manifest=json.loads((out/'readyB-complete.json').read_text())['steps']
    base_manifest[1]['path']='readyB-wrong-context.rho'
    for o in base_manifest[2]['observations']:
        if o['channel'].startswith(R03):o['expect']=[['B',19,19]] if o['channel']==R03+'snapshot-rejected' else []
    write('readyB-wrong-context',base_manifest,out)
def retry(plan,out):
    j=p.logical_job(plan);first='B.reject0';second='B.retry1';sc=p.scope(plan,first)
    f=qualify(p.attempt(plan,'forged-after-registration',first,reject_retry=True),'reject-attempt')
    s=qualify(p.attempt(plan,'positive',second),'retry-attempt')
    # Retired physical continuation cannot be reused; independently check an
    # actual private rejection signal and actual retained job at service.
    source=f'''new needed,retrySignal in {{
      needed!({q(j)}) |
      {f} |
      for (@retained,@retiredScope,@retiredInv,@reason <- retrySignal &
           @job <- needed & @owner,@kind <- @"{RETRY}") {{
        if (retained == {q(j)} and job == retained and retiredScope == {q(sc)} and retiredInv == {q(first)} and reason == "Rejected" and owner == "B" and kind == "retry") {{
          needed!(job) | @"{R03}retry-dispatched"!([job,retiredScope,retiredInv,{q(second)}]) |
          {s}
        }} else {{ needed!(job) | @"{R03}retry-rejected"!(owner) }}
      }}
    }}
'''
    save('retry-after-reject-init.rho',source,out)
    save('retry-grant.rho',f'@"{RETRY}"!("B","retry")\n',out)
    a=attempt_specs(plan,first,'reject-attempt',False,True,'product-rejected',True)
    b=attempt_specs(plan,second,'retry-attempt',True,True)
    end=[spec(R03+'retry-dispatched',[[j,sc,first,second]]),spec(R03+'retry-rejected',[])]
    c=a+empty(b+end);d=a+b+end
    steps=[install(),step('retry-after-reject-init.rho',c),step('retry-grant.rho',d,[x['channel'] for x in c])]
    write('retry-after-reject',steps,out)
    write('retry-after-reject-duplicate-grant',steps+[step('retry-grant.rho',d,[x['channel'] for x in d])],out)
    # Independent first equality experiment uses actual fresh names.
    src=p.program(plan,'seal-probe')
    save('seal-probe.rho',src,out);write('seal-probe',[install(),step('seal-probe.rho',p.expectations(plan,'seal-probe'))],out)
def historical(dev4,out):
    """Reuse exact measured Dev4 source; do not alter baseline expectations."""
    gen=Path(dev4)/'assembly/generated'
    for n,d in D4_HASH.items():read_exact(gen/n,d)
    positive=json.loads((gen/'g-service-positive.json').read_text())['steps']
    delayed=json.loads((gen/'g-service-delayed.json').read_text())['steps']
    # Relocate known exact source paths; never copy or overwrite Dev4 inputs.
    def rel(s):
        s=copy.deepcopy(s)
        if 'install' in s:return install()
        s['path']=D4_PATH+s['path'];return s
    orig=[rel(x) for x in positive]
    delay=[rel(x) for x in delayed]
    # Mutate one actual external input (new source index and private reply
    # observation label); the unchanged actor decides whether to admit.
    def mutation(label,source_idx,new_idx,changes,after,accepted):
        base=(gen/f'g-boundary-deliver-{source_idx}.rho').read_text()
        a=base.index('!(')+2; b=base.rindex(')')
        vals=json.loads('['+base[a:b]+']')
        vals[0]=new_idx; vals[-1]='p3r1meter/g-boundary/ack/'+str(new_idx)
        for i,v in changes.items():vals[i]=v
        name='historical-'+label+'.rho';save(name,base[:a]+','.join(map(q,vals))+base[b:],out)
        obs=copy.deepcopy(orig[after]['observations'])
        obs=[x for x in obs if '/ack/' not in x['channel']]
        for o in obs:
            if o['channel']=='p3r1meter/cfl/g-refused' and not accepted:o.update(expect=[new_idx])
        obs.append(spec(vals[-1],[accepted]))
        mut=step(name,obs,orig[after]['snapshot_observations'])
        tail=copy.deepcopy(orig[after+1:])
        if not accepted:
            for s in tail:
                for o in s.get('observations',[]):
                    if o['channel']=='p3r1meter/cfl/g-refused':o['expect']=[new_idx]
        write('historical-'+label,orig[:after+1]+[mut]+tail,out)
    mutation('duplicate',13,113,{},3,True)
    mutation('wrong-actor',13,113,{2:'C'},2,False)
    mutation('wrong-author',13,113,{4:'D'},2,False)
    mutation('wrong-depth',13,113,{5:1},2,False)
    mutation('wrong-parents',25,125,{6:[]},4,False)
    mutation('child-before-roots',25,125,{},2,False)
    # Test late D1 with NO already-pending check: retain actual pending
    # status from finish and service only after actual sixth acquisition.
    # The historical finish is one-shot; do not invent a second status.
    before=delay[:-1]
    late=copy.deepcopy(orig[7])
    p.need(late['path'].endswith('deliver-50.rho'),'exact late delivery index')
    final=copy.deepcopy(orig[-1])
    for s in (late,final):
        for o in s['observations']:
            if o['channel']=='p3r1meter/cfl/g-status':o['expect']=['pending']
    write('historical-delayed-resume',before+[late,final],out)
def two_delivery_probes(dev3,out):
    # Reuse Dev3's proof-free exact variants; change only third driver
    # release into finish at two. State/receive pattern/advance are identical.
    gen=Path(dev3)/'scenarios/native-prefix/generated'
    for variant,dig in [('persistent-advance','a2ac2ec4ab634eaa1dd4d52251093c639374deb2618a67ace10a24c3a33f86b9'),('inline-advance','64195c878949e3d2936fc994be684dc48a29f94197c33c022dd736437dea5b13')]:
        label='probe-'+variant
        src=read_exact(gen/(label+'.rho'),dig)
        marker='deliver!(3,*ack3) | for (_ <- ack3) { finish!(true) }'
        p.need(src.count(marker)==1 and src.count('final"!([3,')==1,'exact paired two/three probe')
        src=src.replace(marker,'finish!(true)').replace('final"!([3,','final"!([2,')
        name=label+'-two'
        save(name+'.rho',src,out)
        json_pins={'persistent-advance':'ce378bf4ad250d4d731023a5c54252c303bbeab6676da32f6f7d57ada46f1ffb','inline-advance':'8a893379cbd52d8e8102a5579a772441d745313b1ee99579ad82477e29631b0b'}
        d=json.loads(read_exact(gen/(label+'.json'),json_pins[variant]))['steps'][0]['observations']
        for o in d:
            if o['channel'].endswith('/final'):o['expect']=[[2,True,True,False,False,False,False,False]]
            else:o['expect']=o['expect'][:2]
        write(name,[step(name+'.rho',d)],out)

def main():
    ap=argparse.ArgumentParser()
    root=p.ROOT.parent
    ap.add_argument('--dev1-root',type=Path,default=root);ap.add_argument('--dev3-root',type=Path,default=root);ap.add_argument('--dev4-root',type=Path,default=root);ap.add_argument('--out',type=Path,default=DEST)
    args=ap.parse_args();plan=load_plan(args.dev1_root)
    g_bridge(plan,args.dev3_root,args.out);retry(plan,args.out);historical(args.dev4_root,args.out);two_delivery_probes(args.dev3_root,args.out)
    save('binding.json',json.dumps({'status':'EXPECTED_ONLY','dev1':D1,'dev3':D3,'dev4':D4,'theoryID':p.THEORY_ID,'table':p.TABLE,'job':p.logical_job(plan),
        'invocations':{x:p.scope(plan,x) for x in ('B.scan19.check0','B.reject0','B.retry1')},'sourceHashes':{'dev3Rho':RHO_HASH,'dev3Json':JSON_HASH,'dev4':D4_HASH}},indent=2)+'\n',args.out)
    print('16 focused candidate manifests; native NOT RUN; actual Dev4/IR results retained separately')
if __name__=='__main__':main()
