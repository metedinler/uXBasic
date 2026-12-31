#!/usr/bin/env python3
"""S-465: prove validate-all fail-fast stops after the first failed gate."""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
GATE = ROOT / "tool_py/tools/Stools/run_validate_all_gate.ps1"


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="uxb_s465_fail_fast_") as temp:
        root = Path(temp)
        src = root / "src"
        src.mkdir()
        # The gate accepts an explicit source root.  A deliberately incomplete
        # source tree makes the first manifest gate fail without touching uxb.
        (src / "main.bas").write_text("' intentionally incomplete test source\n", encoding="utf-8")
        report = root / "validate_all.json"
        command = [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(GATE),
            "-SrcRoot",
            str(src),
            "-OutJson",
            str(report),
            "-SkipBuild",
            "-FailFast",
        ]
        run = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=False)
        if not report.exists():
            print(run.stdout, end="")
            print(run.stderr, end="")
            print("FAIL report missing")
            return 1
        payload = json.loads(report.read_text(encoding="utf-8-sig"))
        gates = payload.get("gates", [])
        checks = {
            "nonzero_exit": run.returncode != 0,
            "status_fail": payload.get("status") == "FAIL",
            # The minimal source root is sufficient for the manifest, so the
            # lifecycle gate is the first failing gate.  Fail-fast must stop
            # there and must not run the third coverage gate.
            "two_gates_only": len(gates) == 2,
            "second_gate_failed": len(gates) == 2 and gates[1].get("status") == "FAIL",
            "second_gate_is_lifecycle": len(gates) == 2 and gates[1].get("name") == "full_surface_lifecycle_matrix",
        }
        failed = [name for name, ok in checks.items() if not ok]
        print("S465_FAIL_FAST_CHECKS", "PASS" if not failed else "FAIL")
        print("; ".join(f"{name}={'PASS' if ok else 'FAIL'}" for name, ok in checks.items()))
        if failed:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
