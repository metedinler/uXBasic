#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQ = [
    ROOT / "native" / "uxb_runtime" / "backends" / "libuv_backend.h",
    ROOT / "native" / "uxb_runtime" / "backends" / "libuv_backend.cpp",
    ROOT / "native" / "uxb_runtime" / "build_runtime_dll.bat",
    ROOT / "run_yama6_runtime_abi_tests.bat",
]

def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=str(ROOT / "native" / "uxb_runtime"), text=True,
                          capture_output=True, errors="replace")

def main() -> int:
    missing = [str(p) for p in REQ if not p.exists()]
    if missing:
        print("ERROR: Aşama-7 dosyaları eksik:")
        for m in missing:
            print(" -", m)
        return 1
    print("OK: Aşama-7 libuv backend dosyaları mevcut.")

    bat = ROOT / "native" / "uxb_runtime" / "build_runtime_dll.bat"

    # Normal std/Windows backend her ortamda geçmeli. libuv olmadan da bozulmayacak kapı budur.
    proc = run([str(bat)])
    print(proc.stdout)
    if proc.returncode != 0:
        print(proc.stderr)
        print("ERROR: std/Windows backend DLL derlemesi basarisiz.")
        print("IPUCU: .\\run_runtime_toolchain_doctor.bat çıktısına bakın; CodeBlocks g++ ile MSYS2 include/lib karışmamalı.")
        return proc.returncode

    if not (bat.parent / "build" / "uxb_runtime.dll").exists():
        print("ERROR: build\\uxb_runtime.dll olusmadi.")
        return 1
    print("OK: std/Windows backend DLL derlemesi geçti.")

    # Gerçek libuv derlemesi sadece kullanıcı açıkça isterse koşulur.
    if os.environ.get("UXB_TRY_LIBUV", "0") == "1":
        proc2 = run([str(bat), "--libuv"])
        print(proc2.stdout)
        if proc2.returncode != 0:
            print(proc2.stderr)
            print("ERROR: --libuv derlemesi basarisiz. libuv geliştirme paketi ve aynı toolchain g++ kurulu mu?")
            return proc2.returncode
        print("OK: libuv backend DLL derlemesi geçti.")
    else:
        print("NOT: Gerçek libuv derlemesini denemek için: set UXB_TRY_LIBUV=1 && run_yama7_libuv_backend_tests.bat")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
