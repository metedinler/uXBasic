import hashlib
import json
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = ROOT / "bin" / "uxb.exe"
SOURCE = ROOT / "tests" / "cli_redesign" / "ornek.uxb"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="uxb_s471_distinct_") as td:
        root = Path(td)
        semantic = root / "semantic.json"
        module = root / "module.json"
        run_report = root / "run_report.json"
        manifest = root / "manifest.json"
        result = subprocess.run(
            [str(COMPILER), "run", str(SOURCE), "--interpreter-backend", "MIR",
             "--out-root", root / "out",
             "--semantic-mir-json-out", semantic,
             "--mir-module-json-out", module,
             "--run-report-json-out", run_report,
             "--run-manifest-json-out", manifest],
            capture_output=True, text=True,
        )
        assert result.returncode == 0, result.stderr
        for path in (semantic, module, run_report, manifest):
            assert path.exists(), path
            payload = json.loads(path.read_text(encoding="utf-8"))
            assert payload.get("status") == "PASS", (path, payload)
        assert digest(semantic) != digest(module)
        assert digest(run_report) != digest(manifest)
        assert json.loads(manifest.read_text(encoding="utf-8")).get("report_schema") == "uxb.run_manifest.v1"
        assert json.loads(run_report.read_text(encoding="utf-8")).get("report_schema") == "uxb.run_report.v1"

    print("PASS S-471 distinct semantic-MIR and run-manifest aliases")


if __name__ == "__main__":
    main()
