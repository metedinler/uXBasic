#!/usr/bin/env python3
"""S-501: verify UTF-8 Turkish diagnostic fields on all product routes."""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = ROOT / "bin" / "uxb.exe"
SOURCE = ROOT / "tests" / "diagnostics" / "const_write_direct.uxb"
TARGETS = ("par", "ast", "mir", "x64", "jsw", "wat", "run")


def main() -> int:
    failures: list[str] = []
    with tempfile.TemporaryDirectory(prefix="uxb_s501_utf8_") as temp:
        root = Path(temp)
        for target in TARGETS:
            out = root / target
            out.mkdir()
            diag = out / "diagnostics.json"
            result = subprocess.run(
                [
                    str(COMPILER),
                    target,
                    str(SOURCE),
                    "--diag-format=json",
                    "--all-diagnostics-json-out",
                    str(diag),
                    "--out-root",
                    str(out),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            payload = json.loads(diag.read_text(encoding="utf-8")) if diag.exists() else {}
            # The standard artifact envelope stores the diagnostics object in
            # `payload`; accept the direct shape too for older runs.
            entries = payload.get("diagnostics", [])
            if not entries and isinstance(payload.get("payload"), dict):
                entries = payload["payload"].get("diagnostics", [])
            entry = next((item for item in entries if item.get("code") == "UXB_CONST_ASSIGNMENT"), None)
            message = "" if entry is None else str(entry.get("message_tr", ""))
            ok = (
                result.returncode == 1
                and entry is not None
                and "CONST değerine atama yapılamaz" in message
                and "CONST degerine atama yapilamaz" not in message
            )
            if not ok:
                failures.append(f"{target}: rc={result.returncode}, message_tr={message!r}, stderr={result.stderr[-300:]}")

    print(f"S501_UTF8_DIAGNOSTIC_MATRIX {'PASS' if not failures else 'FAIL'} targets={len(TARGETS)} failures={len(failures)}")
    for failure in failures:
        print(failure)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
