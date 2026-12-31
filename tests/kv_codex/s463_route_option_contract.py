import json
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = ROOT / "bin" / "uxb.exe"
SOURCE = ROOT / "tests" / "cli_redesign" / "ornek.uxb"


def run(*args):
    return subprocess.run(
        [str(COMPILER), *map(str, args)], capture_output=True, text=True
    )


def main():
    with tempfile.TemporaryDirectory(prefix="uxb_s463_") as td:
        root = Path(td)
        report = root / "ast.json"
        result = run(
            "run", SOURCE, "--x64-ast-report-json-out", report,
            "--out-root", root / "run",
        )
        assert result.returncode != 0, result.stderr
        assert not report.exists(), report
        assert "CLI_ROUTE_OPTION_MISMATCH" in result.stderr, result.stderr

        report = root / "ast_bld.json"
        result = run(
            "bld", SOURCE, "--x64-mode", "AST",
            "--x64-ast-report-json-out", report,
            "--out-root", root / "bld",
        )
        assert result.returncode == 0, result.stderr
        assert report.exists(), report
        payload = json.loads(report.read_text(encoding="utf-8"))
        assert payload.get("status") == "PASS", payload

    print("PASS S-463 route option contract")


if __name__ == "__main__":
    main()
