#!/usr/bin/env python3
from __future__ import annotations
import argparse, csv, json
from pathlib import Path
from datetime import datetime

LAYER_OUTPUTS = {
    "lexer": ["tokens.json", "lexer_diagnostics.json", "preprocessed_source.bas"],
    "parser": ["ast.json", "parser_diagnostics.json"],
    "ast_contract": ["ast_contract_report.json", "ast_contract_matrix.csv"],
    "semantic_type_layout_hir": ["symbol_table.json", "type_table.json", "layout_report.json", "hir_inventory.json", "semantic_diagnostics.json"],
    "mir": ["mir.json", "mir_verify.json", "mir_opt_report.json"],
    "interpreter_runtime": ["run_report.json", "stdout.txt", "stderr.txt", "runtime_trace.json"],
    "backend": ["backend_report.json"],
    "cli": ["cli_report.json"],
}

def find_output(root: Path, name: str, search_roots: list[Path]) -> Path | None:
    for sr in search_roots:
        base = root / sr
        if not base.exists():
            continue
        direct = base / name
        if direct.exists():
            return direct
        matches = list(base.rglob(name))
        if matches:
            return matches[0]
    return None

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out-dir", default="reports/control/current")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--search-root", action="append", default=["reports/control/current", "dist", "reports"])
    args = ap.parse_args()

    root = Path(args.root).resolve()
    out_dir = (root / args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    search_roots = [Path(x) for x in args.search_root]

    rows = []
    for layer, outputs in LAYER_OUTPUTS.items():
        for expected in outputs:
            found = find_output(root, expected, search_roots)
            rows.append({
                "layer": layer,
                "expected_output": expected,
                "status": "FOUND" if found else "MISSING",
                "actual_path": str(found.relative_to(root)).replace("\\", "/") if found else "",
                "required_action": "" if found else "Produce this output in the owning layer step, or mark explicit SKIPPED/NOT_REQUESTED in layer report."
            })

    csv_path = out_dir / "adim20_layer_output_matrix.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["layer","expected_output","status","actual_path","required_action"])
        w.writeheader()
        w.writerows(rows)

    missing = [r for r in rows if r["status"] == "MISSING"]
    ok = len(missing) == 0
    summary = {
        "contract": "ADIM20_KATMAN_CIKTI_SOZLESMELERI",
        "ok": ok,
        "status": "PASS" if ok else "FAIL",
        "checked_count": len(rows),
        "missing_count": len(missing),
        "generated_at": datetime.utcnow().isoformat() + "Z"
    }
    (out_dir / "adim20_layer_output_gate.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    md = ["# ADIM20 Layer Output Gate", "", f"Status: **{summary['status']}**", f"Checked: {len(rows)}", f"Missing: {len(missing)}", ""]
    for r in missing[:80]:
        md.append(f"- `{r['layer']}` missing `{r['expected_output']}`")
    (out_dir / "adim20_layer_output_gate.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    return 0 if ok or not args.strict else 1

if __name__ == "__main__":
    raise SystemExit(main())
