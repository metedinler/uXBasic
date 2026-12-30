#!/usr/bin/env python3
"""uXBasic artifact schema validation gate.

Two modes:
- source mode (default): validates that the compiler source declares the canonical
  build/<run_id>/json output contract paths and standard header writer.
- artifact mode: validates an already generated artifact root for required JSON
  files and required standard header fields.

The gate intentionally does not inspect retired history as active output.
"""
from __future__ import annotations
import argparse, json, csv
from pathlib import Path

REQUIRED_JSON_REL = [
    "run_manifest.json",
    "diagnostics/all_diagnostics.json",
    "diagnostics/error_summary.json",
    "frontend/preprocess/preprocess_result.json",
    "frontend/lexer/tokens.json",
    "frontend/lexer/lexer_diagnostics.json",
    "frontend/parser/ast.json",
    "frontend/parser/parser_diagnostics.json",
    "frontend/parser/surface_contract.json",
    "semantic/symbols.json",
    "semantic/types.json",
    "semantic/layouts.json",
    "semantic/enums.json",
    "semantic/semantic_diagnostics.json",
    "mir/semantic_mir.json",
    "mir/canonical_mir.json",
    "mir/mir_verify_semantic.json",
    "mir/mir_verify_canonical.json",
    "mir/mir_opt_report.json",
    "execution/ast_exec_result.json",
    "execution/mir_exec_result.json",
    "execution/interpreter_compare.json",
    "execution/runtime_trace.json",
    "backend/x64_ast/report.json",
    "backend/x64_mir/report.json",
    "backend/js/report.json",
    "backend/wasm/report.json",
    "backend/backend_matrix.json",
    "live/session_live.json",
    "live/vscode_diagnostics.json",
]
REQUIRED_NON_JSON_REL = [
    "frontend/source/original_source.uxb",
    "frontend/preprocess/preprocessed.uxb",
    "backend/x64_ast/output.asm",
    "backend/x64_mir/output.asm",
    "backend/js/output.js",
    "backend/wasm/output.wat",
    "backend/browser/index.html",
]
STANDARD_FIELDS = [
    "schema_version", "run_id", "source_hash", "tool_version",
    "layer_name", "status", "diagnostics_count", "started_at", "ended_at",
]


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8-sig", errors="ignore") if p.exists() else ""


def source_mode(src: Path) -> list[dict[str, str]]:
    text = read(src / "main_output_contract_bridge.fbs") + "\n" + read(src / "common" / "artifact_standard.fbs")
    rows: list[dict[str, str]] = []
    for rel in REQUIRED_JSON_REL + REQUIRED_NON_JSON_REL:
        ok = rel in text
        rows.append({"kind": "contract_path", "item": rel, "status": "PASS" if ok else "FAIL", "detail": "declared" if ok else "missing in output contract"})
    for fld in STANDARD_FIELDS:
        ok = fld in text
        rows.append({"kind": "standard_header_field", "item": fld, "status": "PASS" if ok else "FAIL", "detail": "declared" if ok else "missing in standard header writer"})
    for fn in ["UXBArtifactWriteStandardJson", "UXBOutputContractWriteArtifactSchemaCheck"]:
        ok = fn in text
        rows.append({"kind": "writer_api", "item": fn, "status": "PASS" if ok else "FAIL", "detail": "available" if ok else "missing"})
    return rows


def artifact_mode(root: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for rel in REQUIRED_JSON_REL:
        p = root / rel
        if not p.exists():
            rows.append({"kind": "artifact_json", "item": rel, "status": "FAIL", "detail": "missing"})
            continue
        try:
            obj = json.loads(read(p))
        except Exception as e:
            rows.append({"kind": "artifact_json", "item": rel, "status": "FAIL", "detail": f"invalid_json:{e}"})
            continue
        missing = [f for f in STANDARD_FIELDS if f not in obj]
        rows.append({"kind": "artifact_json", "item": rel, "status": "PASS" if not missing else "FAIL", "detail": "standard_header_ok" if not missing else "missing_header:" + "|".join(missing)})
    for rel in REQUIRED_NON_JSON_REL:
        p = root / rel
        rows.append({"kind": "artifact_file", "item": rel, "status": "PASS" if p.exists() else "FAIL", "detail": "exists" if p.exists() else "missing"})
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="src")
    ap.add_argument("--artifact-root", default="")
    ap.add_argument("--mode", choices=["source", "artifact"], default="source")
    ap.add_argument("--out-json", default="reports/current/artifact_schema_check.json")
    ap.add_argument("--out-csv", default="reports/current/artifact_schema_check.csv")
    args = ap.parse_args()
    rows = artifact_mode(Path(args.artifact_root)) if args.mode == "artifact" else source_mode(Path(args.src))
    fail = [r for r in rows if r["status"] != "PASS"]
    Path(args.out_csv).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["kind", "item", "status", "detail"])
        w.writeheader(); w.writerows(rows)
    out = {"schema": "uxb.artifact_schema_check.v1", "status": "PASS" if not fail else "FAIL", "checked_count": len(rows), "fail_count": len(fail), "csv": args.out_csv, "failures": fail[:100]}
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 1 if fail else 0

if __name__ == "__main__":
    raise SystemExit(main())
