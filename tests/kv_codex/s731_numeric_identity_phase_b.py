"""Codex acceptance wrapper for the read-only S-731 phase-B audit."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tool_py/tools/audit/uxb_numeric_identity_phase_b.py"


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="uxb_s731_b_") as temp:
        out = Path(temp) / "phase_b.json"
        run = subprocess.run([sys.executable, str(TOOL), "--root", str(ROOT), "--out-json", str(out)],
                             cwd=ROOT, capture_output=True, text=True, check=False)
        if run.returncode != 0:
            print(run.stdout, end="")
            print(run.stderr, end="", file=sys.stderr)
            return 1
        data = json.loads(out.read_text(encoding="utf-8"))
        checks = {
            "status": data.get("status") == "PASS",
            "audit_only": data.get("mode") == "audit-only",
            "compiler_unchanged": data.get("compiler_behavior_changed") is False,
            "promotion_required": data.get("promotion_required") is True,
            "ast_partial_bridge": data.get("ast", {}).get("numeric_enum_entries", 0) > 0,
            "mir_not_promoted": data.get("mir", {}).get("numeric_identity_ready") is False,
        }
        failed = [name for name, ok in checks.items() if not ok]
        print("S731_PHASE_B_CHECKS", "PASS" if not failed else "FAIL")
        print("; ".join(f"{name}={'PASS' if ok else 'FAIL'}" for name, ok in checks.items()))
        print(f"AST={data['ast']['string_constants']}/{data['ast']['numeric_enum_entries']} "
              f"MIR={data['mir']['string_opcode_constants']}/{data['mir']['numeric_opcode_entries']}")
        return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
