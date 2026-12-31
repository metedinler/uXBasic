#!/usr/bin/env python3
"""S-410: legacy JSON errors carry the same session identity contract."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = Path(os.environ.get("UXB_TEST_COMPILER", str(ROOT / "bin" / "uxb.exe")))
SOURCE = ROOT / "tests/cli_redesign/ornek.uxb"
SEMANTIC_SOURCE = ROOT / "tests/compiler_consolidation/diagnostic_cases/semantic.uxb"


def main() -> int:
    failures: list[str] = []
    with tempfile.TemporaryDirectory(prefix="uxb_s410_legacy_session_") as temp:
        root = Path(temp)
        cases = (
            ("early_cli", ("run", str(SOURCE), "--error-limit", "0"), "UXB_INVALID_ERROR_LIMIT"),
            ("invalid_error_limit", ("run", str(SOURCE), "--error-limit", "0"), "UXB_INVALID_ERROR_LIMIT"),
        )
        for name, args, expected_code in cases:
            out = root / name
            proc = subprocess.run(
                [str(COMPILER), *args, "--diag-format", "json", "--out-root", str(out)],
                cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                errors="replace", check=False, timeout=120,
            )
            try:
                payload = json.loads(proc.stdout + proc.stderr)
                if payload.get("code") != expected_code:
                    failures.append(f"{name}: code={payload.get('code')!r}")
                if not isinstance(payload.get("session_id"), str) or not payload["session_id"].strip():
                    failures.append(f"{name}: missing session_id")
            except json.JSONDecodeError as exc:
                failures.append(f"{name}: invalid JSON: {exc}")

        # A regular structured failure must use the same session id in the
        # top-level diagnostic list and the legacy terminal JSON route.
        out = root / "runtime"
        proc = subprocess.run(
            [str(COMPILER), "run", str(SEMANTIC_SOURCE), "--diag-format", "json",
             "--out-root", str(out)],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
            errors="replace", check=False,
        )
        try:
            terminal = json.loads(proc.stdout + proc.stderr)
            structured = json.loads((out / "son/json/diagnostics/all_diagnostics.json").read_text(encoding="utf-8"))
            if terminal.get("session_id") != structured.get("session_id"):
                failures.append("runtime: terminal/structured session mismatch")
        except (json.JSONDecodeError, OSError) as exc:
            failures.append(f"runtime: {type(exc).__name__}: {exc}")

    print(f"S410_LEGACY_SESSION_MATRIX {'PASS' if not failures else 'FAIL'} "
          f"checks={3 - len(failures) if not failures else 0} failures={len(failures)}")
    for failure in failures:
        print(failure)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
