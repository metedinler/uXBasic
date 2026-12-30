#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Adım 18 layer test runner.

Runs commands from adim13_test_plan.csv. It never edits source files.
"""
from __future__ import annotations
import argparse, csv, json, os, subprocess, time
import shlex
from pathlib import Path
from typing import Dict, List, Any

RESULT_COLUMNS = [
    "test_id", "surface", "layer", "target", "polarity", "source_status",
    "command", "expected_exit", "actual_exit", "result", "duration_sec", "log_file", "notes"
]


def find_uxb_root(start: Path) -> Path:
    p = start.resolve()
    for c in [p] + list(p.parents):
        if (c / "src").is_dir() and (c / "tools").is_dir(): return c
        if (c / "uxb" / "src").is_dir(): return c / "uxb"
    raise SystemExit("uXBasic root not found")


def read_csv(path: Path) -> List[Dict[str, str]]:
    if not path.exists(): return []
    with path.open("r", encoding="utf-8-sig", errors="ignore", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: List[Dict[str, Any]], columns: List[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        w.writeheader()
        for r in rows: w.writerow({k: r.get(k, "") for k in columns})


def resolve_uxb_exe(root: Path, requested: str) -> str:
    if requested:
        return requested
    candidates = [
        root / "compiler" / "wrappers" / "uxb_main_wrapper_64.exe",
        root / "build" / "uxb_main_64.exe",
        root / "uxb_main_64.exe",
    ]
    for c in candidates:
        if c.exists(): return str(c)
    return "uxb_main_64.exe"


def run_cmd(root: Path, command: str, timeout: int, log_path: Path, uxb_exe: str) -> int:
    env = os.environ.copy()
    env["UXB_EXE"] = uxb_exe
    command = command.replace("%UXB_EXE%", f'"{uxb_exe}"')
    command = adapt_legacy_layer_command(command, uxb_exe)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        p = subprocess.run(command, cwd=str(root), shell=True, capture_output=True, text=True, timeout=timeout, env=env, errors="replace")
        out = (p.stdout or "") + ("\n" if p.stdout and p.stderr else "") + (p.stderr or "")
        log_path.write_text(out, encoding="utf-8", errors="ignore")
        return p.returncode
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or "") + "\n" + (exc.stderr or "") + f"\nTIMEOUT after {timeout}s"
        log_path.write_text(str(out), encoding="utf-8", errors="ignore")
        return -777
    except Exception as exc:
        log_path.write_text(f"RUNNER_EXCEPTION: {exc}", encoding="utf-8", errors="ignore")
        return -999


def adapt_legacy_layer_command(command: str, uxb_exe: str) -> str:
    """Normalize patch-plan shorthand commands (lex/par/sem/mir/int/x64/x86/jsw/wat)."""
    try:
        toks = shlex.split(command, posix=False)
    except Exception:
        return command
    if len(toks) < 3:
        return command

    exe = toks[0].strip('"')
    verb = toks[1].lower()
    src = toks[2]
    rest = toks[3:]

    known = {"lex", "par", "ast", "sem", "mir", "int", "x64", "x86", "jsw", "wat"}
    if verb not in known:
        return command

    mapped = [f'"{uxb_exe}"', src]
    if verb in {"sem", "mir", "int", "x64", "x86", "jsw", "wat"}:
        mapped.extend(["--semantic"])
    if verb == "mir":
        mapped.extend(["--mir-verify"])
    if verb == "int":
        mapped.extend(["--execmem", "--interpreter-backend", "AST"])
    if verb in {"x64", "x86"}:
        mapped.extend(["--emit-x64-nasm"])
    if verb == "jsw":
        mapped.extend(["--emit-js"])
    if verb == "wat":
        mapped.extend(["--emit-wat"])
    if verb == "ast":
        mapped.extend(["--ast-contract-check"])

    mapped.extend(rest)
    return " ".join(mapped)




def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--plan", default="reports/control/current/adim13_test_plan.csv")
    ap.add_argument("--out", default="reports/control/current/adim13_test_results.csv")
    ap.add_argument("--uxb-exe", default="")
    ap.add_argument("--timeout", type=int, default=60)
    ap.add_argument("--max-tests", type=int, default=0)
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()
    root = find_uxb_root(Path(args.root))
    plan_path = root / args.plan
    rows = read_csv(plan_path)
    if args.max_tests and args.max_tests > 0:
        rows = rows[:args.max_tests]
    log_dir = root / "reports" / "control" / "current" / "adim13_logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    uxb_exe = resolve_uxb_exe(root, args.uxb_exe)
    results: List[Dict[str, Any]] = []
    fail_count = 0
    skip_count = 0
    for idx, r in enumerate(rows, 1):
        cmd = (r.get("command") or "").strip()
        expected_exit_raw = (r.get("expected_exit") or "0").strip()
        try: expected_exit = int(expected_exit_raw)
        except Exception: expected_exit = 0
        log_file = log_dir / f"{idx:04d}_{r.get('test_id','test')}.log"
        started = time.time()
        if not cmd:
            actual_exit = ""
            result = "FAIL" if args.strict else "SKIP"
            notes = "empty command"
            if args.strict: fail_count += 1
            else: skip_count += 1
        else:
            rc = run_cmd(root, cmd, args.timeout, log_file, uxb_exe)
            actual_exit = rc
            if expected_exit == 0:
                ok = (rc == 0)
            else:
                ok = (rc != 0)
            result = "PASS" if ok else "FAIL"
            notes = ""
            if not ok: fail_count += 1
        results.append({
            "test_id": r.get("test_id", f"T{idx:04d}"),
            "surface": r.get("surface", ""),
            "layer": r.get("layer", ""),
            "target": r.get("target", ""),
            "polarity": r.get("polarity", ""),
            "source_status": r.get("source_status", ""),
            "command": cmd,
            "expected_exit": expected_exit,
            "actual_exit": actual_exit,
            "result": result,
            "duration_sec": round(time.time()-started, 3),
            "log_file": str(log_file.relative_to(root)).replace("\\", "/") if log_file.exists() else "",
            "notes": notes,
        })
    out_path = root / args.out
    write_csv(out_path, results, RESULT_COLUMNS)
    summary = {
        "schema": "uxb-adim13-test-results-1",
        "status": "PASS" if fail_count == 0 else "FAIL",
        "test_count": len(results),
        "fail_count": fail_count,
        "skip_count": skip_count,
        "uxb_exe": uxb_exe,
    }
    (out_path.with_suffix(".json")).write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("ADIM13_TEST_RESULTS=" + str(out_path))
    print("ADIM13_FAIL_COUNT=" + str(fail_count))
    return 0 if fail_count == 0 else 1

if __name__ == "__main__":
    raise SystemExit(main())
