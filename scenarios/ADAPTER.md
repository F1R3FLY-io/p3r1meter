# Provisional boundary / observation contract (not native API)

Dev 3 proposal to Dev 1/2/4. Use a local line-delimited JSON subprocess,
one request/response per line; stdout only JSON, stderr diagnostics. Requests
include request_id, run_id, op; replies contain same request_id and status
"ok", otherwise driver stops (partial receipt retained). Never return
a guessed successful event. The adapter may bridge the actual application's
supported call format, but must not implement its state machine externally.

Handshake (op hello): protocol p3r1meter/scenario-adapter/v1,
evidence_source native-reducer, runtime_commit 946db6b7bd119a928300b1bce529093d4afa5234,
runtime_tree 5450d0e17e7c39b7d4aa02cec7eb6af813eaab11,
cargo_lock_sha256 805ff5ed333f3b6f1c4a4d09c7dcff023cc78dd5cc7c74adbe982dedc26b0de5,
app_commit (40-char actual assembly commit), mapping_revision (source-map
revision), topology isolated-in-process or isolated-local-node, disposable
true, synthetic_identities true, public_peers false, boundary_policy
explicit_delivery_and_local_service. These are adapter assertions to
independently verify. No production credentials or network.

start: create fresh isolated app with distinct actor capabilities and
boundary-only queues, identities A,B,C,D, silent A fixture; initialize
observation buffer (events []). External control may delay delivery or
service, not fabricate any actor outputs, guard transition or state.
input receives one schedule action with id and fields:
* serve_local(actor,service,until?,resource?): schedule actual enabled local
  protected dispatcher/work. Service names graph.init, graph.wake,
  acquire.scan, acquire.check, acquire.pack, selector.pin, registry.retire,
  issue are logical requests, NOT native channel names. "until" bounds
  observation of a real operation; resource transient_refusal is a test
  boundary service disposition, not negative witness or direct state edit.
  Fit means actual computation receives sufficient service. Do not trigger
  Wake/scan/issue by synthesizing a new incoming protocol envelope.
* deliver_pending(lane,source,dest,selector): release exactly one already
  produced authenticated app envelope selected by depth (G) or poll and
  phase (S). Pending envelope selected by actual sender occurrence and
  destination. Absent/ambiguous pending output is a blocker. No packet
  payload supplied by schedule. The S stores remain disjoint from G.
* phase_clock(actor,action,poll,cap?): modeled protected clock service to
  real selector, actions open1/close1_open2/close2_open3/next_poll. App chooses
  scope/lock/vote/WAIT/commit itself. Cap source is the actual measured
  accepted pin; driver resolves size +/- offset from emitted observation.
  Cap must mean the same usable-content unit as the actual app pin, not
  written template byte limit or Python fixture size.
* Each input returns events array including all observed mapped actual steps
  in this bounded window. No hidden incoming mail on serve_local; independent
  logical admissions and async notifications are observable. Unscheduled
  app work may be held at explicit experiment boundary; if runtime does not
  support this without new protocol semantics, report limitation.
* finish returns events [] plus quiesced true, capture_complete true only
  for the bounded observation window, not infinite liveness or node state.
  Report real replay/cost/root/log separately in Dev4's receipt.

Event envelope shape (see observe.py for checked data fields; schema v1 is
provisional). Each event has:
- run_id, seq (strict capture order starting 0), id unique within run,
  label from projection.json, actor A/B/C/D;
- scope: profile C, domain, shard, genesis, target (integer), prior,
  generation (integer), invocation, stage; poll integer for selector labels.
  Use actual named scope and stable invocation; selection labels referring
  to one selector poll share its logical selection scope. Owner advancement
  records the **new** scope and explicitly binds previous generation/commit.
  Pure graph work still binds actual run/domain and owner/head occurrence.
- data: label-specific projected facts (do not derive independent expected
  goal from incoming candidate); causes: earlier observation ids for actual
  causal dependencies. "Earlier" here is capture order in local experiment,
  not an ordering oracle for C.
- native: source "app-reducer", execution (actual local evaluator/deploy or
  runtime execution id), reducer_event (actual reduction/event id),
  subevent (distinct stable source-mapped occurrence when one real atomic
  reduction implements multiple macro steps), raw (actual captured evidence),
  raw_sha256 (SHA-256 of sorted-key compact ASCII JSON canonical raw),
  mapping_revision. Distinguish event identity, execution, COMM, guard
  evaluation, result producer, witness object and auth occurrence.
  A subevent must have a reviewed extraction rule; do not split an event
  into fictitious steps to satisfy tests. If only native deploy record or
  COMM without observable internal state is available, mark blocker.
  Hash checks transport consistency, not signing, trusted origin or proof.

Binding details:
* WORK_ADMIT/ATTEMPT_* /WORK_DISCHARGE: work stable required job ID,
  guard_key actual head/mode/cursor/immutable snapshot key; kind identifies
  local work; attempt fresh physical ID; retained true on refusal/physical
  retirement while work required; reason and actual cause on discharge.
  Actual checked advancement must have newer target and old generation.
* G_CREATE_ACCEPT: actual body/depth; adapter additionally records exact
  parent/closure refs and auth origin for independent adequacy. G_SEND and
  G_ARRIVE bind actual envelope_ref, source/dest, depth and send event id.
* PREALLOC_SLOTS: slots mapping with independently expected goal/context/
  producer/role. SLOT_TERMINAL: exact scope, slot, expected binding, result
  Ok/Refused/Retired; Ok exact witness/check_ref and checked true, no W for
  other terminals. SLOT_CONSUME references terminal id. All/One factors
  reference actual consumed terminals; order B,C,D for BCD. AP leaves bind
  body_ref, expected signed goal. PROOF_OK: terminal, context, expected_goal,
  coalition, anchor, ordered approvers, exact support, manifest, check_kind
  native-ddl or external-checked, check_ref. The latter distinction stays
  explicit; a checked transport is not DDL proof verification. The driver
  checks the exact BCD goal, not all D/K inference rules. Use canonical
  named tags and typed translations for child indexing; no raw numeric alias.
* PERSIST_PIN pin/manifest/size, LEASE pin/hold, ACCEPTED_PIN references
  persist and selector lease plus exact identity/size. RELEASE same pin/hold.
* OPEN1 poll/cap/pin; OFFER references actual sample and accepted_pin and
  matching manifest. S_SEND/S_ARRIVE same envelope_ref/actual send, source,
  dest, poll/phase. SEAL2_OPEN3 values list of actual origin/content references
  (manifest key); WAIT/LOCK reference seal. OWN_VOTE references lock,
  signer, manifest, auth_ref; VOTE_ACCEPT references actual arrived/drained
  matching signer/manifest/auth_ref. CHECKED_COMMIT references lock, exactly
  three vote occurrences, manifest, anchor, logical_prior, journal_ref.
  OWNER_ADVANCE references actual commit and old_generation; S_INERT reason
  late_phase for deliberately delayed offer. Raw event/source map must show
  independent checks/authorization, not just echo expected values.
* ISSUE_ENTRY references commit and journal_ref, INDEXED_EMIT references
  actual entry and body/index. Independent audit checks canonical ancestor
  order/difference and actual atomic cursor; driver checks singleton B0 here.

Further raw evidence needed for full simulation (e.g. auth, exact body
validity, row independence, proof checking, resource charge, replay log)
is not inferable from these fields. R03 adds an uncompiled/unexecuted native session and bounded external-grant
actor adapter candidate in `native-adapter/`; see its README for exact
extraction rules, limits, first unsupported call, and Dev4 linking/run recipe.
The handshakes and native claims are eligible only after real execution and
independent review. Actual check references beyond the G prefix remain the
first application integration dependency.
