"""S-828 WASM Node worker bridge: real spawn/status/join and failure propagation."""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMPILER = Path(os.environ.get("UXB_TEST_COMPILER", ROOT / "bin" / "uxb_codex_s828_wasm.exe"))
WAT2WASM = ROOT / "tools" / "wabt" / "bin" / "wat2wasm.exe"
POSITIVE = Path(__file__).with_name("s828_js_worker_positive.uxb")
NEGATIVE = Path(__file__).with_name("s828_js_worker_negative.uxb")


def run(cmd, cwd):
    return subprocess.run([str(x) for x in cmd], cwd=cwd, text=True,
                          capture_output=True, timeout=180)


def compile_and_run(source: Path, folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    wasm = folder / "program.wasm"
    compile_result = run(
        [COMPILER, "wat", source, "--out-root", folder, "--emit-wasm",
         "--wat-out", folder / "program.wat", "--wasm-out", wasm,
         "--wat2wasm", WAT2WASM], ROOT)
    runner = folder / "run_wasm.js"
    if compile_result.returncode == 0 and runner.is_file():
        return compile_result, run(["node", runner], folder)
    return compile_result, None


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="uxb_s828_wasm_worker_") as temp:
        root = Path(temp)
        pos_compile, pos_run = compile_and_run(POSITIVE, root / "positive")
        pos_text = "" if pos_run is None else "\n".join(
            x.strip() for x in pos_run.stdout.splitlines() if x.strip())
        pos_ok = (pos_compile.returncode == 0 and pos_run is not None and
                  pos_run.returncode == 0 and pos_text == "RUNNING\n20000000")
        print(f"{'PASS' if pos_ok else 'FAIL'} WASM worker spawn/status/join")
        if not pos_ok:
            print(pos_compile.stdout + pos_compile.stderr +
                  ("" if pos_run is None else pos_run.stdout + pos_run.stderr))

        neg_compile, neg_run = compile_and_run(NEGATIVE, root / "negative")
        neg_text = "" if neg_run is None else neg_run.stdout + neg_run.stderr
        neg_ok = (neg_compile.returncode == 0 and neg_run is not None and
                  neg_run.returncode != 0 and
                  "gorev hatasi (BOZUK): worker boom" in neg_text)
        print(f"{'PASS' if neg_ok else 'FAIL'} WASM worker failure propagation")
        if not neg_ok:
            print(neg_compile.stdout + neg_compile.stderr + neg_text)

    print(f"S828_WASM_WORKER {'2/2 PASS' if pos_ok and neg_ok else 'FAIL'}")
    return 0 if pos_ok and neg_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
