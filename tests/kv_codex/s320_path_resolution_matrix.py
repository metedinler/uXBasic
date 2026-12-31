"""S-320: compiler-cwd metadata paths and source-relative INCLUDE."""
from __future__ import annotations

import argparse
import os
import re
import subprocess
from pathlib import Path


def run(cmd: list[str], cwd: Path, env: dict[str, str]) -> tuple[int, str]:
    p = subprocess.run(cmd, cwd=cwd, env=env, text=True, encoding="utf-8",
                       errors="replace", stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=180)
    return p.returncode, p.stdout


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--uxb", required=True)
    ap.add_argument("--runtime", required=True)
    ap.add_argument("--wat2wasm", required=True)
    args = ap.parse_args()

    compiler = Path(args.uxb).resolve()
    # The compiler is under <active-repo>/bin; its grandparent is the active
    # uxb repository whose cwd defines CONFIG_FILE/EMBEDTEXT resolution.
    repo = compiler.parent.parent
    tests = repo / "tests" / "kv_codex"
    env = os.environ.copy()
    env["UXB_NATIVE_RUNTIME_DIR"] = str(Path(args.runtime).resolve())
    engines = ["MIR", "x64", "JS", "WASM"]
    cases = [
        ("s320_compiler_cwd_paths.uxb", "s320-embed-ok", True),
        ("s320_path_resolution.uxb", "config-cwd-ok", True),
        ("s320_source_relative_include.uxb", "s320-include-relative-ok", True),
        ("s320_missing_compiler_cwd_file.uxb", "EMBEDTEXT source could not be read", False),
    ]
    failures: list[str] = []

    for source_name, expected, positive in cases:
        source = tests / source_name
        for engine in engines:
            if engine == "MIR":
                rc, out = run([str(compiler), "run", str(source),
                               "--interpreter-backend", "MIR"], repo, env)
            elif engine == "x64":
                rc, out = run([str(compiler), "bld", str(source), "-o",
                               "s320_" + source.stem + ".exe"], repo, env)
                match = re.search(r"build tamamlandi:\s*(\S+)", out)
                if rc == 0 and match:
                    exe = Path(match.group(1))
                    if not exe.is_absolute():
                        exe = repo / exe
                    rc, out = run([str(exe)], repo, env)
            elif engine == "JS":
                js = repo / "build" / ("s320_" + source.stem + ".js")
                js.parent.mkdir(parents=True, exist_ok=True)
                rc, out = run([str(compiler), "jsw", str(source), "--js-out",
                               str(js)], repo, env)
                if rc == 0 and js.exists():
                    rc, out = run(["node", str(js)], repo, env)
            else:
                wd = repo / "build" / ("s320_" + source.stem + "_wasm")
                wd.mkdir(parents=True, exist_ok=True)
                wat = wd / "program.wat"
                wasm = wd / "program.wasm"
                rc, out = run([str(compiler), "wat", str(source),
                               "--emit-wasm", "--wasm-out", str(wasm),
                               "--wat-out", str(wat),
                               "--wat2wasm=" + str(Path(args.wat2wasm).resolve())],
                              repo, env)
                runner = wd / "run_wasm.js"
                if rc == 0 and runner.exists():
                    rc, out = run(["node", str(runner)], repo, env)

            ok = (rc == 0 and expected in out) if positive else (
                rc != 0 and "EMBEDTEXT source could not be read" in out)
            if not ok:
                failures.append(f"{source_name}/{engine}: rc={rc}: {out[-700:]}")

    if failures:
        print("FAIL S-320 path matrix")
        print("\n".join(failures))
        return 1
    print("PASS S-320 path matrix: 12/12 positive + 4/4 negative = 16/16")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
