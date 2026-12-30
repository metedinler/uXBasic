#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UXBc test matrix linker.

Builds a first-pass mapping between tests and language surface/layer families.
Copilot will refine the produced CSV; this tool provides deterministic seed data.
"""

from __future__ import annotations

import csv, json, re
from pathlib import Path
from typing import Dict, List, Any


FAMILIES = [
    ("interactive", ["interactive", "messagebox", "msgbox"]),
    ("test_harness", ["#include once", "rtparseprogram", "rtexecprogram", "runtime_test_common", "mir_test_common"]),
    ("extfp", ["f80", "f128", "bigf", "bigd", "ball", "float", "fp_"]),
    ("ffi", ["ffi", "call_dll", "call_api", "inline", "import", "interop", "dll"]),
    ("type_class", ["type", "field", "class", "method", "this", "ctor", "dtor", "oop", "interface"]),
    ("file_io", ["file", "open", "close", "lof", "eof", "seek", "get", "put"]),
    ("string", ["string", "left", "right", "mid", "instr", "ltrim", "rtrim", "str"]),
    ("memory", ["memory", "varptr", "peek", "poke", "ptr", "stride"]),
    ("control_flow", ["if", "for", "while", "do", "loop", "goto", "gosub", "return", "select", "case"]),
    ("mir_x64", ["mir_x64", "x64", "native", "codegen", "asm"]),
    ("parser", ["parse", "lexer", "keyword"]),
    ("basic", ["print", "input", "dim", "const", "operator"]),
]


def find_root(start: Path) -> Path:
    p = start.resolve()
    for c in [p] + list(p.parents):
        if (c / "uxb" / "src").is_dir():
            return c
    raise SystemExit("UXBc root not found")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def classify(path: Path) -> Dict[str, str]:
    name = path.name.lower()
    text = read(path).lower()[:12000]
    combined = name + "\n" + text
    found = []
    for fam, keys in FAMILIES:
        if any(k in combined for k in keys):
            found.append(fam)
    if not found:
        found = ["basic"]

    required = ["SOURCE_LOAD", "LEXER", "PARSER"]
    if "type_class" in found:
        required += ["SEMANTIC", "TYPE_CLASS_BACKEND"]
    if "ffi" in found:
        required += ["SEMANTIC", "FFI_BACKEND"]
    if "extfp" in found:
        required += ["SEMANTIC", "MIR_BUILD", "EXTFP_RUNTIME"]
    if "mir_x64" in found:
        required += ["MIR_BUILD", "MIR_VERIFY", "MIR_X64_CODEGEN"]
    if "file_io" in found or "string" in found or "memory" in found:
        required += ["MIR_BUILD", "MIR_X64_CODEGEN"]
    if "basic" in found or "control_flow" in found:
        required += ["AST_INTERPRETER", "MIR_INTERPRETER"]

    expected = "PASS_INTERPRETERS_ONLY"
    strictness = "normal"
    if "extfp" in found:
        expected = "EXPECTED_DIAGNOSTIC"
        strictness = "strict"
    if "ffi" in found:
        expected = "EXPECTED_DIAGNOSTIC"
    if "mir_x64" in found and ("smoke" in name or "completion" in str(path).lower()):
        expected = "PASS_INTERPRETERS_ONLY"
    if "interactive" in found:
        expected = "MANUAL_INTERACTIVE"
        strictness = "manual"

    return {
        "feature_family": ";".join(sorted(set(found))),
        "surface_items": ";".join(sorted(set(k.upper() for fam, keys in FAMILIES for k in keys if k in combined)))[:300],
        "required_layers": ";".join(dict.fromkeys(required)),
        "expected_status": expected,
        "strictness": strictness,
    }


def main() -> int:
    root = find_root(Path("."))
    out = root / "uxb" / "dist" / "step6"
    out.mkdir(parents=True, exist_ok=True)

    tests_dir = root / "uxb" / "tests"
    test_files = sorted([p for p in tests_dir.rglob("*") if p.is_file() and p.suffix.lower() in {".bas", ".uxb", ".uxm"}])

    rows = []
    seen_base = {}
    for idx, p in enumerate(test_files, 1):
        rel = str(p.relative_to(root)).replace("\\", "/")
        base_name = p.name.replace("__dup1", "")
        duplicate_of = ""
        if "__dup" in p.name.lower() and base_name in seen_base:
            duplicate_of = seen_base[base_name]
        else:
            seen_base.setdefault(base_name, rel)

        c = classify(p)
        rows.append({
            "test_id": f"t{idx:05d}",
            "test_path": rel,
            **c,
            "duplicate_of": duplicate_of,
            "notes": "auto-linked by filename/content heuristic" + ("; FreeBASIC harness source may be extracted by project runner" if "test_harness" in c["feature_family"] else "") + ("; manual interactive test" if c["expected_status"] == "MANUAL_INTERACTIVE" else ""),
        })

    csv_path = out / "test_matrix_link.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        fieldnames = ["test_id", "test_path", "feature_family", "surface_items", "required_layers", "expected_status", "strictness", "duplicate_of", "notes"]
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)

    report = {
        "schema_version": "uxb-test-matrix-link-1",
        "test_count": len(rows),
        "rows": rows[:500],
        "note": "JSON contains first 500 rows; CSV is complete."
    }
    (out / "test_matrix_link.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    md = ["# UXBc Test Matrix Link", "", f"- test_count: `{len(rows)}`", ""]
    md.append("| test | family | expected | duplicate_of |")
    md.append("|---|---|---|---|")
    for r in rows[:200]:
        md.append(f"| `{r['test_path']}` | {r['feature_family']} | {r['expected_status']} | `{r['duplicate_of']}` |")
    if len(rows) > 200:
        md.append(f"\n> CSV içinde {len(rows)} testin tamamı var.")
    (out / "test_matrix_link.md").write_text("\n".join(md), encoding="utf-8")

    print("TEST_MATRIX_LINK=" + str(out / "test_matrix_link.md"))
    print("TEST_COUNT=" + str(len(rows)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
