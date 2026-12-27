"""Project only the B observer's six actual G inputs from Dev3 R01.
This is a finite synthetic acquisition projection, not an S/D/I state machine.
No CHECKED_COMMIT, SLOT_OK, PROOF_OK or other derived event is used as an input.
The native actor, not this projector, advances readiness and invokes CFL.
"""
from prepare_r01 import ROOT,F,GEN,cases,specialize,q,need
import json
source=json.loads((F/'dev3-r01-events.json').read_text())['positive']
labels=source['labels']
targets=('B0','C0','D0','B1','C1','D1')
names={v:k for k,v in labels.items() if v in targets}
need(set(names)==set(targets),'exact six symbolic identities')
created={e['body']:e for e in source['events'] if e['kind']=='G_CREATE_ACCEPT' and labels.get(e['body']) in targets}
roots=sorted(names[x] for x in targets[:3])
# Project actual trace source records and synthetic body metadata only.
events=[]
for e in source['events']:
    if e['actor']!='B' or e['kind'] not in ('G_CREATE_ACCEPT','G_ARRIVE') or e.get('body') not in created:continue
    x=created[e['body']]
    need(x['event']<=e['event'],'actual origin earlier than arrival')
    events.append(dict(index=e['event'],kind=e['kind'],actor=e['actor'],body=e['body'],author=x['actor'],depth=x['depth'],parents=x['parents']))
need([labels[e['body']] for e in events]==list(targets),'exact original acquisition sequence')
# Expose literal source/event provenance; delayed variant is an explicitly truncated prefix.
(GEN/'scenario-inputs.json').write_text(json.dumps({'source':'Dev3 R01 positive','projection':events,'delayed_prefix':len(events)-1,'mapping':{names[v]:i for v,i in zip(targets,[0,1,2,10,11,12])}},indent=2)+'\n')

def build(es,program):
    statevars=['b0','c0','d0','b1','c1','d1','started']
    body_branches=[]
    for i,name in enumerate(targets):
        ar=name[0]; d=int(name[1]); kind='G_CREATE_ACCEPT' if ar=='B' else 'G_ARRIVE'
        vals=statevars.copy();vals[i]='true'
        conditions=f'actor == "B" && author == "{ar}" && kind == "{kind}" && depth == {d} && parents == {q(roots if d else [])}'
        if d:conditions+=' && b0 && c0 && d0'
        body_branches.append(f'''      {q(names[name])} => {{
        if ({conditions}) {{
          if ({statevars[i]} == false) {{
            @"p3r1meter/cfl/g-accepted"!([idx,body]) | advance!({','.join(vals)},*reply)
          }} else {{ state!({','.join(statevars)}) | reply!(true) }}
        }} else {{ state!({','.join(statevars)}) | @"p3r1meter/cfl/g-refused"!(idx) | reply!(false) }}
      }}''')
    branches='\n'.join(body_branches)
    branch_state=','.join('@'+x for x in statevars)
    # Acknowledged event delivery, so the native actor's actual receive order is the trace order.
    tail='finish!(true)'
    for i,e in reversed(list(enumerate(es))):
        fields=','.join(q(e[k]) for k in ('index','kind','actor','body','author','depth','parents'))
        tail=f'deliver!({fields},*ack{i}) | for (_ <- ack{i}) {{ {tail} }}'
    acks=','.join('ack'+str(i) for i in range(len(es)))
    return f'''// Dev3 R01 finite positive G-prefix acquisition, one synthetic B observer.
new deliver,state,advance,ready,finish,{acks} in {{
  state!(false,false,false,false,false,false,false) |
  contract deliver(@idx,@kind,@actor,@body,@author,@depth,@parents,reply) = {{
    for ({branch_state} <- state) {{
      match body {{
{branches}
      _ => {{ state!({','.join(statevars)}) | reply!(false) }}
      }}
    }}
  }} |
  contract advance({branch_state},reply) = {{
    if (b0 && c0 && d0 && b1 && c1 && d1 && started == false) {{
      state!(true,true,true,true,true,true,true) | ready!(true) | reply!(true)
    }} else {{ state!({','.join(statevars)}) | reply!(true) }}
  }} |
  {tail} |
  for (_ <- finish) {{
    for ({branch_state} <- state) {{
      state!({','.join(statevars)}) |
      if (started) {{ @"p3r1meter/cfl/g-status"!("ready") }}
      else {{ @"p3r1meter/cfl/g-status"!("pending") }}
    }}
  }} |
  // A real application receive enables the checked witness invocation, not a source-order oracle.
  for (_ <- ready) {{
{program}
  }}
}}
'''

name,doc,e,c=next(cases())
need(name=='positive','positive source')
program=specialize(e,c)
exp=json.loads((GEN/'expected.json').read_text())
for n,es in [('scenario_g_positive',events),('scenario_g_delayed',events[:-1])]:
    (GEN/(n+'.rho')).write_text(build(es,program))
    exp[n]={'observation':exp['positive']['observation'] if len(es)==6 else None,'terminal':None,'status':'EXPECTED_ONLY','g_status':'ready' if len(es)==6 else 'pending','g_accepted':[[x['index'],x['body']] for x in es]}
(GEN/'expected.json').write_text(json.dumps(exp,sort_keys=True,indent=2)+'\n')
print('Dev3 exact G input projection:', [(x['index'],labels[x['body']]) for x in events])
print('2 native source candidates; delayed prefix withholds actual D1 arrival; no decision claimed.')
