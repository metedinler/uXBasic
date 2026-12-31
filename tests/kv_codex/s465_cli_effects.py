"""S-465: verify observable CLI contracts without changing Claude tests."""

import json
import os
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = Path(os.environ.get("UXB_TEST_COMPILER", str(ROOT / "bin" / "uxb.exe")))
SOURCE = ROOT / "tests" / "cli_redesign" / "ornek.uxb"


def run(*args: str):
    return subprocess.run(
        [str(COMPILER), *args], capture_output=True, text=True
    )


def main() -> None:
    timed = run("run", str(SOURCE), "--interpreter-backend", "MIR", "--time-passes")
    assert timed.returncode == 0, timed.stderr
    assert "TOPLAM" in (timed.stdout + timed.stderr), timed.stdout + timed.stderr

    removed = run(
        "run", str(SOURCE), "--interpreter-backend", "MIR", "--parse-only"
    )
    assert removed.returncode == 20, removed.stdout + removed.stderr
    assert "CLI_OPTION_REMOVED" in (removed.stdout + removed.stderr)
    assert "par" in (removed.stdout + removed.stderr)

    with tempfile.TemporaryDirectory(prefix="uxb_s465_effects_") as td:
        trace = Path(td) / "trace.json"
        traced = run(
            "run", str(SOURCE), "--interpreter-backend", "MIR",
            "--trace-json", str(trace), "--out-root", str(Path(td) / "out")
        )
        assert traced.returncode == 0, traced.stdout + traced.stderr
        payload = json.loads(trace.read_text(encoding="utf-8"))
        assert payload.get("schema") == "uxb.trace.v1", payload
        assert payload.get("status") == "OK", payload

    print("PASS S-465 CLI effects 3/3")


if __name__ == "__main__":
    main()
