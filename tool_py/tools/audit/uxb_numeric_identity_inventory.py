#!/usr/bin/env python3
"""S-731 phase A: inventory stable AST/MIR numeric identity candidates.

This is deliberately an audit-only tool.  It does not alter compiler inputs,
replace string names, or make the generated compiler consume the IDs.  The
source order is used only to make a reproducible proposed ID list; phase B
must review and promote that list before any runtime/codegen migration.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

CONST_RE = re.compile(
    r'^\s*Const\s+(?P<symbol>[A-Za-z_][A-Za-z0-9_]*)\s+As\s+String\s*=\s*"(?P<value>[^"]*)"',
    re.IGNORECASE | re.MULTILINE,
)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect(path: Path, prefix: str) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for match in CONST_RE.finditer(read_text(path)):
        symbol = match.group("symbol")
        if not symbol.startswith(prefix):
            continue
        rows.append(
            {
                "proposed_id": len(rows) + 1,
                "symbol": symbol,
                "name": match.group("value"),
            }
        )
    return rows


def duplicate_names(rows: list[dict[str, object]]) -> list[str]:
    seen: set[str] = set()
    duplicates: set[str] = set()
    for row in rows:
        name = str(row["name"])
        if name in seen:
            duplicates.add(name)
        seen.add(name)
    return sorted(duplicates)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="uxb repository root")
    parser.add_argument("--out-json", default="", help="optional inventory JSON")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    ast_path = root / "src/parser/ast_node_kinds.fbs"
    mir_path = root / "src/mir/mir_opcode.fbs"
    missing = [str(path.relative_to(root)) for path in (ast_path, mir_path) if not path.exists()]
    if missing:
        print("S731_INVENTORY_INPUT_MISSING:", ", ".join(missing))
        return 2

    ast = collect(ast_path, "ASTK_")
    mir = collect(mir_path, "UXB_MIR_OPCODE_")
    ast_duplicates = duplicate_names(ast)
    mir_duplicates = duplicate_names(mir)
    result = {
        "schema": "uxb.s731.numeric_identity_inventory.v1",
        "mode": "audit-only",
        "status": "PASS" if ast and mir and not ast_duplicates and not mir_duplicates else "FAIL",
        "promotion_required": True,
        "sources": {
            "ast": {"path": str(ast_path.relative_to(root)), "sha256": sha256(ast_path)},
            "mir": {"path": str(mir_path.relative_to(root)), "sha256": sha256(mir_path)},
        },
        "ast": {"count": len(ast), "duplicate_names": ast_duplicates, "records": ast},
        "mir": {"count": len(mir), "duplicate_names": mir_duplicates, "records": mir},
        "compiler_behavior_changed": False,
    }
    if args.out_json:
        output = Path(args.out_json)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        "S731_NUMERIC_IDENTITY_INVENTORY_" + result["status"]
        + f" ast={len(ast)} mir={len(mir)} promotion_required=true"
    )
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
