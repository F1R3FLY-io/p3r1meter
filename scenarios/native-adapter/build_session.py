#!/usr/bin/env python3
"""Derive app-only session source from exact Dev4 measured runner prefix.
Does not run Cargo or edit Dev4 source. Link using Dev4's already-built cache.
"""
import argparse,hashlib,pathlib,subprocess
HERE=pathlib.Path(__file__).resolve().parent
RUNNER_SHA="ba6057315dc79a359f229cec08e267db6820666f5f5b5a2c3a5127ad741566ef"
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--assembly",required=True,type=pathlib.Path)
    p.add_argument("--source",required=True,type=pathlib.Path)
    p.add_argument("--build-log",type=pathlib.Path)
    p.add_argument("--binary",type=pathlib.Path)
    a=p.parse_args()
    raw=(a.assembly/"native/runner.rs").read_bytes()
    if hashlib.sha256(raw).hexdigest()!=RUNNER_SHA:raise SystemExit("exact 4836b7f9 Dev4 runner bytes required")
    prefix=raw.decode().split("\nfn main() {",1)[0]
    with a.source.open("x") as out:out.write(prefix+"\n"+(HERE/"session-tail.rs").read_text())
    print("generated",a.source,hashlib.sha256(a.source.read_bytes()).hexdigest())
    if a.build_log or a.binary:
        if not (a.build_log and a.binary):raise SystemExit("both --build-log and --binary required")
        if a.binary.exists():raise SystemExit("new binary path required")
        subprocess.run(["python3",str(a.assembly/"scripts/link-runner.py"),str(a.build_log),str(a.source),str(a.binary),"1.97.0"],check=True)
        print("linked",a.binary,hashlib.sha256(a.binary.read_bytes()).hexdigest())
if __name__=="__main__":main()
