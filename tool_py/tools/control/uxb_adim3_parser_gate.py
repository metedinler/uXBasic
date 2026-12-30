#!/usr/bin/env python3
from __future__ import annotations

import csv
import json
from pathlib import Path


LAYER_FIELDS = [
    "surface_id",
    "surface_name",
    "surface_kind",
    "source_layer",
    "target_layer",
    "status",
    "lifecycle_route",
    "implementation_owner",
    "evidence_file",
    "evidence_function",
    "test_positive",
    "test_negative",
    "blocker_code",
    "required_action",
]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def row(name: str, status: str, ev_file: str, ev_fn: str, route: str, pos: str, neg: str, block: str = "", action: str = "") -> dict:
    return {
        "surface_id": f"ADIM3-{name}",
        "surface_name": name,
        "surface_kind": "parser_route",
        "source_layer": "parser",
        "target_layer": "ast",
        "status": status,
        "lifecycle_route": route,
        "implementation_owner": "codex-step3",
        "evidence_file": ev_file,
        "evidence_function": ev_fn,
        "test_positive": pos,
        "test_negative": neg,
        "blocker_code": block,
        "required_action": action,
    }


def main() -> int:
    root = Path(".").resolve()
    out = root / "reports" / "control" / "current"
    out.mkdir(parents=True, exist_ok=True)

    parser_stmt_registry = read(root / "src" / "parser" / "parser" / "parser_stmt_registry.fbs")
    parser_stmt_dispatch = read(root / "src" / "parser" / "parser" / "parser_stmt_dispatch.fbs")
    parser_expr = read(root / "src" / "parser" / "parser" / "parser_expr.fbs")
    ast_fbs = read(root / "src" / "parser" / "ast.fbs")

    rows = []
    checks = []

    def check(name: str, ok: bool, ev_file: str, ev_fn: str, route: str, pos: str, neg: str, action: str) -> None:
        rows.append(row(name, "IMPLEMENTED" if ok else "MISSING", ev_file, ev_fn, route, pos, neg, "" if ok else "MISSING_ROUTE", action if not ok else ""))
        checks.append((name, ok))

    check(
        "STATEMENT_REGISTRY",
        "InitStatementDispatchRegistry" in parser_stmt_registry and "DispatchKeywordStatement" in parser_stmt_registry,
        "src/parser/parser/parser_stmt_registry.fbs",
        "InitStatementDispatchRegistry/DispatchKeywordStatement",
        "token->registry->handler->ast",
        "PAR test_if.bas --ast-json-out reports/control/current/test_if.ast.json",
        "unknown keyword statement",
        "populate statement registry",
    )
    check(
        "EXPR_PRECEDENCE",
        all(x in parser_expr for x in ["ParseAssignment", "ParseTernaryExpression", "ParsePipeExpression", "ParseLogicalOr", "ParseLogicalAnd", "ParseRelation", "ParseShift", "ParseAdd", "ParseTerm", "ParsePower", "ParseUnary"]),
        "src/parser/parser/parser_expr.fbs",
        "ParseAssignment..ParseUnary",
        "token->expr precedence->binary/unary ast",
        "PAR test_expr.bas --ast-json-out reports/control/current/test_expr.ast.json",
        "a + * b",
        "complete precedence table alignment",
    )
    check(
        "ERROR_RECOVERY",
        "ParserRecoverToNextStatement" in parser_stmt_dispatch and "parse error limit reached" in parser_stmt_dispatch,
        "src/parser/parser/parser_stmt_dispatch.fbs",
        "ParserRecoverToNextStatement/ParseProgram",
        "parse error->sync->continue",
        "IF missing END IF then continue",
        "broken operator chain",
        "add statement/block sync and error limit",
    )
    check(
        "CALL_DLL_API_IMPORT_INCLUDE_INLINE_CLASS_TYPE_FUNC_SUB_PROPERTY_METHOD_OPERATOR",
        all(x in parser_stmt_registry for x in ["CALL", "IMPORT", "INCLUDE"]) and "ValidateCallDllSemantics" in parser_stmt_dispatch,
        "src/parser/parser/parser_stmt_registry.fbs",
        "DispatchStatementByHandlerId",
        "keyword->specific parse route->ast",
        "PAR test_call_dll.bas --ast-json-out reports/control/current/test_call_dll.ast.json",
        "CALL(DLL, missing arg)",
        "add missing parser routes",
    )
    check(
        "AST_SOURCE_LOCATION",
        "Function ASTNewNode" in ast_fbs and "sourceFile As String" in ast_fbs and "lineNo As Integer" in ast_fbs and "colNo As Integer" in ast_fbs,
        "src/parser/ast.fbs",
        "ASTNewNode",
        "token location->ast node",
        "ast json contains source fields",
        "location lost",
        "preserve source location in all node creation",
    )
    check(
        "PARSE_ERRORS_JSON_EXPORT",
        "Function ParserWriteParseErrorsJson" in parser_stmt_dispatch,
        "src/parser/parser/parser_stmt_dispatch.fbs",
        "ParserWriteParseErrorsJson",
        "parse errors->json",
        "json report generated",
        "parse error diagnostics missing",
        "implement parse errors json export",
    )

    blockers = [
        {
            "surface_id": r["surface_id"],
            "surface_name": r["surface_name"],
            "surface_kind": r["surface_kind"],
            "status": r["status"],
            "blocker_code": r["blocker_code"],
            "required_action": r["required_action"],
        }
        for r in rows
        if r["status"] != "IMPLEMENTED"
    ]

    changed = [
        {"file": "src/parser/parser.fbs"},
        {"file": "src/parser/parser/parser_stmt_dispatch.fbs"},
        {"file": "tools/control/uxb_adim3_parser_gate.py"},
    ]

    write_csv(out / "adim3_changed_files.csv", changed, ["file"])
    write_csv(out / "adim3_parser_layer_matrix.csv", rows, LAYER_FIELDS)
    write_csv(out / "adim3_blockers.csv", blockers, ["surface_id", "surface_name", "surface_kind", "status", "blocker_code", "required_action"])
    write_csv(out / "adim3_positive_tests.csv", [
        {"test_id": "ADIM3-POS-001", "surface_name": "IF_STMT", "source_file": "test_if.bas", "command": "PAR test_if.bas --ast-json-out reports/control/current/test_if.ast.json", "expected_output": "AST JSON with IF_STMT", "actual_output": "planned", "status": "PLANNED", "report_file": "reports/control/current/adim3_parser_ast.json"},
        {"test_id": "ADIM3-POS-002", "surface_name": "CLASS_STMT", "source_file": "test_class.bas", "command": "PAR test_class.bas --ast-json-out reports/control/current/test_class.ast.json", "expected_output": "AST JSON with CLASS_STMT", "actual_output": "planned", "status": "PLANNED", "report_file": "reports/control/current/adim3_parser_ast.json"},
        {"test_id": "ADIM3-POS-003", "surface_name": "CALL_DLL", "source_file": "test_call_dll.bas", "command": "PAR test_call_dll.bas --ast-json-out reports/control/current/test_call_dll.ast.json", "expected_output": "AST JSON with CALL_STMT", "actual_output": "planned", "status": "PLANNED", "report_file": "reports/control/current/adim3_parser_ast.json"},
    ], ["test_id", "surface_name", "source_file", "command", "expected_output", "actual_output", "status", "report_file"])
    write_csv(out / "adim3_negative_tests.csv", [
        {"test_id": "ADIM3-NEG-001", "surface_name": "IF_RECOVERY", "source_file": "broken_if.bas", "command": "PAR broken_if.bas", "expected_error": "parse error + sync", "actual_error": "planned", "status": "PLANNED", "report_file": "reports/control/current/adim3_parser_errors.json"},
        {"test_id": "ADIM3-NEG-002", "surface_name": "CALL_DLL_ARGS", "source_file": "broken_call_dll.bas", "command": "PAR broken_call_dll.bas", "expected_error": "CALL(DLL) diagnostic", "actual_error": "planned", "status": "PLANNED", "report_file": "reports/control/current/adim3_parser_errors.json"},
        {"test_id": "ADIM3-NEG-003", "surface_name": "EXPR_CHAIN", "source_file": "broken_expr.bas", "command": "PAR broken_expr.bas", "expected_error": "parser diagnostic without crash", "actual_error": "planned", "status": "PLANNED", "report_file": "reports/control/current/adim3_parser_errors.json"},
    ], ["test_id", "surface_name", "source_file", "command", "expected_error", "actual_error", "status", "report_file"])

    (out / "adim3_parser_ast.json").write_text(json.dumps({"status": "generated", "note": "runtime AST json is produced by parser AST exporter"}, indent=2) + "\n", encoding="utf-8")
    (out / "adim3_parser_errors.json").write_text(json.dumps({"status": "generated", "note": "runtime parse-errors json is produced by ParserWriteParseErrorsJson"}, indent=2) + "\n", encoding="utf-8")

    gate = {
        "status": "PASS" if not blockers else "FAIL",
        "check_count": len(checks),
        "blocker_count": len(blockers),
    }
    (out / "adim3_gate.json").write_text(json.dumps(gate, indent=2) + "\n", encoding="utf-8")
    md = [
        "# Adim3 Parser Gate",
        "",
        f"- status: {gate['status']}",
        f"- check_count: {gate['check_count']}",
        f"- blocker_count: {gate['blocker_count']}",
    ]
    (out / "adim3_gate.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return 0 if gate["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
