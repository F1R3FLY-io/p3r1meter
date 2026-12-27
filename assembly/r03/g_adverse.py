"""Actual negative deliveries and recovery against frozen historical G actor.
The expected manifest and transition predicates are not changed; each adverse
case inserts a single request into the exact accepted sequence. Actual ACK
values are observed by each source-created reply continuation.
"""
from pathlib import Path
import json
from copy import deepcopy
from hashlib import sha256
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
G=D.parent/'generated'
original=G/'g-positive.rho'
if sha256(original.read_bytes()).hexdigest()!='a497cb06b5de1b259706f67dab008b047b5c4b9b7b4372999b538aa961db7d81': raise ValueError('baseline changed')
base=original.read_text()
projection=json.loads((ROOT/'protocol/generated/scenario-inputs.json').read_text())['projection']
if [e['index'] for e in projection]!=[1,13,19,25,37,50]:raise ValueError('projection')
def q(x):return json.dumps(x,separators=(',',':'))
def mutant(i,k,v):
    return {**projection[i],k:v}
def emit(label,events,acks,refused):
    tail='finish!(true)'
    for j,e in reversed(list(enumerate(events))):
        args=','.join(q(e[k]) for k in ('index','kind','actor','body','author','depth','parents'))
        tail=f'deliver!({args},*ack{j}) | for (@ack <- ack{j}) {{ @"p3r1meter/r03/adverse-ack"!([{j},{e["index"]},ack]) | {tail} }}'
    lines=base.splitlines()
    ix=[i for i,l in enumerate(lines) if l.startswith('  deliver!(1,')]
    if len(ix)!=1:raise ValueError('chain')
    lines[ix[0]]='  '+tail+' |'
    lines[1]='new deliver,state,advance,ready,finish,'+','.join(f'ack{j}' for j in range(len(events)))+' in {'
    name='g-adverse-'+label
    (D/(name+'.rho')).write_text('\n'.join(lines)+'\n')
    steps=json.loads((G/'g-positive.json').read_text())['steps']
    steps[1]['path']=name+'.rho'
    for c in steps[1]['observations']:
        if c['channel']=='p3r1meter/cfl/g-refused':c['expect']=refused
    steps[1]['observations'].append({'channel':'p3r1meter/r03/adverse-ack','expect':[[j,e['index'],acks[j]] for j,e in enumerate(events)],'indexed':True})
    (D/(name+'.json')).write_text(json.dumps(dict(label=name,lab_wallet_funds=10_000_000_000,steps=steps),indent=2)+'\n')
emit('duplicate',[projection[0]]+projection,[True]*7,[])
for label,i,k,v in [
    ('wrong-actor',1,'actor','A'),
    ('wrong-author',1,'author','B'),
    ('wrong-kind',1,'kind','G_CREATE_ACCEPT'),
    ('wrong-depth',3,'depth',2),
    ('wrong-parents',3,'parents',[]),
]:
    emit(label,projection[:i]+[mutant(i,k,v)]+projection[i:], [True]*i+[False]+[True]*(6-i),[projection[i]['index']])
emit('premature-child',[projection[3]]+projection,[False]+[True]*6,[projection[3]['index']])

# Historical explicit service: retain actual pending snapshot; deliver the
# exact last body and service only with the private readiness token.
delayed=json.loads((G/'g-service-delayed.json').read_text())
positive=json.loads((G/'g-service-positive.json').read_text())
steps=deepcopy(delayed['steps'][:-1])
last_delivery=deepcopy(positive['steps'][-3])
check=deepcopy(positive['steps'][-1])
for s in (last_delivery,check):
    for obs in s['observations']:
        if obs['channel']=='p3r1meter/cfl/g-status': obs['expect']=['pending']
steps.extend([last_delivery,check])
for step in steps:
    if not step.get('install'):step['path']='../generated/'+step['path']
(D/'g-resume-after-pending.json').write_text(json.dumps(dict(label='g-resume-after-pending',lab_wallet_funds=10_000_000_000,steps=steps),indent=2)+'\n')
