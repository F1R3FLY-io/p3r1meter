"""Finite guarded single-receive controls. Dev2 owns the join/actor assignment."""
from pathlib import Path
here=Path(__file__).resolve().parent
dest=here/'rho'
dest.mkdir(exist_ok=True)
q=chr(96); hole=chr(36)+'{c}'
for row in (here/'native-cases.tsv').read_text().splitlines():
    name,expected,body=row.split('\t')
    text=f'''new s : CProofSlice in {{
  for (@CProofSlice:NMachine{q}{hole}{q} <- s where
       c matches (<||> <||> <||> <||> CProofSlice:NMachine{q}done(h0,B0,BCD,B1,C1,D1){q})) {{
    @"p3r1meter-dev1-proof-observed"!(["{name}","h0","B0","BCD","B1","C1","D1"])
  }} |
  s!(CProofSlice:NMachine{q}{body}{q})
}}
'''
    (dest/f'{name}.rho').write_text(text)
