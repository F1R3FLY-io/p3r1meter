"""Hand-authored fake observations to test validation code ONLY.
No actual reducer, proof, protocol state machine, signature or native execution.
"""
import copy
import unittest
from observe import Reject, digest, validate
from drive import handshake, resolve, step_check

def fake(stall=False):
    E=[]; base=dict(profile="C",domain="test",shard="synthetic",genesis="g",target=0,prior="g",generation=0,invocation="i",stage="test")
    def emit(label,a="B",s=None,causes=(),**d):
        i=len(E); eid=f"fake-{i}";raw={"synthetic_test_only":True,"label":label,"data":d}
        E.append(dict(run_id="FAKE",seq=i,id=eid,label=label,actor=a,scope=base| (s or {}),data=d,causes=list(causes),
                      native=dict(execution="fake-execution",reducer_event=eid,subevent="0",source="app-reducer",raw=raw,raw_sha256=digest(raw),mapping_revision="fake-test")))
        return eid
    for a in "BCD":
        emit("G_CREATE_ACCEPT",a,depth=0,body=a+"0")
        emit("WORK_ADMIT",a,work=a+"wake",kind="graph.wake",guard_key=0)
        emit("G_CREATE_ACCEPT",a,depth=1,body=a+"1")
    emit("SCAN_EXHAUSTED")
    send=emit("G_SEND","D",dest="B",envelope_ref="d1",depth=1)
    emit("G_ARRIVE",source="D",send=send,envelope_ref="d1",depth=1)
    w="Bcheck"; guard=["snapshot","tuple",0]
    emit("WORK_ADMIT",work=w,kind="acquire.check",guard_key=guard)
    for i in range(3):
        emit("ATTEMPT_START",work=w,attempt=f"attempt{i}",guard_key=guard)
        if i<2:emit("ATTEMPT_REFUSED",work=w,attempt=f"attempt{i}",guard_key=guard,retained=True)
    goal=lambda member,op,open:{"context":"h","member":member,"open":list(open),"sign":"+","threshold":"t","formula":op}
    expected={tag:dict(goal=goal(tag,{"ApprBy":"B0"},"BCD"),context="h",role="AP",producer=tag) for tag in "BCD"}
    expected["All"]=dict(goal=goal("B",{"BoxM":{"ApprBy":"B0"}},"BCD"),context="h",role="All",producer="all")
    expected["One"]=dict(goal=goal("B",{"Co":{"ApprBy":"B0"}},"ABCD"),context="h",role="One",producer="one")
    emit("PREALLOC_SLOTS",slots=expected)
    factors=[]
    for a in "BCD":
        v=emit("SLOT_TERMINAL",slot=a,expected=expected[a],result="Ok",checked=True,witness="w"+a,check_ref="check"+a,body_ref=a+"1")
        factors.append(v);emit("SLOT_CONSUME",slot=a,terminal=v)
    allv=emit("SLOT_TERMINAL",slot="All",expected=expected["All"],result="Ok",checked=True,witness="allW",check_ref="cAll",factors=factors)
    emit("SLOT_CONSUME",slot="All",terminal=allv)
    one=emit("SLOT_TERMINAL",slot="One",expected=expected["One"],result="Ok",checked=True,witness="oneW",check_ref="cOne",factors=[allv])
    emit("SLOT_CONSUME",slot="One",terminal=one)
    proof=emit("PROOF_OK",terminal=one,expected_goal=expected["One"]["goal"],context="h",coalition=list("BCD"),anchor="B0",approvers=["B1","C1","D1"],support=[a+str(i) for a in "BCD" for i in range(2)],manifest="m",check_kind="external-checked",check_ref="checkM")
    emit("WORK_DISCHARGE",work=w,guard_key=guard,reason="completion",cause=proof,causes=[proof])
    persist=emit("PERSIST_PIN",pin="p",manifest="m",size=10)
    lease=emit("LEASE",pin="p",hold="selector")
    pin=emit("ACCEPTED_PIN",pin="p",manifest="m",size=10,persist=persist,lease=lease)
    if not stall:
        q=dict(poll=0)
        emit("OPEN1",s=q,pin="p",cap=9,poll=0)
        emit("NONFIT",s=q)
        for a in "BCD":
            seal=emit("SEAL2_OPEN3",a,s=q,values=[])
            emit("WAIT",a,s=q,seal=seal)
    q=dict(poll=0 if stall else 1)
    sample=emit("OPEN1",s=q,pin="p",cap=10,poll=q["poll"])
    emit("OFFER",s=q,manifest="m",sample=sample,accepted_pin=pin)
    voters="B" if stall else "BCD"
    locks={};owns={}
    if not stall:
        for a in "CD":emit("STAGE_NEXT",a,s=q)
    for a in "BCD":
        seal=emit("SEAL2_OPEN3",a,s=q,values=[{"manifest":"m"}] if a in voters else [])
        if a in voters:
            locks[a]=emit("LOCK",a,s=q,manifest="m",seal=seal)
            owns[a]=emit("OWN_VOTE",a,s=q,signer=a,manifest="m",lock=locks[a],auth_ref="auth"+a)
        else:emit("WAIT",a,s=q,seal=seal)
    if stall:
        for a in "CD":emit("S_INERT",a,s=q,reason="late_phase")
        emit("SERVICE_BREACH",s=q)
    else:
        for a in "BCD":
            refs=[owns[a]]
            for b in "BCD":
                if a==b:continue
                auth="auth"+b;env="env"+b+a
                send=emit("S_SEND",b,s=q,dest=a,envelope_ref=env)
                arr=emit("S_ARRIVE",a,s=q,send=send,source=b,envelope_ref=env,manifest="m",auth_ref=auth)
                refs.append(emit("VOTE_ACCEPT",a,s=q,signer=b,manifest="m",auth_ref=auth,arrival=arr))
            c=emit("CHECKED_COMMIT",a,s=q,lock=locks[a],votes=refs,manifest="m",anchor="B0",logical_prior="next",journal_ref="journal"+a)
            if a=="C":emit("WORK_ADMIT",a,work="oldC",guard_key="old",kind="acquire.check")
            adv=emit("OWNER_ADVANCE",a,s=dict(target=1,prior="next",generation=1),commit=c,old_generation=0)
            if a=="C":
                emit("WORK_DISCHARGE",a,work="oldC",guard_key="old",reason="checked_advance",cause=adv,causes=[adv])
                emit("REGISTRY_MARK",a)
            emit("WORK_ADMIT",a,work="issue"+a,kind="issue",guard_key=0)
            entry=emit("ISSUE_ENTRY",a,commit=c,journal_ref="journal"+a)
            emit("INDEXED_EMIT",a,index=0,body="B0",entry=entry)
    return E

def match(es,label,actor=None):
    return next(e for e in es if e["label"]==label and (actor is None or e["actor"]==actor))

class Tests(unittest.TestCase):
    def test_bounded_fake(self):
        self.assertEqual(validate(fake(),"bounded-BCD","FAKE")["result"],"PASS_STRUCTURAL_OBSERVATIONS_ONLY")
    def test_stalled_fake(self):
        self.assertEqual(validate(fake(True),"delayed-no-S","FAKE")["result"],"PASS_STRUCTURAL_OBSERVATIONS_ONLY")
    def bad(self,label,mutation,actor=None,stall=False):
        es=fake(stall);mutation(match(es,label,actor))
        with self.assertRaises((Reject,KeyError,TypeError,ValueError)):
            validate(es,"delayed-no-S" if stall else "bounded-BCD","FAKE")
    def test_wrong_run(self):self.bad("WORK_ADMIT",lambda e:e.update(run_id="other"))
    def test_duplicate_native(self):
        es=fake();es[1]["native"]=copy.deepcopy(es[0]["native"])
        with self.assertRaises(Reject):validate(es,"bounded-BCD","FAKE")
    def test_wrong_hash(self):self.bad("WORK_ADMIT",lambda e:e["native"].update(raw_sha256="wrong"))
    def test_substrate_source(self):self.bad("WORK_ADMIT",lambda e:e["native"].update(source="CBC"))
    def test_retained(self):self.bad("ATTEMPT_REFUSED",lambda e:e["data"].update(retained=False))
    def test_wrong_cursor(self):self.bad("ATTEMPT_START",lambda e:e["data"].update(guard_key="wrong"))
    def test_terminal_wrong_goal(self):self.bad("SLOT_TERMINAL",lambda e:e["data"]["expected"]["goal"].update(member="A"))
    def test_refused_as_w(self):self.bad("SLOT_TERMINAL",lambda e:e["data"].update(result="Refused"))
    def test_phase_before_pin(self):self.bad("OFFER",lambda e:e["data"].update(accepted_pin="fake-999"))
    def test_bad_vote_receipt(self):self.bad("CHECKED_COMMIT",lambda e:e["data"].update(votes=[e["data"]["votes"][0]]*3))
    def test_wrong_advance(self):self.bad("OWNER_ADVANCE",lambda e:e["scope"].update(prior="bad"))
    def test_wrong_issue(self):self.bad("INDEXED_EMIT",lambda e:e["data"].update(index=1))
    def test_late_not_inert(self):self.bad("S_INERT",lambda e:e["data"].update(reason="not_late"),actor="C",stall=True)
    def test_no_adapter(self):
        with self.assertRaises(Reject):handshake({"evidence_source":"symbolic"})
    def test_cap_not_known(self):
        with self.assertRaises(Reject):resolve({"cap":{"actor":"B","offset":0}},[])
    def test_no_hidden_arrival(self):
        es=[{"label":"G_ARRIVE","actor":"C"}]
        with self.assertRaises(Reject):step_check({"kind":"serve_local","service":"graph.wake","actor":"B"},es)

if __name__=="__main__":unittest.main(verbosity=2)
