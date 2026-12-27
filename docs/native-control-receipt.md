# Native lab control receipt — 26 December 2026

Runtime 946db6b7bd119a928300b1bce529093d4afa5234, tree
5450d0e17e7c39b7d4aa02cec7eb6af813eaab11, lock SHA256
805ff5ed333f3b6f1c4a4d09c7dcff023cc78dd5cc7c74adbe982dedc26b0de5.
Rust 1.97.0; unchanged runtime; no node patch. Linux x86_64 Debian 13,
three build jobs, eight MiB Rust stack, test/dev debug-info disabled.

Existing native control: `cargo +1.97.0 test --locked -p rholang --features
f1r3lang-ddl --test f1r3lang_theory_install` returned 0: **21 passed,
0 failed, 0 ignored**, 5.06 seconds test execution (7m45.968s including
rebuild after privately provisioning CMake).
First build attempt stopped before running tests at libz-ng-sys missing CMake.
No original test changed. Additional existing target guard_replay_commit_spec
returned 0: **7 passed, 0 failed, 0 ignored** (33.47 s test execution,
43.868 s command), including forged false-guard COMM refusal and true-root replay.
Total across the two existing focused controls: 28/0/0.

External runner built via `scripts/runtime.sh build` (9.066 s, exit 0),
then `scripts/runtime.sh run tests/controls/scenario.json` (4.158 s, exit 0).
Actual installed-theory in-memory control and replay; not the C proof or
a standard network node deployment. Each row below is observed in that run.
Play generated the actual log; replay consumed those recorded events,
and exact root and observation equality was checked. Cost columns are evaluator-cost + booked COMM work,
with equal total per recorded run (individual attribution splits can differ).

| Step | Manifest expected | Observed | COMM / events | Guard record | Play split = total | Replay split = total |
|---|---|---|---|---|---|---|
| W install (138 byte source, 409 byte install expression) | accepted | accepted, digest 4c81fa3fd216389abf78115b8f842c8a424671a898cd147ecc3202aa40d62a82 | 3 / 11 | none | 409 + 3514 = 3923 | 535 + 3388 = 3923 |
| Positive (166 bytes) | true | true | 1 / 5 | 446 phlo, non-starved | 383 + 3150 = 3533 | 1124 + 2409 = 3533 |
| Negative (166 bytes) | no observation | none | 0 / 3 | 446 phlo, non-starved | 383 + 4020 = 4403 | 967 + 3436 = 4403 |

Initial root c4942db60b51dcbb4d9b0bff7542ce4bbfc9631594f93d1113d2d7bf05208979.
Both play/replay roots after each step:

1. 129f1db603346029e3e58e79724f1fcc12b8cfad2a2a8d3f54277f8933ae3a99
2. 2c48d9a217ab23d35c354a9b78c3dc1362ec3547cebdb491b62d7e1ae630f66b
3. 1136a9762760df79742252cc9b9c150e12fab3f7110eb3a7ac6458b666d7582c

Earlier separate run before strengthening exact count assertions also
passed all observations/root/total replay comparisons; positive total
3376 (383+2993 play; 967+2409 replay), compared with 3533 on the later run.
Both positive guard records 446 and same post-root. This is direct evidence
that fresh play can vary even for this simple scenario: do not mistake same
recorded replay for deterministic fresh-play costing. No general performance
claim or total equality across independent plays.

The source is W transport-only. No AP leaf, signed W, R02 checker or C decision
was run. Negative join no observation is not a signed negative proof. No
claim of native C adequacy, node/CBC agreement, actual shard operation or
production readiness. Dev 1/2/3 exact component commits pending receipt.
