# p3r1meter

> **Manager consolidated source review (27 Dec 2026; R05): not accepted integration.**
> Read [current status, exact component commits, evidence and known blockers](docs/review-snapshot/STATUS.md) first.
> Dev4 remains sole authorized assembler. The original README below is historical;
> its pending-source descriptions predate this review snapshot.

A correct-by-construction edge-computing consensus protocol (research objective,
not a claim proved by this candidate). This repository is the **application**
running on the pinned F1R3Node-Rust runtime. It does not replace CBC/Casper,
modify the node, introduce a consensus host gate, or establish production safety.

## Current assembly status

Dev 4 owns the application assembly. The first executable
control is a small W theory transport/reaching-guard specimen, **not** the C BCD
proof calculation. On the pinned runtime the existing theory-install controls
passed 21/0/0 and the external W scenario passed actual play/replay. See
[the concrete native smoke receipt](docs/native-control-receipt.md). Dev 1's DDL components, Dev 2's CFL program, and Dev 3's exact scenario
are pending exact reviewed input commits through Manager. Their source files
and inference claims are not fabricated here. Gate 1 and Gate 2 remain open.
See the Manager receipt for actual results; a source fixture is not a test pass.

## Runtime pins and private prerequisites

`runtime.json` is authoritative for the node commit, tree, Cargo.lock digest,
Rust and direct DDL dependencies. Obtain Rust 1.97.0 (minimal, rustfmt and
clippy) from official verified sources, with private CARGO_HOME and
RUSTUP_HOME. Also need Git, Python 3, jq, bash, gcc/g++, linker, make, pkg-config,
CMake, protoc and protobuf headers/libs, OpenSSL headers/libs and LMDB headers/libs
(depending on target). On Debian the corresponding packages include
protobuf-compiler, libprotobuf-dev, libssl-dev, liblmdb-dev, cmake, build-essential.
Use a trusted CA; never disable TLS. Provision privately if system tools absent.
No machine caches or downloaded tools belong in Git.

Set absolute paths outside the runtime checkout and its Git tree. Example
(start with a previously installed exact toolchain and native prerequisites):

```bash
export P3_RUNTIME="$HOME/p3-lab/node"  # must not yet exist for fetch
export RUSTUP_HOME="$HOME/p3-lab/rustup"
export CARGO_HOME="$HOME/p3-lab/cargo"
export CARGO_TARGET_DIR="$HOME/p3-lab/target"
export PATH="$CARGO_HOME/bin:$PATH"
# If using private extracted OS packages, set PROTOC, PROTOC_INCLUDE,
# PATH, LD_LIBRARY_PATH and PKG_CONFIG_PATH to the appropriate local paths.
scripts/runtime.sh fetch
scripts/runtime.sh verify
scripts/runtime.sh control f1r3lang_theory_install
scripts/runtime.sh control f1r3lang_oslf guard_replay_commit_spec guard_record_carrier_spec f1r3lang_where_binders
```

The scripts check detached HEAD/tree, lock SHA-256 and clean status before and
after supported native work; Cargo uses --locked, f1r3lang-ddl, 3 jobs by default,
8 MiB Rust stack and debug-info reduction. Local disk/memory must be sufficient.
They do not start a node, open ports, install packages or alter the baseline.

## Build / install / execute / inspect / replay

```bash
scripts/runtime.sh build
mkdir -p logs
set -o pipefail
scripts/runtime.sh run tests/controls/scenario.json | tee logs/w-control.jsonl
```

The external runner links directly to rlib artifacts from the locked workspace
Cargo build of the existing theory-install test target (--no-run), via rustc using the exact same toolchain and recorded Cargo
artifact/native-search paths. It neither resolves a second dependency graph nor
adds a new test target to the node. It fails closed if identical crate names
resolve to ambiguous artifacts; there are two locked serde_json feature variants,
and the app explicitly selects 1.0.157 with arbitrary_precision/default/raw_value/std
for app-only JSON (not a runtime interface type). Ordinary node file CLI in this pin precompiles
before invoking installed-theory evaluation; that is not a sufficient substitute.

The runner constructs real in-memory RSpace play/replay runtimes, no external
services, two local Tokio workers and synthetic lab identities/funding.
A scenario has an explicit ordered array of steps, each with a source path
relative to its scenario file; install steps specify theory name and source,
and each step specifies a fresh observation channel and independently expected
observation. The native install URI receives actual DDL bytes; acknowledgment
and its canonical theory digest are observed in state. Other steps execute
actual rho source; boolean/string observations compare to explicit expectations.
JSON null means no observation (not a signed negative theorem). Logs include
actual event trace in debug form, pre/post roots, source bytes, COMM count, guard
charges, play/replayed evaluator cost and booked COMM charges. Replay uses the
actual play log via the runtime's replay_charged API, verifies consumption,
compares post-roots, observations and total phlo including booked work. Full
execution records remain in-memory; debug JSON is a human inspection receipt,
not a canonical portable replay encoding. Re-running the scenario creates a
fresh play with its own replay; not a cross-play determinism claim.
No standard Casper application deploy, network fault tolerance, or C theorem
is established by this topology.

The W control installs a tiny theory, checks a join that compares a later
bound value against the earlier captured term, and checks a well-formed
nonmatching value yields no observation. The manifest additionally requires
exactly one recorded COMM on the positive join, zero on the negative join, and
one non-starved paid guard record in each (guard failure is not starvation). This is an actual transport/control
fixture only, not C rule verification. Do not label its result Gate 1.

## Component intake and gates

Dev 1: theories/, exact DDL component and inference interfaces.
Dev 2: protocol/, CFL witness/process assignments.
Dev 3: scenarios/, actual event/choice/schedule, independent expectations,
adverse case. Nothing imported until exact authorized commits are received and
coherence checked. Native DDL rule-supported acceptance, AP factors, strict
manifest, signed W vs refused/pending, independent open rows/terminal rules and
actual observations are required for Gate 1, together with own trace/root/cost
replay. Gate 2 additionally requires a runnable finite C application scenario
and meaningful delayed/stalled/adverse protocol observations. The node's CBC
consensus is substrate only. Any external adapter/checker will be separately
identified and does not count as native DDL adequacy.

CA-37, client equivalence, future 256-bit REV and settlement acceptance,
independent proof/operational adequacy and host boundary remain open. No network
node deploy accepted; if an isolated supported loopback deployment later
becomes practical it will have its own independent receipt.

License: Apache-2.0 (unchanged from base).
