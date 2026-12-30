#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EN: uxbrarp.py wrapper
TR: Test sonuclari derin analiz araci (Turkce ad). Mevcut run test ciktilarini analiz eder.
EN: Deep test-results analyzer (Turkish alias). Analyzes existing run outputs.

Input:
- uxb/_work/projects/default/runs

Primary outputs (upstream tool):
- uxb/_work/projects/default/uxbc_runs_analysis_report/latest_out/*

Mirror outputs (this wrapper):
- uxb/reports/control/current/runs_analysis_latest/*
"""
from pathlib import Path
import shutil
import subprocess
import sys


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    analyzer = root / "uxb" / "_work" / "projects" / "default" / "uxbc_runs_analysis_report" / "uxbrarp.py"
    if not analyzer.exists():
        print(f"Analyzer not found: {analyzer}")
        return 1

    rc = subprocess.call([sys.executable, str(analyzer)], cwd=str(root))
    if rc != 0:
        return rc

    latest_out = analyzer.parent / "latest_out"
    mirror = root / "uxb" / "reports" / "control" / "current" / "runs_analysis_latest"
    mirror.mkdir(parents=True, exist_ok=True)

    for p in latest_out.glob("*"):
        if p.is_file():
            shutil.copy2(p, mirror / p.name)

    print(f"Mirrored outputs: {mirror}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

