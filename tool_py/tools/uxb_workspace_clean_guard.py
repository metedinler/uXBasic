#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Workspace clean guard for UXBc.

Scans forbidden artifacts under uxb/src and optionally moves them to uxb/_retired.
"""

from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime
from pathlib import Path


FORBIDDEN_SUFFIXES = {".exe", ".obj", ".o", ".asm", ".nasm", ".log", ".tmp", ".pdb"}
FORBIDDEN_DIRS = {"build", "dist", "tmp", "__pycache__"}


def find_root(start: Path) -> Path:
    p = start.resolve()
    for c in [p] + list(p.parents):
        if (c / "uxb" / "src").is_dir():
            return c
    raise SystemExit("UXBc root not found")


def collect_violations(src_root: Path):
    file_hits = []
    dir_hits = []
    for p in src_root.rglob("*"):
        if p.is_dir() and p.name.lower() in FORBIDDEN_DIRS:
            dir_hits.append(p)
        elif p.is_file() and p.suffix.lower() in FORBIDDEN_SUFFIXES:
            file_hits.append(p)
    return file_hits, dir_hits


def move_to_retired(root: Path, paths: list[Path]) -> list[str]:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    retired_root = root / "uxb" / "_retired" / f"workspace_clean_guard_{stamp}"
    moved = []
    for p in sorted(paths, key=lambda x: (len(x.parts), str(x)), reverse=True):
        if not p.exists():
            continue
        rel = p.relative_to(root)
        dest = retired_root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(p), str(dest))
        moved.append(str(rel).replace("\\", "/"))
    return moved


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    root = find_root(Path(args.root))
    out = root / "uxb" / "dist" / "step7"
    out.mkdir(parents=True, exist_ok=True)

    src_root = root / "uxb" / "src"
    files, dirs = collect_violations(src_root)

    moved = []
    if args.apply and (files or dirs):
        moved = move_to_retired(root, dirs + files)
        files, dirs = collect_violations(src_root)

    report = {
        "schema_version": "uxb-workspace-clean-guard-1",
        "status": "PASS" if not files and not dirs else "BLOCKED",
        "apply": bool(args.apply),
        "violations": {
            "files": [str(p.relative_to(root)).replace("\\", "/") for p in files],
            "dirs": [str(p.relative_to(root)).replace("\\", "/") for p in dirs],
        },
        "moved": moved,
        "violation_count": len(files) + len(dirs),
    }

    (out / "workspace_clean_guard.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    md = ["# UXBc Workspace Clean Guard", "", f"- status: `{report['status']}`", f"- apply: `{report['apply']}`", f"- violation_count: `{report['violation_count']}`", ""]
    if moved:
        md.append("## Moved")
        for m in moved:
            md.append(f"- `{m}`")
        md.append("")
    md.append("## Violations")
    if not report["violations"]["files"] and not report["violations"]["dirs"]:
        md.append("- none")
    else:
        for d in report["violations"]["dirs"]:
            md.append(f"- DIR: `{d}`")
        for f in report["violations"]["files"]:
            md.append(f"- FILE: `{f}`")
    (out / "workspace_clean_guard.md").write_text("\n".join(md), encoding="utf-8")

    print("WORKSPACE_CLEAN_GUARD=" + str(out / "workspace_clean_guard.md"))
    print("STATUS=" + report["status"])
    print("VIOLATION_COUNT=" + str(report["violation_count"]))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
