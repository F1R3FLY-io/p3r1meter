"""Re-express the *same* historical G prefix as isolated native boundary calls.
No scheduler model, no injected checked result, no modification to the originals.
The actual Rho actor alone owns state, advances readiness, and runs the guard.
The manifests check cumulative source-indexed observations; they are not inputs.
This is not the Dev3 67/37-step four-identity experiment.
"""
import json
from pathlib import Path
from hashlib import sha256
APP = Path(__file__).resolve().parents[1]
D = APP / 'assembly/generated'
P = 'p3r1meter/g-boundary/'
source = APP / 'protocol/fixtures/dev3-r01-events.json'
def need(ok, why):
    if not ok: raise ValueError(why)
need(sha256(source.read_bytes()).hexdigest() == '49dcb7ba5e5d7e6dcb56b50c11cd74be41a0d3ca0b9e469167341a0d69f176c1', 'historical source digest')
projection = json.loads((APP/'protocol/generated/scenario-inputs.json').read_text())['projection']
need([e['index'] for e in projection] == [1,13,19,25,37,50], 'exact input indices')
def q(x): return json.dumps(x,separators=(',',':'))
# Preserve source and all actual transition predicates. Replace only
# transport from same-deploy ack chain with explicit boundary calls.
rho = (D/'g-positive.rho').read_text()
lines = rho.splitlines()
need(lines[1].startswith('new deliver,state,advance,ready,finish,ack0,'), 'historical transport')
lines[1] = 'new state,advance,ready in {'
found = [i for i,l in enumerate(lines) if l.startswith('  deliver!(1,')]
need(len(found)==1, 'exact original transport chain')
lines.pop(found[0])
for old,new in [('contract deliver(',f'contract @"{P}deliver"('),('for (_ <- finish)',f'for (_ <- @"{P}finish")')]:
    need(sum(l.count(old) for l in lines)==1, 'one boundary replacement')
    lines = [l.replace(old,new) for l in lines]
(D/'g-boundary-init.rho').write_text('\n'.join(lines)+'\n')
positive = json.loads((D/'g-positive.json').read_text())
checks = positive['steps'][1]['observations']
gch='p3r1meter/cfl/g-accepted'
status='p3r1meter/cfl/g-status'
def step(path,n,finish=False,ack=None):
    observations=[]
    for check in checks:
        c=check['channel']
        if c==gch: vals=[[e['index'],e['body']] for e in projection[:n]]
        elif c==status: vals=['ready' if n==6 else 'pending'] if finish else []
        else: vals=check['expect'] if n==6 else []
        observations.append({**check,'expect':vals})
    if ack is not None: observations.append({'channel':ack,'expect':[True]})
    return {'path':path,'observations':observations,'snapshot_observations':[c['channel'] for c in checks]}
for e in projection:
    n=e['index']; ack=P+'ack/'+str(n)
    fields=','.join(q(e[k]) for k in ('index','kind','actor','body','author','depth','parents'))
    (D/f'g-boundary-deliver-{n}.rho').write_text(f'@"{P}deliver"!({fields},{q(ack)})\n')
(D/'g-boundary-finish.rho').write_text(f'@"{P}finish"!(true)\n')
for n,label in [(6,'positive'),(5,'delayed')]:
    steps=[positive['steps'][0],step('g-boundary-init.rho',0)]
    for i,e in enumerate(projection[:n],1):
        steps.append(step(f'g-boundary-deliver-{e["index"]}.rho',i,ack=P+'ack/'+str(e['index'])))
    steps.append(step('g-boundary-finish.rho',n,finish=True))
    (D/f'g-boundary-{label}.json').write_text(json.dumps({'label':f'g-boundary-{label}','steps':steps},indent=2)+'\n')


# Separately service the acquisition-enabled proof job. This is a boundary
# request only: the actual producer still must have emitted the private ready
# token. With no ready, even a requested check cannot run. Keep the immediate
# ready variant above, including its failed positive expectation.
init = (D/'g-boundary-init.rho').read_text()
need(init.count('for (_ <- ready)') == 1, 'one actual ready receive')
(D/'g-service-init.rho').write_text(init.replace('for (_ <- ready)',f'for (_ <- ready & _ <- @"{P}check")'))
(D/'g-service-check.rho').write_text(f'@"{P}check"!(true)\n')
for n,label in [(6,'positive'),(5,'delayed')]:
    d=json.loads((D/f'g-boundary-{label}.json').read_text())
    d['label']=f'g-service-{label}'
    d['steps'][1]['path']='g-service-init.rho'
    for s in d['steps'][1:]:
        for obs in s['observations']:
            if obs['channel'].startswith('p3r1meter/assembly/'):
                obs['expect']=[]
    d['steps'].append(step('g-service-check.rho',n,finish=True))
    (D/f'g-service-{label}.json').write_text(json.dumps(d,indent=2)+'\n')
