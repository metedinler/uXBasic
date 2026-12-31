#!/usr/bin/env python3
"""S-500: provider diagnostics share structured fields and UTF-8 messages."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = Path(os.environ.get("UXB_TEST_COMPILER", str(ROOT / "bin" / "uxb.exe")))
CASES = (
    ("missing", "tests/library_type_contract/rational_libtype_missing_provider_runtime.uxb", "run", "MIR", "UXB_LIBTYPE_PROVIDER_MISSING", "provider_call"),
    ("operation", "tests/library_type_contract/rational_libtype_unsupported_operation.uxb", "run", "MIR", "UXB_LIBTYPE_PROVIDER_OPERATION_UNAVAILABLE", "provider_call"),
    ("unavailable", "tests/library_type_contract/library_shared_value.uxb", "run", "AST", "UXB_LIBTYPE_PROVIDER_UNAVAILABLE", "target_validation"),
)


def main() -> int:
    failures: list[str] = []
    with tempfile.TemporaryDirectory(prefix="uxb_s500_libtype_utf8_") as temp:
        root = Path(temp)
        for name, source, verb, backend, code, phase in CASES:
            out = root / name
            out.mkdir()
            diag_path = out / "diagnostics.json"
            result = subprocess.run(
                [str(COMPILER), verb, str(ROOT / source), "--interpreter-backend", backend,
                 "--all-diagnostics-json-out", str(diag_path), "--out-root", str(out)],
                cwd=ROOT, capture_output=True, text=True, check=False,
            )
            payload = json.loads(diag_path.read_text(encoding="utf-8")) if diag_path.exists() else {}
            entries = payload.get("diagnostics", [])
            if not entries and isinstance(payload.get("payload"), dict):
                entries = payload["payload"].get("diagnostics", [])
            entry = next((item for item in entries if item.get("code") == code), None)
            ok = (
                result.returncode != 0
                and entry is not None
                and entry.get("layer") == "library_type"
                and entry.get("phase") == phase
                and isinstance(entry.get("message_en"), str)
                and isinstance(entry.get("message_tr"), str)
                and any(ch in entry["message_tr"] for ch in "çğıöşü")
            )
            if not ok:
                failures.append(f"{name}: rc={result.returncode}, entry={entry!r}")
        # S-500 contract: the human Turkish line and the structured diagnostic
        # must render the same sentence for provider-unavailable rejection.
        text_result = subprocess.run(
            [str(COMPILER), "run", str(ROOT / "tests/library_type_contract/library_shared_value.uxb"),
             "--interpreter-backend", "AST", "--message-lang", "tr",
             "--out-root", str(root / "text_contract")],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
            check=False,
        )
        text_lines = [line.removeprefix("ERROR: ").strip()
                      for line in (text_result.stdout + text_result.stderr).splitlines()
                      if line.startswith("ERROR:")]
        structured_path = root / "text_contract_structured"
        subprocess.run(
            [str(COMPILER), "run", str(ROOT / "tests/library_type_contract/library_shared_value.uxb"),
             "--interpreter-backend", "AST", "--message-lang", "tr",
             "--out-root", str(structured_path)],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
            check=False,
        )
        try:
            structured = json.loads((structured_path / "son/json/diagnostics/all_diagnostics.json").read_text(encoding="utf-8"))
            structured_message = structured["diagnostics"][0]["message_tr"]
            if len(text_lines) != 1 or text_lines[0] != structured_message:
                failures.append(f"text/json mismatch: text={text_lines!r}, json={structured_message!r}")
        except (OSError, json.JSONDecodeError, KeyError, IndexError) as exc:
            failures.append(f"text/json contract: {type(exc).__name__}: {exc}")
    print(f"S500_LIBTYPE_UTF8_MATRIX {'PASS' if not failures else 'FAIL'} cases={len(CASES)} failures={len(failures)}")
    for failure in failures:
        print(failure)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
