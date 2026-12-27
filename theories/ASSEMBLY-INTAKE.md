# Assembly intake for Dev2/Dev4 — 26 December 2026

Exact reviewed inputs (local, not remote publication): Dev1 e13b9e7fcdedb3b68f1eb1048e05d9c4e7d49860; Dev2 1c1f09527b3146ed96296ded4c4b603a36367ce8; Dev3 65561da29d4d2d4f10295920c5cf2d80a87bb567; Dev4 5fdd1304ca3d84998da40efd3cc089021600dd79 (W control). Common base a542794677169a1ed1576bf36f2aaa96de5d57dc. Use Dev1's actual R02 theory and fixture as the authoritative application component; Dev2's earlier copies are R01, NOT a second install. All runtime/dependency pins unchanged.

## Exact common proof

- h=84, stage=0, B0=0, C0=1, D0=2, B1=10, C1=11, D1=12; six-body view (all later bodies have all three roots).
- Claim: point B, open ABCD, positive threshold t, formula 131 (exists-open(box(APBy B0))); chosen tag BCD, product goal 133 / formula 130 (Box APBy B0), leaf formula 129. Outer goal ref 132; leaf goal refs 134,159,178; leaf proof refs 158,177,196; actual leaf bodies 10,11,12. Strict target 0, M=1, support exactly 6, nil 197, ordered slots 200,199,198, All 201, One 202, tuple 206, manifest 207. See shared-bcd.json and fixture.json. All numeric refs are scoped to the actual immutable table and its independently admitted context.
- R02 table SHA256 6bde446a0123039afe5b32ff9272764c0a646659c985265c820580cb11050a5c; actual fixed scope from shared-bcd.json: profile C, domain C-fixture, run BCD-demo, observer fixture, target 0, prior genesis, generation 0, invocation check-0, theory CProofSlice-R02, rules AX-C01-R02/COM-02, frame I=ABCD;Q=5, dictionary finite-id-v1, valuation fixture-v1. No reuse of Dev2's old projected table/scope digest. A different actual projection requires new checked table identity, caller scope and manifest bindings; neither hash is a native wire identity.

## Key migration confirmed on both reachable R01 specimens

Tests/dev1/check_r01_intake.py independently walked actual record refs from the two R01 manifests using the exact Dev2 bundle's fixture. All 122 reachable records of strict root 207 and all 104 of reflexive root 335 matched byte-for-byte except the 4 explicitly specified key changes in each. R02 strict 207 passed, R02 ordinary W 330 passed, R02 strict reflexive 335 refused ("strict later"). This proves a finite record representation translation, not canonical identity equivalence. Full unrelated R01 open-dependent rows are not admitted.

| R01 literal | R02 literal |
|---|---|
| slot(1,...), slot(2,...), slot(3,...) for B,C,D | slot(keyMember(B),...), slot(keyMember(C),...), slot(keyMember(D),...) |
| one(r(132),0,r(201)) | one(r(132),keyOpen(BCD),r(201)) |
| one(r(270),0,r(329)) | one(r(270),keyOpen(BCD),r(329)) |

Use named R02 keys for all construction and consuming patterns; binary children keyChild(1/2); opens canonical BCD,ACD,ABD,ABC,ABCD. Update Dev2 source generator, literal selects, install source and tests rather than editing only expected observation files. Confirm full theory sha and generated native image on install. No reusing stale provenance/digest or old reference checker identity; use Dev1's current adapter rather than copied R01 implementation.

## Required operational splice (Dev2/4 implement/run)

1. Retain the independent expected caller scope, owner and role/slot/goal for each AP leaf; validate actual record and native projection on the same table. The three NLeaf projections come from each actual APByProofRef path/comparison data (bridge.native_leaf); do not substitute a fixed positive machine independent of incoming leaves. The positive projection values are in shared-bcd.json.
2. After the real scoped terminal join admits three current checked leaves, use actual captured typed NLeaf terms b,c,d to construct NMachine go(ng(h0,B,ABCD,pos,t,B0),BCD,d0,d1,${b},${c},${d}); apply the installed generated OSLF four-tau query to that subject (exact terminal done(h0,B0,BCD,B1,C1,D1)). This must causally gate the same product construction/witness, not a parallel unaffiliated control. No check-label trust. Proposed minimal join/guard splice files tests/dev1/rho-join/positive.rho, wrong-path.rho, duplicate-B.rho; NOT RUN on the node. Dev4 can separately run these for focused admission/guard controls before integrating actual scoped Dev2 proof output. Actual source/trace evidence has to show how real Rec/receipt and NLeaf were linked.
3. Construct keyed slot records using actual consumed leaf proof refs, then All 201. Consume only an active, independently scoped product matching expected All goal 133, selected slot BCD and actual proof provenance. One 202 must bind the same accepted product, independent outer goal 132 and expected owner before forming strict Manifest 207 or observation. Reference ProductPort models this and rechecks the actual factor proofs; a Python object identity is not a native capability, nor does it prove an owner-registry race. Dev2/4 own actual private one-shot gate and stale/forged/duplicate/refused/retired/missing native tests. No public input or self-described result may mint W.
4. Dev3 historical G inputs may align via validated body metadata, not numeric identity alias or injected outputs. No C decision, selected pin, lease, lock, vote, checked advancement, trace event or resource cost inferred from this one proof. Observe only actual app source occurrences.
5. Dev4 capture actual install ACK, literal category/term admission, guard and COMM, positive/adverse result, charge/own recorded replay/root. No native C outcome from the W control. Report budget refusal separately from nonholding, and full app runtime vs external proof check. Do not use ordinary CLI precompile.

## Evidence and limits

Original MettaIL native standalone result in tests/dev1/mettail-native-run.txt remains applicable to byte-identical CProofSlice.theory and native cases; no node or native build rerun in this assembly handoff. Local reference checks in tests/dev1/product-port-run*.txt (27 controls each, ordinary/optimized) and r01-intake-run.txt (both modes identical). ProductPort uses a minimal invocation-local one-shot registration model in ordinary Python API. Actual native registry atomicity, authenticated scope, scheduler, CFL, installed-theory guard, log/replay, protocol and observer adequacy NOT RUN. No node or other agent branch changes. No Gate 1 closure.
