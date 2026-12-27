"""Audit received Dev4 raw play/replay records; no new native execution."""
import json,sys
from pathlib import Path
root=Path(sys.argv[1])/'r02'
def need(condition,msg):
    if not condition:raise RuntimeError(msg)
def records(name):
    rows=[]
    for line in (root/(name+'.log')).read_text().splitlines():
        try:v=json.loads(line)
        except json.JSONDecodeError:continue
        if isinstance(v,dict):rows.append(v)
    return rows
def pairs(name):
    rows=records(name);plays=[v for v in rows if 'actual_log' in v];replays=[v for v in rows if 'replay' in v and 'root' in v]
    need(len(plays)==len(replays),'replay count '+name)
    for p,r in zip(plays,replays):
        need(p['step']==r['step'] and p['post_root']==r['root'] and p['observed']==r['observed'] and p['cost']+p['ledger_booked']==r['cost']+r['ledger_booked'],'recorded replay mismatch '+name)
    return plays,replays
for name,ids,status,w in [('g-service-positive',[1,13,19,25,37,50],'ready',True),('g-service-delayed',[1,13,19,25,37],'pending',False)]:
    plays,replays=pairs(name);p=plays[-1];o=p['observed']
    need([x[0] for x in o[5][0]]==ids and o[6][0]==[status],'actual G acquisition/status')
    need(bool(o[0][0])==w and bool(o[1][0])==w and bool(o[2][0])==w,'actual W/guard/product')
    print(name, 'actual',ids,status,'W',w,'COMM/events',p['comm_count'],p['log_count'],'total',p['cost']+p['ledger_booked'],'root',p['post_root'],'paired steps',len(plays))
plays,_=pairs('g-boundary-positive');p=plays[-1];o=p['observed']
need([x[0] for x in o[5][0]]==[1,13,19,25,37,50] and not o[0][0] and o[1][0] and o[2][0],'immediate ready still fails W')
print('g-boundary-positive actual six acquisitions, guard/All, NO manifest; failure retained root',p['post_root'])
plays,_=pairs('dev1-BCD-budget-retry');p3,p4=plays[-2:]
need('starved: true' in p3['guard_charges'] and not p3['observed'][0][0] and 'starved: false' in p4['guard_charges'] and p4['observed'][0][0],'budget actual retained receive and funded proof')
print('budget retry actual',p3['guard_charges'],p4['guard_charges'],'final root',p4['post_root'])
print('PASS received raw log and recorded own-replay comparison, NOT independent native execution')
