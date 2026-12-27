"""Single-variable R03 diagnostics from preserved R02 monolithic G source.
All expected observations are harness assertions, not actor input. 2/3 events
are exact source-indexed inputs; removing proof continuation isolates G only.
"""
import json
from pathlib import Path
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
D=ROOT/'assembly/generated'
S=D/'g-positive.rho'
def need(ok,msg):
    if not ok: raise ValueError(msg)
need(sha256(S.read_bytes()).hexdigest()=='a497cb06b5de1b259706f67dab008b047b5c4b9b7b4372999b538aa961db7d81','exact frozen G source')
projection=json.loads((ROOT/'protocol/generated/scenario-inputs.json').read_text())['projection']
need([e['index'] for e in projection]==[1,13,19,25,37,50],'projection')
base=S.read_text()
lines=base.splitlines(keepends=True)
chain=[i for i,s in enumerate(lines) if s.startswith('  deliver!(1,')]
need(len(chain)==1,'chain')
idx=chain[0]
boundary='  // A real application receive enables the checked witness invocation, not a source-order oracle.'
need(base.count(boundary)==1,'proof boundary')
def q(x): return json.dumps(x,separators=(',',':'))
def chain_for(events,ack_observe=False,finish=True):
    tail='finish!(true)' if finish else 'Nil'
    for j,e in reversed(list(enumerate(events))):
        args=','.join(q(e[k]) for k in ('index','kind','actor','body','author','depth','parents'))
        # For instrumentation only, observe received ack (actual bound value).
        if ack_observe:
            tail=f'deliver!({args},*ack{j}) | for (@ack <- ack{j}) {{ @"p3r1meter/r03/ack"!([{e["index"]},ack]) | {tail} }}'
        else:
            tail=f'deliver!({args},*ack{j}) | for (_ <- ack{j}) {{ {tail} }}'
    return '  '+tail+' |\n'
install=json.loads((D/'g-positive.json').read_text())['steps'][0]
install={**install,'path':'../../theories/CProofSlice.theory'}
hashes=['3ca414f90c1e7e0c512027886645ad5339e5898151252ddf8d01605b29d6599a']
def emit(n,kind,remove_proof=False,instrument=False,single_list=False,finish=True):
    es=projection[:n]
    cur=''.join(lines[:idx])+chain_for(es,instrument,finish)+''.join(lines[idx+1:])
    if remove_proof:
        cur=cur.split(boundary)[0].rstrip()
        need(cur.endswith('|'),'prefix boundary')
        cur=cur[:-1]+'\n}\n'
    if instrument:
        # Read actual values at consume and advance, not hypothesized ones.
        needle='    for (@b0,@c0,@d0,@b1,@c1,@d1,@started <- state) {\n      match body {'
        need(cur.count(needle)==1,'delivery receive')
        cur=cur.replace(needle,'    for (@b0,@c0,@d0,@b1,@c1,@d1,@started <- state) {\n      @"p3r1meter/r03/entrance"!([idx,kind,actor,body,author,depth,parents,[b0,c0,d0,b1,c1,d1,started]]) |\n      match body {')
        # actual state at final successful read; no prescribed transition.
        needle='      state!(b0,c0,d0,b1,c1,d1,started) |\n      if (started)'
        need(cur.count(needle)==1,'finish receive')
        cur=cur.replace(needle,'      state!(b0,c0,d0,b1,c1,d1,started) |\n      @"p3r1meter/r03/final-state"!([b0,c0,d0,b1,c1,d1,started]) |\n      if (started)')
    if single_list:
        # same state fields but carried as one ground list, not 7-arity tuple.
        import re
        cur=re.sub(r'state!\(([^()]+)\)',r'state!([\1])',cur)
        cur=cur.replace('@b0,@c0,@d0,@b1,@c1,@d1,@started <- state','@[b0,c0,d0,b1,c1,d1,started] <- state')
    name=f'g-{n}-{kind}'
    (OUT/(name+'.rho')).write_text(cur)
    checks=[
        {'channel':'p3r1meter/cfl/g-accepted','expect':[[e['index'],e['body']] for e in es],'indexed':True},
        {'channel':'p3r1meter/cfl/g-status','expect':['pending'] if finish else []},
        {'channel':'p3r1meter/cfl/g-refused','expect':[]},
    ]
    if instrument:
        checks += [
          {'channel':'p3r1meter/r03/ack','expect':[[e['index'],True] for e in es],'indexed':True},
          {'channel':'p3r1meter/r03/entrance','expect':[[e['index'],e['kind'],e['actor'],e['body'],e['author'],e['depth'],e['parents'],[p<j for p in range(7)]] for j,e in enumerate(es)],'indexed':True},
          {'channel':'p3r1meter/r03/final-state','expect':[[p<n for p in range(7)]] if finish else []},
        ]
    step={'path':name+'.rho','observations':checks,'inspect_hot_hashes':hashes}
    # use same seed 2 as baseline by retaining install even if unused
    (OUT/(name+'.json')).write_text(json.dumps({'label':name,'steps':[install,step]},indent=2)+'\n')
for n in (2,3):
    emit(n,'exact')
    emit(n,'no-proof',remove_proof=True)
    emit(n,'instrumented',remove_proof=True,instrument=True)
    emit(n,'list',remove_proof=True,single_list=True)
    emit(n,'ack-only',remove_proof=True,instrument=True,finish=False)
