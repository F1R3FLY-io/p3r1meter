#!/usr/bin/env python3
"""Adverse control for the R02 toy terminal model, not for its paper theorem."""
import hashlib
import sys
from pathlib import Path

packet=Path(sys.argv[1]).resolve()
expected="6039fbf99e45199de78c316b7cfeb90741fe383d8b0bc41e197e56f39a5e2505"
if hashlib.sha256((packet/"terminal_controls.py").read_bytes()).hexdigest()!=expected:
    raise SystemExit("Unexpected terminal-controls revision")
sys.path.insert(0,str(packet))
import terminal_controls as t

old=tuple(t.Result(t.Kind.OK,j,"old","checked:"+j) for j in "BCD")
product=t.combine(tuple("BCD"),old,"old")
actual=t.one(product,"new")
print("independent stale-product control: expected non-Ok at scope=new; observed",actual)
# Also bypass combine: this illustrates why a bare tuple is not a checked capability.
unverified=t.one(("Ok","new",("unverified",)),"new")
print("independent unverified product control: expected non-Ok; observed",unverified)
if actual[0]=="Ok" or unverified[0]=="Ok":
    raise SystemExit("FAIL: toy One adapter does not enforce exact live scoped checked-result input")
