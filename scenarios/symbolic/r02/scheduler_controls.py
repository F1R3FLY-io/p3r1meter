"""Small IR-05 obligation controls; NOT a model of the complete C scheduler or an all-run proof."""
from dataclasses import dataclass,replace
@dataclass(frozen=True)
class Job:
    r:int=0; kind:str="Wake"; live:bool=True; enabled:bool=False
    pending:bool=False; active:bool=False; completed:bool=False
    attempt:int=0; retired:bool=False
def arm(j):
    # Actor-state guard, not dependence on a later mailbox message.
    if j.live and j.enabled and not(j.pending or j.active or j.completed):
        return replace(j,pending=True)
    return j
def start(j):
    if j.live and j.pending and j.enabled:
        return replace(j,pending=False,active=True,attempt=j.attempt+1)
    return j
def retry(j):
    # Cancel/refuse attempt: logical obligation retained.
    if j.live and j.active:return replace(j,active=False,pending=True)
    return j
def finish(j,fits,valid_actual_inputs):
    if j.live and j.active and fits and valid_actual_inputs:
        return replace(j,active=False,completed=True)
    return j
def advance(j,checked):
    if checked:return replace(j,live=False,pending=False,active=False,retired=True)
    return j
def ensure(x,name):
    if not x:raise RuntimeError(name)
    print("PASS",name)
# Three guards (illustrative Wake, scan, issue) each enabled after existing data insertion;
# fair internal arm/dispatch takes place without a subsequent network arrival.
for kind in ("Wake","Scan","Issue"):
    j=Job(kind=kind,enabled=True)
    ensure(not j.pending and not j.completed,"initial "+kind+" = enabled guard without mailbox event")
    j=start(arm(j)); ensure(j.active and j.attempt==1,"guard arms actual "+kind+" job")
    j=finish(j,True,True);ensure(j.completed,"actual "+kind+" completion with fit/inputs")
j=Job(kind="Scan",enabled=True);j=arm(j)
for n in range(1,5):
    j=start(j);j=retry(j)
    ensure(j.pending and j.live and j.attempt==n and not j.retired,"transient refusal/cancel retains logical scan "+str(n))
j=start(j);j=finish(j,True,True);ensure(j.completed and j.attempt==5,"fifth actual fitting attempt completed")
j=arm(Job(kind="Scan",enabled=True));ensure(advance(j,False)==j,"unchecked advance cannot abandon required job")
j=advance(j,True);ensure(j.retired and not j.live and not start(arm(j)).active,"actual checked advance permits retirement; no stale start")
print("16 bounded transition checks passed; no scheduler fairness or network liveness established by finite tests.")
