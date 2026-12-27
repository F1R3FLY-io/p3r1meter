"""Verify exact source/fixture provenance, deterministic generated candidates.
No Rho parsing, native rule, execution, scheduler, budget or replay claim.
"""
from pathlib import Path
import argparse, hashlib, json, re, sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'adapter'))
import prepare as p
import scenario as g

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--dev1-root',type=Path,required=True);a=ap.parse_args()
    plan=p.load_plan(a.dev1_root)
    print('8 exact Dev1 constituent SHA-256 checks PASS; authoritative table',plan['table'])
    print('Actual separately extended table',plan['adverse']['table'])
    for name,x in plan['adverse']['cases'].items():
        print('ordinary W',x['w'],'checked; strict manifest',x['manifest'],'refused:',x['reason'],name)
    print('Actual B0 reflexive projection',plan['adverse']['reflexiveLeaf'])
    def check(name,source,checks):
        p.need(source==(p.DEST/(name+'.rho')).read_text(),'source generation mismatch '+name)
        data=json.loads((p.DEST/(name+'.json')).read_text())
        p.need(data['steps'][0]['path']=='../../theories/CProofSlice.theory' and data['steps'][0]['expect']=={'accepted':p.THEORY_ID},'exact installed identity '+name)
        p.need(data['steps'][1]['observations']==checks,'manifest mismatch '+name)
        p.need(not re.search(r'CProofSlice:Rec`(?:slot\([0-9]|one\(r\([0-9]+\),[0-9])',source),'old numeric keys '+name)
        p.need('&&' not in source and not re.search(r'\s\|\|\s',source),'wrong pinned boolean syntax '+name)
        # Source metrics: literal/written template bytes only, not native fills.
        bodies=re.findall(r'CProofSlice:[A-Za-z]+`([^`]+)`',source)
        p.need(all(len(x.encode())<=256 for x in bodies),'written body cap '+name)
        return len(source.encode()),max([len(x.encode()) for x in bodies],default=0)
    for n in p.ALL_CASES:
        check(n,p.program(plan,n),p.expectations(plan,n))
    # Exact source relationships, not native effects or a new proof model.
    positive=(p.DEST/'positive.rho').read_text()
    p.need(positive.count('<||>')==4 and 'go(ng(h0,B,ABCD,pos,t,B0),BCD,d0,d1,${b},${c},${d})' in positive,'actual three terms feed guard')
    p.need('rseal == offeredSeal' in positive and 'rphase == "completed"' in positive,'private result provenance')
    p.need('rphase == "verified"' in positive and '@job <- needed' in positive,'only strict terminal consumes logical job')
    forged=(p.DEST/'forged-after-registration.rho').read_text()
    p.need('allTerm!' in forged and ',*fakeSeal)' in forged and 'rseal == offeredSeal' in forged,'same-scope forged post-completion')
    p.need('needed!(required)' in (p.DEST/'retry-refused.rho').read_text(),'retain/retry actual token in source')
    reflexive=(p.DEST/'reflexive.rho').read_text()
    p.need(plan['adverse']['reflexiveLeaf'] in reflexive and '134,2003,0,0,0' in reflexive,'genuine B0 proof binding not old AP ref')
    for name,es in [('g-positive-one-shot',g.events),('g-delayed-one-shot',g.events[:-1]),('g-duplicate-one-shot',g.events[:2]+[g.events[1]]+g.events[2:]),('g-state-probe',g.events[:3]),('g-state-duplicate-probe',g.events[:2]+[g.events[1]]+g.events[2:3])]:
        file=p.DEST/(name+'.rho');actual=file.read_text()
        proof='Nil' if name.startswith('g-state') else p.program(plan,'positive')
        p.need(actual==g.build(es,proof),'one-shot source '+name)
        p.need('contract deliver' not in actual and 'contract advance' not in actual,'no persistent reused state')
        p.need(all(f'<- state{i}' in actual for i in range(len(es)+1)),'actual state consumption '+name)
        p.need(actual.count('@"p3r1meter/cfl/g-accepted"')==len(es)*6,'generic checks at each stage')
        print(name,len(es),'actual input occurrences; source bytes',len(actual.encode()),'EXPECTED_ONLY')
    install=(p.DEST/'install.rho').read_text()
    hexsrc=re.search(r'"([0-9a-f]+)"\.hexToBytes',install).group(1)
    p.need(hashlib.sha256(bytes.fromhex(hexsrc)).hexdigest()==p.THEORY_SHA,'actual authoritative install source')
    print('source candidates',len(p.ALL_CASES)+5,'max written template/manifest checks PASS; native NOT RUN')
    for n in ('positive','reflexive','forged-after-registration','retry-refused'):
        x=check(n,p.program(plan,n),p.expectations(plan,n))
        print(n,'source_bytes',x[0],'max_written_term_bytes',x[1])
if __name__=='__main__':main()
