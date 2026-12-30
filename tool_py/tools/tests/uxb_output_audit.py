#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""uXBasic build/<run-id> cikti denetleyicisi.
JSON/log/txt dosyalarini azaltmaz; beklenen gorev klasorlerinin ve kritik
cikti dosyalarinin varligini denetler.
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

EXPECTED_DIRS = [
    "json", "json/frontend", "json/frontend/parser", "json/frontend/lexer",
    "json/frontend/preprocess", "json/frontend/source", "json/live",
    "json/reports", "json/runtime", "logs",
]
OPTIONAL_DIRS = ["json/mir", "json/semantic", "json/type_binding", "json/execution", "json/build", "asm", "obj", "exe", "dll", "web"]
CRITICAL_ANY = [
    "json/run_manifest.json",
    "logs/uxbasic.log",
    "logs/uxbasic.hata.log",
    "logs/layer_events.log",
]

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_root", help="build/<run-id> klasoru")
    ap.add_argument("--require-execution", action="store_true", help="json/execution ve MIR sonuc dosyalarini zorunlu say")
    args = ap.parse_args()
    root = Path(args.run_root)
    errors: list[str] = []
    warnings: list[str] = []
    if not root.exists():
        errors.append(f"run root yok: {root}")
    else:
        for rel in EXPECTED_DIRS:
            if not (root / rel).exists():
                warnings.append(f"beklenen klasor yok: {rel}")
        for rel in CRITICAL_ANY:
            if not (root / rel).exists():
                warnings.append(f"kritik cikti yok: {rel}")
        if args.require_execution:
            for rel in ["json/execution/mir_exec_result.json", "json/execution/mir_program_output.txt", "json/execution/mir_stdout.txt", "json/execution/mir_stderr.txt"]:
                if not (root / rel).exists():
                    errors.append(f"execution cikti yok: {rel}")
            res = root / "json/execution/mir_exec_result.json"
            if res.exists():
                try:
                    data = json.loads(res.read_text(encoding="utf-8"))
                    if data.get("status") == "FAIL":
                        errors.append(f"MIR interpreter FAIL: {data.get('error_text','')}")
                except Exception as exc:
                    errors.append(f"mir_exec_result.json okunamadi: {exc}")
    for w in warnings:
        print("WARN:", w)
    for e in errors:
        print("ERROR:", e)
    if errors:
        return 1
    print("OK: output audit gecti:", root)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
