"""Source checks, not parser, runtime, guard, protocol or replay results."""
import argparse, json, re, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'adapter'))
import prepare_r03 as n
import prepare as p
from prepare import need
def main():
    ap=argparse.ArgumentParser()
    for label in ('dev1','dev3','dev4'):ap.add_argument('--'+label+'-root',type=Path,required=True)
    a=ap.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        t=Path(temp)
        subprocess.run([sys.executable,str(Path(n.__file__)), '--dev1-root',str(a.dev1_root.resolve()),'--dev3-root',str(a.dev3_root.resolve()),'--dev4-root',str(a.dev4_root.resolve()),'--out',str(t)],check=True)
        expected={x.name:x.read_bytes() for x in n.DEST.iterdir() if x.is_file()}
        actual={x.name:x.read_bytes() for x in t.iterdir() if x.is_file()}
        need(actual==expected,'deterministic bytes for all R03 artifacts')
    plan=n.load_plan(a.dev1_root)
    manifests={x.stem:json.loads(x.read_text()) for x in n.DEST.glob('*.json') if x.stem!='binding'}
    need(len(manifests)==16,'focused cases')
    for name,d in manifests.items():
        for s in d['steps']:
            path=s['path']
            if 'install' in s:
                need(path=='../../theories/CProofSlice.theory' and s['expect']=={'accepted':p.THEORY_ID},'actual installed-ID expectation '+name)
                need((a.dev1_root/'theories/CProofSlice.theory').is_file(),'exact input source')
                continue
            if path.startswith(n.D4_PATH):target=a.dev4_root/'assembly/generated'/path.removeprefix(n.D4_PATH)
            else:target=n.DEST/path
            need(target.is_file(),'resolvable source '+path)
            obs=s['observations']
            need(len({x['channel'] for x in obs})==len(obs),'no duplicate observation channels '+name)
            need(all(x in {o['channel'] for o in obs} for x in s.get('snapshot_observations',[])),'exact per-step observed channels')
            text=target.read_text()
            need('&&' not in text and ' || ' not in text,'pinned Rho Boolean syntax')
            need(all(len(term.encode())<=256 for term in re.findall(r'CProofSlice:[A-Za-z]+`([^`]+)`',text)),'written template size')
    source=(n.DEST/'readyB-complete.rho').read_text()
    original=(a.dev3_root/'scenarios/native-prefix/generated/g-actual-prefix-complete.rho').read_text()
    need(source.startswith(original[:-3]+' |\n'),'exact Dev3 unmodified worker/source bytes')
    need(' <- readyB & @owner,@kind,@sourceScan <- @"'+n.CHECK+'"' in source,'private actual ready + service')
    need('snapshot == [0,1,2,10,11,12]' in source and 'scan == 19' in source and 'context == 84' in source,'independent fixed scope')
    need(source.count('readyB!(')==original.count('readyB!('),'no fabricated private producer')
    for a0,body,ref,goal,leaf in zip('BCD',('provedB','provedC','provedD'),p.PROOFS,p.GOALS,plan['leaves']):
        need(f',{goal},{ref},{body},1,0)' in source and leaf in source,'actual captured IDs and exact checked leaf projection')
    need(source.count('<||>')==4 and 'go(ng(h0,B,ABCD,pos,t,B0),BCD,d0,d1,${b},${c},${d})' in source,'native guard from captured typed leaves')
    wrong=(n.DEST/'readyB-wrong-context.rho').read_text()
    need(len(wrong)==len(source)+1 and wrong.replace(',128,0,"genesis",0,0,19,',',84,0,"genesis",0,0,19,',1)==source,'one actual producer context corruption')
    for label in ('readyB-delayed','readyB-wrong-context'):
        obs=manifests[label]['steps'][-1]['observations']
        need(all(not x['expect'] for x in obs if '/G-proof/' in x['channel']),'no W or forged proof on absent/misbound '+label)
    retry=(n.DEST/'retry-after-reject-init.rho').read_text()
    job=p.logical_job(plan)
    need(retry.count(f'needed!("{job}")')==1,'one initial job allocation')
    need('retrySignal!(retainedJob,rscope,rinv,"Rejected")' in retry and 'needed!(retainedJob)' in retry and '@job <- needed & @owner,@kind' in retry,'actual retention/dispatch')
    need('rseal == offeredSeal' in retry and retry.count('rphase == "verified"')==2,'private checked terminal paths')
    need(p.scope(plan,'B.reject0')!=p.scope(plan,'B.retry1'),'distinct physical scopes same job')
    for name in ('retry-after-reject','retry-after-reject-duplicate-grant'):
        d=manifests[name]
        for idx,s in enumerate(d['steps'][1:],1):
            observed={o['channel']:o['expect'] for o in s['observations']}
            need(observed[n.R03+'reject-attempt/discharged']==[],'no erroneous first discharge')
            need(len(observed[n.R03+'retry-attempt/discharged'])==(0 if idx==1 else 1),'only single exact retry discharge expected')
    # Historical test stages deliberately reuse exact measured source, not
    # newly generated G actor. Late D1 follows actual pending observation.
    resume=manifests['historical-delayed-resume']['steps']
    need(resume[-3]['path'].endswith('finish.rho') and resume[-2]['path'].endswith('deliver-50.rho') and resume[-1]['path'].endswith('check.rho'),'separate late arrival then service')
    for k,d in sorted(manifests.items()):
        print(k,len(d['steps']),'steps EXPECTED_ONLY')
    print('PASS: 16 manifests; deterministic source bytes, exact scope/input provenance, staged assertions; native NOT RUN')
if __name__=='__main__':main()
