"""S-465: --hook-trace emits the runtime trace contract on six verbs."""

import json
import os
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = Path(os.environ.get("UXB_TEST_COMPILER", str(ROOT / "bin" / "uxb.exe")))
SOURCE = Path(__file__).with_name("s465_strict_positive.uxb")


def main() -> None:
    routes = ("run", "x64", "jsw", "wat", "mir", "bld")
    with tempfile.TemporaryDirectory(prefix="uxb_s465_hook_routes_") as td:
        root = Path(td)
        for route in routes:
            out = root / route
            command = [
                str(COMPILER), route, str(SOURCE), "--hook-trace", "--out-root", str(out)
            ]
            if route == "bld":
                command.extend(("-o", str(out / "program.exe")))
            result = subprocess.run(
                command,
                cwd=ROOT,
                text=True,
                capture_output=True,
                timeout=180,
            )
            text = result.stdout + result.stderr
            assert result.returncode == 0, (route, text)
            session = out / "son" / "json" / "live" / "session_live.json"
            assert session.is_file(), (route, session, text)
            payload = json.loads(session.read_text(encoding="utf-8"))
            assert payload["schema"] == "uxb.trace.v1", (route, payload)
            assert payload["status"] == "OK", (route, payload)
            assert payload["enabled"] is True and payload["events"], (route, payload)
            if route == "run":
                runtime_trace = out / "son" / "json" / "execution" / "runtime_trace.json"
                assert runtime_trace.is_file(), (route, runtime_trace, text)
            print(f"PASS {route}")

    print("S465_HOOK_TRACE_ROUTE_MATRIX 6/6 PASS")


if __name__ == "__main__":
    main()
