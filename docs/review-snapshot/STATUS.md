# Consolidated source review — 26 December 2026, 20:14 PST evidence cutoff

**Not an accepted integration candidate, release, or runnable end-to-end protocol.**
This Manager-owned branch is a source and provenance snapshot for team review.
Dev 4 remains the sole application assembler. No shared runtime/host code,
node pin, charges, refusal text, or other owner branch was modified. The review
branch combines sources without changing any application logic. IR contributions
are review-only documents and tests, not runtime authority.

## Exact inputs (all included as ancestors)

| Source | Commit | Status |
|---|---|---|
| Manager provisioning | `6e86531c66a53d108944af8637d1adbfc8c1a2b8` | Ancestor of Dev 4 |
| Dev 4 funded runner | `cc85e169131cd09f54c75ff68628db2855e09354` | Exact baseline; prior funding diagnosis |
| Dev 1 strict fixed projection | `00b03d28bdf8abc384348f4dc460871ff80c92a1` | DDL, scope, ProductPort |
| Dev 2 readyB and live retry | `989436fb06e3c42e38bf52156e60e925dad5746b` | Closed separate native cases |
| Dev 3 streaming actor boundary | `c96d8eb1b1536b541e63a7528b809b17950c4822` | Actual streaming prefix |
| Independent Reviewer | `8b64836780c4703866272c8f4f6bd8ffde96bed2` | Review documents/tests only |

The source merges are ordinary non-fast-forward merges with no conflicts.
Independent reviewer content is under docs/reviews and tests/independent-reviewer.
The pin in runtime.json is node `946db6b7bd119a928300b1bce529093d4afa5234`,
not a moving branch and not the unfinished ca-canary sync.

## Review this first

- Dev 4's 20:14 receipt in this directory: 16/16 isolated Dev2 native manifests,
  100/100 own-log replay pairs. Actual Dev3 graph prefix: 47/47 own-log replay
  pairs over 3 sessions, including both schedules' first 20 inputs.
  Both stop BEFORE native eval at s020 acquire.check (no scoped binding from
  the streaming actor readyB token to checked proof). No full 67/37 input runs.
- The evidence contexts are distinct: closed readyB consumer and rejected
  attempt/live retry vs real streaming G. Do not combine their traces into a
  single-session proof, decision or liveness claim.
- Dev 4's original 19:52 funding diagnosis and prior negative cases remain in
  the source history; latest 20:14 evidence ZIP SHA-256
  `cd4f561aedf8ce36553f886d19411ca9c92df40ee520321aeb603a2122bc4891`;
  Manager verified all 232 named payload checksums. Raw ZIP kept separately.
- The Manager's 20:09 R04 assignment in this directory documents the next
  implementation and review priorities. The subsequent 20:14 receipt
  supersedes its descriptions of work not yet performed.

## Verification of this branch only

Executed in Manager's environment (not a native evaluation):
- Python AST parsing: 51 Python files.
- `python tests/dev1/test_native_projection.py`: 42 controls (7 positives,
  35 intended rejections).
- `python tests/dev1/test_product_port.py`: 27 ordinary API controls.
- `python scenarios/test_observe.py`: 18 tests pass; structural only.
- `python scenarios/native-adapter/test_adapter.py`: 9 tests pass; structural only.

Known intentional compatibility gap (not remedied in this review branch):
`assembly/admission.py` still imports removed `combine_one`; and
`assembly/generate.py` still calls the old two-argument `native_leaf`.
The strict Dev1 interface requires independently bound caller goal/ref and
registered ProductPort. Do not restore a permissive shim. Dev4 must migrate
callers and verify actual authority. The merged tree itself has **NOT RUN**
native builds, node tests, full protocol scenarios, or integrated gates.
Previous component evidence is bound to the exact source versions/contexts
in their own receipts, not automatically inherited as tests on this tree.

## Next measurable exit

One streaming session connecting actual graph-readyB to native installed DDL,
the strict AP leaves and consuming typed All/One/Manifest, retaining logical
work across an actual refused attempt. Then actual pin/lease/capacity WAIT,
early staging, offer/seal/votes, checked local journal and issue. Run unchanged
67-step bounded-BCD and 37-step delayed-no-S schedules with own charged
replay and independent review. Both gates remain open. No real distributed
node acceptance, generic proof adequacy, certified host boundary, client
equivalence, or production resource/synchrony promise.
