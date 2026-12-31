"""S-828 JS Node worker_threads: real spawn and failure propagation."""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMPILER = Path(os.environ.get("UXB_TEST_COMPILER", ROOT / "bin" / "uxb_codex_g8.exe"))
POSITIVE = Path(__file__).with_name("s828_js_worker_positive.uxb")
NEGATIVE = Path(__file__).with_name("s828_js_worker_negative.uxb")

def run(cmd, cwd):
    return subprocess.run([str(x) for x in cmd], cwd=cwd, text=True,
                          capture_output=True, timeout=120)

def compile_js(source, folder):
    folder.mkdir(parents=True, exist_ok=True)
    js = folder / "program.js"
    compile_result = run([COMPILER, "jsw", source, "--out-root", folder, "--js-out", js], ROOT)
    if compile_result.returncode != 0 or not js.is_file():
        return compile_result, None
    return compile_result, run(["node", js], folder)

def main():
    with tempfile.TemporaryDirectory(prefix="uxb_s828_js_worker_") as temp:
        root = Path(temp)
        positive_compile, positive_run = compile_js(POSITIVE, root / "positive")
        if positive_run is None:
            print("FAIL positive compile")
            print(positive_compile.stdout + positive_compile.stderr)
            return 1
        positive_text = "\n".join(x.strip() for x in positive_run.stdout.splitlines() if x.strip())
        positive_ok = (positive_compile.returncode == 0 and positive_run.returncode == 0 and
                       positive_text == "RUNNING\n20000000")
        print(f"{'PASS' if positive_ok else 'FAIL'} JS worker spawn/status/join")
        if not positive_ok: print(positive_run.stdout + positive_run.stderr)

        negative_compile, negative_run = compile_js(NEGATIVE, root / "negative")
        negative_text = "" if negative_run is None else negative_run.stdout + negative_run.stderr
        negative_ok = (negative_compile.returncode == 0 and negative_run is not None and
                       negative_run.returncode != 0 and "gorev hatasi (BOZUK): worker boom" in negative_text)
        print(f"{'PASS' if negative_ok else 'FAIL'} JS worker failure propagation")
        if not negative_ok: print(negative_compile.stdout + negative_compile.stderr + negative_text)

    print(f"S828_JS_WORKER {'2/2 PASS' if positive_ok and negative_ok else 'FAIL'}")
    return 0 if positive_ok and negative_ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
