"""Bounded historical R01 G-prefix diagnostic with one-shot state handoff.

Exports events, build(es, program) for Dev4's existing generator; importing
does not generate or overwrite any files. No native C decision or R02 full
schedule asserted. Every acceptance is emitted by actual native transition.
"""
from pathlib import Path
import argparse, hashlib, json
from prepare import ROOT, DEST, q, need, load_plan, program, expectations, write_case
F=ROOT/'fixtures'
p=F/'dev3-r01-events.json'
need(hashlib.sha256(p.read_bytes()).hexdigest()=='49dcb7ba5e5d7e6dcb56b50c11cd74be41a0d3ca0b9e469167341a0d69f176c1','actual historical Dev3 source')
source=json.loads(p.read_text())['positive']
labels=source['labels']
targets=('B0','C0','D0','B1','C1','D1')
names={v:k for k,v in labels.items() if v in targets}
roots=sorted(names[x] for x in targets[:3])
need(set(names)==set(targets),'exact six synthetic identities')
created={e['body']:e for e in source['events'] if e['kind']=='G_CREATE_ACCEPT' and labels.get(e['body']) in targets}
events=[]
for e in source['events']:
    if e['actor']!='B' or e['kind'] not in ('G_CREATE_ACCEPT','G_ARRIVE') or e.get('body') not in created:continue
    x=created[e['body']]
    need(x['event']<=e['event'],'actual origin precedes arrival')
    events.append(dict(index=e['event'],kind=e['kind'],actor=e['actor'],body=e['body'],author=x['actor'],depth=x['depth'],parents=x['parents']))
need([labels[e['body']] for e in events]==list(targets),'actual six source events')
need([e['index'] for e in events]==[1,13,19,25,37,50],'exact event indices')
STATE=['b0','c0','d0','b1','c1','d1','started']
# Input names and expected graph are independent from event values. Each
# stage uses identical validation; stages differ only in fresh channels.
def stage(i):
    nxt=f'state{i+1}'
    def carry(state):return f'{nxt}!('+','.join(state)+')'
    branches=[]
    for k,name in enumerate(targets):
        ar=name[0]; depth=int(name[1]); kind='G_CREATE_ACCEPT' if ar=='B' else 'G_ARRIVE'
        changed=STATE.copy();changed[k]='true'
        ready_test=' and '.join(changed[:6]+['started == false'])
        new_state=changed[:6]+['true']
        check=f'actor == "B" and author == "{ar}" and kind == "{kind}" and depth == {depth} and parents == {q(roots if depth else [])}'
        if depth:check+=' and b0 and c0 and d0'
        branches.append(f'''      {q(names[name])} => {{
        if ({check}) {{
          if ({STATE[k]} == false) {{
            @"p3r1meter/cfl/g-accepted"!([idx,body]) |
            if ({ready_test}) {{
              {carry(new_state)} | ready!(true) | ack{i}!(true)
            }} else {{ {carry(changed)} | ack{i}!(true) }}
          }} else {{ {carry(STATE)} | ack{i}!(true) }}
        }} else {{ {carry(STATE)} | @"p3r1meter/cfl/g-refused"!(idx) | ack{i}!(false) }}
      }}''')
    branches='\n'.join(branches)
    bind=','.join('@'+x for x in STATE)
    return f'''  // Same checked transition, fresh stage-local input and state channels.
  for (@idx,@kind,@actor,@body,@author,@depth,@parents <- deliver{i} &
       {bind} <- state{i}) {{
    match body {{
{branches}
      _ => {{ {carry(STATE)} | @"p3r1meter/cfl/g-refused"!(idx) | ack{i}!(false) }}
    }}
  }}'''
def build(es,proof):
    need(len(es)>0,'finite nonempty schedule')
    # Input release waits for the actual native acknowledgement. Crucially
    # no reused persistent deliver/advance continuation or state channel.
    # One-shot transition can run only when actual incoming event AND state
    # token meet; the source sequence cannot manufacture accepted flags.
    tail='finish!(true)'
    for i,e in reversed(list(enumerate(es))):
        fields=','.join(q(e[k]) for k in ('index','kind','actor','body','author','depth','parents'))
        tail=f'deliver{i}!({fields}) | for (_ <- ack{i}) {{ {tail} }}'
    channels=['ready','finish']+[f'state{i}' for i in range(len(es)+1)]+[f'{a}{i}' for i in range(len(es)) for a in ('deliver','ack')]
    states=' |\n'.join(stage(i) for i in range(len(es)))
    return f'''// One-shot stage-local R02 diagnostic of the historical Dev3 R01 G prefix.
new {','.join(channels)} in {{
 state0!(false,false,false,false,false,false,false) |
{states} |
 {tail} |
 for (_ <- finish & {','.join('@'+x for x in STATE)} <- state{len(es)}) {{
   state{len(es)}!({','.join(STATE)}) |
   if (started) {{ @"p3r1meter/cfl/g-status"!("ready") }}
   else {{ @"p3r1meter/cfl/g-status"!("pending") }}
 }} |
 for (_ <- ready) {{
{proof}
 }}
}}
'''
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--dev1-root',type=Path,default=ROOT.parent);a=ap.parse_args()
    plan=load_plan(a.dev1_root)
    for name,es in [('g-positive-one-shot',events),('g-delayed-one-shot',events[:-1]),
                    ('g-duplicate-one-shot',events[:2]+[events[1]]+events[2:])]:
        complete=name!='g-delayed-one-shot'
        distinct={e['body']:e for e in es}
        extra=[dict(channel='p3r1meter/cfl/g-accepted',expect=[[x['index'],x['body']] for x in distinct.values()],indexed=True),
               dict(channel='p3r1meter/cfl/g-status',expect=['ready' if complete else 'pending']),
               dict(channel='p3r1meter/cfl/g-refused',expect=[])]
        checks=expectations(plan,'positive')
        if not complete:checks=[dict(x,expect=[]) for x in checks]
        write_case(name,build(es,program(plan,'positive')),checks+extra)
    # Minimal without proof payload: isolate same actor state/ack behavior.
    for name,es in [('g-state-probe',events[:3]),('g-state-duplicate-probe',events[:2]+[events[1]]+events[2:3])]:
        distinct={e['body']:e for e in es}
        checks=[dict(channel='p3r1meter/cfl/g-accepted',expect=[[x['index'],x['body']] for x in distinct.values()],indexed=True),
                dict(channel='p3r1meter/cfl/g-status',expect=['pending']),dict(channel='p3r1meter/cfl/g-refused',expect=[])]
        write_case(name,build(es,'Nil'),checks)
    (DEST/'g-inputs.json').write_text(json.dumps(dict(source='Dev3 R01 historical positive event file',projection=events,missing_D1_index=50,body_transport_mapping={names[n]:i for n,i in zip(targets,[0,1,2,10,11,12])},status='EXPECTED_ONLY'),indent=2)+'\n')
    print('5 one-shot G source probes; actual native G stall not rerun here')
if __name__=='__main__':main()
