"""S-465: --trace is observable on all six canonical CLI verbs."""

import os
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = Path(os.environ.get("UXB_TEST_COMPILER", str(ROOT / "bin" / "uxb.exe")))
SOURCE = Path(__file__).with_name("s465_strict_positive.uxb")


def main() -> None:
    routes = ("run", "x64", "jsw", "wat", "mir", "bld")
    with tempfile.TemporaryDirectory(prefix="uxb_s465_trace_routes_") as td:
        root = Path(td)
        for route in routes:
            out = root / route
            log = out / "logs" / "trace.log"
            out.mkdir(parents=True)
            command = [
                str(COMPILER),
                route,
                str(SOURCE),
                "--trace",
                "--debug-log-out",
                str(log),
                "--out-root",
                str(out),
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
            assert log.is_file(), (route, log, text)
            assert "TRACE: compiler tracing enabled" in log.read_text(encoding="utf-8"), route
            print(f"PASS {route}")

    print("S465_TRACE_ROUTE_MATRIX 6/6 PASS")


if __name__ == "__main__":
    main()
