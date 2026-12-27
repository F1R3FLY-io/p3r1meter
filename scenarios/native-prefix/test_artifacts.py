#!/usr/bin/env python3
"""Static source/custody checks ONLY, not CFL syntax or native execution."""
from pathlib import Path
import json, unittest, re, hashlib
HERE=Path(__file__).resolve().parent
GEN=HERE/"generated"
def read(name):return json.loads((GEN/name).read_text())
def specs(name):
    x=read(name+".json")["steps"][-1]
    return {s["channel"].split("/")[-1]:s["expect"] for s in x["observations"]}
def source(name):return (GEN/(name+".rho")).read_text()
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
class Controls(unittest.TestCase):
    def test_alias_distinct_record(self):
        m=read("binding.json")["body_map"]
        self.assertEqual([m[k]["body"] for k in ("B0","C0","D0","B1","C1","D1")],[0,1,2,10,11,12])
        self.assertEqual([m[k]["record"] for k in ("B0","C0","D0","B1","C1","D1")],[1,4,7,13,19,25])
        self.assertEqual(len({v["historical_symbolic_body_sha256"] for v in m.values()}),6)
        self.assertEqual([m[k]["parents"] for k in ("B1","C1","D1")],[[0,1,2]]*3)
    def test_complete_expected(self):
        d=specs("g-actual-prefix-complete")
        self.assertEqual(len(d["create"]),6);self.assertEqual(len(d["send"]),18)
        self.assertEqual(len(d["arrive"]),12);self.assertEqual(len(d["accept"]),12)
        self.assertEqual(d["scan"],[[17,"B","exhausted",[0,1,2,10,11,-1]],[19,"B","checking",[0,1,2,10,11,12]]])
        self.assertEqual(d["snapshot"][0][-1],[0,1,2,10,11,12]);self.assertFalse(d["refused"])
        self.assertEqual(d["snapshot"][0][2:4],["C","C-fixture"])
        self.assertEqual(d["snapshot"][0][5:-1],[84,0,"genesis",0,0,19])
    def test_delayed_features(self):
        d=specs("g-actual-prefix-delayed")
        self.assertEqual(len(d["create"]),6);self.assertEqual(len(d["send"]),18)
        self.assertEqual(len(d["arrive"]),11);self.assertFalse(d["snapshot"])
        self.assertEqual(d["scan"],[[17,"B","exhausted",[0,1,2,10,11,-1]]])
        self.assertNotIn("inbox18",source("g-actual-prefix-delayed"))
        self.assertIn("queueD1B!",source("g-actual-prefix-delayed"))
    def test_early_refuse(self):
        d=specs("g-early-wake-refused")
        self.assertEqual(len(d["create"]),1);self.assertEqual(d["refused"],[[1,"B","graph.wake"]])
        self.assertEqual(d["stop"],[[1,"refused"]]);self.assertFalse(d["end"]);self.assertEqual(len(d["send"]),3)
    def test_observation_not_authority(self):
        for n in ("g-actual-prefix-complete","g-actual-prefix-delayed","g-early-wake-refused"):
            s=source(n)
            self.assertNotIn("CHECKED_COMMIT",s);self.assertNotIn("assembly/observation",s)
            self.assertNotIn("CProofSlice:NMachine",s);self.assertNotIn("&&",s)
    def test_only_actual_pending_forward(self):
        s=source("g-actual-prefix-complete")
        forward=re.findall(r"for \(_ <- gate(\d+) & @rid,@rauthor,@rdepth,@rparents,@rrecord,@rclosure <- (queue\w+)\) \{ inbox\1!\(rid,rauthor,rdepth,rparents,rrecord,rclosure\) \}",s)
        self.assertEqual(len(forward),12)
        self.assertIn(("18","queueD1B"),forward)
        self.assertNotIn("inbox18!(12",s)
    def test_actual_wake_guard(self):
        s=source("g-actual-prefix-complete")
        self.assertEqual(s.count("head == 0 and b0 == 0 and c0 == 1 and d0 == 2"),3)
        self.assertIn("if (b0 == 0 and c0 == 1 and d0 == 2 and b1 == 10 and c1 == 11 and d1 == 12)",s)
    def test_probes_expected_unchanged(self):
        a=specs("probe-persistent-advance");b=specs("probe-inline-advance")
        self.assertEqual(a,b)
        self.assertTrue("contract advance" in source("probe-persistent-advance"))
        self.assertFalse("contract advance" in source("probe-inline-advance"))
        self.assertEqual(a["final"],[[3,True,True,True,False,False,False,False]])
    def test_pinned_source_manifest(self):
        for n in ("g-actual-prefix-complete","g-actual-prefix-delayed","g-early-wake-refused"):
            self.assertEqual(read(n+".json")["steps"][0]["path"],"../../../theories/CProofSlice.theory")
if __name__=="__main__":unittest.main(verbosity=2)
