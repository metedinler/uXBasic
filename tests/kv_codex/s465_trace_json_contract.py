"""S-465: --trace-json must be a real, schema-bearing output contract."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = Path(os.environ.get("UXB_TEST_COMPILER", str(ROOT / "bin" / "uxb.exe")))
SOURCE = ROOT / "tests" / "cli_redesign" / "ornek.uxb"


def main() -> int:
    work = Path(tempfile.mkdtemp(prefix="uxb_s465_trace_"))
    try:
        routes = ("run", "ast", "mir", "jsw", "wat")
        for route in routes:
            output = work / f"{route}.json"
            result = subprocess.run(
                [str(COMPILER), route, str(SOURCE), "--trace-json", str(output)],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            if result.returncode != 0 or not output.is_file():
                raise AssertionError(f"{route}: rc={result.returncode} output={output}")
            payload = json.loads(output.read_text(encoding="utf-8"))
            if payload.get("schema") != "uxb.trace.v1":
                raise AssertionError(f"{route}: schema={payload.get('schema')!r}")
            if payload.get("status") != "OK" or not payload.get("events"):
                raise AssertionError(f"{route}: incomplete trace contract")

        missing = subprocess.run(
            [str(COMPILER), "run", str(SOURCE), "--trace-json"],
            cwd=ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if missing.returncode == 0 or "CLI_MISSING_OPTION_VALUE" not in missing.stderr:
            raise AssertionError("missing --trace-json value was not rejected")
        print("PASS S-465 trace-json 5 routes + missing-value rejection")
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
