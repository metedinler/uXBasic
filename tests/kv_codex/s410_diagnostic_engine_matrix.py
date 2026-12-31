"""S-410 Codex matrix: one structured diagnostic contract across product routes.

This is an additive Codex test. It does not alter Claude-owned tests or fixtures.
"""
import json
import os
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = Path(os.environ.get("UXB_TEST_COMPILER", str(ROOT / "bin" / "uxb.exe")))
SOURCE = ROOT / "tests" / "diagnostics" / "const_write_direct.uxb"
ROUTES = ("run", "mir", "x64", "jsw", "wat")


def main():
    failures = []
    with tempfile.TemporaryDirectory(prefix="s410_engine_matrix_") as tmp:
        out_root = Path(tmp)
        for route in ROUTES:
            diag_path = out_root / f"{route}.json"
            route_root = out_root / route
            proc = subprocess.run(
                [str(COMPILER), route, str(SOURCE), "--message-lang", "tr",
                 "--diag-format", "json", "--all-diagnostics-json-out",
                 str(diag_path), "--out-root", str(route_root)],
                cwd=ROOT, capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=120,
            )
            try:
                document = json.loads(diag_path.read_text(encoding="utf-8-sig"))
                payload = document.get("payload", document)
                entries = payload["diagnostics"]
                first = entries[0]
                expected = {
                    "code": "UXB_CONST_ASSIGNMENT",
                    "layer": "parser",
                    "phase": "parse",
                    "message_tr": "CONST değerine atama yapılamaz: sabitler salt okunurdur",
                    "message_en": "Cannot assign to CONST: constants are read-only",
                }
                for key, value in expected.items():
                    if first.get(key) != value:
                        failures.append(f"{route}: {key}={first.get(key)!r}")
                if proc.returncode == 0:
                    failures.append(f"{route}: expected rejection rc!=0")
                if payload.get("count") != 1 or len(entries) != 1:
                    failures.append(f"{route}: expected one diagnostic")
                if "source" not in first or "known" not in first["source"]:
                    failures.append(f"{route}: source contract missing")
            except (OSError, json.JSONDecodeError, KeyError, IndexError) as exc:
                failures.append(f"{route}: {type(exc).__name__}: {exc}")

    if failures:
        for failure in failures:
            print("FAIL " + failure)
        print(f"FAIL S-410 engine matrix ({len(failures)} failures)")
        return 1
    print(f"PASS S-410 engine matrix ({len(ROUTES)}/{len(ROUTES)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
