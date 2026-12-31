#!/usr/bin/env python3
"""S-463: every special output option must write or explicitly reject."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = ROOT / "bin" / "uxb.exe"
SOURCE = ROOT / "tests" / "cli_redesign" / "ornek.uxb"
VERBS = ("run", "x64", "jsw", "wat", "mir", "bld")
OUTPUT_OPTIONS = (
    "--parser-json-out",
    "--error-summary-json-out",
    "--active-bind-plan-txt-out",
)


def invoke(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run([str(COMPILER), *args], cwd=ROOT, capture_output=True, text=True, check=False)


def main() -> int:
    checks = 0
    failures: list[str] = []
    with tempfile.TemporaryDirectory(prefix="uxb_s463_matrix_") as temp:
        root = Path(temp)
        for verb in VERBS:
            for option in OUTPUT_OPTIONS:
                checks += 1
                directory = root / f"{verb}_{option[2:].replace('-', '_')}"
                directory.mkdir()
                requested = directory / "requested.out"
                result = invoke(
                    [
                        verb,
                        str(SOURCE),
                        option,
                        str(requested),
                        "--out-root",
                        str(directory / "out"),
                    ]
                )
                if result.returncode != 0 or not requested.exists():
                    failures.append(f"{verb} {option}: rc={result.returncode} file={requested.exists()}\n{result.stderr}")

            checks += 1
            directory = root / f"{verb}_x64_ast"
            directory.mkdir()
            requested = directory / "x64_ast.json"
            args = [
                verb,
                str(SOURCE),
                "--x64-ast-report-json-out",
                str(requested),
                "--out-root",
                str(directory / "out"),
            ]
            if verb in {"x64", "bld"}:
                args.extend(["--x64-mode", "AST"])
                result = invoke(args)
                ok = result.returncode == 0 and requested.exists()
            else:
                result = invoke(args)
                combined = result.stdout + result.stderr
                ok = result.returncode != 0 and "CLI_ROUTE_OPTION_MISMATCH" in combined and not requested.exists()
            if not ok:
                failures.append(f"{verb} --x64-ast-report-json-out: rc={result.returncode} file={requested.exists()}\n{result.stderr}")

    print(f"S463_ALL_ROUTE_OPTIONS {'PASS' if not failures else 'FAIL'} checks={checks} failures={len(failures)}")
    for failure in failures:
        print(failure)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
