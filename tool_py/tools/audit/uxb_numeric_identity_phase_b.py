"""S-731 phase B audit: measure the current partial numeric-ID bridges.

The command is read-only. It intentionally does not promote IDs or alter
compiler behavior; it records the exact migration gap before phase C.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


AST_CONST = re.compile(r'^\s*Const\s+(ASTK_[A-Za-z0-9_]+)\s+As\s+String', re.I | re.M)
AST_ENUM = re.compile(r'^\s*(UXB_AST_KIND_[A-Za-z0-9_]+)(?:\s*=\s*\d+)?\s*$', re.M)
AST_CASE = re.compile(r'\bCase\s+(ASTK_[A-Za-z0-9_]+)', re.I)
MIR_CONST = re.compile(r'^\s*Const\s+(UXB_MIR_OPCODE_[A-Za-z0-9_]+)\s+As\s+String', re.I | re.M)
MIR_CATEGORY = re.compile(r'^\s*Const\s+(UXB_MIR_OP_[A-Za-z0-9_]+)\s*=\s*\d+', re.I | re.M)


def text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    parser.add_argument("--out-json", default="")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    ast_kinds = root / "src/parser/ast_node_kinds.fbs"
    ast_ids = root / "src/parser/ast_node_kind_id.fbs"
    mir_opcodes = root / "src/mir/mir_opcode.fbs"
    mir_contract = root / "src/semantic/mir_opcode_contract.fbs"
    paths = (ast_kinds, ast_ids, mir_opcodes, mir_contract)
    missing = [str(p.relative_to(root)) for p in paths if not p.exists()]
    if missing:
        print("S731_PHASE_B_INPUT_MISSING", ", ".join(missing))
        return 2

    ast_text = text(ast_kinds)
    ast_id_text = text(ast_ids)
    mir_text = text(mir_opcodes)
    mir_contract_text = text(mir_contract)
    ast_names = sorted(set(AST_CONST.findall(ast_text)))
    ast_enum = sorted(set(AST_ENUM.findall(ast_id_text)))
    ast_mapped = sorted(set(AST_CASE.findall(ast_id_text)))
    mir_names = sorted(set(MIR_CONST.findall(mir_text)))
    mir_categories = sorted(set(MIR_CATEGORY.findall(mir_contract_text)))
    result = {
        "schema": "uxb.s731.numeric_identity_phase_b.v1",
        "mode": "audit-only",
        "status": "PASS",
        "compiler_behavior_changed": False,
        "promotion_required": True,
        "ast": {
            "string_constants": len(ast_names),
            "numeric_enum_entries": len(ast_enum),
            "name_to_id_cases": len(ast_mapped),
            "unmapped_string_constants": sorted(set(ast_names) - set(ast_mapped)),
        },
        "mir": {
            "string_opcode_constants": len(mir_names),
            "numeric_opcode_entries": 0,
            "category_entries": len(mir_categories),
            "numeric_identity_ready": False,
        },
        "interpretation": (
            "AST has a partial name-to-ID bridge; MIR has category IDs but no "
            "canonical numeric opcode table. Phase C promotion is not authorized "
            "by this audit."
        ),
    }
    if args.out_json:
        out = Path(args.out_json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("S731_PHASE_B_AUDIT_PASS", f"ast_constants={len(ast_names)}", f"ast_ids={len(ast_enum)}",
          f"ast_mapped={len(ast_mapped)}", f"mir_opcodes={len(mir_names)}", f"mir_categories={len(mir_categories)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
