#!/usr/bin/env python3
"""Source/transport/extraction-unit tests ONLY; no native execution."""
import json,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from adapter import Adapter, gen, raw_produce, raw_comm
from observe import Reject

class SourceAndExtractor(unittest.TestCase):
    def setUp(self):
        self.d={"producer_hash":"p1","channel_hash":"q1"}
        self.trace={"events":[{"index":0,"kind":"produce",**self.d},
                              {"index":1,"kind":"comm","produces":[self.d,{"producer_hash":"p2","channel_hash":"q2"}]}]}
    def test_unique_actual_produce(self):
        self.assertEqual(raw_produce(self.trace,self.d)["index"],0)
    def test_produce_not_by_payload_or_channel_only(self):
        with self.assertRaises(Reject):raw_produce(self.trace,dict(self.d,producer_hash="wrong"))
        with self.assertRaises(Reject):raw_produce(self.trace,dict(self.d,channel_hash="wrong"))
    def test_duplicate_producer_fails_closed(self):
        self.trace["events"].append(dict(self.trace["events"][0],index=2))
        with self.assertRaises(Reject):raw_produce(self.trace,self.d)
    def test_unique_exact_consume_comm(self):
        self.assertEqual(raw_comm(self.trace,self.d)["index"],1)
    def test_comm_without_exact_send_fails(self):
        with self.assertRaises(Reject):raw_comm(self.trace,dict(self.d,producer_hash="wrong"))
        with self.assertRaises(Reject):raw_comm(self.trace,dict(self.d,channel_hash="wrong"))
    def test_duplicate_comm_fails(self):
        self.trace["events"].append(dict(self.trace["events"][1],index=5))
        with self.assertRaises(Reject):raw_comm(self.trace,self.d)
    def test_exact_schedule_prefix_shared(self):
        a=json.loads((HERE.parent/"schedules/bounded-BCD.json").read_text())["steps"]
        b=json.loads((HERE.parent/"schedules/delayed-no-S.json").read_text())["steps"]
        self.assertEqual((len(a),len(b)),(67,37));self.assertEqual(a[:20],b[:20])
        self.assertEqual(a[20]["service"],"acquire.check")
    def test_external_source_contains_grants_but_no_grant_send_or_expected(self):
        # Fixed fixture is already checked into the earlier exact candidate's
        # binding source; no execution/expected observations are simulated.
        binding=json.loads((HERE.parent/"native-prefix/generated/binding.json").read_text())
        steps=json.loads((HERE.parent/"schedules/bounded-BCD.json").read_text())["steps"][:20]
        table=binding["body_map"];shared={"scope":binding["fixture_scope"]}
        source,expected=gen.gen_program(steps,table,shared,external_run="test-run")
        self.assertEqual(expected,[])
        self.assertIn('for (_ <- @"p3r1meter/dev3/actor/test-run/grant/0"',source)
        for i in range(20):
            self.assertNotIn(f'grant/{i}"!',source)
        self.assertNotIn('bounded-prefix-finished',source)
        self.assertNotIn('/send"!(',source)
        self.assertIn('queueB0C!(',source)
        self.assertIn('/cap/queueB0C"!(*queueB0C)',source)
        self.assertIn('silentA!("A")',source)
        self.assertNotIn('stateA',source)
        self.assertNotIn('PROOF_OK',source)
        # The schedule's until is observational, not an application state input.
        flipped=[dict(x) for x in steps]
        flipped[17]["until"]="checking";flipped[19]["until"]="exhausted"
        self.assertEqual(gen.gen_program(flipped,table,shared,external_run="test-run")[0],source)
    def test_first_unsupported_call_fails_before_eval(self):
        steps=json.loads((HERE.parent/"schedules/bounded-BCD.json").read_text())["steps"]
        a=Adapter(None,None);a.run="unit";a.started=True;a.steps=steps;a.step=20
        with self.assertRaisesRegex(Reject,"UNSUPPORTED_NATIVE_CALL s020 acquire.check"):
            a.input({"run_id":"unit","input":steps[20]})

if __name__=="__main__":unittest.main(verbosity=2)
