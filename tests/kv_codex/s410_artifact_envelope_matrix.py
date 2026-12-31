#!/usr/bin/env python3
"""S-410: failed invocations keep one session identity and FAIL envelopes."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = Path(os.environ.get("UXB_TEST_COMPILER", str(ROOT / "bin" / "uxb.exe")))
SOURCE = ROOT / "tests" / "cli_redesign" / "bozuk.uxb"
TARGET_FAILURE_SOURCE = ROOT / "tests" / "library_type_contract" / "library_shared_value.uxb"


def read_json(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="uxb_s410_artifact_envelope_") as temp:
        root = Path(temp)
        cases = (
            ("run", SOURCE, ()),
            ("x64_target_gate", TARGET_FAILURE_SOURCE, ("x64",)),
        )
        for name, source, prefix in cases:
            out = root / name
            proc = subprocess.run(
                [str(COMPILER), *(prefix or ("run",)), str(source), "--out-root", str(out)],
                cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                errors="replace", check=False, timeout=120,
            )
            assert proc.returncode != 0, (name, proc.stdout + proc.stderr)
            paths = {
                "manifest": out / "son/json/run_manifest.json",
                "diagnostics": out / "son/json/diagnostics/all_diagnostics.json",
                "summary": out / "son/json/diagnostics/error_summary.json",
                "vscode": out / "son/json/live/vscode_diagnostics.json",
            }
            payloads = {item: read_json(path) for item, path in paths.items()}
            session = payloads["manifest"].get("session_id")
            run_id = payloads["manifest"].get("run_id")
            assert isinstance(session, str) and session, (name, payloads["manifest"])
            assert session == run_id, (name, payloads["manifest"])
            assert payloads["manifest"].get("exit_code") == 1, (name, payloads["manifest"])
            for item, payload in payloads.items():
                assert payload.get("status") == "FAIL", (name, item, payload)
                identity = payload.get("session_id") or payload.get("run_id")
                assert identity == session, (name, item, identity, session)

    print("S410_ARTIFACT_ENVELOPE_MATRIX PASS cases=2 artifacts=8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
