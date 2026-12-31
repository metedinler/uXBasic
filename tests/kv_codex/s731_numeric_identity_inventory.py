#!/usr/bin/env python3
"""Codex-owned S-731 phase-A audit; no Claude test or compiler behavior change."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tool_py/tools/audit/uxb_numeric_identity_inventory.py"


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="uxb_s731_") as temp:
        output = Path(temp) / "inventory.json"
        run = subprocess.run(
            [sys.executable, str(TOOL), "--root", str(ROOT), "--out-json", str(output)],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        if run.returncode != 0:
            print(run.stdout, end="")
            print(run.stderr, end="", file=sys.stderr)
            return 1
        data = json.loads(output.read_text(encoding="utf-8"))
        checks = {
            "status": data.get("status") == "PASS",
            "audit_only": data.get("mode") == "audit-only",
            "promotion_required": data.get("promotion_required") is True,
            "compiler_unchanged": data.get("compiler_behavior_changed") is False,
            "ast_inventory": data.get("ast", {}).get("count", 0) >= 100,
            "mir_inventory": data.get("mir", {}).get("count", 0) >= 200,
            "ast_unique": not data.get("ast", {}).get("duplicate_names"),
            "mir_unique": not data.get("mir", {}).get("duplicate_names"),
        }
        failed = [name for name, ok in checks.items() if not ok]
        print("S731_PHASE_A_CHECKS", "PASS" if not failed else "FAIL")
        print("; ".join(f"{name}={'PASS' if ok else 'FAIL'}" for name, ok in checks.items()))
        return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
