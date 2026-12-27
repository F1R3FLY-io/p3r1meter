# C-DDL-R02 scenario harness — Dev 3 / NATIVE-PROVISION-R01

**Status: executable external input driver and structural observation checker;
native adapter unimplemented/unagreed; no native scenario has run.** This is not
the C implementation, a proof kernel, or a device/network scheduler. The
application must supply the real CFL process, DDL checks, and the adapter
described below. The driver never manufactures graph records, AP proofs,
manifests, signatures, receipts, locks, or indexed outputs.

## Run

Python 3.12+ standard library. From app root:

```sh
python3 scenarios/make_schedules.py
python3 scenarios/test_observe.py
python3 -O scenarios/test_observe.py
(cd scenarios/symbolic/r01 && sha256sum -c SHA256SUMS)
(cd scenarios/symbolic/r02 && sha256sum -c SHA256SUMS)
python3 scenarios/drive.py bounded-BCD
python3 scenarios/drive.py delayed-no-S
```

Last two commands deliberately exit **2 / NOT_RUN_NATIVE** absent an explicit
native adapter. Dev 4, once the actual installed-theory process provides the
boundary operations, can align or translate the provisional contract:

```sh
python3 scenarios/drive.py bounded-BCD --out /path/to/new-private-directory --adapter /path/to/actual-adapter
python3 scenarios/drive.py delayed-no-S --out /path/to/another-new-private-directory --adapter /path/to/actual-adapter
```

These are command templates, not claims that an adapter executable exists.
The driver writes exchange.jsonl, adapter.stderr, events.json, receipt.json in
the fresh isolated output directory; do not commit raw logs containing sensitive
material. Exit 0 means selected structural observations passed, not certified
native adequacy or proof of C. Exit 1 means incomplete/failed capture or
structural rejection; exit 2 without adapter. The adapter's claimed pins and
source labels require independent source/log verification. A fake reducer label
or digest cannot transform a fabricated record into actual reducer evidence.

## Exact scenarios (fresh identity spaces, never concatenate)

The **bounded-BCD** schedule is a new R02 boundary scenario, not a renaming of
the R01 trace. Silent A is *external fixture configuration*, never an actor
H-classifier. B,C,D create their own roots and publish actual closures; grant
their enabled local Wake after the last root delivery without new incoming
mail. They create depth 1; delay D1→B; B scans finite incomplete snapshot and
exhausts without a strict pack. Deliver the actual D1 envelope. B must admit
scan/check work, retain the same immutable tuple during two transient resource
refusals, retry with actual sufficient service, consume exact scoped checked
terminal results and persist/pin an actual six-body BCD strict witness. No
external proof injection. Cap for first poll = actual measured pinned size-1;
all WAIT and B retains selector lease. B enters next poll, samples actual cap
equal to measured size **strictly after** accepted pin; deliver B's actual
offer early at C,D after WAIT but before their next entry; they stage and drain.
Seal/relay/vote under modeled aligned delivery; each actual local journal
commits same content and logical prior with three distinct checked votes. Hold
C's old acquisition job (resource refusal), advance through actual checked
successor, asynchronously mark registry; discharge old logical work only by
actual checked advancement. I0 issue service without additional network
delivery: each actor emits exactly index 0 = actual B0, not a consumer-receive
or shared-node order. Finite logs need not have matching event IDs or exact
symbolic counts.

**delayed-no-S** repeats graph, incomplete scan, refusal/retry, exact proof and
pin in a new run; fitting poll at e=0. Hold B's phase-1 offers until after all
Close2/Open3. B locks, C,D have empty seals and WAIT. Deliver late actual offers;
C,D must record inertness. B NextPoll without completed record diagnoses
service breach, never commits or advances. No automatic re-sign, lock removal
or issue. This deliberately violates aligned S1; not a counterexample to the
conditional theorem. No all-run guarantee or ordinary eventual synchrony claim.

Historical immutable R01 alternatives: positive 288 events/26 checks;
adverse 420/16 (A1 only S, strict G only B,C vs reflexive A,B,C; actual raw log
both incomparable A roots preceding B2; child proof rebuilt at M+3); no_aligned_S
98/6. Their independent fixture signing ledgers and IDs are separate.
`symbolic/r01` retains the exact files and checksum manifest; never present
as R02 or native. Manager's R02 scheduler/terminal toy controls in
`symbolic/r02` remain separate (16 + 8). R01 additional adverse cases
(stale old completion racing registry mark, duplicate/wrong slot, strict
reflexive, invalid auth/lane etc.) are retained there, not silently promoted
to executed R02/native coverage. R02 tests also need native refused/retired/
missing/duplicate/stale factor, retirement-before-dependent-dispatch and
wrong independently expected p/O/claim controls (Dev 1/2 slice). No proof
object from these models enters the native input schedule.

## Provisional adapter contract for Dev 1/2/4

See [ADAPTER.md](ADAPTER.md), [projection.json](projection.json), and
[SIMULATION.md](SIMULATION.md). No CFL channel name is guessed as agreed.
Dev 4 owns runtime and candidate; Dev 1 supplies independently expected
ContextRef/BodyRef/APByProofRef/ExpectedGoal/CheckedResult/All-One/Manifest;
Dev 2 supplies actual scoped rho actor channels and result-dispatch identities.
Map these by typed tags and actual rule occurrences, not numeric index/hash
identity. Adapter must report actual failure if a boundary is not expressible.
The source map must point to actual rule/process, extraction code, and raw
native reducer observation, not merely the JSON label.
