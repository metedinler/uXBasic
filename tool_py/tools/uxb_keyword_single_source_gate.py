#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Single-source gate: lexer keyword table must match matrix rows."""
from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Set

from uxb_layer_status_policy import CANONICAL_SET


AST_GENERIC_TYPE_KEYWORDS = {
    "I8", "U8", "I16", "U16", "I32", "U32", "I64", "U64",
    "F32", "F64", "F80", "F128", "BIGF", "BIGD", "BALL",
    "BOOLEAN", "STRING", "OBJECT", "ARRAY", "LIST", "DICT", "SET",
    "PTR", "STRPTR", "BYREF", "BYVAL", "CDECL", "STDCALL",
}

AST_GENERIC_EXPR_KEYWORDS = {
    "AND", "OR", "NOT", "XOR", "MOD", "SHL", "SHR", "ROL", "ROR", "IS", "IN",
}

AST_GENERIC_CALL_KEYWORDS = {
    "ABS", "SGN", "INT", "FIX", "CINT", "CLNG", "CSNG", "CDBL", "LEN", "VAL", "STR",
    "ASC", "CHR", "SPACE", "MID", "LCASE", "UCASE", "LTRIM", "RTRIM",
    "SIN", "COS", "TAN", "ATN", "EXP", "LOG", "SQR", "RND", "TIMER",
    "GETKEY", "INKEY", "LOF", "EOF", "SIZEOF", "OFFSETOF", "VARPTR", "SADD", "LPTR", "CODEPTR",
    "PEEKB", "PEEKW", "PEEKD",
}


def is_ast_generic_design_exception(keyword: str) -> bool:
    return (
        keyword in AST_GENERIC_TYPE_KEYWORDS
        or keyword in AST_GENERIC_EXPR_KEYWORDS
        or keyword in AST_GENERIC_CALL_KEYWORDS
    )


def find_root(start: Path) -> Path:
    p = start.resolve()
    for c in [p] + list(p.parents):
        if (c / "uxb" / "src").is_dir():
            return c
    raise SystemExit("UXBc root not found")


def read_text(path: Path) -> str:
    for enc in ("utf-8", "cp1254", "latin-1"):
        try:
            return path.read_text(encoding=enc, errors="ignore")
        except Exception:
            pass
    return ""


def extract_lexer_keywords(root: Path) -> List[str]:
    candidates = [
        root / "uxb" / "src" / "parser" / "lexer" / "lexer_keyword_table.fbs",
        root / "uxb" / "src" / "parser" / "lexer_keyword_table.fbs",
    ]

    found: Set[str] = set()
    for path in candidates:
        if not path.exists():
            continue

        text = read_text(path)
        for m in re.finditer(r"^\s*Case\s+(.+)$", text, re.IGNORECASE | re.MULTILINE):
            case_line = m.group(1)
            for kw in re.findall(r'"([A-Za-z_][A-Za-z0-9_]*)"', case_line):
                found.add(kw.upper())

    return sorted(found)


def read_rows(path: Path) -> List[Dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", errors="ignore", newline="") as f:
        return list(csv.DictReader(f))


def shorten(values: List[str], limit: int = 20) -> str:
    if not values:
        return ""
    if len(values) <= limit:
        return ", ".join(values)
    head = ", ".join(values[:limit])
    return f"{head} ... (+{len(values) - limit})"


def main() -> int:
    root = find_root(Path("."))
    dist = root / "uxb" / "dist"
    out_dir = dist / "step6"
    out_dir.mkdir(parents=True, exist_ok=True)

    matrix_csv = dist / "keyword_layer_matrix.csv"
    rows = read_rows(matrix_csv)

    blockers: List[str] = []
    warnings: List[str] = []

    lexer_keywords = extract_lexer_keywords(root)
    if not lexer_keywords:
        blockers.append("lexer keyword table could not be parsed")

    if not rows:
        blockers.append("keyword_layer_matrix.csv not found or empty")

    required_columns = [
        "decision_lexer",
        "decision_parser",
        "decision_ast",
        "decision_semantic",
        "decision_mir",
        "decision_js_transpiler",
        "decision_wasm_emitter",
        "decision_browser_runtime",
    ]

    decision_columns: List[str] = []
    if rows:
        decision_columns = [c for c in rows[0].keys() if c.startswith("decision_")]

    missing_columns = [c for c in required_columns if c not in decision_columns]
    if missing_columns:
        blockers.append("required decision columns are missing: " + ", ".join(missing_columns))

    layer_counts: Dict[str, Counter] = {c: Counter() for c in decision_columns}
    invalid_samples: Dict[str, List[str]] = defaultdict(list)

    matrix_keywords: Set[str] = set()
    chain_warnings: List[str] = []
    chain_design_exceptions: List[str] = []

    for row in rows:
        kw = (row.get("keyword") or "").strip().upper()
        if not kw:
            continue
        matrix_keywords.add(kw)

        for col in decision_columns:
            status = (row.get(col) or "").strip().upper()
            layer_counts[col][status] += 1
            if status not in CANONICAL_SET and len(invalid_samples[col]) < 10:
                invalid_samples[col].append(f"{kw}:{status or '<empty>'}")

        parser_status = (row.get("decision_parser") or "").strip().upper()
        ast_status = (row.get("decision_ast") or "").strip().upper()
        semantic_status = (row.get("decision_semantic") or "").strip().upper()
        mir_status = (row.get("decision_mir") or "").strip().upper()

        if parser_status == "REMOVED_OR_RESERVED" and (
            ast_status == "IMPLEMENTED" or semantic_status == "IMPLEMENTED" or mir_status == "IMPLEMENTED"
        ):
            chain_warnings.append(
                f"{kw}: parser REMOVED_OR_RESERVED but downstream has IMPLEMENTED"
            )

        if ast_status == "REMOVED_OR_RESERVED" and (
            semantic_status == "IMPLEMENTED" or mir_status == "IMPLEMENTED"
        ):
            msg = f"{kw}: ast REMOVED_OR_RESERVED but downstream has IMPLEMENTED"
            if is_ast_generic_design_exception(kw):
                chain_design_exceptions.append(msg + " [design_exception_ast_generic]")
            else:
                chain_warnings.append(msg)

        if semantic_status == "REMOVED_OR_RESERVED" and mir_status == "IMPLEMENTED":
            chain_warnings.append(f"{kw}: semantic REMOVED_OR_RESERVED but mir IMPLEMENTED")

    for col, samples in invalid_samples.items():
        if samples:
            blockers.append(f"{col} has invalid statuses: {', '.join(samples)}")

    lexer_set = set(lexer_keywords)
    missing_in_matrix = sorted(lexer_set - matrix_keywords)
    extra_in_matrix = sorted(matrix_keywords - lexer_set)

    if missing_in_matrix:
        blockers.append(
            "lexer keywords missing in matrix: " + shorten(missing_in_matrix, limit=24)
        )

    if extra_in_matrix:
        warnings.append(
            "matrix has non-lexer keywords: " + shorten(extra_in_matrix, limit=24)
        )

    if chain_warnings:
        warnings.extend(chain_warnings[:80])
    if chain_design_exceptions:
        warnings.append(
            "ast generic tasarim istisnasi sayisi=" + str(len(chain_design_exceptions))
        )

    status = "PASS" if not blockers else "BLOCKED"

    report = {
        "schema_version": "uxb-keyword-single-source-gate-1",
        "status": status,
        "blockers": blockers,
        "warnings": warnings,
        "lexer_keyword_count": len(lexer_keywords),
        "matrix_keyword_count": len(matrix_keywords),
        "missing_in_matrix_count": len(missing_in_matrix),
        "extra_in_matrix_count": len(extra_in_matrix),
        "required_columns": required_columns,
        "decision_columns": decision_columns,
        "layer_status_counts": {k: dict(v) for k, v in layer_counts.items()},
        "chain_gap_candidates": chain_warnings,
        "chain_design_exceptions": chain_design_exceptions,
    }

    (out_dir / "keyword_single_source_gate.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    md: List[str] = [
        "# UXBc Keyword Single Source Gate",
        "",
        f"- status: `{status}`",
        f"- lexer_keyword_count: `{len(lexer_keywords)}`",
        f"- matrix_keyword_count: `{len(matrix_keywords)}`",
        "",
        "## Blockers",
    ]
    if blockers:
        md.extend([f"- {b}" for b in blockers])
    else:
        md.append("- none")

    md.append("")
    md.append("## Warnings")
    if warnings:
        md.extend([f"- {w}" for w in warnings])
    else:
        md.append("- none")

    md.append("")
    md.append("## Chain Gap Candidates")
    if chain_warnings:
        md.extend([f"- {w}" for w in chain_warnings[:120]])
    else:
        md.append("- none")

    md.append("")
    md.append("## Chain Design Exceptions")
    if chain_design_exceptions:
        md.extend([f"- {w}" for w in chain_design_exceptions[:120]])
    else:
        md.append("- none")

    md.append("")
    md.append("## Decision Columns")
    for col in decision_columns:
        md.append(f"- {col}")

    md.append("")
    md.append("## Counts")
    md.append("| layer | counts |")
    md.append("|---|---|")
    for col in decision_columns:
        md.append(f"| {col} | `{dict(layer_counts.get(col, {}))}` |")

    (out_dir / "keyword_single_source_gate.md").write_text("\n".join(md), encoding="utf-8")

    print("KEYWORD_SINGLE_SOURCE_GATE=" + str(out_dir / "keyword_single_source_gate.md"))
    print("STATUS=" + status)
    print("BLOCKER_COUNT=" + str(len(blockers)))

    return 0 if status == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
