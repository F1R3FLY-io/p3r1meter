# R03 — exact native G stall and finite laboratory funding diagnosis

Frozen comparison: f8a9d244d602b8560cba280953a27f692ca1cf8e,
tree 7255949cf82aca6e82c46616492b042df5ba3bc0. Historical positive
and delayed Rho/expectation manifests are unchanged. Earlier staged
service experiment 4836b7f is preserved, not required as the fix.

## What is measured
The external runner's old synthetic wallet limit was 1,000,000,000;
each deploy has a sealed 100,000,000 phlo limit and price 1. The pinned
runtime reserves the continuation firing bound plus follow/storage and
data-purse costs, not just the actually spent phlo. In the old experiment,
9 ordinary communications leave 99,998,830 available, below even the
next 100,000,000 bound. The tenth admission cannot hold that reservation.
This is not exhausted evaluation phlo, proof-guard starvation, a proved
RSpace defect, or a missed state token.

Pinned source map (read-only): rholang/src/rust/interpreter/accounting/
membrane.rs::MembraneMeter::{comm_needs,hold,available}; rev_stack/seal.rs::
{holds_comm,admits_comm}; matcher/match.rs::Matcher::check_commit;
storage/charging_rspace.rs::hold_replayed_comm. Play and own-log replay
independently apply the actual metering rule. The runner now optionally
supplies explicit bounded synthetic lab wallet capacity (default unchanged
1B, ceiling 20B), and reads actual deployer availability. No runtime,
deploy phlo limit, price, language, matching, charge/refusal semantics,
replay or production wallet is changed. Keep finite funding explicit.

## Reproduce
From application root, private exact locked runtime setup as in
assembly/README.md. Do not rebuild node if exact locked artifacts exist.

```sh
python3 assembly/r03/g_reproduce.py
python3 assembly/r03/funding_probe.py
python3 assembly/r03/g_adverse.py
scripts/runtime.sh build
# Both original 1B expected-full controls fail; 2B controls pass.
scripts/runtime.sh run assembly/r03/parallel-12-fund1000000000.json
scripts/runtime.sh run assembly/r03/parallel-12-fund2000000000.json
scripts/runtime.sh run assembly/r03/sequential-12-fund1000000000.json
scripts/runtime.sh run assembly/r03/sequential-12-fund2000000000.json
# Unchanged original Rho and assertions, only explicit lab funding.
scripts/runtime.sh run assembly/r03/historical-g-positive-fund1000000000.json
scripts/runtime.sh run assembly/r03/historical-g-positive-fund10000000000.json
scripts/runtime.sh run assembly/r03/historical-g-delayed-fund10000000000.json
# At 10B, actual 33 and 22 COMM respectively, ready+manifest vs pending.
# Negative/recovery controls have independent ACK values and actual
# admission observations. They are not predictions fed as actor output.
for f in assembly/r03/g-adverse-*.json assembly/r03/g-resume-after-pending.json; do
  scripts/runtime.sh run "$f"
done
```

2/3 exact projected events retain original state shape/hash. Two accepted
and acked without attempted final state read passes; requesting its final
state status stalls just as the third delivery does at 1B. No proof
continuation and single-list state variants still stall. A pure ordinary
parallel 12-communication and sequential 12-communication pair of
experiments reproduces the 9-COMM threshold without GSLT, graph, persistent
dispatcher, state reinsert or ack race. Both pass at 2B. The same actual
historical G sources pass at 10B, so no graph generator rewrite is needed
to address the observed funding truncation. The source has not been proved
generically safe under arbitrary concurrent deliveries/retries.

`fund_manifest.py` creates a relocated, explicitly-funded manifest for
other unchanged inputs, with source paths resolved and all assertions intact.
Dev2 and Dev3 read-only exact source exports tested separately, not merged.
Their one-shot bounded source variants and actual Dev3 multi-actor G
prefix are separate evidence, not the full 67/37-step scenario. The
complete Dev3 prefix leaves a private readyB token without proof consumer;
a checked B/C/D decision, retained logical work/lease/fit/selection/issue,
live actor adapter and occurrence attribution remain unimplemented or
unverified. No Gate 1 or Gate 2 closure.

Adverse cases exercise fixed historical synthetic identity, parent/depth
and prerequisite predicates, duplicate credit and recovery. The staged
resumption preserves the earlier pending status observation (one-shot
status query) and emits a checked manifest only after exact late D1 and
a separate check request joined with the actual private ready token.
These are laboratory identity checks, not authenticated body identity.
