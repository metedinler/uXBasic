import json
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = ROOT / "bin" / "uxb.exe"
SOURCE = ROOT / "tests" / "cli_redesign" / "ornek.uxb"
REPORT_OPTIONS = [
    "ast-json-out", "hir-json-out", "parser-diagnostics-json-out",
    "hir-inventory-json-out", "runtime-trace-json-out", "session-live-json-out",
    "layer-timing-json-out", "ir-json-out", "inventory-json-out",
    "pipeline-json-out", "mir-pipeline-json-out", "mir-opcodes-json-out",
    "mir-surface-json-out", "mir-module-json-out", "mir-json-out",
    "ast-contract-json-out", "ast-contract-report-json-out",
    "program-output-json-out", "final-screen-json-out",
    "mir-verify-semantic-json-out", "parser-ast-json-out", "semantic-mir-json-out",
]


def check_envelope(path: Path) -> None:
    payload = json.loads(path.read_text(encoding="utf-8"))
    # S-468 requires machine-readable schema/status fields.  S-768 decision B
    # preserves each report's own schema, so runtime trace is intentionally
    # uxb.trace.v1/status=OK rather than the generic artifact envelope.
    assert isinstance(payload.get("schema"), str) and payload["schema"], payload
    assert payload.get("status") in {"PASS", "OK"}, payload


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="uxb_s468_matrix_") as td:
        root = Path(td)
        for option in REPORT_OPTIONS:
            output = root / f"{option}.json"
            result = subprocess.run(
                [str(COMPILER), "run", str(SOURCE),
                 "--interpreter-backend", "MIR",
                 "--out-root", root / f"out_{option}",
                 f"--{option}", output],
                capture_output=True, text=True,
            )
            assert result.returncode == 0, (option, result.stderr)
            assert output.exists(), option
            check_envelope(output)

        manifest = root / "manifest.json"
        result = subprocess.run(
            [str(COMPILER), "jsw", str(SOURCE), "--emit-browser",
             "--manifest-out", manifest, "--out-root", root / "out_manifest"],
            capture_output=True, text=True,
        )
        assert result.returncode == 0, result.stderr
        assert manifest.exists()
        check_envelope(manifest)

    print("PASS S-468 JSON contract matrix 23/23")


if __name__ == "__main__":
    main()
