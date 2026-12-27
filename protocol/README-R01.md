# Dev 2: NATIVE-PROVISION-R01 / bounded BCD CFL application

**PROVISIONAL; native source and test runner uncompiled/unexecuted.** This is an application candidate for the pinned F1R3Node-Rust, not a node change, consensus decision, full C implementation, production admission or a passing native GSLT proof gate. Dev 4 is responsible for assembly, runtime test insertion in a disposable private checkout, and the full application runner. No merge to main or PR.

## Pins and provenance

- p3r1meter base: a542794677169a1ed1576bf36f2aaa96de5d57dc, tree be08acf690b1879859c5e6cc2746a83078f1b126.
- read-only runtime: 946db6b7bd119a928300b1bce529093d4afa5234 (tree 5450d0e17e7c39b7d4aa02cec7eb6af813eaab11); Cargo.lock SHA-256 805ff5ed333f3b6f1c4a4d09c7dcff023cc78dd5cc7c74adbe982dedc26b0de5; rust-toolchain 1.97.0 minimal + rustfmt/clippy.
- Rust 1.97.0 commit 2d8144b7880597b6e6d3dfd63a9a9efae3f533d3; Cargo 1.97.0 c980f4866; seven MettaIL Cargo dependencies 8617ef98311f49623bdb90a261fc4bb7668c216a; rholang-rs 360a286142421d349504fdedce0f2d5d8e78391f.
- Dev 1's delivered R01 specimen ZIP 93d421f0b71c77a7348e6c41f910bd8b0385499b35e12c3cdd13a79803dc48fb; its closed theory/module, reference checker and original fixture/index are copied byte-for-byte as a temporary local reference dependency under `protocol/`, not as a competing theory. Replace copies with Dev 1's exact reviewed commit on assembly, verify interface/digests. At specialization time no collaborator application commit was available to consume. No independent numeric handle equivalence across tables.
- Dev 3's R01 trace fixture ZIP 239e23843831e6b5a7905834edb2cccb9d68fdbb53cf56207ee1b8a2020a717a; exact 288/420/98 alternative traces preserved for input custody, not combined. `scenario.py` uses only one six-body G prefix of the positive alternative. The R02 packet 26342f1c7e4b9fc8156682fb81d0f42e3d2b6dad52d7989d10793b3bf7e06369 provides independent corrected checker copied byte-for-byte. See `fixtures/provenance.sha256` for consumed member hashes.
- Synthetic external sign/closure data trust boundary: Dev1's fixture auth map models independently authenticated inputs; Dev3's fixture hash labels model symbolic IDs. Neither is a signature or node/native cryptographic authority. The actor uses a fixed mapping of actual symbolic bodies to integer refs. The generated specialization explicitly does not accept arbitrary network clients/records.

## Run order

From this checkout, Python 3 standard library only:

    cd protocol
    sha256sum -c fixtures/provenance.sha256
    python adapter/prepare.py
    python adapter/scenario.py
    python tests/check_bridge.py
    python -O tests/check_bridge.py

The last two independently translate actual Dev1 carried AP paths/comparisons, goal indices, All/One tags to R02, not rebuild a proof by truth. Both passed identically in Dev 2. The fixture contains AP-only contexts: unrelated original R01 open-varying synthetic rows are **not admitted**. No general atomic-row or binary-connective proof assignment is implemented here. Finite DAG reference bodies remain bounded; table identity and independent caller claim are separate. `generated/expected.json` means expected only; NOT observed. Source generator is a fixture specializer, not a runtime protocol engine. The generated .rho files are the application processes, including each actual communication, choice, join, rule constructor and observation.

Native installation uses `generated/install.rho` through installed-theory `RhoRuntime::evaluate`. The standard CLI precompile rejects typed terms without installed theory and is not a valid native check. The PINNED runtime and its toolchain remain unchanged. Dev 4/IR only: authorized private disposable runtime copy, existing dependency settings and Cargo.lock intact, copy `protocol/tests/native_cfl.rs.fixture` to the disposable runtime's `rholang/tests/p3r1meter_cfl.rs`. Set:

    export P3R1METER_CFL_GENERATED="$(pwd)/protocol/generated" # use absolute path to app checkout
    export RUST_MIN_STACK=8388608
    export CARGO_BUILD_JOBS=3
    export CARGO_PROFILE_DEV_DEBUG=0  # optional, disclosed
    # Set private absolute CARGO_HOME, RUSTUP_HOME, CARGO_TARGET_DIR and PATH.
    cd /absolute/path/to/disposable/pinned/node
    P3R1METER_CASE=positive cargo +1.97.0 test --locked -p rholang --features f1r3lang-ddl --test p3r1meter_cfl -- --nocapture
    P3R1METER_CASE=reflexive cargo +1.97.0 test --locked -p rholang --features f1r3lang-ddl --test p3r1meter_cfl -- --nocapture
    cargo +1.97.0 test --locked -p rholang --features f1r3lang-ddl --test p3r1meter_cfl -- --nocapture

A native failure must be preserved as such; do not weaken the tests or change node production semantics. Harness requires positive install ack, no evaluation errors, literal observation/terminal values, no false/missing/invalid W, own-log replay equality of errors, costs, observations and root, recorded guard charges and ground Par encoded sizes. Rho runtime execution has not occurred in this session; rustfmt parse of the runner is not typechecking. Neither actual rule-generated OSLF checking of an AP derivation nor typed transport is demonstrated. Log actual first install/parse/sort/where/guard/runtime refusal before proceeding, and distinguish native record body sizes from whole proof table and external fixture sizes.

## CFL flow and boundary

- Independent caller plans (explicit fixed refs and expected `goal(h,min J,I,+t,Co)`) in adapter/prepare.py are specified separately from incoming record/terminal envelopes. Their scope binds external fixture scope, full table digest, stage, generation/invocation,target,role and claim. The external checker validates the table, exact AP evidence, support, auth fixture and precise AP leaf indices against caller goals. There is no trust in a public result send. Source specializer injects private test inputs, and covers transport mutation after checker. Real admission/crypto/acquisition adapter is missing.
- Each of B,C,D has an exact private terminal slot. One consuming join checks caller-supplied scope, role, slot, goal, and (only for Ok) proof, body, depth. Refused/Retired have no proof reference (-1 sentinel). Missing leaves pending. One native typed guarded consuming join reads three actual `apby` records; D where guard must match its independent expected literal, B/C/D also checked against exact expected term. This is a **closed** specialization and not arbitrary AP derivation checking by generated OSLF.
- Native term filling builds each ordered `slot` record using actual leaf proof handles, then emits `all`, checks actual outer goal and owner generation and emits `one` at the independent claim. Allocated record indices/next refs come from caller plan and checked table. All/One refer to actual preceding checked slots in that immutable finite DAG; they are not nested monolithic terms. Strict manifestation checks actual externally admitted depths > target, computes max via native processes, fills manifest, and extracts actual typed values through pattern holes before ground observation. Only accepted strict observation discharges the private required token. Refused/Retired/invalid/missing do not become signed W or advance a logical cursor. Retaining a token does not prove fair retry or scheduler liveness; full logical protected dispatcher/lease/worker registry and conditional G2 fitting are outstanding.
- Ground observation channel `p3r1meter/cfl/observation`: [scopeDigest,h,target,"BCD",anchor,tupleRef,wRef,M]. Positive [33e79cdbecd95dc6fcf1fb08543f8645e47a25306ec64f6c23f112c0a4600974,84,0,BCD,0,206,202,1]. Terminal channel `p3r1meter/cfl/terminal`: e.g. "not-strict" for the valid ordinary reflexive W; "wrong-outer-goal" for genuine wrong-p and wrong-O proofs; "misbound-result" wrong slot/scope/factor goal; "refused", "retired", "retired-owner". False guarded join and missing/duplicate-with-missing produce no W or diagnostic; duplicates of the entire valid B slot permit one observation only in the closed one-shot receive. No assertion of general untrusted duplicate/stale registry behavior. Separate reaching-back positive/negative programs use common Ref/Rec constructors.
- Independent semantic proof obligation: no DDL rule here derives Checked from Rec; this release is the permissible **explicit transitional adapter**. Do not claim DDL parseability, a literal where guard or transport of an externally checked proof ref establishes native proof verification. A future generated machine must check the real immutable record DAG, graph, paths, AP factors, expected claim, context, and strict manifest on its own, with native cost/refusal distinctions. Dev1 owns component GSLTs. General COM-02 proof assignment and machine-kernel adequacy remain open.

## Dev 3 scenario interface (first G-prefix only)

Project actual Dev3 positive G input event indices 1 B0, 13 C0, 19 D0, 25 B1, 37 C1, 50 D1 for B. The specializer joins each original arrival to its preceding source create event to carry real synthetic body metadata. Native deliver contract receives event index, kind, actor, hash, author, depth, exact parents and private reply. Its mutable state begins empty. Each checked root/next body advances a one-shot flag; exact later body requires all three actual roots; duplicate accepted id is inert. The scheduler driver delivers next only after native ack. Once all six flags are true a protected ready token triggers the same witness application; event source order itself does not make it ready. `scenario_g_delayed` explicitly truncates the schedule before D1 arrives, leaving pending. No universal arbitrary out-of-order buffer/retry. Native `g-accepted` is [sourceIndex,symbolicHash] and `g-status` is "ready"/"pending". These are acquisition/observation source candidates, **not a checked C decision**.

Dev3 T-G/A/P/S/I, scan/pack/pin, vote/seal/checked commit, WAIT/nonfit and indexed issue, child/staging/OBS, actual independent actors/services and local-node deployment still require integration. The scenario does not import Dev3's SLOT_OK, CHECKED_COMMIT or other derived outcomes as authoritative inputs. Dev4 should use actual scenario stimuli and native transitions to produce those outputs, retaining all R02 service and missing/adverse obligations. No proof or performance claim from one synthetic schedule.

## Build outcome in Dev 2

Rust private 1.97.0 official checksum-verified rustup bootstrap installed, exact Cargo/compiler ran, trivial Rust binary worked. Focused locked command targeting the three existing tests reached dependency compilation; libz-ng-sys v1.1.29 CMake build failed with "failed to execute command: No such file or directory (os error 2) / is cmake not installed?", exit 101, 2m47.323s. No tests ran. Environment approval layer rejected pending private signed Debian package-index retrieval. No bypass or alternate package fetch attempted. User/Manager must authorize an available approved CMake/native dependency route if needed; Dev4 has independent environment responsibility. No node patch applied, no node repository write.
