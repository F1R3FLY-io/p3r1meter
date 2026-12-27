"""Test finite harness wallet capacity without changing pinned semantics.
Existing expected outputs and existing Rho sources remain unchanged.
Every funded manifest differs only by explicit laboratory funding, label
and relocated relative path. This is not production fee estimation.
"""
from pathlib import Path
import json
from hashlib import sha256
D=Path(__file__).resolve().parent
G=D.parent/'generated'
funds=(1_000_000_000,2_000_000_000)
def write(label,steps,fund):
    (D/(label+'.json')).write_text(json.dumps(dict(label=label,lab_wallet_funds=fund,steps=steps),indent=2)+'\n')
N=12
names=','.join(f'p{i}' for i in range(N))
rho='new '+names+' in {\n'+' |\n'.join(f'  p{i}!({i}) | for (@x <- p{i}) {{ @"p3r1meter/r03/funding-probe"!([x,x]) }}' for i in range(N))+'\n}\n'
(D/'parallel-12.rho').write_text(rho)
tail='Nil'
for i in range(N-1,-1,-1):
    tail=f'p{i}!({i}) | for (@x <- p{i}) {{ @"p3r1meter/r03/funding-probe"!([x,x]) | {tail} }}'
(D/'sequential-12.rho').write_text('new '+names+' in { '+tail+' }\n')
for kind in ('parallel','sequential'):
    for fund in funds:
        write(f'{kind}-12-fund{fund}',[{'path':kind+'-12.rho','observations':[{'channel':'p3r1meter/r03/funding-probe','expect':[[i,i] for i in range(N)],'indexed':True}]}],fund)
for kind in ('positive','delayed'):
    src=G/f'g-{kind}.json'
    obj=json.loads(src.read_text())
    steps=obj['steps']
    for s in steps:
        if not s.get('install'): s['path']='../generated/'+s['path']
    for fund in (1_000_000_000,10_000_000_000):
        write(f'historical-g-{kind}-fund{fund}',steps,fund)
