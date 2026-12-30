#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CANDIDATES = [
    Path(os.environ.get("UXB_MINGW_ROOT", "")) / "bin" / "g++.exe" if os.environ.get("UXB_MINGW_ROOT") else None,
    Path("C:/msys64/ucrt64/bin/g++.exe"),
    Path("C:/msys64/mingw64/bin/g++.exe"),
]

def show(title: str, value: object) -> None:
    print(f"{title}: {value}")

def exists(path: Path | None) -> bool:
    return bool(path and path.exists())

def gxx_version(path: str) -> str:
    try:
        p = subprocess.run([path, "--version"], text=True, capture_output=True, errors="replace", timeout=10)
        return (p.stdout or p.stderr).splitlines()[0] if (p.stdout or p.stderr) else ""
    except Exception as exc:
        return f"ERROR: {exc}"

def main() -> int:
    print("uXBasic runtime toolchain doctor")
    print("ROOT:", ROOT)
    print()

    where_gxx = shutil.which("g++")
    show("PATH g++", where_gxx or "YOK")
    if where_gxx:
        show("PATH g++ version", gxx_version(where_gxx))
    print()

    for p in CANDIDATES:
        if not p:
            continue
        root = p.parents[1] if p.exists() else p.parents[1]
        print("ADAY:", p)
        print("  var:", p.exists())
        print("  root:", root)
        print("  include:", (root / "include").exists())
        print("  lib:", (root / "lib").exists())
        print("  uv.h:", (root / "include" / "uv.h").exists())
        print("  tbb/global_control.h:", (root / "include" / "tbb" / "global_control.h").exists())
        if p.exists():
            print("  version:", gxx_version(str(p)))
        print()

    print("ÖNERİLEN UCRT64 kurulum komutu:")
    print("  pacman -S --needed mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-libuv mingw-w64-ucrt-x86_64-tbb")
    print("PowerShell için:")
    print("  set UXB_MINGW_ROOT=C:\\msys64\\ucrt64")
    print("  .\\native\\uxb_runtime\\build_runtime_dll.bat")
    print("  .\\native\\uxb_runtime\\build_runtime_dll.bat --libuv")
    print("  .\\native\\uxb_runtime\\build_runtime_dll.bat --tbb")
    print()
    print("UYARI: CodeBlocks g++ ile C:\\msys64 include/lib karışırsa quick_exit/timespec_get hatası oluşur.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
