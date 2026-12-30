#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UXBc final merge / release candidate creator.

Creates a clean release candidate directory without modifying canonical source.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import shutil
from pathlib import Path
from typing import List, Dict, Any


INCLUDE_DIRS = [
    "uxb/src",
    "uxb/compiler",
    "uxb/runtime_ext",
    "uxb/tests",
    "uxb/tools",
    "uxb/docs",
    "uxb/manifests",
    "uxb/include",
    "uxb/ide",
    "uxb/vscode-extension",
    ".vscode",
]

ROOT_FILES = [
    "build_64.bat",
    "build_compiler_64.bat",
    "run_uxb_ast.bat",
    "run_uxb_mir.bat",
    "run_prompt0_baseline.bat",
    "install_vscode_extension_local.bat",
    "README.md",
    "README_DIST.md",
    "PROMPT0_BASLINE_BU_PAKETI_ONCE_CALISTIR.md",
]

EXCLUDE_PARTS = {
    "dist", "_work", "_retired", "_release", "__pycache__", ".pytest_cache", "node_modules", ".git",
}

EXCLUDE_EXTS = {
    ".exe", ".obj", ".o", ".pdb", ".ilk", ".tmp", ".log", ".bak", ".stage2bak", ".stage3bak",
}

ALLOW_EXE_UNDER = {
    # none by default. Tool binaries should live outside release candidate unless explicitly packaged later.
}


def find_root(start: Path) -> Path:
    p = start.resolve()
    for c in [p] + list(p.parents):
        if (c / "uxb" / "src").is_dir():
            return c
    raise SystemExit("UXBc root not found")


def should_exclude(rel: Path) -> bool:
    parts = {p.lower() for p in rel.parts}
    if parts & EXCLUDE_PARTS:
        return True
    if rel.suffix.lower() in EXCLUDE_EXTS:
        return True
    return False


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def copy_tree(root: Path, dst_root: Path, rel_dir: str, manifest: List[Dict[str, Any]], dry_run: bool) -> None:
    src_dir = root / rel_dir
    if not src_dir.exists():
        return
    for p in src_dir.rglob("*"):
        rel = p.relative_to(root)
        if should_exclude(rel):
            continue
        if p.is_dir():
            if not dry_run:
                (dst_root / rel).mkdir(parents=True, exist_ok=True)
            continue
        if not p.is_file():
            continue
        dst = dst_root / rel
        info = {
            "path": str(rel).replace("\\", "/"),
            "bytes": p.stat().st_size,
            "sha256": sha256(p),
        }
        manifest.append(info)
        if not dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dst)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--name", default="")
    args = ap.parse_args()

    root = find_root(Path(args.root))
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    name = args.name or f"UXBc_release_candidate_{stamp}"
    release_root = root / "uxb" / "_release" / name
    out = root / "uxb" / "dist" / "step7"
    out.mkdir(parents=True, exist_ok=True)

    manifest: List[Dict[str, Any]] = []
    missing: List[str] = []

    for d in INCLUDE_DIRS:
        if not (root / d).exists():
            missing.append(d)
            continue
        copy_tree(root, release_root, d, manifest, args.dry_run)

    for f in ROOT_FILES:
        src = root / f
        if src.exists() and not should_exclude(Path(f)):
            manifest.append({
                "path": f,
                "bytes": src.stat().st_size,
                "sha256": sha256(src),
            })
            if not args.dry_run:
                (release_root / f).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, release_root / f)

    report = {
        "schema_version": "uxb-final-merge-1",
        "dry_run": args.dry_run,
        "release_root": str(release_root),
        "file_count": len(manifest),
        "missing_dirs": missing,
        "manifest": manifest[:1000],
        "note": "Manifest JSON contains first 1000 rows; CSV contains all rows.",
    }

    suffix = "dry_run" if args.dry_run else "created"
    (out / f"final_merge_{suffix}.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    csv_path = out / f"final_merge_{suffix}_manifest.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["path", "bytes", "sha256"])
        w.writeheader()
        for row in manifest:
            w.writerow(row)

    md = [f"# UXBc Final Merge {'Dry Run' if args.dry_run else 'Created'}", ""]
    md.append(f"- release_root: `{release_root}`")
    md.append(f"- file_count: `{len(manifest)}`")
    md.append(f"- missing_dirs: `{missing}`")
    md.append("")
    md.append("## Policy")
    md.append("- build/test/log/artifact outputs excluded")
    md.append("- uxb/src pollution excluded")
    md.append("- dist/_work/_retired/_release excluded")
    md.append("")
    md.append("## First files")
    for row in manifest[:100]:
        md.append(f"- `{row['path']}`")
    (out / f"final_merge_{suffix}.md").write_text("\n".join(md), encoding="utf-8")

    if not args.dry_run:
        (release_root / "UXBc_RELEASE_CANDIDATE_MANIFEST.csv").write_text(csv_path.read_text(encoding="utf-8"), encoding="utf-8")
        (release_root / "UXBc_RELEASE_NOTES.md").write_text("\n".join(md), encoding="utf-8")

    print("FINAL_MERGE_REPORT=" + str(out / f"final_merge_{suffix}.md"))
    print("RELEASE_ROOT=" + str(release_root))
    print("FILE_COUNT=" + str(len(manifest)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
