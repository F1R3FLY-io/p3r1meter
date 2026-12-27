"""Negative mutations of the exact Dev1 native positive, never of expected output."""
import json
from pathlib import Path
A=Path(__file__).resolve().parents[1]
D=A/'assembly/generated'
source=(A/'tests/dev1/rho/BCD-positive.rho').read_text()
base=json.loads((D/'dev1-BCD-positive.json').read_text())
for name, old, new in [
    ('wrong-outer-open','ng(h0,B,ABCD,pos,t,B0)','ng(h0,B,BCD,pos,t,B0)'),
    ('wrong-leaf-member','lf(ng(h0,C,BCD,pos,t,B0),C1','lf(ng(h0,B,BCD,pos,t,B0),C1'),
    ('wrong-leaf-context','lf(ng(h0,C,BCD,pos,t,B0),C1','lf(ng(hOther,C,BCD,pos,t,B0),C1'),
]:
    if source.count(old)!=1: raise ValueError(name)
    label='dev4-'+name
    (D/(label+'.rho')).write_text(source.replace(old,new))
    d=json.loads(json.dumps(base))
    d['label']=label
    d['steps'][1].update(path=label+'.rho',expect=None,nonstarved_guards=1)
    (D/(label+'.json')).write_text(json.dumps(d,indent=2)+'\n')
