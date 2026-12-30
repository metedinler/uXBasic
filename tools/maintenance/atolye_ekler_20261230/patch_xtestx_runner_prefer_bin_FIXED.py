# -*- coding: utf-8 -*-
"""
patch_xtestx_runner_prefer_bin_FIXED.py

Amaç:
  xtestx/_runners/run_xtestx_expected_tests.py içinde uXBasic exe arama sırasını
  yamalı derleyicinin üretildiği bin/uxb.exe lehine düzeltir.

Kullanım:
  python patch_xtestx_runner_prefer_bin_FIXED.py --root .
  python patch_xtestx_runner_prefer_bin_FIXED.py --root . --dry-run

Not:
  Bu betik proje kökünden çalıştırılmalıdır.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path
from datetime import datetime


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def write_text(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")


def patch_runner(text: str) -> tuple[str, str]:
    # En güvenli yöntem: find_uxb_exe fonksiyonu varsa tamamen değiştir.
    pattern = re.compile(
        r"def\s+find_uxb_exe\s*\([^)]*\)\s*:[\s\S]*?(?=\n\ndef\s+|\n\nclass\s+|\n\s*if\s+__name__\s*==|\Z)",
        re.MULTILINE,
    )
    replacement = r'''def find_uxb_exe(root: Path, explicit: str | None = None) -> Path:
    """uXBasic executable seçimi.

    Öncelik sırası bilinçli olarak bin/uxb.exe ile başlar; çünkü build_64.bat
    yamalı derleyiciyi buraya üretir. Eski wrapper exe'ler yalnızca fallback'tir.
    """
    if explicit:
        p = Path(explicit)
        if not p.is_absolute():
            p = root / p
        if p.exists():
            return p
        raise SystemExit(f"uXBasic exe bulunamadi: {p}")

    candidates = [
        root / "bin" / "uxb.exe",
        root / "uxb.exe",
        root / "compiler" / "wrappers" / "uxb_main_wrapper_64.exe",
        root / "compiler" / "wrappers" / "uxb_main_wrapper.exe",
    ]
    for p in candidates:
        if p.exists():
            return p
    raise SystemExit("uXBasic exe bulunamadi. --uxb .\\bin\\uxb.exe ile açıkça verin.")
'''
    new_text, n = pattern.subn(replacement, text, count=1)
    if n:
        return new_text, "find_uxb_exe fonksiyonu degistirildi"

    # Fonksiyon bulunamazsa candidates listesini düzeltmeyi dene.
    old_patterns = [
        'root / "compiler" / "wrappers" / "uxb_main_wrapper_64.exe"',
        "root / 'compiler' / 'wrappers' / 'uxb_main_wrapper_64.exe'",
    ]
    if any(x in text for x in old_patterns) and 'root / "bin" / "uxb.exe"' in text:
        # candidates bloğunda bin varsa ama sonra geliyorsa, basitçe ilk wrapper öncesine bin'i al.
        text2 = text
        # Duplicate bin satırlarını temizle.
        text2 = re.sub(r"\n\s*root\s*/\s*['\"]bin['\"]\s*/\s*['\"]uxb\.exe['\"]\s*,", "", text2)
        text2 = re.sub(
            r"(candidates\s*=\s*\[\s*)",
            "\\1\n        root / \"bin\" / \"uxb.exe\",",
            text2,
            count=1,
        )
        if text2 != text:
            return text2, "candidates listesinde bin/uxb.exe en uste alindi"

    raise SystemExit("Runner icinde find_uxb_exe/candidates yapisi bulunamadi; manuel kontrol gerekli.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".", help="uXBasic proje kökü")
    ap.add_argument("--runner", default=None, help="Runner yolu; verilmezse xtestx/_runners/run_xtestx_expected_tests.py")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    runner = Path(args.runner).resolve() if args.runner else root / "xtestx" / "_runners" / "run_xtestx_expected_tests.py"
    if not runner.exists():
        raise SystemExit(f"Runner bulunamadi: {runner}")

    old = read_text(runner)
    new, action = patch_runner(old)
    changed = old != new

    report_dir = root / "reports" / "runner_patch_prefer_bin"
    if not args.dry_run:
        report_dir.mkdir(parents=True, exist_ok=True)

    if changed and not args.dry_run:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        bak = runner.with_suffix(runner.suffix + f".bak_prefer_bin_{stamp}")
        shutil.copy2(runner, bak)
        write_text(runner, new)
    else:
        bak = None

    result = {
        "schema": "uxb-runner-prefer-bin-patch-1",
        "status": "DRY_RUN_OK" if args.dry_run else "OK",
        "root": str(root),
        "runner": str(runner),
        "changed": changed,
        "action": action,
        "backup": str(bak) if bak else None,
        "next": "python xtestx\\_runners\\run_xtestx_expected_tests.py --root . --tests xtestx --only strings",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
