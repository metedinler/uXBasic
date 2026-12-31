#!/usr/bin/env python3
"""S-463: malformed and removed-option contexts never fail silently."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER = ROOT / "bin" / "uxb.exe"
BAD_SOURCE = ROOT / "tests" / "cli_redesign" / "bozuk.uxb"
GOOD_SOURCE = ROOT / "tests" / "cli_redesign" / "ornek.uxb"
VERBS = ("run", "x64", "jsw", "wat", "mir", "bld")
OPTIONS = ("--parser-json-out", "--error-summary-json-out", "--active-bind-plan-txt-out")


def invoke(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run([str(COMPILER), *args], cwd=ROOT, capture_output=True, text=True, check=False)


def main() -> int:
    failures: list[str] = []
    checks = 0
    with tempfile.TemporaryDirectory(prefix="uxb_s463_error_contexts_") as temp:
        root = Path(temp)
        for verb in VERBS:
            for option in OPTIONS:
                checks += 1
                directory = root / f"bad_{verb}_{option[2:].replace('-', '_')}"
                directory.mkdir()
                requested = directory / "requested.out"
                result = invoke([verb, str(BAD_SOURCE), option, str(requested), "--out-root", str(directory / "out")])
                # A malformed source may reject the output after recording a
                # diagnostic, but it must never silently return success while
                # omitting the requested artifact.
                if result.returncode == 0 and not requested.exists():
                    failures.append(f"silent missing artifact: {verb} {option}")

        checks += 1
        removed = invoke(["run", str(GOOD_SOURCE), "--parse-only"])
        combined = removed.stdout + removed.stderr
        if removed.returncode == 0 or "CLI_OPTION_REMOVED" not in combined:
            failures.append("--parse-only was not explicitly rejected")

    print(f"S463_ERROR_CONTEXTS {'PASS' if not failures else 'FAIL'} checks={checks} failures={len(failures)}")
    for failure in failures:
        print(failure)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
