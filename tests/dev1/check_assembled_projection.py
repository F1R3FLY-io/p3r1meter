"""Reproduce exact Dev4 f8a9d24 generator output with the strict Dev1 projection.

Uses an isolated temporary copy; no change to Dev4 source/ref, no node run.
Usage: python tests/dev1/check_assembled_projection.py /path/to/exact/dev4/checkout
"""
import hashlib,os,shutil,subprocess,sys,tempfile
from pathlib import Path
APP=Path(__file__).resolve().parents[2]
candidate=Path(sys.argv[1]).resolve()
def need(cond,msg):
    if not cond:raise RuntimeError(msg)
def git(*args):
    return subprocess.check_output(['git','-C',str(candidate),*args],text=True).strip()
need(git('rev-parse','HEAD')=='f8a9d244d602b8560cba280953a27f692ca1cf8e','exact Dev4 input')
need(git('rev-parse','HEAD^{tree}')=='7255949cf82aca6e82c46616492b042df5ba3bc0','exact Dev4 tree')
need(git('status','--porcelain')=='','clean Dev4 input')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old_generated={p.name:sha(p) for p in (candidate/'assembly/generated').iterdir() if p.is_file()}
with tempfile.TemporaryDirectory(prefix='dev1-intake-',dir=Path.cwd().parent) as tmp:
    dst=Path(tmp)/'candidate'
    shutil.copytree(candidate,dst,ignore=shutil.ignore_patterns('.git','__pycache__','*.pyc'))
    for fn in ('bridge.py','reference.py'):
        shutil.copyfile(APP/'adapters/dev1'/fn,dst/'adapters/dev1'/fn)
    gen=dst/'assembly/generate.py'
    s=gen.read_text();old='from admission import load_fixture, positive, R, need\nfrom bridge import native_leaf'
    new=("sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'adapters/dev1'))\n"
         "from bridge import load_fixture, positive, R, need, native_leaf, FIXED_PROOF_REFS")
    need(s.count(old)==1,'exact generator import');s=s.replace(old,new)
    old='leaves=[native_leaf(c,x) for x in results]'
    new='leaves=[native_leaf(c,x,g,r) for x,g,r in zip(results,goals,FIXED_PROOF_REFS)]'
    need(s.count(old)==1,'exact generator call');gen.write_text(s.replace(old,new))
    flags=['-O'] if sys.flags.optimize else []
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
    subprocess.run([sys.executable,*flags,str(gen)],cwd=dst,env=env,check=True)
    generated={p.name:sha(p) for p in (dst/'assembly/generated').iterdir() if p.is_file()}
    need(generated==old_generated,'generated native source/expectations changed')
    for f in ('theories/CProofSlice.theory','tests/dev1/shared-bcd.json','tests/dev1/native-cases.tsv'):
        need(sha(APP/f)==sha(candidate/f)==sha(dst/f),'exact unchanged '+f)
    print('PASS',len(generated),'generated Dev4 files byte-identical after stricter caller-bound projection')
    print('positive.rho SHA256',generated['positive.rho'])
    print('Not an integrated Dev4 commit or native/replay rerun; external admission.py still requires ProductPort migration.')
need(git('status','--porcelain')=='','Dev4 source unchanged')
