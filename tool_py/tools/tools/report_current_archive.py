#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""reports/current arşivleyici.

Bu araç kaynak kodu veya compiler çıktısını değiştirmez. Sadece Python rapor
araçları yeni rapor üretmeden önce mevcut reports/current içeriğini zaman damgalı
zip olarak reports/history altına kopyalar. Varsayılan davranış current içeriğini
silmez; --clear-current verilirse yalnız rapor klasörü temizlenir.
"""
from __future__ import annotations

import argparse
import shutil
import time
import zipfile
from pathlib import Path
from typing import Iterable


def find_repo_root(start: Path) -> Path:
    p = start.resolve()
    for c in [p] + list(p.parents):
        if (c / "src").is_dir() and (c / "tools").is_dir():
            return c
        if (c / "uxb" / "src").is_dir() and (c / "uxb" / "tools").is_dir():
            return c / "uxb"
    return p


def iter_files(path: Path) -> Iterable[Path]:
    if not path.exists():
        return []
    return [p for p in path.rglob("*") if p.is_file()]


def archive_reports_current(root: Path, reason: str = "python_tool_report", clear_current: bool = False) -> Path | None:
    root = find_repo_root(root)
    current = root / "reports" / "current"
    history = root / "reports" / "history"
    files = list(iter_files(current))
    if not files:
        history.mkdir(parents=True, exist_ok=True)
        return None

    history.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y-%m-%d_%H%M%S")
    safe_reason = "".join(ch if ch.isalnum() or ch in "_-" else "_" for ch in reason.strip() or "python_tool_report")
    zip_path = history / f"reports_current_{stamp}_{safe_reason}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        reason_text = [
            "reports/current archive",
            f"timestamp={stamp}",
            f"reason={reason}",
            "note=This archive was created before a Python report tool wrote new reports.",
            "note=Compiler source files are not modified by this helper.",
            "",
        ]
        z.writestr("RETIRED_REASON.txt", "\n".join(reason_text))
        for f in files:
            z.write(f, f.relative_to(current).as_posix())

    if clear_current:
        for f in files:
            try:
                f.unlink()
            except Exception:
                pass
        for d in sorted([p for p in current.rglob("*") if p.is_dir()], reverse=True):
            try:
                d.rmdir()
            except Exception:
                pass
    return zip_path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--reason", default="python_tool_report")
    ap.add_argument("--clear-current", action="store_true")
    args = ap.parse_args()
    zp = archive_reports_current(Path(args.root), args.reason, args.clear_current)
    if zp is None:
        print("REPORTS_CURRENT_ARCHIVE=NONE")
    else:
        print("REPORTS_CURRENT_ARCHIVE=" + str(zp))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
