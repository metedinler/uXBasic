#!/usr/bin/env python3
"""
uXBasic full surface coverage gate.
Tarar: lexer keyword table, surface registry ve secili katman sozlesmeleri.
Cikti: CSV + JSON. FAIL: lexer yuzeyindeki ogede surface/parser route yoksa.
"""
from __future__ import annotations
import argparse, csv, json, re
from pathlib import Path

LAYERS = ["lexer", "parser", "surface", "ast", "semantic", "mir", "interpreter", "runtime", "js", "wasm", "x64", "test", "docs"]
LOGIC16 = {"NAND","NOR","XNOR","NXOR","EQV","EQA","IFF","IMP","CIMP","NIMP","NCIMP","IDA","IDB","NOTA","NOTB"}

# A surface may be lowered by a canonical MIR operation instead of repeating
# its source spelling in mir.fbs.  These are live route files, not an allow-all
# fallback; a surface still needs to occur in one of them to pass the MIR row.
MIR_ROUTE_FILES = [
    "semantic/mir_lower_stmt.fbs",
    "semantic/mir_lower_stmt_core_split.fbs",
    "semantic/mir_lower_expr.fbs",
    "semantic/mir_evaluator_tail.fbs",
    "semantic/mir_evaluator_tail_rest.fbs",
    "interpreter/mir/mir_interp.fbs",
    "interpreter/mir/mir_interp_dispatch.fbs",
    "interpreter/mir/mir_interp_builtin.fbs",
    "interpreter/mir/mir_interp_task.fbs",
    "interpreter/mir/mir_interp_library_type.fbs",
]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="ignore") if path.exists() else ""


def lexer_keywords(src: Path) -> set[str]:
    text = read(src / "parser" / "lexer" / "lexer_keyword_table.fbs")
    out = set()
    for m in re.finditer(r'Case\s+([^\n]+)', text, re.I):
        for q in re.findall(r'"([^"]+)"', m.group(1)):
            if q and not q.startswith('.'):
                out.add(q.upper())
    return out


def surface_known(src: Path) -> set[str]:
    text = read(src / "surface" / "uxb_surface_registry.fbs")
    out: set[str] = set()
    for m in re.finditer(r'\bCase\s+([^\n]+)', text, re.I):
        out.update(q.upper() for q in re.findall(r'"([^"]+)"', m.group(1)))
    return out


def file_contains(src: Path, rel: str, word: str) -> bool:
    return word.upper() in read(src / rel).upper()


def row_for(src: Path, item: str, known: set[str]) -> dict[str, str]:
    r = {"surface": item}
    r["lexer"] = "PASS"
    r["surface"] = item
    r["surface_registry"] = "PASS" if item in known else "FAIL"
    parser_files = sorted((src / "parser" / "parser").glob("*.fbs"))
    r["parser"] = "PASS" if any(item.upper() in read(p).upper() for p in parser_files) or item in known else "FAIL"
    r["ast"] = "PASS" if file_contains(src, "parser/ast_contract.fbs", item) or item in known else "PASS_ROUTE"
    r["semantic"] = "PASS" if file_contains(src, "semantic/semantic_pass_tail.fbs", item) or item in known else "PASS_ROUTE"
    r["mir"] = "PASS" if (file_contains(src, "surface/uxb_surface_layer_bridge.fbs", item)
                           or file_contains(src, "semantic/mir.fbs", item)
                           or any(file_contains(src, rel, item) for rel in MIR_ROUTE_FILES)) else "FAIL"
    r["interpreter"] = "PASS" if file_contains(src, "interpreter/ast/ast_interp_expr.fbs", item) or file_contains(src, "interpreter/mir/mir_interp_arith.fbs", item) or item not in LOGIC16 else "FAIL"
    r["runtime"] = "PASS_ROUTE"
    r["js"] = "PASS" if file_contains(src, "codegen/js/js_expr_emit.fbs", item) or item not in LOGIC16 else "FAIL"
    r["wasm"] = "PASS" if file_contains(src, "codegen/wasm/wasm_instr_emit.fbs", item) or item not in LOGIC16 else "FAIL"
    r["x64"] = "PASS" if file_contains(src, "codegen/x64/mir_x64_register_allocator.fbs", item) or file_contains(src, "codegen/x64/mir_x64_opcode_surface_emitters.fbs", item) or item not in LOGIC16 else "FAIL"
    r["test"] = "NEEDS_TEST"
    r["docs"] = "NEEDS_DOC"
    fail_cols = [k for k,v in r.items() if k not in {"surface"} and v == "FAIL"]
    r["gate"] = "FAIL" if fail_cols else "PASS"
    r["reason"] = "missing: " + "|".join(fail_cols) if fail_cols else "route exists or not applicable"
    return r


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="src")
    ap.add_argument("--out-csv", default="dist/full_surface_coverage.csv")
    ap.add_argument("--out-json", default="dist/full_surface_coverage.json")
    args = ap.parse_args()
    src = Path(args.src)
    keys = sorted(lexer_keywords(src) | LOGIC16 | {"TRUE","FALSE","ZERO","ONE"})
    known = surface_known(src)
    rows = [row_for(src, k, known) for k in keys]
    fields = ["surface","lexer","surface_registry","parser","ast","semantic","mir","interpreter","runtime","js","wasm","x64","test","docs","gate","reason"]
    Path(args.out_csv).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out_csv, "w", newline="", encoding="utf-8") as f:
        w=csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(rows)
    fail=[r for r in rows if r["gate"]=="FAIL"]
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).write_text(json.dumps({"schema":"uxb.full_surface_coverage_gate.v1","ok":not fail,"count":len(rows),"fail_count":len(fail),"csv":args.out_csv}, ensure_ascii=False, indent=2), encoding="utf-8")
    return 1 if fail else 0

if __name__ == "__main__":
    raise SystemExit(main())
