#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Adım 18 surface test plan generator.

This tool does not edit source files. It reads the latest surface lifecycle
matrix and produces reports/control/current/adim13_test_plan.csv.
"""
from __future__ import annotations
import argparse, csv, json, time
from pathlib import Path
from typing import Dict, List, Any, Optional

LAYERS = ["lexer", "parser", "ast", "semantic", "hir", "mir", "runtime", "interpreter", "x64", "x86", "js", "wat", "wasm", "browser"]
TEST_PLAN_COLUMNS = [
    "test_id", "surface", "surface_kind", "layer", "scope", "target", "polarity",
    "source_status", "evidence_file", "command", "expected_exit", "expected_contains",
    "negative_expectation", "generated_from", "notes"
]


def find_uxb_root(start: Path) -> Path:
    p = start.resolve()
    candidates = [p] + list(p.parents)
    for c in candidates:
        if (c / "src").is_dir() and (c / "tools").is_dir():
            return c
        if (c / "uxb" / "src").is_dir():
            return c / "uxb"
    raise SystemExit("uXBasic root not found")


def read_csv(path: Path) -> List[Dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", errors="ignore", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: List[Dict[str, Any]], columns: List[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in columns})


def latest_existing(paths: List[Path]) -> Optional[Path]:
    existing = [p for p in paths if p.exists()]
    if not existing:
        return None
    existing.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return existing[0]


def locate_matrix(root: Path) -> Optional[Path]:
    current = root / "reports" / "control" / "current"
    candidates = [
        current / "surface_lifecycle_matrix.csv",
        current / "keyword_layer_matrix.csv",
        root / "docs" / "matrix" / "surface_lifecycle_matrix.csv",
        root / "reports" / "step1" / "keyword_layer_matrix.csv",
    ]
    # Also search latest history entry.
    hist = root / "reports" / "control" / "history"
    if hist.exists():
        candidates += list(hist.glob("**/surface_lifecycle_matrix.csv"))
        candidates += list(hist.glob("**/keyword_layer_matrix.csv"))
    return latest_existing(candidates)


def get_first(row: Dict[str, str], names: List[str], default: str = "") -> str:
    lower = {k.lower(): k for k in row.keys()}
    for n in names:
        k = lower.get(n.lower())
        if k is not None and str(row.get(k, "")).strip() != "":
            return str(row.get(k, "")).strip()
    return default


def norm_status(s: str) -> str:
    return (s or "").strip().upper()


def status_is_testable(s: str) -> bool:
    return norm_status(s) in {"IMPLEMENTED", "COMPILE_TIME_ONLY", "RUNTIME_CALL", "NATIVE_ONLY", "JS_ONLY", "WASM_UNSUPPORTED", "DOC_ONLY"}


def safe_id(text: str) -> str:
    out = []
    for ch in text.upper():
        if ch.isalnum(): out.append(ch)
        elif ch in "+-*/%=<>[](){}.:,\\|&^@": out.append("OP")
        else: out.append("_")
    s = "".join(out).strip("_")
    while "__" in s: s = s.replace("__", "_")
    return s[:48] or "SURFACE"


def infer_surface_kind(row: Dict[str, str]) -> str:
    return get_first(row, ["surface_kind", "kind", "category", "group"], "surface")


def build_command(root: Path, surface: str, layer: str, polarity: str) -> str:
    # Do not invent source repairs. Prefer existing test file if present.
    test_dir = root / "tests" / "adim18" / ("negative" if polarity == "negative" else "positive")
    test_file = test_dir / f"surface_{safe_id(surface).lower()}_{layer}.bas"
    if test_file.exists():
        return f"%UXB_EXE% {test_file.as_posix()} --mode=min --check"
    return ""


def make_rows(root: Path, matrix_path: Path, max_rows: int = 0) -> List[Dict[str, str]]:
    matrix = read_csv(matrix_path)
    rows: List[Dict[str, str]] = []
    if max_rows and max_rows > 0:
        matrix = matrix[:max_rows]
    for idx, m in enumerate(matrix, 1):
        surface = get_first(m, ["surface", "surface_text", "name", "keyword", "token", "symbol"], f"surface_{idx}")
        surface_kind = infer_surface_kind(m)
        evidence = get_first(m, ["evidence_file", "evidence", "source_file", "parser_file"], "")
        for layer in LAYERS:
            status = get_first(m, [layer, f"{layer}_status", f"status_{layer}"], "")
            if status == "":
                continue
            # Positive route for implemented-like status.
            rows.append({
                "test_id": f"ADIM13_{idx:04d}_{safe_id(surface)}_{layer.upper()}_POS",
                "surface": surface,
                "surface_kind": surface_kind,
                "layer": layer,
                "scope": "surface-layer",
                "target": layer,
                "polarity": "positive",
                "source_status": status,
                "evidence_file": evidence,
                "command": build_command(root, surface, layer, "positive"),
                "expected_exit": "0" if status_is_testable(status) else "1",
                "expected_contains": "",
                "negative_expectation": "",
                "generated_from": str(matrix_path.relative_to(root)) if matrix_path.is_relative_to(root) else str(matrix_path),
                "notes": "command empty means evidence-only; strict runner will block it",
            })
            # Negative route for BROKEN/MISSING/PARTIAL or explicit unsupported.
            if norm_status(status) in {"BROKEN", "MISSING", "PARTIAL", "TODO", "UNKNOWN"}:
                rows.append({
                    "test_id": f"ADIM13_{idx:04d}_{safe_id(surface)}_{layer.upper()}_NEG",
                    "surface": surface,
                    "surface_kind": surface_kind,
                    "layer": layer,
                    "scope": "surface-layer",
                    "target": layer,
                    "polarity": "negative",
                    "source_status": status,
                    "evidence_file": evidence,
                    "command": build_command(root, surface, layer, "negative"),
                    "expected_exit": "1",
                    "expected_contains": "",
                    "negative_expectation": "must fail or must remain blocker until implemented",
                    "generated_from": str(matrix_path.relative_to(root)) if matrix_path.is_relative_to(root) else str(matrix_path),
                    "notes": "negative generated because source status is not implemented",
                })
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default="reports/control/current/adim13_test_plan.csv")
    ap.add_argument("--matrix", default="")
    ap.add_argument("--max-rows", type=int, default=0)
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()
    root = find_uxb_root(Path(args.root))
    matrix_path = Path(args.matrix) if args.matrix else locate_matrix(root)
    if matrix_path is None or not matrix_path.exists():
        print("ADIM13_TEST_GENERATOR_FAIL: matrix not found")
        return 1 if args.strict else 0
    rows = make_rows(root, matrix_path.resolve(), args.max_rows)
    out_path = root / args.out
    write_csv(out_path, rows, TEST_PLAN_COLUMNS)
    summary = {
        "schema": "uxb-adim13-test-plan-1",
        "status": "PASS" if rows else "FAIL",
        "matrix": str(matrix_path),
        "test_count": len(rows),
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    (out_path.with_suffix(".json")).write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"ADIM13_TEST_PLAN={out_path}")
    print(f"ADIM13_TEST_COUNT={len(rows)}")
    return 0 if rows or not args.strict else 1

if __name__ == "__main__":
    raise SystemExit(main())
