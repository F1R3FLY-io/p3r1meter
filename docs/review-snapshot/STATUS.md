# Consolidated source review — 27 December 2026, R05 update

**NOT an accepted integration candidate, release, or runnable end-to-end
protocol.** Dev 4 remains sole application assembler. This Manager review
snapshot advances the previously published branch, preserving earlier
reviewer documents and test-only contributions. Prior status is archived in
[STATUS-R03-2026-12-26.md](STATUS-R03-2026-12-26.md).

## Exact immutable input

- Previous consolidated review: 8306db2c955cbafb254be6d8d7ed418b01b9a802.
- Dev4 R05 complete-history bundle: SHA-256
  1ed8b4e0a2035733f78f7dfe389fa2d25d93f5842b3b7067da08728fa9272aca.
- Dev4 measured R05: 7437f445b6654fc391f42d1c9f0c484728a7d05a,
  tree 9ed4027bb468df08985cac0ead780345ccbbe4aa.
- Dev4 R05 HEAD: c65441bcfe52c1d016084306bfd7cd2d5dfe46bf,
  tree 369d505b30943adbe2248804bae19576978cb372.
  The only measured-to-HEAD addition is scenarios/native-adapter/R05.md.
- Ordinary conflict-free merge: 51b068e92312f55607545abe75fe1b69f345b008,
  tree e0a159207233ce9e238d9212a47a3abc3b6e846c. Merge tree differs from
  Dev4 HEAD only in the previous README, review documents and reviewer
  tests. This status update changes review documentation only.
- Node runtime pin unchanged: 946db6b7bd119a928300b1bce529093d4afa5234.
  No changes to host/node, language, charges, replay or official schedules.

Both source bundles verified and imported into a private repository;
full Git fsck passed. Dev4 R05 evidence archive SHA-256
24ff472f853a9f12c440601dc33122c578d95475be6d7a6a91dd6eeeb0d99113;
210/210 listed payload checksums and ZIP CRC checks passed. Dev3 pack/pin
source evidence archive SHA-256
35ef6bbaef08e60d64eff9fc60118a75fe48e442b7ebd24f40aa277c84e51cd6;
11/11 listed payload checksums and ZIP CRC checks passed. Raw evidence is
held separately; checksum verification is not native re-execution.

## Current measured source boundary

Read [Dev4 R05](../../scenarios/native-adapter/R05.md) and
[Dev4 R04](../../scenarios/native-adapter/R04.md).
The later Dev4 receipt reports actual both official 23-input prefixes through
s022 (25/25 native evaluation/replay pairs each), scoped 0/0/1 admission,
same private logical job and captured snapshot across two refusals, fresh
scoped fit with actual checked strict proof, and a separate actual
typed-output diagnostic. It reports 296/296 matched pairs across final 12
sessions (including the above; not additive). These are owner-reported
measurements on the exact measured Dev4 tree, not native runs on this
consolidated snapshot. The older IR/Astra R04 reviews do not establish R05
independent acceptance.

First unsupported actual operation: s023 acquire.pack (stops before
native evaluation). Actual pack/pin/lease/capacity, downstream selection,
seal/votes, commit, journal and issuance remain open. Full observer
completeness still fails on missing internal Wake work attribution.
The unchanged full 67/37 scenarios have NOT RUN end to end.
Both admission gates remain open. No proof of distributed or production
consensus correctness or liveness. No dynamic configuration work.

Dev3 d5c58a649f66d29f70e1ac12a1746fd4fb2fd4fa pack/pin source is
**NOT MERGED and NOT RUN**. Its smallest lexical patch is intended for
Dev4 to adapt after exact R05 adjudication. Dev2 later source-only
814946fb2dd1e279b68775943a5c20d426819bda is also NOT MERGED;
do not replace the actual measured acquisition with a source-only candidate.

## Manager local checks on this consolidation (non-native)

- AST parse of all 55 tracked Python files: PASS.
- tests/dev1/test_native_projection.py: 42 controls (7 positives,
  35 intended rejections): PASS.
- tests/dev1/test_product_port.py: 27 ordinary API controls: PASS.
- scenarios/test_observe.py: 18 structural tests: PASS.
- scenarios/native-adapter/test_adapter.py: 9 structural tests: PASS.

These are 96 source/reference/structural controls, not native runtime
evidence. No fresh Cargo build, evaluator run, network test, or native
proof or gate acceptance in this consolidation. Old test-only review
scripts are retained, not all rerun. The earlier migration incompatibility
in the R03 status is historical: Dev4's R04/R05 changes replace those
callers; do not reintroduce permissive shims.

## Next

R06: exact R05 independent reproduction and review; actual private s023
pack/pin/lease/capacity then selection/commit/issue, complete replayed
67/37 runs and full observer adjudication. Keep the generic dynamic
consensus/adaptive resilience research separate. This is a source review
snapshot only, not authorization to change protected integration refs or
replace Dev4 as assembler.
