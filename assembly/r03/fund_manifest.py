"""Create test-only manifest at another path with explicit finite wallet cap.
The source payload bytes and every assertion are untouched. Source paths are
resolved to absolute paths so the copy may live in a private scratch directory.
"""
import json,sys
from pathlib import Path
if len(sys.argv)!=4:raise SystemExit('usage: fund_manifest.py input.json fund output.json')
src,fund,out=Path(sys.argv[1]).resolve(),int(sys.argv[2]),Path(sys.argv[3])
if not 0<=fund<=20_000_000_000:raise ValueError('finite lab wallet cap')
d=json.loads(src.read_text())
if 'lab_wallet_funds'in d:raise ValueError('do not silently replace a declared cap')
d['lab_wallet_funds']=fund
for s in d['steps']:
    p=(src.parent/s['path']).resolve()
    if not p.is_file():raise ValueError(p)
    s['path']=str(p)
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(d,indent=2)+'\n')
