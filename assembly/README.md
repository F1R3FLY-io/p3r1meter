# NATIVE-PROVISION-R01, Dev 4: exact bounded C candidate

## Custody and execution
The application is on Dev 4's OWN local branch. The exact starting base and
runtime pins are in runtime.json. This assembly merges the exact latest Dev 4
5fdd1304ca3d84998da40efd3cc089021600dd79, Dev 1
e13b9e7fcdedb3b68f1eb1048e05d9c4e7d49860, Dev 2
1c1f09527b3146ed96296ded4c4b603a36367ce8, Dev 3
65561da29d4d2d4f10295920c5cf2d80a87bb567 and Manager recipe
6e86531c66a53d108944af8637d1adbfc8c1a2b8. Original inputs preserved
in history; no runtime source change, network peer, Casper or host dispatch.

```sh
python3 assembly/admission.py
python3 -O assembly/admission.py
python3 assembly/generate.py
python3 scenarios/test_observe.py
python3 -O scenarios/test_observe.py
# Set private absolute P3_RUNTIME/CARGO_HOME/RUSTUP_HOME/CARGO_TARGET_DIR
# and signed private prerequisites per docs/provisioning.
scripts/runtime.sh build
scripts/runtime.sh run assembly/generated/dev1-BCD-positive.json
scripts/runtime.sh run assembly/generated/positive.json
scripts/runtime.sh run assembly/generated/stale-completed-product.json
scripts/runtime.sh run assembly/generated/forged-product.json
# remaining manifests are fresh isolated cases, NOT sequential shared state
scripts/runtime.sh run assembly/generated/g-positive.json
scripts/runtime.sh run assembly/generated/g-delayed.json
```

Generated JSON manifests are independent EXPECTATIONS, not results.
The external runner records actual response, actual source bytes and Par
encoded lengths, native guard charges and COMM log, pre/post root, cost plus
booked work and actual own-log replay. Only explicitly indexed G observations
are sorted for comparison; storage enumeration is not an event log.
The original W control remains unchanged in purpose.

## Source mapping and limitations
- Dev2 R01 copied theory has integer slots and no generated BCD machine.
  It remains historical under protocol/fixtures; do NOT install that
  copy for this candidate. We install the exact Dev1 theory in theories/.
  The typed keys are keyMember(B/C/D) and keyOpen(BCD). Dev1's bridge
  independently checks and translates the exact R02 fixture/leaf DAG.
- Context h=84, table digest 6bde446a0123039afe5b32ff9272764c0a646659c985265c820580cb11050a5c,
  stage 0, fixed outer goal 132 and product goal 133; exact leaf goals
  134,159,178 and proof refs 158,177,196; body refs 10,11,12. These are scoped
  reference-table handles, not independent global IDs. Synthetic external
  auth, six-body view and immutable table are assumptions, not native
  cryptography or a general graph checker.
- Native factor slots carry separately supplied scope, role, slot, goal,
  proof, body, depth. Actual typed NLeaf inputs feed the generated four-step
  NMachine guard (BeginStrict/CheckB/CheckC/CheckD). Guard success alone enables
  checkedInput and typed keyed slot construction; literal exact slot receives
  plus checkedInput are the only route to register the checked All. The
  independent strict target/bound is d0/d1; this specialization has only
  depth-one approvers, not a general max algorithm.
- IR-R02-07: actual All is the exact typed rec all(r(133),r(200)). The
  one-shot registry holds independent checked scope/invocation/goal/role/
  slot/proof after guard plus actual slot join. The consuming combineOne join
  needs exact All, actual product envelope, the same registry token and required
  work token; compares both to independently fixed expected scope/new invocation,
  goal 133, All/BCD, proof 201. On rejection tokens return and no One is emitted.
  On acceptance the tokens are spent, One/Manifest created, exact typed
  receives project actual manifest fields. No external/public channel for
  product admission or registry mutation; forged control is an intentional
  injection into the private product path without checked registry authority.
  Stale completed product is checked with old scope and rejected at new.
  Old duplicate and duplicate active products cannot produce a second One in
  this one-shot invocation. An intentionally misrouted old factor fails before
  guard. A separate completed product retirement consumes/replaces the same
  token before releasing the product. This is a serialized finite controlled
  interleaving, NOT a concurrent persistent registry proof; arbitrary concurrent
  producer/registry/owner races and fair retry remain outside this slice.
- External admission.py independently checks the immutable actual All proof,
  expected context/goal/role/slot and active invocation; no truth from label.
  It is a reference helper only. Native admission and guard are separate.
- G positive/delayed reuse Dev2's actual six original Dev3 R01 acquisition
  event inputs (indices 1,13,19,25,37,50); delayed omits event 50. Native
  deliver/state/advance code must independently reach ready. No expected
  C transitions are inputs. This is the historical finite G-prefix
  specialization, NOT the current Dev3 67/37-step driver, multi-actor
  acquisition, G/A/P/S/I or finality. The newer driver requires real
  subprocess adapter handshake and actual per-actor channel/execution/COMM/
  guard/subevent extractor. First missing boundary is fresh A/B/C/D start and
  graph.init protected service; no synthetic source occurrences accepted.
- No signed refusal/retirement-as-negation, signed W from absent evidence,
  production authority, full consensus decision, COM-02 lowering/adequacy,
  Gate 1/2 or client equivalence implied. Independent review required.

## R02 continuation: staged historical G, budget, and actual diagnostics

The unchanged same-deploy G actor is retained with its failed expectations.
A read-only hot-store diagnostic exposes the stalled state datum and receive
patterns by their actual channel hash. It is an observation, not a verdict
about the runtime's cause. The generated staged variants preserve the six
historical input indices, bodies, transition predicates and guard/join logic.
The only input actions are external deliveries, finish and (in the service
variant) a request to service a local job; the private ready token is emitted
by the native actor, never by the harness. The runner compares cumulative
observations from actual storage for explicitly listed snapshot channels;
the default observation remains fresh. The expected JSON is not fed to Rho.

```sh
python3 assembly/g_boundary.py
python3 -O assembly/g_boundary.py
python3 assembly/extra_controls.py
python3 -O assembly/extra_controls.py
scripts/runtime.sh build
scripts/runtime.sh run assembly/generated/g-service-positive.json
scripts/runtime.sh run assembly/generated/g-service-delayed.json
scripts/runtime.sh run assembly/generated/dev1-BCD-budget-named.json
scripts/runtime.sh run assembly/generated/dev1-BCD-budget-retry.json
# historical failed expectations (expected nonzero, retain stderr/stdout):
scripts/runtime.sh run assembly/generated/g-positive-inspect-original.json
scripts/runtime.sh run assembly/generated/g-boundary-positive.json
scripts/runtime.sh run assembly/generated/dev1-BCD-budget-split.json
scripts/runtime.sh run assembly/generated/dev1-BCD-budget-undecided.json
```

The split boundary without a separate service action still fails positive:
actual checked All but no final manifest at the assertion. The explicit
join of private ready and service request yields the positive manifest;
the delayed case remains pending with no proof even if check is requested.
This is an exposed app-side boundary, not a change to evaluator order.
It is one historical observer, not authenticated A/B/C/D, G/A/P/S/I,
actual 67/37-step driver or a decision/issue experiment.

The budget test charges a named private guard wallet, not the enclosing
deployer. A cap of 10,000 laboratory units induces a real starved guard
(11 charge) and no proof; a separately funded retry on a retained guarded
receive produces the proof with nonstarved charge. No negation is inferred
from starvation. The all-wallet split and unnamed funding attempts are
retained as failed controls, not claimed as working refusal. Observations,
actual log and total accounting are replayed before checking expectations
where evaluation itself succeeded. No change to runtime or ledger semantics.
