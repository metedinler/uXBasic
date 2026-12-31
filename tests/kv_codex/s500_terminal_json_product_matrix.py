#!/usr/bin/env python3
"""S-500: terminal and JSON Turkish messages match on every product route."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = Path(os.environ.get("UXB_TEST_COMPILER", str(ROOT / "bin" / "uxb.exe")))
UNAVAILABLE = ROOT / "tests/library_type_contract/library_shared_value.uxb"
MISSING = ROOT / "tests/library_type_contract/rational_libtype_missing_provider_runtime.uxb"


CASES = (
    ("MIR", ("run", str(MISSING), "--interpreter-backend", "MIR"),
     "UXB_LIBTYPE_PROVIDER_MISSING", "provider_call"),
    ("MIR_OPERATION", ("run", str(ROOT / "tests/library_type_contract/rational_libtype_unsupported_operation.uxb"),
                       "--interpreter-backend", "MIR"),
     "UXB_LIBTYPE_PROVIDER_OPERATION_UNAVAILABLE", "provider_call"),
    ("X64", ("x64", str(UNAVAILABLE)),
     "UXB_LIBTYPE_PROVIDER_UNAVAILABLE", "target_validation"),
    ("JS", ("jsw", str(UNAVAILABLE)),
     "UXB_LIBTYPE_PROVIDER_UNAVAILABLE", "target_validation"),
    ("WASM", ("wat", str(UNAVAILABLE)),
     "UXB_LIBTYPE_PROVIDER_UNAVAILABLE", "target_validation"),
)


def read_entry(out: Path, code: str) -> dict[str, object] | None:
    path = out / "son/json/diagnostics/all_diagnostics.json"
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    entries = data.get("diagnostics", [])
    if not entries and isinstance(data.get("payload"), dict):
        entries = data["payload"].get("diagnostics", [])
    return next((item for item in entries if item.get("code") == code), None)


def main() -> int:
    failures: list[str] = []
    with tempfile.TemporaryDirectory(prefix="uxb_s500_terminal_json_") as temp:
        root = Path(temp)
        for name, argv, code, phase in CASES:
          for language, field in (("tr", "message_tr"), ("en", "message_en")):
            out = root / f"{name}_{language}"
            proc = subprocess.run(
                [str(COMPILER), *argv, "--message-lang", language, "--out-root", str(out)],
                cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                errors="replace", check=False, timeout=120,
            )
            try:
                entry = read_entry(out, code)
                terminal = next(
                    (line.removeprefix("ERROR: ").strip()
                     for line in (proc.stdout + proc.stderr).splitlines()
                     if line.startswith("ERROR:")),
                    "",
                )
                ok = (
                    proc.returncode != 0
                    and entry is not None
                    and entry.get("layer") == "library_type"
                    and entry.get("phase") == phase
                    and terminal == entry.get(field)
                    and (language == "en" or any(ch in terminal for ch in "çğıöşü"))
                )
                if not ok:
                    failures.append(f"{name}/{language}: rc={proc.returncode}, terminal={terminal!r}, entry={entry!r}")
            except (OSError, json.JSONDecodeError, KeyError, IndexError) as exc:
                failures.append(f"{name}: {type(exc).__name__}: {exc}")
    print(f"S500_TERMINAL_JSON_PRODUCT_MATRIX {'PASS' if not failures else 'FAIL'} "
          f"cases={len(CASES) * 2} failures={len(failures)}")
    for failure in failures:
        print(failure)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
