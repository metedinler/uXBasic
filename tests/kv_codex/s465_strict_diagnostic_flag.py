"""S-465: all_diagnostics.json exposes the effective --strict mode."""
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMPILER = ROOT / "bin" / "uxb.exe"
SOURCE = Path(__file__).with_name("s465_strict_positive.uxb")

def main():
    with tempfile.TemporaryDirectory(prefix="uxb_s465_diag_") as td:
        root = Path(td)
        for enabled, expected in ((False, False), (True, True)):
            out = root / ("strict" if enabled else "normal")
            diag = out / "all_diagnostics.json"
            out.mkdir()
            args = [COMPILER, "run", SOURCE, "--interpreter-backend", "MIR",
                    "--out-root", out, "--all-diagnostics-json-out", diag]
            if enabled:
                args.insert(3, "--strict")
            p = subprocess.run([str(x) for x in args], cwd=ROOT,
                               text=True, capture_output=True, timeout=120)
            if p.returncode != 0:
                raise AssertionError((enabled, p.returncode, p.stdout, p.stderr))
            payload = json.loads(diag.read_text(encoding="utf-8-sig"))
            actual = bool(payload.get("strict"))
            if actual != expected:
                raise AssertionError((enabled, expected, payload))
            print(f"PASS strict={str(actual).lower()}")
    print("S465_STRICT_DIAGNOSTIC 2/2 PASS")

if __name__ == "__main__":
    main()
