#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQ = [
    ROOT / "native" / "uxb_runtime" / "backends" / "tbb_backend.h",
    ROOT / "native" / "uxb_runtime" / "backends" / "tbb_backend.cpp",
    ROOT / "native" / "uxb_runtime" / "build_runtime_dll.bat",
]

def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=str(ROOT / "native" / "uxb_runtime"), text=True,
                          capture_output=True, errors="replace")

def main() -> int:
    missing = [str(p) for p in REQ if not p.exists()]
    if missing:
        print("ERROR: Aşama-8 oneTBB backend dosyaları eksik:")
        for m in missing:
            print(" -", m)
        return 1
    print("OK: Aşama-8 oneTBB backend dosyaları mevcut.")

    bat = ROOT / "native" / "uxb_runtime" / "build_runtime_dll.bat"
    proc = run([str(bat)])
    print(proc.stdout)
    if proc.returncode != 0:
        print(proc.stderr)
        print("ERROR: std/Windows backend DLL derlemesi basarisiz.")
        print("IPUCU: .\\run_runtime_toolchain_doctor.bat çıktısına bakın; toolchain kökü tek olmalı.")
        return proc.returncode

    if not (bat.parent / "build" / "uxb_runtime.dll").exists():
        print("ERROR: build\\uxb_runtime.dll olusmadi.")
        return 1
    print("OK: std/Windows backend DLL derlemesi geçti.")

    if os.environ.get("UXB_TRY_TBB", "0") == "1":
        proc2 = run([str(bat), "--tbb"])
        print(proc2.stdout)
        if proc2.returncode != 0:
            print(proc2.stderr)
            print("ERROR: --tbb derlemesi basarisiz. oneTBB/tbb geliştirme paketi ve aynı toolchain g++ kurulu mu?")
            return proc2.returncode
        print("OK: oneTBB backend DLL derlemesi geçti.")
    else:
        print("NOT: Gerçek oneTBB derlemesini denemek için: set UXB_TRY_TBB=1 && run_yama8_tbb_backend_tests.bat")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
