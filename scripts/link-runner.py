#!/usr/bin/env python3
"""Link an external runner using the exact locked workspace's Cargo artifacts.

No second Cargo resolution, no additions to the runtime workspace or lockfile.
Fail closed on ambiguous crate artifacts. Build JSON is private generated data.
"""
import json, pathlib, subprocess, sys
log, source, output, toolchain = sys.argv[1:]
needed = {"crypto", "models", "rholang", "rspace_plus_plus", "tokio", "serde_json", "prost"}
artifacts = {x: set() for x in needed}
native = set()
for line in pathlib.Path(log).read_text().splitlines():
    msg = json.loads(line)
    if msg.get("reason") == "compiler-artifact":
        name = msg["target"]["name"].replace("-", "_")
        if name == "prost" and (not msg["package_id"].endswith("#prost@0.14.4") or set(msg["features"]) != {"default", "derive", "std"}):
            # models uses the prost version in the pinned Cargo.lock.
            continue
        if name == "serde_json":
            # Cargo has separate host/target (feature-unified) artifacts for this
            # locked package. Use the exact declared variant for app-only JSON;
            # JSON Values never cross the runtime API boundary.
            if msg["package_id"].split("#")[-1] != "serde_json@1.0.157" or set(msg["features"]) != {"arbitrary_precision", "default", "raw_value", "std"}:
                continue
        if name in needed and "lib" in msg["target"]["kind"]:
            artifacts[name].update(p for p in msg["filenames"] if p.endswith(".rlib"))
    elif msg.get("reason") == "build-script-executed":
        native.update(msg.get("linked_paths", []))
    elif msg.get("reason") == "build-finished" and not msg.get("success"):
        raise SystemExit("Cargo build did not succeed")
args = ["rustc", "+" + toolchain, "--edition=2021", source, "-o", output]
depdirs = set()
for name, files in sorted(artifacts.items()):
    if len(files) != 1:
        raise SystemExit(f"expected one pinned rlib for {name}, got {files}")
    path = next(iter(files))
    depdirs.add(str(pathlib.Path(path).parent))
    # workspace build can emit target/debug/librholang.rlib; transitive deps in deps/
    depdirs.add(str(pathlib.Path(path).parent / "deps"))
    args += ["--extern", f"{name}={path}"]
for path in sorted(depdirs):
    if pathlib.Path(path).is_dir():
        args += ["-L", "dependency=" + path]
for path in sorted(native):
    args += ["-L", path]
subprocess.run(args, check=True)
