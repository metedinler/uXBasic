#!/usr/bin/env python3
"""S-170: mtx must write all five matrices under the selected output root."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = ROOT / "bin" / "uxb.exe"
MATRIX_NAMES = (
    "surface_backend_matrix.json",
    "builtin_backend_matrix.json",
    "type_backend_matrix.json",
    "library_target_matrix.json",
    "design_semantics_matrix.json",
)


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([str(COMPILER), *args], cwd=ROOT, capture_output=True, text=True, check=False)


def check(root: Path, option: str) -> None:
    result = run("mtx", "--emit-surface-matrices", option, str(root))
    assert result.returncode == 0, (option, result.stdout, result.stderr)
    matrix_dir = root / "son" / "matrices"
    actual = {path.name for path in matrix_dir.glob("*.json")}
    assert actual == set(MATRIX_NAMES), (option, actual, result.stdout, result.stderr)
    assert "PASS: 5 JSON" in (result.stdout + result.stderr)


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="uxb_s170_matrix_") as td:
        base = Path(td)
        check(base / "out_root", "--out-root")
        check(base / "out_dir", "--out-dir")
    print("PASS S-170 surface matrix output 10/10")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
