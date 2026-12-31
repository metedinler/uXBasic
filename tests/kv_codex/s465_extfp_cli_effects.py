"""S-465: EXTFP CLI flags must produce the declared policy contract."""

import json
import os
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = Path(os.environ.get("UXB_TEST_COMPILER", str(ROOT / "bin" / "uxb.exe")))
SOURCE = Path(__file__).with_name("s465_strict_positive.uxb")


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="uxb_s465_extfp_") as td:
        root = Path(td)
        policy = root / "reports" / "nested" / "extfp_policy.json"
        result = subprocess.run(
            [
                str(COMPILER),
                "run",
                str(SOURCE),
                "--interpreter-backend",
                "MIR",
                "--enable-extfp-runtime",
                "--extfp-diagnostics",
                "--extfp-policy-json-out",
                str(policy),
                "--out-root",
                str(root / "out"),
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=120,
        )
        assert result.returncode == 0, result.stdout + result.stderr
        assert policy.is_file(), policy
        payload = json.loads(policy.read_text(encoding="utf-8"))
        assert payload["schema_version"] == "uxb-extfp-policy-json-2", payload
        assert payload["kind"] == "extfp_policy", payload
        runtime = payload["runtime"]
        assert runtime["enabled"] is True, runtime
        assert runtime["strict_mode"] is False, runtime
        for type_name in ("F80", "F128", "BIGF", "BIGD", "BALL"):
            assert type_name in payload["types"], payload

        missing_runtime = root / "missing-runtime"
        strict = subprocess.run(
            [
                str(COMPILER),
                "bld",
                str(SOURCE),
                "--enable-extfp-runtime",
                "--extfp-strict",
                "--extfp-runtime-dir",
                str(missing_runtime),
                "--out-root",
                str(root / "strict-out"),
                "-o",
                str(root / "strict-out" / "program.exe"),
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=120,
        )
        strict_text = strict.stdout + strict.stderr
        assert strict.returncode == 21, strict_text
        assert "required runtime DLL missing" in strict_text, strict_text

    print("S465_EXTFP_CLI_EFFECTS PASS positive=1 negative=1")


if __name__ == "__main__":
    main()
