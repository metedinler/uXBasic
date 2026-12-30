#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uXBasic xtestx beklenen-değer testlerini güvenli kurar.

Bu sürüm eski installer'daki sessiz hata durumunu düzeltir:
- ready_to_copy klasörü gerçekten var mı kontrol eder.
- script proje kökünde de, toolkit klasöründe de çalışabilir.
- gerekirse uxb_expected_surface_tests_paketi.zip içinden otomatik çıkarır.
- kopyalamadan sonra runner dosyasının gerçekten oluştuğunu doğrular.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Optional


def copytree_merge(src: Path, dst: Path) -> int:
    if not src.exists():
        raise FileNotFoundError(f"Kopya kaynağı yok: {src}")
    count = 0
    for p in src.rglob("*"):
        rel = p.relative_to(src)
        q = dst / rel
        if p.is_dir():
            q.mkdir(parents=True, exist_ok=True)
        else:
            q.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, q)
            count += 1
    return count


def find_ready_to_copy(root: Path, script_dir: Path, explicit_toolkit: Optional[Path]) -> tuple[Path, Optional[tempfile.TemporaryDirectory]]:
    candidates: list[Path] = []

    if explicit_toolkit:
        explicit = explicit_toolkit.resolve()
        candidates += [
            explicit / "ready_to_copy" / "xtestx",
            explicit / "uxb_expected_surface_toolkit" / "ready_to_copy" / "xtestx",
        ]

    candidates += [
        script_dir / "ready_to_copy" / "xtestx",
        script_dir / "uxb_expected_surface_toolkit" / "ready_to_copy" / "xtestx",
        root / "ready_to_copy" / "xtestx",
        root / "uxb_expected_surface_toolkit" / "ready_to_copy" / "xtestx",
    ]

    for c in candidates:
        if c.exists() and (c / "_runners" / "run_xtestx_expected_tests.py").exists():
            return c, None

    zip_candidates = [
        root / "uxb_expected_surface_tests_paketi.zip",
        script_dir / "uxb_expected_surface_tests_paketi.zip",
        root / "uxb_expected_surface_toolkit" / "uxb_expected_surface_tests_paketi.zip",
    ]
    for z in zip_candidates:
        if z.exists():
            tmp = tempfile.TemporaryDirectory(prefix="uxb_expected_install_")
            tmp_path = Path(tmp.name)
            with zipfile.ZipFile(z, "r") as zz:
                zz.extractall(tmp_path)
            extracted = tmp_path / "uxb_expected_surface_toolkit" / "ready_to_copy" / "xtestx"
            if extracted.exists() and (extracted / "_runners" / "run_xtestx_expected_tests.py").exists():
                return extracted, tmp
            tmp.cleanup()

    tried = "\n".join(f"  - {c}" for c in candidates)
    tried_zip = "\n".join(f"  - {z}" for z in zip_candidates)
    raise SystemExit(
        "ready_to_copy/xtestx kaynağı bulunamadı.\n"
        "Denediğim klasörler:\n" + tried + "\n"
        "Denediğim zipler:\n" + tried_zip + "\n\n"
        "Çözüm: uxb_expected_surface_tests_paketi.zip dosyasını proje kökünde tut veya "
        "--toolkit .\\uxb_expected_surface_toolkit parametresi ver."
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="uXBasic xtestx expected-surface testlerini kur")
    ap.add_argument("--root", default=".", help="uXBasic proje kökü")
    ap.add_argument("--tests", default="xtestx", help="hedef temiz test klasörü")
    ap.add_argument("--toolkit", default=None, help="uxb_expected_surface_toolkit klasörü veya paket kökü")
    ap.add_argument("--clean-generated", action="store_true", help="önce generated_expected_surface klasörünü sil")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    target = (root / args.tests).resolve()
    script_dir = Path(__file__).resolve().parent
    toolkit = Path(args.toolkit) if args.toolkit else None

    if not root.exists():
        raise SystemExit(f"Proje kökü yok: {root}")
    if not target.exists():
        raise SystemExit(f"Hedef test klasörü yok: {target}")

    ready, tmp = find_ready_to_copy(root, script_dir, toolkit)
    try:
        if args.clean_generated and (target / "generated_expected_surface").exists():
            shutil.rmtree(target / "generated_expected_surface")

        copied = copytree_merge(ready, target)

        runner = target / "_runners" / "run_xtestx_expected_tests.py"
        manifest = target / "generated_expected_surface" / "_expected" / "expected_manifest.json"
        if not runner.exists():
            raise SystemExit(f"Kurulum eksik: runner oluşmadı: {runner}")
        if not manifest.exists():
            raise SystemExit(f"Kurulum eksik: manifest oluşmadı: {manifest}")

        summary = {
            "schema": "uxb-expected-surface-install-fixed-1",
            "status": "OK",
            "root": str(root),
            "target": str(target),
            "source": str(ready),
            "copied_files": copied,
            "runner": str(runner),
            "manifest": str(manifest),
            "next_command": f"python {runner.relative_to(root)} --root . --tests {target.relative_to(root)}",
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    finally:
        if tmp is not None:
            tmp.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
