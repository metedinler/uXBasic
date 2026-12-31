"""S-465: hook tracing and AST contract flags have observable contracts."""

import json
import os
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = Path(os.environ.get("UXB_TEST_COMPILER", str(ROOT / "bin" / "uxb.exe")))
SOURCE = Path(__file__).with_name("s465_strict_positive.uxb")


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="uxb_s465_trace_") as td:
        out_root = Path(td) / "out"
        hook = subprocess.run(
            [str(COMPILER), "run", str(SOURCE), "--hook-trace", "--out-root", str(out_root)],
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=120,
        )
        assert hook.returncode == 0, hook.stdout + hook.stderr
        trace = out_root / "son" / "json" / "execution" / "runtime_trace.json"
        assert trace.is_file(), trace
        payload = json.loads(trace.read_text(encoding="utf-8"))
        assert payload["schema_version"] == "uxb-runtime-trace-1", payload
        assert payload["ast_status"] == "PASS", payload

        contract = subprocess.run(
            [str(COMPILER), "run", str(SOURCE), "--ast-contract-check"],
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=120,
        )
        assert contract.returncode == 0, contract.stdout + contract.stderr
        assert "7" in contract.stdout, contract.stdout + contract.stderr

        debug_log = Path(td) / "logs" / "trace.log"
        traced = subprocess.run(
            [
                str(COMPILER),
                "run",
                str(SOURCE),
                "--trace",
                "--debug-log-out",
                str(debug_log),
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=120,
        )
        assert traced.returncode == 0, traced.stdout + traced.stderr
        assert debug_log.is_file(), debug_log
        assert "TRACE: compiler tracing enabled" in debug_log.read_text(encoding="utf-8"), debug_log

    print("S465_TRACE_HOOK_CONTRACT PASS hook=1 ast_contract=1 trace=1")


if __name__ == "__main__":
    main()
