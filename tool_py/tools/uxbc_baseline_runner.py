#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UXBc Prompt-0 Baseline Runner

Purpose:
- Analyze the current UXBc tree.
- Do not add new compiler features.
- Do not move/delete source files.
- Build compiler if possible.
- Run existing smoke scripts if present.
- Report which checks passed, emitted diagnostics, failed build, or were skipped.

Outputs:
  uxb/dist/baseline/baseline_status.json
  uxb/dist/baseline/baseline_status.md
  uxb/dist/baseline/baseline_checks.csv
  uxb/dist/baseline/logs/*.log
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import platform
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, Any, List, Optional


SOURCE_EXTS = {".bas", ".bi", ".fbs", ".c", ".h", ".py", ".ts", ".json", ".md", ".bat", ".ps1", ".yml", ".yaml"}
BUILD_OUTPUT_EXTS = {".exe", ".obj", ".o", ".asm", ".nasm", ".log", ".tmp", ".pdb", ".dll", ".lib", ".a"}

DIAG_PATTERNS = [
    r"\bdiagnostic\b",
    r"\bnot supported\b",
    r"\bunsupported\b",
    r"\bnot implemented\b",
    r"\bruntime.*missing\b",
    r"\bdll.*missing\b",
    r"\btoolchain.*missing\b",
    r"\brequires external\b",
]

BUILD_FAIL_PATTERNS = [
    r"\berror\b",
    r"\bfailed\b",
    r"\bfatal\b",
    r"\bsyntax error\b",
    r"\bundefined reference\b",
]

TOOL_MISSING_PATTERNS = [
    r"not found",
    r"cannot find",
    r"gcc not found",
    r"fbc.*not found",
    r"msys2",
    r"freebasic",
]


def now_iso() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


def find_root(start: Path) -> Path:
    p = start.resolve()
    candidates = [p] + list(p.parents)
    for c in candidates:
        if (c / "uxb" / "src").is_dir():
            return c
    raise SystemExit("Cannot find UXBc root containing uxb/src")


def safe_rel(root: Path, p: Path) -> str:
    try:
        return str(p.relative_to(root)).replace("\\", "/")
    except Exception:
        return str(p).replace("\\", "/")


def read_text_safe(path: Path, limit: Optional[int] = None) -> str:
    try:
        data = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        try:
            data = path.read_text(encoding="cp1254", errors="ignore")
        except Exception:
            return ""
    if limit is not None and len(data) > limit:
        return data[:limit]
    return data


def count_tree(path: Path) -> Dict[str, Any]:
    result: Dict[str, Any] = {
        "exists": path.exists(),
        "file_count": 0,
        "dir_count": 0,
        "bytes": 0,
        "by_ext": {},
        "build_output_file_count": 0,
        "largest_files": [],
    }
    if not path.exists():
        return result

    largest = []
    for p in path.rglob("*"):
        if p.is_dir():
            result["dir_count"] += 1
            continue
        if not p.is_file():
            continue
        result["file_count"] += 1
        try:
            size = p.stat().st_size
        except OSError:
            size = 0
        result["bytes"] += size
        ext = p.suffix.lower() or "<none>"
        result["by_ext"][ext] = result["by_ext"].get(ext, 0) + 1
        if ext in BUILD_OUTPUT_EXTS:
            result["build_output_file_count"] += 1
        largest.append((size, str(p)))
    largest.sort(reverse=True)
    result["largest_files"] = [{"bytes": s, "path": str(p)} for s, p in largest[:15]]
    return result


def detect_key_files(root: Path) -> Dict[str, bool]:
    key_paths = [
        "build_64.bat",
        "build_compiler_64.bat",
        "run_uxb_ast.bat",
        "run_uxb_mir.bat",
        "uxb/src/main.bas",
        "uxb/src/main_program_entry.fbs",
        "uxb/src/semantic/mir.fbs",
        "uxb/src/codegen/x64/mir_x64_codegen.fbs",
        "uxb/src/codegen/x64/mir_x64_capability.fbs",
        "uxb/src/codegen/x64/mir_x64_keyword_surface.fbs",
        "uxb/src/semantic/extfp_type_policy.fbs",
        "uxb/src/codegen/x64/x64_extfp_call_emit.fbs",
        "uxb/runtime_ext/fp80/uxb_fp80_fb.bas",
        "uxb/runtime_ext/fp128/uxb_fp128_quad.c",
        "uxb/runtime_ext/bigfp/uxb_bigfp_mpfr.c",
        "uxb/vscode-extension/package.json",
        "uxb/vscode-extension/src/extension.ts",
        "uxb/compiler/scripts/run_full_fp_runtime_smoke.bat",
        "uxb/compiler/scripts/run_extfp_codegen_smoke.bat",
        "uxb/compiler/scripts/run_mir_x64_prompt3_smoke.bat",
        "uxb/compiler/scripts/run_mir_x64_completion_smoke.bat",
    ]
    return {p: (root / p).exists() for p in key_paths}


def classify_result(name: str, returncode: int, output: str) -> str:
    lower = output.lower()
    if returncode == 0:
        if any(re.search(p, lower) for p in DIAG_PATTERNS):
            return "PASS_WITH_DIAGNOSTIC_TEXT"
        return "PASS"

    if any(re.search(p, lower) for p in TOOL_MISSING_PATTERNS):
        return "TOOLCHAIN_OR_FILE_MISSING"

    if any(re.search(p, lower) for p in DIAG_PATTERNS):
        return "EXPECTED_OR_EXPLICIT_DIAGNOSTIC"

    if any(re.search(p, lower) for p in BUILD_FAIL_PATTERNS):
        return "BUILD_OR_RUNTIME_FAIL"

    return "FAIL"


def run_command(root: Path, out_dir: Path, name: str, cmd: str, timeout: int) -> Dict[str, Any]:
    logs = out_dir / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    log_path = logs / (re.sub(r"[^A-Za-z0-9_.-]+", "_", name) + ".log")

    started = time.time()
    try:
        p = subprocess.run(
            cmd,
            cwd=str(root),
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            errors="replace",
        )
        output = (p.stdout or "") + ("\n" if p.stdout and p.stderr else "") + (p.stderr or "")
        rc = p.returncode
    except subprocess.TimeoutExpired as exc:
        output = (exc.stdout or "") + "\n" + (exc.stderr or "") + f"\nTIMEOUT after {timeout}s"
        rc = -777
    except Exception as exc:
        output = f"RUNNER_EXCEPTION: {exc}"
        rc = -999

    ended = time.time()
    log_path.write_text(output, encoding="utf-8", errors="ignore")
    status = classify_result(name, rc, output)

    return {
        "name": name,
        "cmd": cmd,
        "returncode": rc,
        "status": status,
        "duration_sec": round(ended - started, 3),
        "log": safe_rel(root, log_path),
    }


def existing_smoke_commands(root: Path) -> List[Dict[str, str]]:
    candidates = [
        ("build_compiler_root", "build_compiler_64.bat", "build_compiler_64.bat"),
        ("build_compiler_script", "uxb\\compiler\\scripts\\build_uxb_main_64.bat", "uxb\\compiler\\scripts\\build_uxb_main_64.bat"),
        ("stage4_audit", "uxb\\compiler\\scripts\\run_stage4_audit.bat", "uxb\\compiler\\scripts\\run_stage4_audit.bat"),
        ("keyword_layer_matrix", "uxb\\compiler\\scripts\\run_keyword_layer_matrix.bat", "uxb\\compiler\\scripts\\run_keyword_layer_matrix.bat"),
        ("mir_x64_surface_audit", "uxb\\compiler\\scripts\\run_mir_x64_surface_audit.bat", "uxb\\compiler\\scripts\\run_mir_x64_surface_audit.bat"),
        ("mir_x64_prompt3_smoke", "uxb\\compiler\\scripts\\run_mir_x64_prompt3_smoke.bat", "uxb\\compiler\\scripts\\run_mir_x64_prompt3_smoke.bat"),
        ("mir_x64_completion_smoke", "uxb\\compiler\\scripts\\run_mir_x64_completion_smoke.bat", "uxb\\compiler\\scripts\\run_mir_x64_completion_smoke.bat"),
        ("extfp_codegen_smoke", "uxb\\compiler\\scripts\\run_extfp_codegen_smoke.bat", "uxb\\compiler\\scripts\\run_extfp_codegen_smoke.bat"),
        ("full_fp_runtime_smoke", "uxb\\compiler\\scripts\\run_full_fp_runtime_smoke.bat", "uxb\\compiler\\scripts\\run_full_fp_runtime_smoke.bat"),
    ]

    commands = []
    for name, path, cmd in candidates:
        if (root / path).exists():
            commands.append({"name": name, "cmd": cmd})
    return commands


def direct_compiler_smokes(root: Path) -> List[Dict[str, str]]:
    exe_candidates = [
        "uxb\\compiler\\wrappers\\uxb_main_wrapper_64.exe",
        "uxb\\build\\uxb_main_64.exe",
        "uxb\\build\\uxb_main_wrapper_64.exe",
        "uxb\\build\\uxb_main_64.exe",
    ]
    exe = None
    for e in exe_candidates:
        if (root / e).exists():
            exe = e
            break
    if not exe:
        return []

    test_candidates = [
        "uxb\\tests\\basicCodeTests\\42_uxb_native_console_codegen_smoke.bas",
        "uxb\\tests\\mir_x64_completion\\mir_x64_array_index.bas",
        "uxb\\tests\\fp_ext\\f80_type_policy.bas",
    ]
    existing_tests = [t for t in test_candidates if (root / t).exists()]
    commands = []
    for t in existing_tests:
        stem = Path(t).stem
        commands.append({
            "name": f"direct_ast_exec_{stem}",
            "cmd": f'{exe} {t} --execmem --interpreter-backend AST --debug'
        })
        commands.append({
            "name": f"direct_mir_exec_{stem}",
            "cmd": f'{exe} {t} --execmem --interpreter-backend MIR --debug'
        })
    return commands


def write_reports(root: Path, out_dir: Path, report: Dict[str, Any]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "baseline_status.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    with (out_dir / "baseline_checks.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["name", "status", "returncode", "duration_sec", "cmd", "log"])
        for r in report["checks"]:
            w.writerow([r["name"], r["status"], r["returncode"], r["duration_sec"], r["cmd"], r["log"]])

    lines = []
    lines.append("# UXBc Prompt-0 Baseline Status")
    lines.append("")
    lines.append(f"- generated_at: `{report['generated_at']}`")
    lines.append(f"- root: `{report['root']}`")
    lines.append(f"- python: `{report['environment']['python']}`")
    lines.append(f"- os: `{report['environment']['os']}`")
    lines.append("")
    lines.append("## Directory inventory")
    lines.append("")
    lines.append("| directory | exists | files | dirs | size MB | build outputs |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for name, inv in report["inventory"].items():
        mb = round(inv.get("bytes", 0) / (1024 * 1024), 3)
        lines.append(f"| {name} | {inv.get('exists')} | {inv.get('file_count')} | {inv.get('dir_count')} | {mb} | {inv.get('build_output_file_count')} |")
    lines.append("")
    lines.append("## Key files")
    lines.append("")
    for k, v in report["key_files"].items():
        lines.append(f"- [{'x' if v else ' '}] `{k}`")
    lines.append("")
    lines.append("## Checks")
    lines.append("")
    lines.append("| check | status | rc | seconds | log |")
    lines.append("|---|---|---:|---:|---|")
    for r in report["checks"]:
        lines.append(f"| {r['name']} | {r['status']} | {r['returncode']} | {r['duration_sec']} | `{r['log']}` |")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    for k, v in report["summary"].items():
        lines.append(f"- {k}: `{v}`")
    lines.append("")
    lines.append("## Interpretation")
    lines.append("")
    lines.append("- PASS: görev geçti.")
    lines.append("- PASS_WITH_DIAGNOSTIC_TEXT: komut sıfır koduyla bitti ama çıktı içinde diagnostic/unsupported metni var.")
    lines.append("- EXPECTED_OR_EXPLICIT_DIAGNOSTIC: komut hata koduyla bitti ama açık diagnostic verdi; bu bazı eksik backend yolları için kabul edilebilir.")
    lines.append("- TOOLCHAIN_OR_FILE_MISSING: FreeBASIC, MSYS2, GCC, DLL veya beklenen dosya eksik.")
    lines.append("- BUILD_OR_RUNTIME_FAIL: derleme veya çalışma kırıldı; önce log okunmalı.")
    lines.append("- FAIL: sınıflandırılamayan hata.")
    (out_dir / "baseline_status.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".", help="UXBc root; default current dir")
    parser.add_argument("--timeout", type=int, default=180, help="Timeout seconds per check")
    parser.add_argument("--skip-heavy-runtime", action="store_true", help="Skip full FP runtime smoke that may need MSYS2")
    parser.add_argument("--no-run", action="store_true", help="Only inventory; do not run commands")
    args = parser.parse_args()

    root = find_root(Path(args.root))
    out_dir = root / "uxb" / "dist" / "baseline"
    out_dir.mkdir(parents=True, exist_ok=True)

    inventory = {
        "uxb/src": count_tree(root / "uxb" / "src"),
        "uxb/runtime_ext": count_tree(root / "uxb" / "runtime_ext"),
        "uxb/tests": count_tree(root / "uxb" / "tests"),
        "uxb/vscode-extension": count_tree(root / "uxb" / "vscode-extension"),
        "uxb/compiler": count_tree(root / "uxb" / "compiler"),
        "uxb/tools": count_tree(root / "uxb" / "tools"),
    }

    checks: List[Dict[str, Any]] = []
    if not args.no_run:
        cmds = existing_smoke_commands(root)
        if args.skip_heavy_runtime:
            cmds = [c for c in cmds if c["name"] != "full_fp_runtime_smoke"]
        for c in cmds:
            checks.append(run_command(root, out_dir, c["name"], c["cmd"], args.timeout))
        for c in direct_compiler_smokes(root):
            checks.append(run_command(root, out_dir, c["name"], c["cmd"], args.timeout))

    summary: Dict[str, int] = {}
    for c in checks:
        summary[c["status"]] = summary.get(c["status"], 0) + 1
    summary["total_checks"] = len(checks)

    report = {
        "schema_version": "uxbc-prompt0-baseline-1",
        "producer": "UXBc",
        "generated_at": now_iso(),
        "root": str(root),
        "environment": {
            "python": sys.version,
            "os": platform.platform(),
            "cwd": str(Path.cwd()),
        },
        "inventory": inventory,
        "key_files": detect_key_files(root),
        "checks": checks,
        "summary": summary,
        "notes": [
            "This runner adds no compiler features.",
            "It only inventories the current tree and runs existing smoke/build scripts.",
            "Use logs under uxb/dist/baseline/logs to diagnose failures.",
        ],
    }

    write_reports(root, out_dir, report)
    print("BASELINE_JSON=" + str(out_dir / "baseline_status.json"))
    print("BASELINE_MD=" + str(out_dir / "baseline_status.md"))
    print("BASELINE_CSV=" + str(out_dir / "baseline_checks.csv"))
    print("TOTAL_CHECKS=" + str(summary.get("total_checks", 0)))
    for k, v in sorted(summary.items()):
        print(f"{k}={v}")

    # Do not fail the runner only because compiler checks failed; user needs report.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
