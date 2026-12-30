#!/usr/bin/env python3
from __future__ import annotations
import argparse, csv, json
from pathlib import Path
from datetime import datetime

REQUIRED_COLUMNS = [
    "surface_id","surface_name","surface_kind","lexer_status","preprocessor_status",
    "parser_status","ast_status","ast_contract_status","semantic_status","type_status",
    "layout_status","hir_status","mir_status","mir_verify_status","ast_interpreter_status",
    "mir_interpreter_status","runtime_status","x64_status","x86_status","js_status",
    "wat_status","wasm_status","browser_status","lifecycle_route","implementation_owner",
    "evidence_file","evidence_function","positive_test","negative_test","blocker_code",
    "recommended_step","required_action"
]
STATUS_COLUMNS = [
    "lexer_status","preprocessor_status","parser_status","ast_status","ast_contract_status",
    "semantic_status","type_status","layout_status","hir_status","mir_status",
    "mir_verify_status","ast_interpreter_status","mir_interpreter_status","runtime_status",
    "x64_status","x86_status","js_status","wat_status","wasm_status","browser_status"
]
TARGET_BACKEND_COLUMNS = ["x64_status","x86_status","js_status","wat_status","wasm_status","browser_status"]
FAIL_STATUSES = {"BROKEN", "MISSING"}
BACKEND_FAIL_STATUSES = {"PARTIAL", "BROKEN", "MISSING"}

def rel(root: Path, p: Path) -> str:
    try:
        return str(p.relative_to(root)).replace("\\", "/")
    except Exception:
        return str(p).replace("\\", "/")

def write_csv(path: Path, rows: list[dict], columns: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        for row in rows:
            w.writerow({c: row.get(c, "") for c in columns})

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--matrix", default="reports/control/current/surface_lifecycle_matrix.csv")
    ap.add_argument("--out-dir", default="reports/control/current")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    matrix_path = (root / args.matrix).resolve()
    out_dir = (root / args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    violations: list[dict] = []
    rows: list[dict] = []
    missing_columns: list[str] = []

    if not matrix_path.exists():
        violations.append({
            "surface_id": "",
            "surface_name": "",
            "column": "",
            "violation_code": "MATRIX_NOT_FOUND",
            "detail": rel(root, matrix_path)
        })
    else:
        with matrix_path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames or []
            missing_columns = [c for c in REQUIRED_COLUMNS if c not in fieldnames]
            if missing_columns:
                for c in missing_columns:
                    violations.append({
                        "surface_id": "",
                        "surface_name": "",
                        "column": c,
                        "violation_code": "MISSING_COLUMN",
                        "detail": c
                    })
            for row in reader:
                rows.append(row)

        if not missing_columns:
            for idx, row in enumerate(rows, start=2):
                sid = row.get("surface_id", "")
                sname = row.get("surface_name", "")
                for col in REQUIRED_COLUMNS:
                    if str(row.get(col, "")).strip() == "":
                        violations.append({
                            "surface_id": sid,
                            "surface_name": sname,
                            "column": col,
                            "violation_code": "EMPTY_CELL",
                            "detail": f"line={idx}"
                        })
                for col in STATUS_COLUMNS:
                    status = str(row.get(col, "")).strip().upper()
                    if status in FAIL_STATUSES:
                        violations.append({
                            "surface_id": sid,
                            "surface_name": sname,
                            "column": col,
                            "violation_code": status,
                            "detail": row.get("required_action", "")
                        })
                for col in TARGET_BACKEND_COLUMNS:
                    status = str(row.get(col, "")).strip().upper()
                    if status in BACKEND_FAIL_STATUSES:
                        violations.append({
                            "surface_id": sid,
                            "surface_name": sname,
                            "column": col,
                            "violation_code": "BACKEND_" + status,
                            "detail": row.get("required_action", "")
                        })
                implemented = any(str(row.get(col, "")).strip().upper() == "IMPLEMENTED" for col in STATUS_COLUMNS)
                if implemented and str(row.get("evidence_file", "")).strip() == "":
                    violations.append({
                        "surface_id": sid,
                        "surface_name": sname,
                        "column": "evidence_file",
                        "violation_code": "IMPLEMENTED_WITHOUT_EVIDENCE_FILE",
                        "detail": f"line={idx}"
                    })

    violation_cols = ["surface_id","surface_name","column","violation_code","detail"]
    write_csv(out_dir / "adim19_surface_contract_violations.csv", violations, violation_cols)

    ok = len(violations) == 0
    summary = {
        "contract": "ADIM19_SURFACE_ROUTE_MATRIX_CSV_SOZLESMESI",
        "ok": ok,
        "status": "PASS" if ok else "FAIL",
        "matrix": rel(root, matrix_path),
        "row_count": len(rows),
        "required_column_count": len(REQUIRED_COLUMNS),
        "missing_column_count": len(missing_columns),
        "violation_count": len(violations),
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "outputs": {
            "json": "reports/control/current/adim19_surface_contract_gate.json",
            "md": "reports/control/current/adim19_surface_contract_gate.md",
            "violations": "reports/control/current/adim19_surface_contract_violations.csv"
        }
    }
    (out_dir / "adim19_surface_contract_gate.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    md = [
        "# ADIM19 Surface Route Matrix Gate",
        "",
        f"Status: **{summary['status']}**",
        f"Rows: {len(rows)}",
        f"Missing columns: {len(missing_columns)}",
        f"Violations: {len(violations)}",
        "",
        "## First violations",
        ""
    ]
    for v in violations[:40]:
        md.append(f"- `{v['violation_code']}` `{v['surface_name']}` `{v['column']}` {v['detail']}")
    (out_dir / "adim19_surface_contract_gate.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    return 0 if ok or not args.strict else 1

if __name__ == "__main__":
    raise SystemExit(main())
