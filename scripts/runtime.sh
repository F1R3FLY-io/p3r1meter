#!/usr/bin/env bash
# Run from any directory. No node production/source modifications.
set -euo pipefail
app="$(cd "$(dirname "$0")/.." && pwd)"
manifest="$app/runtime.json"
get() { jq -er ".$1" "$manifest"; }
: "${P3_RUNTIME:?set P3_RUNTIME to an absolute private runtime checkout path}"
: "${CARGO_HOME:?set absolute private CARGO_HOME}"
: "${RUSTUP_HOME:?set absolute private RUSTUP_HOME}"
: "${CARGO_TARGET_DIR:?set absolute private CARGO_TARGET_DIR}"
for path in "$P3_RUNTIME" "$CARGO_HOME" "$RUSTUP_HOME" "$CARGO_TARGET_DIR"; do
  [[ "$path" = /* ]] || { echo 'use absolute paths' >&2; exit 1; }
done
for path in "$CARGO_HOME" "$RUSTUP_HOME" "$CARGO_TARGET_DIR"; do
  [[ "$(realpath -m "$path")/" != "$(realpath -m "$P3_RUNTIME")/"* ]] || { echo 'cache inside runtime forbidden' >&2; exit 1; }
done
if [[ -n "${SSL_CERT_FILE:-}" ]]; then
  test -r "$SSL_CERT_FILE"
  export GIT_SSL_CAINFO="$SSL_CERT_FILE" CARGO_HTTP_SSL_CAINFO="$SSL_CERT_FILE"
fi
export CARGO_NET_GIT_FETCH_WITH_CLI=true RUST_MIN_STACK=8388608
export CARGO_BUILD_JOBS="${CARGO_BUILD_JOBS:-3}" CARGO_PROFILE_DEV_DEBUG=0 CARGO_PROFILE_TEST_DEBUG=0
export PATH="$CARGO_HOME/bin:$PATH"
verify() {
  [[ "$(git -C "$P3_RUNTIME" rev-parse HEAD)" = "$(get commit)" ]]
  [[ "$(git -C "$P3_RUNTIME" rev-parse 'HEAD^{tree}')" = "$(get tree)" ]]
  [[ "$(sha256sum "$P3_RUNTIME/Cargo.lock" | cut -d' ' -f1)" = "$(get cargo_lock_sha256)" ]]
  [[ -z "$(git -C "$P3_RUNTIME" status --porcelain)" ]]
  if git -C "$P3_RUNTIME" symbolic-ref -q HEAD; then echo 'runtime must be detached' >&2; exit 1; fi
  git -C "$P3_RUNTIME" rev-parse HEAD 'HEAD^{tree}'
  sha256sum "$P3_RUNTIME/Cargo.lock"
  rustc +"$(get rust)" --version --verbose
  cargo +"$(get rust)" --version
}
case "${1:-}" in
  fetch)
    [[ ! -e "$P3_RUNTIME" ]] || { echo 'refuse existing path' >&2; exit 1; }
    mkdir -p "$P3_RUNTIME"
    git -C "$P3_RUNTIME" init --quiet
    git -C "$P3_RUNTIME" fetch --depth=1 --no-tags "$(get repository)" "$(get commit)"
    git -C "$P3_RUNTIME" checkout --detach FETCH_HEAD
    verify
    ;;
  verify) verify ;;
  control)
    [[ $# -ge 2 ]] || { echo "control requires a test target" >&2; exit 1; }
    verify
    trap verify EXIT
    cd "$P3_RUNTIME"
    for test in "${@:2}"; do
      case "$test" in
        f1r3lang_theory_install|f1r3lang_ddl|f1r3lang_oslf|f1r3lang_where_binders|f1r3lang_where_e2e|guard_replay_commit_spec|guard_record_carrier_spec|two_bind_forms_spec) ;;
        *) echo "unknown control: $test" >&2; exit 1 ;;
      esac
      cargo +"$(get rust)" test --locked -p rholang --features "$(get feature)" --test "$test"
    done
    ;;
  build)
    verify
    trap verify EXIT
    mkdir -p "$app/.local"
    cd "$P3_RUNTIME"
    cargo +"$(get rust)" test --locked -p rholang --features "$(get feature)" --test f1r3lang_theory_install --no-run --message-format=json > "$app/.local/build.jsonl"
    python3 "$app/scripts/link-runner.py" "$app/.local/build.jsonl" "$app/native/runner.rs" "$app/.local/p3-native" "$(get rust)"
    ;;
  run)
    verify
    trap verify EXIT
    [[ $# = 2 ]] || { echo 'run requires scenario JSON (absolute or relative)' >&2; exit 1; }
    "$app/.local/p3-native" "$(realpath "$2")"
    ;;
  *) echo "usage: $0 fetch|verify|control TEST...|build|run SCENARIO.json" >&2; exit 2 ;;
esac
