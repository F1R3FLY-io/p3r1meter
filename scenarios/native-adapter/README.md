# Dev3 R03 real boundary candidate — NOT RUN NATIVE

Source-only application-side intake for Dev4, not a replacement for the
19:05 comparison baseline or historical single-observer staged G evidence.
No node/runtime edits. The 67 and 37 input schedules remain byte-identical.
This is a finite unrolled **experimental actor implementation**, not an
adapter that retroactively labels the single-observer acquisition as three
actors. It shares fixed body/record fixture bindings with Dev1, not the
historical acquisition trace. It is not yet a general C actor implementation.

## Boundary, protection and evidence

* A fresh in-memory play/follower pair persists across interactive JSONL
  calls. Each call evaluates the actual submitted Rholang input and replays
  its own actual log, checks consumption, equal roots, observation payloads,
  producer identities and total charged work. Session randomness is fresh
  synthetic bytes; replay reuses the exact per-evaluation seed. The
  runtime's single synthetic deployer is not three cryptographic actors.
* `start` evaluates only actor definitions, private initial tokens, and
  observation descriptors. A has distinct private silent state; B, C and D
  have separate private chains of linear state names, one current token each.
  All 18 directed G queues (including six to silent A) are actual private
  native names. The driver never gets a write-capable API to the queue or
  state. Read-only diagnostic descriptors carry the actual native Par names,
  only in the disposable lab. Those descriptors and run-specific public grant
  channels are **not** secure production interfaces; no arbitrary deploys or
  peers are admitted. Actor independence here means separate local native
  state and envelope origin, not distributed isolation or signature security.
* Only `@"run-specific grant channel"!(true)` is evaluated per input.
  Init/Wake join the grant and actor's prior private state. Release joins
  grant and a previously observed private queue; forwards the actual
  six-field immutable envelope to a private recipient inbox. Receiver
  validates fixture author, exact body/record/depth/parent/closure binding and
  prior admitted roots before a new private state token. No input body,
  target derivation, expected value, candidate W or vote is injected.
  The finite worker order is intentionally specialized to the identical
  first 20 schedule actions; an altered order is refused, not simulated.
* Source-map revision `dev3/r03/private-queue-produce-comm-v1`:
  - Real stored datum source hash/channel hash must match exactly one IO
    Produce in the current native log. Read-only channel hashes come from the
    native hash provider applied to actual Par names. An absent/ambiguous
    match means extraction stops; no invented subevents. Every normalized
    event is one actual observation Produce.
  - Root/init and wake map `create` to G_CREATE_ACCEPT only after native
    prior-state COMM, next-state token, true acknowledgement and marker.
    The native queue datum itself (not a separate `send` echo) maps to G_SEND.
    Send identity is the actual producer hash; complete closure is captured.
    Creation and queue outputs are siblings of the guarded state transition
    (no false causal/log order asserted between their separate Produces).
  - G_ARRIVE requires the same actual pending producer hash AND channel hash
    in a unique COMM joined with the actual grant, removed pending token,
    and exact native recipient arrival marker; link to previously captured
    G_SEND. G_ACCEPT requires the subsequent local state/accept output;
    fixture checks are ordinary Rholang and private synthetic origin, not
    crypto auth or generic recursive validity.
  - A state COMM and next-state token are recorded independently, and
    unrelated actor state/queues must not change. The state and ack are
    observed after evaluation, not presumed from an ack produced in parallel.
    Scans of the **fixed unique BCD tuple** map ordinary native exhaustion or
    checking diagnostics only. Checking requires the private readyB datum
    emitted by actual local state. This is not a general finite cursor or
    actual native proof invocation; raw snapshot/ready payload retained.
  - Native guard charge placements are captured on IO events (and COMM
    components for audit), with actual receive hash/phlo/starved. No guard
    charge invented for ordinary `if`, no signed negation from exhaustion.
    The source does not map WORK_ADMIT from a service-time marker, as this
    has not established an independent required-work obligation. No slot,
    proof, pin, lease, phase, lock, vote, journal or issue labels synthesized.
* Scope is bound to actual run-scoped fixture datum, actor graph invocation,
  fixed target/prior/genesis/shard. Raw diagnostic scan/ready includes the
  fixed context/table digest and actual scan source step. A proper scoped
  proof invocation and typed slots from readyB are still missing.
* Raw inner transcript records exact Rho source, read-only query specs, full
  log with actual event indexes, COMM/guard hashes, datum hashes/encoded
  bytes, roots, costs and replay, including intermediate actual trace
  before extraction. Driver transcript retains adapter refusals. Capture
  ordering is source-map grouping, **not** global reducer or consensus order.
* Handshake checks exact detached clean runtime, lock, staged assembly
  ancestor and tracked exact adapter source in the named application commit.
  Binary hash is recorded; link provenance is separately verified by Dev4/IR.
  No theory installation is needed for the ordinary CFL G prefix; a real
  proof connection must install exact CProofSlice and bind typed ready input
  in this same live actor session.

## First run (Dev4 owns assembly and native execution)

Keep Dev4 original baseline and staged evidence unchanged. After Manager
intake of exact Dev3 commit, assemble on Dev4's own branch including
4836b7f9 and this source; no mutation of Dev3 or protected runtime refs.
Reuse Dev4's verified private lock/cache. Do not start a redundant build.

```bash
# APP: clean assembled commit containing R03 sources and staged-G ancestor.
# STAGED: detached exact 4836b7f9 source (may be APP if runner bytes unchanged).
# P3_RUNTIME: exact detached runtime; CACHE_LOG: verified existing Dev4 build.jsonl.
# Retain original runtime.sh verify environment and private cache configuration.
"$APP/scripts/runtime.sh" verify
mkdir -p "$OUTPUT"
python3 "$APP/scenarios/native-adapter/build_session.py" --assembly "$STAGED" \
  --source "$OUTPUT/p3-session.rs" --build-log "$CACHE_LOG" \
  --binary "$OUTPUT/p3-native-session"
# First actual minimal handshake/start, 3 root inits, 1 release (s003).
python3 "$APP/scenarios/drive.py" bounded-BCD --stop-after 4 --timeout 120 \
  --out "$OUTPUT/smoke" --adapter python3 -u "$APP/scenarios/native-adapter/adapter.py" \
  --assembly "$APP" --runtime "$P3_RUNTIME" --binary "$OUTPUT/p3-native-session" \
  --evidence "$OUTPUT/smoke-native.jsonl"
# Only after first run/extraction succeeds: separate fresh 20-input G/scan run.
python3 "$APP/scenarios/drive.py" bounded-BCD --stop-after 20 --timeout 120 \
  --out "$OUTPUT/gprefix" --adapter python3 -u "$APP/scenarios/native-adapter/adapter.py" \
  --assembly "$APP" --runtime "$P3_RUNTIME" --binary "$OUTPUT/p3-native-session" \
  --evidence "$OUTPUT/gprefix-native.jsonl"
"$APP/scripts/runtime.sh" verify
```

`--stop-after` is a strict prefix capture (no finish/full validation).
Preserve all raw failures with exact first missing call/extractor. In a full
driver run, if every G step succeeds, the first unsupported call is
s020 acquire.check(B, transient_refusal) in BOTH schedules. It is refused
before evaluation, as no registered scoped proof request currently consumes
the actual readyB source. Finish explicitly refuses complete/quiesced.
Dev2/Dev4 should connect actual readyB and the installed-theory/registered
proof path (including retained retry and actual named guard payer), not
reconstruct native proof inputs from expected fixture rows in Python.
Then separate A/P/S/I implementation and source-mapping work remains.
Do not promote prefix receipt to either gate or bounded consensus decision.

## Local tests and limitation

`python3 scenarios/native-adapter/test_adapter.py` and `-O` exercise source
constraints and synthetic **extractor units**, not native evidence. The old
`scenarios/test_observe.py` structural tests are also not native evidence.
Dev3 has no Rust compiler or Dev4 private linked build/cache. The attempted
real driver invocation fails at hello with MISSING_NATIVE_SESSION_BINARY;
zero executed inputs, zero native observations. Rust API and Rho syntax
remain subject to actual pinned link, parser and execution. The local
source derivation from exact Dev4 runner is not a compiled artifact.
