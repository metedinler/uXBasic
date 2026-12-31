"""S-500 product-route matrix for library-type provider diagnostics."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = Path(os.environ.get("UXB_TEST_COMPILER", str(ROOT / "bin" / "uxb.exe")))
UNAVAILABLE = ROOT / "tests/library_type_contract/library_shared_value.uxb"
MIR_MISSING = ROOT / "tests/library_type_contract/rational_libtype_missing_provider_runtime.uxb"


def read_diagnostic(out: Path):
    path = out / "son/json/diagnostics/all_diagnostics.json"
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    entries = data.get("diagnostics", [])
    return entries[0] if entries else None


def main() -> int:
    failures: list[str] = []
    with tempfile.TemporaryDirectory(prefix="uxb_s500_routes_") as temp:
        root = Path(temp)
        cases = [
            ("MIR", "run", MIR_MISSING, ("--interpreter-backend", "MIR"),
             "UXB_LIBTYPE_PROVIDER_MISSING", "provider_call"),
            ("x64", "x64", UNAVAILABLE, (),
             "UXB_LIBTYPE_PROVIDER_UNAVAILABLE", "target_validation"),
            ("JS", "jsw", UNAVAILABLE, (),
             "UXB_LIBTYPE_PROVIDER_UNAVAILABLE", "target_validation"),
            ("WASM", "wat", UNAVAILABLE, (),
             "UXB_LIBTYPE_PROVIDER_UNAVAILABLE", "target_validation"),
        ]
        for name, verb, source, extra, code, phase in cases:
            out = root / name
            proc = subprocess.run(
                [str(COMPILER), verb, str(source), "--message-lang", "tr",
                 *extra, "--out-root", str(out)],
                cwd=ROOT, capture_output=True, text=True,
                encoding="utf-8", errors="replace", check=False, timeout=120,
            )
            try:
                entry = read_diagnostic(out)
                ok = (
                    proc.returncode != 0
                    and entry is not None
                    and entry.get("code") == code
                    and entry.get("layer") == "library_type"
                    and entry.get("phase") == phase
                    and any(ch in entry.get("message_tr", "") for ch in "çğıöşü")
                )
                if not ok:
                    failures.append(f"{name}: rc={proc.returncode}, entry={entry!r}")
            except (OSError, json.JSONDecodeError, KeyError, IndexError) as exc:
                failures.append(f"{name}: {type(exc).__name__}: {exc}")
    print(f"S500_PROVIDER_ROUTE_MATRIX {'PASS' if not failures else 'FAIL'} cases=4 failures={len(failures)}")
    for failure in failures:
        print(failure)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
