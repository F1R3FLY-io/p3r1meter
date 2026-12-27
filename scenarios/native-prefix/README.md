# Native assembly R02 — Dev3 bounded prefix and G stall investigation

**Evidence classes:** Dev4's exact f8a9d24 execution is received actual native evidence, independently source/receipt-correlated here, **not rerun here**. Its historical G tests both FAILED. The new CFL probes and actor prefix are **NOT RUN native**. Original symbolic alternatives and driver unchanged. No pin, selection, decision, issue or all-run claim from this prefix.

## Reproduce review and execute candidates

Use Dev4 verified assembly f8a9d244d602b8560cba280953a27f692ca1cf8e (tree 7255949cf82aca6e82c46616492b042df5ba3bc0) and evidence ZIP SHA256 d9fc405b6bc844ea991368622211ff85085f904ce62b6c1b23efed92ccc10dba. No node changes or new runtime build needed for this handoff.

```sh
# From assembled application root, after Dev4's own integration of this
# Dev3 contribution (theory manifest paths relative to this tree).
python3 scenarios/native-prefix/test_artifacts.py
python3 -O scenarios/native-prefix/test_artifacts.py
python3 scenarios/native-prefix/audit_g_stall.py /path/to/exact-f8a9d24 /path/to/evidence --out /tmp/g-stall-audit.json
# Use Dev4's existing private runtime/cache.
scripts/runtime.sh verify
scripts/runtime.sh run scenarios/native-prefix/generated/probe-persistent-advance.json
scripts/runtime.sh run scenarios/native-prefix/generated/probe-inline-advance.json
scripts/runtime.sh run scenarios/native-prefix/generated/g-early-wake-refused.json
scripts/runtime.sh run scenarios/native-prefix/generated/g-actual-prefix-delayed.json
scripts/runtime.sh run scenarios/native-prefix/generated/g-actual-prefix-complete.json
```

Run each in fresh disposable play/replay using existing runner. Commands are proposed, not claimed exits. For source regeneration against the exact review tree without modifying it:
```sh
python3 scenarios/native-prefix/generate.py --assembly /path/to/exact-f8a9d24 --out /path/to/new-scratch-directory
# --portable instead produces manifest theory paths for
# scenarios/native-prefix/generated inside the merged assembly.
```
Expected manifest comparisons separate from source behavior. Runner mismatch, parser refusal, evaluation error or timeout is failure/blocker, not successful adverse case. Retain actual phlo, root, own-log replay, source bytes and observations; not independent fresh play identity.

## Mapped received native evidence: original G stall

evidence/dev4-g-stall-source-audit.json is a read-only source/log audit of both actual Dev4 traces, not a new execution/replay. Included 32 raw occurrence indices per case and exact hash refs are from Debug records. Source-indexed two ground observations [1,B0] and [13,C0] are actual received output-channel values, not raw event-payload records. Exact generated g-positive/g-delayed.rho and log digests recorded.

| Occurrence (zero-based in case-specific step-2 capture) | positive | delayed |
|---|---|---|
| state initial / reinsert / reinsert Produce | 0,16,27 | 0,16,27 |
| state matched COMM (actual producer hashes joined) | 10,21 | 10,21 |
| deliver COMM | 6,18,30 | 6,19,30 |
| advance COMM | 13,24 | 13,24 |
| state final Consume, unmatched | 31 | 31 |

The third state token's produce hash does not appear in any state-channel COMM, despite a third dispatcher COMM and third state Consume record. Both logs have 32 records and 9 COMM, no guard charge, exactly two g-accepted values and **no g-status (including no Pending)**, no refused value, guard, product or W. Own-log replay receipt matches root/cost/values, not independent performance/fresh execution. This is more specific than D1 missing: failed before D0 admission despite D0 delivery COMM. Debug Produce output_value empty here; no actual state token body or match binding recoverable. Cannot infer whether third token has wrong arity/value, pattern, substitution, persistent continuation reuse, or scheduler/matcher interaction. Do not call this a runtime defect.

Two minimal native probes isolate repeated delivery with seven-Boolean state token, both requiring the same three actual receives/publishes and final state. One uses persistent advance with reply capability, other inlines reinsert/ack in deliver; same expected state vector. Compare actual native receipts:
- persistent fails, inline passes: investigate application trampoline/use of reply capability; not proof of runtime defect.
- both fail: inspect actual state at third receive/reinsert, pattern/arity, match binding and native event/source; determine precise unsupported step.
- both pass: re-test original exact source with body/parent guards and scopes; inspect substitution/data shapes in original.
Original failed evidence immutable regardless of result. Probe data are diagnostic state observations, not C proof/decision labels.

## New G-prefix candidate (bounded finite specialization)

The candidate is a specified rho process, not Python computation of actor outcomes. Only first 20 actions (s000..s019) of BOTH 67/37-step schedules exercised. Delayed prefix ends after s017 and retains actual D1→B private output; not delayed-no-S whole scenario. For each B,C,D, one-shot private state continuations carry head depth and six admitted body-ID slots initially -1. A silent, sends to A queued but not released. Finite worker unroll avoids **unverified** repeated state/advance trampoline; proposed bounded alternative experiment, not accepted general implementation. Controller grants local service or releases a single already-produced private queue element, waits for actual ack; never injects body, proof, lock, terminal W, decision, or indexed result. Grant is modeled protected local service, not graph mail. Native graph state determines guards. Source step index is not actual reducer log order.

- Actual Init creates own depth-zero record only with empty own head/slot. At Wake actual head=0, exact B/C/D roots accepted, own depth-one slot empty; creates child using actual admitted root slots. No graph delivery during local service.
- Immutable six-body fixture: exact body ID, record ref, author, depth, parents, complete closure independently bound to private source/destination/depth queue. Source child constructed from admitted roots, not projected R01 arrival input. Fixed finite membership/closure check, not arbitrary GSLT graph verification or crypto; actor stores admitted IDs relative to pinned immutable table instead of arbitrary DAG.
- Each deliver_pending releases one actual sender queue; actor receives envelope, validates independent expected complete closure; refused/duplicate in bound gives diagnostic, not negative W; stores ID and acknowledges. R02 general duplicate inert/retry requires further implementation; harness stops on refused test input.
- B first scan after five later messages tests exact finite tuple; actual state [0,1,2,10,11,-1] exhausted in this fixture, not absence in all views or signed negative. After held D1 received, second reads [0,1,2,10,11,12], emits checking and actual snapshot with exact context. Private readyB output carries actual profile/domain/table/context/target/prior/gen/stage/scan source-step/B0/B1/C1/D1 and six IDs; **no consumer in this probe**, deliberately no literal precomputed W. DDL install may pass separately; no new proof accepted from this specimen. No check attempt, persistent job, retry, pin, selector, commit or issue yet.
- Early Wake adverse: only B init, local grant missing C/D roots must refuse and stop, no child or proof. Same native worker generation, independent expected negative. Guard test, not S-delay test.

### Precise reference translation

generated/binding.json: R01 symbolic hashes, named body IDs, real table record refs, never equate any with native execution/store hash. Table digest 6bde446a... context 84, outer goal 132, All-goal 133, scope exact shared-bcd.json (fixture_scope in binding.json, not a real execution identity or check capability); B0 body 0 **record 1**, C0 body 1 record 4, D0 body 2 record 7; B1 body 10 record 13, C1 body 11 record 19, D1 body 12 record 25. Target=0, prior genesis, gen=0, stage 0, BCD, +t Co APBy(B0), independent open ABCD; leaves 158/177/196, tuple 206, All 201, One 202, Manifest 207, M=1. Actual install digest from Dev4 evidence 5c59e26a... (not source SHA). Complete snapshot enables subsequent real exact rule/join; Dev1/2/4 must bind actual leaf refs/typed native terms from admitted IDs/active independent scope, not independently emit copy of positive.rho or equate scope digest with authentication.

### Actual source map candidate (not actual raw native occurrence mapping)

| Scenario/source location | Proposed T projection | Evidence required in actual run |
|---|---|---|
| gate + state joint receive, guard true | WORK_ADMIT, T-G Init/Wake (G0) | raw gate & own-state COMM + actual guard, work keyed by own head |
| create output/next own-state | G_CREATE_ACCEPT (A0-2/T-G) | actual state token, own identity/no skip, body/closure, source output occurrence |
| queue X depth Y to Z production | G_SEND (G1) | actual private queue Produce carrying package, source/body/dest |
| gate & same queue joint receive, forward inbox | boundary release, G_ARRIVE (G1) | actual matched Produce and release COMM, actual inbox/actor receive |
| inbox & actual state receive, guard true | G_ACCEPT (T-G) | actual check/accept and next state, exact immutable body |
| state receive with local scan grant | T-A Idle/Step, bounded scan | own state, no incoming graph envelope, exact admitted IDs |
| exhausted observation absent D1 | SCAN_EXHAUSTED (G2 conditional) | actual finite fixture guard; no negative W |
| six-body snapshot and readyB send | snapshot/candidate for CHECKING | consumed state refs and readyB Produce; no further logical work proof |
| refused check and false ack | diagnostic G_REJECT or Wake not admitted | guard false and unchanged state, NOT W− |

Generated source visible step tags/channel names; record actual run ID, execution/deploy ID, raw producer/consumer hashes and unique occurrence index, channel, payload/body and scoped cause links separately. Current runner receives fixed manifest, reads ground values at evaluation end, sorts indexed observations, reports Debug IO/COMM hashes. Does **not** expose state token values per COMM, unique source mapping, external queue/gate APIs or JSONL handshake. Observation values are not individually authenticated raw events. No map claimed normalized observe.py native event; require Dev4 actual instrumentation/immutable log association; never generate missing events. Runner initial synthetic deployer is not four independent network actors. No use of substrate finality or shared RSpace order as C evidence.

### Next integration and first unsupported points

Dev4 runner can execute five manifests without runtime change. Existing 67/37 driver requires actual hello/start, protected service and queue release plus raw occurrence/scope extraction; unavailable in f8a9d24. For full proof-to-actor coupling, consume actual readyB and validate expected active independent scope, actual native specialized leaf paths/comparisons, four-step guarded machine and consuming join, then persist actual pin/lease. Reconcile Dev1/2 exact reference; no synthetic proof receipt. Until actual positive/delayed G prefix run, no pin/fit/S wait/receipts or I emit claim. No changes to Dev4 branch or node; Dev4 sole assembler. All original R02 simulation obligations open; one-shot finite unroll does not prove protected recurrent admission, general scheduler fairness, durable logical job, wider graph/DDL validity or S service.
