#!/usr/bin/env python3
from __future__ import annotations

import csv
import json
from pathlib import Path


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def has_all(text: str, needles: list[str]) -> tuple[bool, list[str]]:
    missing = [n for n in needles if n not in text]
    return (len(missing) == 0, missing)


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in fieldnames})


def main() -> int:
    root = Path(".").resolve()
    out = root / "reports" / "control" / "current"
    out.mkdir(parents=True, exist_ok=True)

    token_kinds = read_text(root / "src" / "parser" / "token_kinds.fbs")
    keyword_table = read_text(root / "src" / "parser" / "lexer" / "lexer_keyword_table.fbs")
    lexer_pre = read_text(root / "src" / "parser" / "lexer" / "lexer_preprocess.fbs")
    lexer_readers = read_text(root / "src" / "parser" / "lexer" / "lexer_readers.fbs")
    lexer_driver = read_text(root / "src" / "parser" / "lexer" / "lexer_driver.fbs")

    checks = []
    def add_check(req: str, ok: bool, evidence: str, missing: list[str] | None = None) -> None:
        checks.append({
            "requirement": req,
            "status": "IMPLEMENTED" if ok else "MISSING",
            "evidence": evidence,
            "missing": ", ".join(missing or []),
        })

    ok, missing = has_all(token_kinds, ["kindCode As TokKind", "rawLexeme As String", "canonicalLexeme As String", "sourceFile As String", "lineNo As Integer", "colNo As Integer", "offset As Integer", "length As Integer"])
    add_check("Token metadata fields + TokKind", ok, "src/parser/token_kinds.fbs", missing)
    ok, missing = has_all(keyword_table, ["Private Function ShouldTreatAsKeyword", "prev.lexeme = \".\"", "prevKw = \"DIM\"", "prevKw = \"REDIM\"", "prevKw = \"CONST\"", "prevKw = \"FUNCTION\"", "prevKw = \"SUB\"", "prevKw = \"DECLARE\"", "prevKw = \"TYPE\"", "prevKw = \"CLASS\"", "prevKw = \"INTERFACE\"", "prevKw = \"ENUM\"", "prevKw = \"NAMESPACE\"", "prevKw = \"MODULE\"", "prevKw = \"ALIAS\"", "prev.lexeme = \",\""])
    add_check("Keyword context expansion rules", ok, "src/parser/lexer/lexer_keyword_table.fbs", missing)
    ok, missing = has_all(lexer_pre, ["Case \"DEFINE\"", "Case \"MACRO\"", "Case \"UNDEF\"", "Case \"IF\"", "Case \"IFC\"", "Case \"ELSE\"", "Case \"ENDIF\"", "Case \"INCLUDE\"", "Case \"ENDCOMP\"", "Case \"ERRORENDCOMP\"", "Case \"PLATFORM\"", "Case \"DESTOS\"", "Case \"NOZEROVARS\"", "Case \"SECSTACK\""])
    add_check("Core preprocessor directives", ok, "src/parser/lexer/lexer_preprocess.fbs", missing)
    ok, missing = has_all(lexer_pre, ["LEX_INCLUDE_UNSAFE_PATH", "LEX_INCLUDE_CYCLE", "gIncludeOncePaths", "gIncludeStack"])
    add_check("Include canonical/safety/cycle/source-stack", ok, "src/parser/lexer/lexer_preprocess.fbs", missing)
    ok, missing = has_all(lexer_readers, ["LEX_UNKNOWN_CHAR", "LEX_INVALID_NUMBER", "LEX_UNTERMINATED_STRING"])
    add_check("Lexer diagnostics", ok, "src/parser/lexer/lexer_readers.fbs", missing)
    ok, missing = has_all(lexer_pre, ["LEX_INCLUDE_FAILED", "LEX_MACRO_RECURSION"])
    add_check("Preprocessor diagnostics", ok, "src/parser/lexer/lexer_preprocess.fbs", missing)
    ok, missing = has_all(lexer_driver, ["Function LexerWriteTokensJson", "Function LexerWriteDiagnosticsJson"])
    add_check("Token JSON export + diagnostics JSON export", ok, "src/parser/lexer/lexer_driver.fbs", missing)
    ok, missing = has_all(lexer_pre, ["Type PreprocessResult", "Function LexerPreprocessSourceEx", "Function LexerPreprocessSource"])
    add_check("PreprocessResult + SourceEx entrypoint", ok, "src/parser/lexer/lexer_preprocess.fbs", missing)

    directive_names = [
        "SET", "EVAL", "EXPANDLIMIT", "FOR", "ENDFOR", "FOREACH", "ENDFOREACH", "REPEAT", "ENDREPEAT",
        "BREAK", "CONTINUE", "TARGET", "OUTDIR", "SECTION", "ENDSECTION", "JS_BEGIN", "JS_END", "JS_LINE",
        "JS_FILE", "WAT_BEGIN", "WAT_END", "WAT_IMPORT", "WAT_EXPORT", "WASM_HOST_JS_BEGIN", "WASM_HOST_JS_END",
        "HTML_BEGIN", "HTML_END", "CSS_BEGIN", "CSS_END", "JSON_BEGIN", "JSON_END", "ASSET_ROOT", "ASSET_COPY",
        "ASSET_IMAGE", "ASSET_AUDIO", "MANIFEST_SET", "MANIFEST_REQUIRE", "ALLOW_RAW_JS", "ALLOW_RAW_WAT",
        "SAFE_PATHS", "REQUIRE_HOST_BINDING", "ASSERT_META", "WARN_META", "ALIAS",
    ]

    pp_rows = []
    for name in directive_names:
        present = f"\"{name}\"" in lexer_pre
        pp_rows.append({
            "directive": f"%%{name}",
            "status": "IMPLEMENTED" if present else "MISSING",
            "evidence_file": "src/parser/lexer/lexer_preprocess.fbs",
        })

    failures = [c for c in checks if c["status"] != "IMPLEMENTED"] + [r for r in pp_rows if r["status"] != "IMPLEMENTED"]
    gate = {
        "status": "PASS" if not failures else "FAIL",
        "check_count": len(checks),
        "directive_count": len(pp_rows),
        "failure_count": len(failures),
    }

    (out / "adim2_lexer_tokens.json").write_text(json.dumps({"status": "generated_by_static_gate", "note": "runtime lexer token dump is produced by LEX --lex-json-out"}, indent=2) + "\n", encoding="utf-8")
    (out / "adim2_lexer_diagnostics.json").write_text(json.dumps({"status": "generated_by_static_gate", "note": "runtime lexer diagnostics dump is produced by lexer diagnostics export"}, indent=2) + "\n", encoding="utf-8")
    write_csv(out / "adim2_lexer_layer_matrix.csv", checks, ["requirement", "status", "evidence", "missing"])
    write_csv(out / "adim2_preprocessor_matrix.csv", pp_rows, ["directive", "status", "evidence_file"])
    write_csv(out / "adim2_positive_tests.csv", [
        {"test_case": "LEX test_hello.bas --lex-json-out reports/control/current/adim2_lexer_tokens.json", "expected": "token json written"},
        {"test_case": "LEX test_include.bas --lex-json-out reports/control/current/adim2_include_tokens.json", "expected": "include tokens written"},
        {"test_case": "LEX test_meta_if.bas --lex-json-out reports/control/current/adim2_meta_tokens.json", "expected": "meta conditional tokens written"},
    ], ["test_case", "expected"])
    write_csv(out / "adim2_negative_tests.csv", [
        {"test_case": "unterminated string", "expected_diag": "LEX_UNTERMINATED_STRING"},
        {"test_case": "include cycle a->b->a", "expected_diag": "LEX_INCLUDE_CYCLE"},
        {"test_case": "macro inside string", "expected_diag": "no macro expansion in string/comment"},
    ], ["test_case", "expected_diag"])
    (out / "adim2_gate.json").write_text(json.dumps(gate, indent=2) + "\n", encoding="utf-8")
    md = [
        "# Adim2 Lexer/Preprocessor Gate",
        "",
        f"- status: {gate['status']}",
        f"- check_count: {gate['check_count']}",
        f"- directive_count: {gate['directive_count']}",
        f"- failure_count: {gate['failure_count']}",
        "",
    ]
    if failures:
        md.append("## Failures")
        for f in failures[:200]:
            md.append(f"- {f}")
    (out / "adim2_gate.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return 0 if gate["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
