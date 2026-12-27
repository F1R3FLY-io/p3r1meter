"""Proposed Dev4/Dev2 splice controls; native execution NOT RUN by Dev1.
Use the actual three independently checked NLeaf projections. Do not use
this private review control as a substitute for CFL record/result binding.
"""
from pathlib import Path
import json
here=Path(__file__).resolve().parent
m=json.loads((here/'shared-bcd.json').read_text())
b,c,d=[x['nativeLeaf'] for x in m['leaves']]
body='go(ng(h0,B,ABCD,pos,t,B0),BCD,d0,d1,${b},${c},${d})'
cases=[
  ('positive',b,c,d,True),
  ('wrong-path',b,c.replace('ed(C1,B0)','ed(C1,C0)',1),d,False),
  ('duplicate-B',b,b,d,False)
]
dest=here/'rho-join';dest.mkdir(exist_ok=True)
q=chr(96);hole=lambda v:chr(36)+'{'+v+'}'
for name,lb,lc,ld,expected in cases:
    text=f'''// PROPOSED bounded three-factor native join; expected, NOT run by Dev1.
new bch : CProofSlice, cch : CProofSlice, dch : CProofSlice, machine : CProofSlice in {{
  bch!(CProofSlice:NLeaf{q}{lb}{q}) |
  cch!(CProofSlice:NLeaf{q}{lc}{q}) |
  dch!(CProofSlice:NLeaf{q}{ld}{q}) |
  for (@CProofSlice:NLeaf{q}{hole("b")}{q} <- bch &
       @CProofSlice:NLeaf{q}{hole("c")}{q} <- cch &
       @CProofSlice:NLeaf{q}{hole("d")}{q} <- dch) {{
    machine!(CProofSlice:NMachine{q}{body}{q})
  }} |
  for (@CProofSlice:NMachine{q}{hole("subject")}{q} <- machine where
       subject matches (<||> <||> <||> <||> CProofSlice:NMachine{q}done(h0,B0,BCD,B1,C1,D1){q})) {{
    @"p3r1meter/dev1/join-proof"!(["{name}","h0","B0","BCD","B1","C1","D1"])
  }}
}}
'''
    (dest/f'{name}.rho').write_text(text)
    print(name,'expected observation' if expected else 'expected no observation')
