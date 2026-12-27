# Dev 2 — NATIVE-PROVISION-R01 application assembly R02

**Source candidates only — native execution of this revision NOT RUN.** Dev 4
is the sole assembler and native runner owner. Do not mistake Dev 4's
successful prior bounded proof/registry observations or a reference-checker
PASS for a result of these changed sources. Both gates remain open.

The historical R01 generator, tests, fixtures, install and original generated
cases are preserved as `prepare_r01.py`, `scenario_r01.py`, `README-R01.md`,
`protocol/fixtures/`, `protocol/generated/`. **Do not install the historical
copied theory for R02.** The new actual generator is `adapter/prepare.py`, and
the single authoritative theory is Dev 1's `theories/CProofSlice.theory`.

## Exact intake and commands

- Own starting commit 1c1f09527b3146ed96296ded4c4b603a36367ce8 (tree
  d030f5fbcb64035e0e94469ef060b3c97a0f8fd3); common base
  a542794677169a1ed1576bf36f2aaa96de5d57dc.
- Read-only exact Dev1 latest intake 175a0ce988d21fb3ab00e6135e1548ecd034b608,
  tree f36376b757bd4782fc03fc7abbe95d726e8009b1, parent e13b9e7fcdedb3b68f1eb1048e05d9c4e7d49860.
  The new bridge implements ProductPort; no old combine_one. The dev1 snapshot
  is a separate immutable source input; no duplicate theories or other session
  worktree files committed into Dev2 history.
- Dev4 tested assembly f8a9d244d602b8560cba280953a27f692ca1cf8e (tree
  7255949cf82aca6e82c46616492b042df5ba3bc0). This is the source shape/provenance
  basis for the new generator: independent typed NLeaf three-way join,
  four-tau guard, keyed slot records, product owner gate. No changes to
  Dev4 assembly/runner or other branch.
- Exact runtime pin 946db6b7bd119a928300b1bce529093d4afa5234, tree
  5450d0e17e7c39b7d4aa02cec7eb6af813eaab11, Cargo.lock
  805ff5ed333f3b6f1c4a4d09c7dcff023cc78dd5cc7c74adbe982dedc26b0de5,
  Rust 1.97.0. Dev4's actual reported runtime/probe evidence is input evidence,
  not a new build here. No node checkout or touched file this turn.

In assembled checkout including latest exact Dev1 intake, use standard library:

    python protocol/adapter/prepare.py
    python protocol/adapter/scenario.py
    python protocol/tests/check_r02_source.py --dev1-root .
    python -O protocol/tests/check_r02_source.py --dev1-root .
    python protocol/tests/check_bridge.py # historical R01 expected comparison

From own Dev2 branch without the Dev1 paths, use `--dev1-root /absolute/path/to/verified-dev1-175a0ce-snapshot` on the first four. Every run verifies eight independently pinned constituent hashes (theory, module, fixture/index, shared plan, native cases, bridge and reference code). No old table identity alias. Native JSON manifests
under protocol/r02/ use relative path ../../theories/CProofSlice.theory, which
resolves to the assembled checkout, not the historical fixture. `install.rho`
is generated from the same exact authoritative bytes, SHA-256
5f1697024ee803e63db6fc3cadab73e46cabb46dd85c78c9839b7c9537a81dd7.
Module hash 993277e6f799de7dc9f132eec4d01d3b475655f542524fe78dffa7799c867d59.
Expected exact accepted installed ID
5c59e26aaf0e307512fc8c5f950827163e3a9ab6a5a18e82903b491c4dc44702
(from prior Dev4's actual 20 installs), independently asserted in EVERY
new manifest; the current Dev4 runner accepts install expectation objects.
Native installation must actually occur, not a literal hardcoded ack.

## Small focused native order for Dev4/IR

Preserve prior f8a9d24 controls/logs unchanged and use own pinned external
runner. Do not rebuild for each developer. Once the exact new source and
latest Dev1 are in Dev4's local assembly:

    scripts/runtime.sh run protocol/r02/seal-probe.json
    scripts/runtime.sh run protocol/r02/positive.json
    scripts/runtime.sh run protocol/r02/reflexive.json
    scripts/runtime.sh run protocol/r02/wrong_p.json
    scripts/runtime.sh run protocol/r02/wrong_O.json
    scripts/runtime.sh run protocol/r02/forged-after-registration.json
    scripts/runtime.sh run protocol/r02/stale-completed-product.json
    scripts/runtime.sh run protocol/r02/wrong-manifest.json
    scripts/runtime.sh run protocol/r02/retry-refused.json
    scripts/runtime.sh run protocol/r02/g-state-probe.json
    scripts/runtime.sh run protocol/r02/g-positive-one-shot.json
    scripts/runtime.sh run protocol/r02/g-delayed-one-shot.json

The remaining 37 manifests are independently expected controls, not measured
native outputs. Include duplicates/missing, owner/role/slot/generation/scope,
false guard, incomplete path/comps, forged done, skipped start, refusal,
retirement, cancellation, budget-disposition, reachback and one-shot G
duplicate cases. **Budget-disposition** injects a synthetic resource status,
not actual guard starvation. Actual Undecided from native budget needs a
separate Dev4 measured control: current runner asserts no guard starvation.
No inference of negative W, and no weakening of expected cases. Record actual
guard charges/COMM, install ID, observation sizes, costs and roots, own-log
replay and exact parser/guard/equality failures. All new source expected only.
First private fresh-name equality probe checks same/different private values
with two actual comparisons; this is NOT yet executed, and subsequent proof
must not fall back to label equality if this fails.

## Scope and actual proof-to-join binding

The authoritative immutable Dev1 table digest is
6bde446a0123039afe5b32ff9272764c0a646659c985265c820580cb11050a5c.
Fixed h84 stage0, B0=0, target0, genesis, exact BCD tuple 10/11/12, M=1;
leaf APBy goal refs 134/159/178, proof refs 158/177/196. Outer goal 132
(B,ABCD,pos,t,131), product 133 (B,BCD,pos,t,130). Exact source scope fields
are from independently checked shared-bcd.json, translated fixed six-body
graph (not production auth or arbitrary graph verification). Bind the actual
installed-ID expectation separately from actual record/table identity and
physical invocation. The logical job digest binds the strict claim, table,
theory source/ID, prior and generation; no invocation in job identity.
New/old/retry scope digests separately bind role=All, slot=BCD, product
goal/ref and outer claim; see `r02/binding.json`.

The actual three immutable AP record paths/comparisons travel as Dev1 NLeaf.
Metadata has expected independent exact scope/invocation/role/slot/goal,
proof/body/depth/generation. One consuming receive on three distinct typed
channels fills the actual captured terms b,c,d into

    go(ng(h0,B,ABCD,pos,t,B0),BCD,d0,d1,${b},${c},${d})

Guard must match exactly four tau diamonds to done(h0,B0,BCD,B1,C1,D1).
This is real finite native generated rule checking **if executed**, not a
constructor-typing proof. Successful continuation alone creates keyed slot
terms from actual refs. Complete slot join gates registration of
All 201; subsequent One 202 and strict Manifest 207 are actual typed term
construction/receive, not an injected result. Fixed graph/M=1 specialization;
no general AP graph checking, authenticated network, or generated OSLF
adequacy theorem.

A separately extended, immutable table with new record IDs (see
r02/adverse-records.json) carries ordinary W in the same exact six-body graph:
reflexive W2006 with actual B0 AP ref 2003, wrong-p W2013, wrong-O W2016.
External current Dev1 Checker validates each ordinary W and rejects strict
manifest 2008/2014/2017 for "strict later"/"Co conclusion index"/"Co conclusion
index". Its table digest differs from original; the case job and scope are
recomputed explicitly. Actual B0 leaf input uses body0/depth0/goal134/
proof2003 and genuine sf(B0), not a false B1 metadata receipt or h128 alias.
Wrong-p/O native machine uses actual new ordinary goal translation. Actual
Dev1 weak W330 context128 remains separately checked; strict 335 refused.
Native tests are operational (same well-formed grammar, actual four-tau
query), not expected parser rejection. No native results yet.

## Strengthened terminal / IR-R02-07 boundary

- Each physical attempt allocates private name seal and separate fakeSeal,
  private channels, and registry state (phase, scope, invocation, product goal,
  role, slot, proof, owner generation, seal). Actual guard plus **actual
  checked slots** produces the registered All and the offer bearing the
  attempt seal. The completion transition independently checks the precise
  registry's expected scope, invocation and product identity.
- Old completed product is produced from a real *old* registry with old
  expected scope and invocation, not by overwriting the new registry label.
  New independent expected scope rejects it. Same-scope forged label
  before registration and forged **after actual completed registry**
  both lack matching private seal. They cannot create an accepted permit.
  Invalid ingress does not consume the actual typed All or required work.
  An invalid offer retires that one-shot physical port; retained logical
  work needs authorized retry, not arbitrary competing traffic.
- Actual permit validated against independently expected role/slot/goal,
  proof, generation, owner state and seal; typed All then creates exact
  One/Manifest and final permit. **Only the final consuming strict terminal**
  joins actual One and Manifest, final permit, verified registry AND
  required job, extracts actual typed fields, and permanently discharges
  job on exact matching target/context/M/claim/owner/seal. Wrong-manifest
  bound test is well formed and restores job while retiring attempt;
  diagnostics are not signed W. No stale/forged or absent negative W.
- Refused/Retired/Budget/Cancelled (single controlled non-Ok factor) have
  no proof/body/depth, must bind independent current role/slot/goal/scope.
  Scoped terminal retirement consumes/protects then re-posts actual job
  token and emits retained observation. Retry-refused dispatches only on
  exact prior attempt Refused, starts fresh private scope/port "retry",
  same immutable graph and job; final matching strict observation is
  expected to produce single discharge. This bounded actual Rho source is
  not a fairness/service proof, complete persistent registry or arbitrary
  concurrent owner interleaving. Multiple non-Ok terminal ordering,
  production crypto/auth, logical cursor recycling, general actor scheduler
  and eventual service remain open.
- Failed/absent modality stays pending; no default fabricated Refused
  label or negative W. Diagnostics of stale or forged envelope are not
  current scoped Refused/Retired. Actual budget starvation is not measured.
  Native seal comparison and the changed multiway joins have NOT RUN.

## G stall: diagnostic only, not full new scenario

Dev4 f8a9d24 reported actual old R01 G-positive/delayed stalls after
indices 1,13, both native own logs replayed; 9 COMM / 32 events each. Its raw
logs show after second advance state produce hash
3ca414f90c1e7e0c512027886645ad5339e5898151252ddf8d01605b29d6599a,
third deliver COMM hash
0100ada83ce6db1c92ef1f2c519c60926964cd6d99231acd4226853f1ebe381a,
then unmatched state consume. This does not identify a native bug.

New scenario.build is a deliberately bounded source probe: replace reused
persistent deliver/advance contracts and state channel with fresh stage-local
input and state channels; each stage has identical actual consuming
event/state join, validates actor/hash/author/depth/parents, roots before
later bodies, duplicate inert; only flags actually acquired can produce
ready. Driver releases next actual source input only after ack; state
token passed by actual send, not synthesized from event index. Final status
reads actual state. Positive indices 1,13,19,25,37,50; delayed withholds 50;
explicit duplicate injects the already-delivered C0 occurrence. Probe
g-state-probe tests first three acquisitions without proof to isolate
stalled transition. Both historical source and failure preserved. One-shot
unrolling is finite diagnostic, NOT an unbounded solution or a proved
persistent contract issue. No native G output of this revision yet.
No new Dev3 67/37-step T-G/A/P/S/I decision scenario, no S or I claims,
no C consensus/Byzantine/liveness/client equivalence.

### Specific Dev4 intake incompatibility and suggested route

In read-only exported copy of Dev4 f8a9d24 with latest Dev1 175a0ce, running
assembly/generate.py raised **ImportError: cannot import name 'combine_one'
from 'bridge'** (assembly/admission.py import). Do not restore old unsafe
helper. Native generator only needs load_fixture, positive, R, need:
import these directly from the exact Dev1 bridge (sys.path from
adapters/dev1), and migrate separate external admission tests to actual
ProductPort.complete / ProductPort.one with registered actual factors.
Dev4 owns that change. A scratch-only source probe of the direct import
and new scenario.build regenerated the exact old positive native source
SHA 9099d70fbe0f4c4f7b402593bc7aea0062b21277b552ea5116dbd68ec296f8c4
(byte-identical to actual earlier run), and new G variants with source SHAs
e710931ff98e4cbf3e38c7422cb509785365e5d00b7002bf8574a2dfb420b458
and 8d2c140e71336c7499f9c50ae3620d0b7d8ae27263999dd4926b533b47713087.
This permits G isolation against **same previously native-tested proof
program**; no changes to Dev4 branch and no new native results. New
protocol/r02 cases bypass the legacy assembly/admission.py import and use
current Dev1 API directly.
