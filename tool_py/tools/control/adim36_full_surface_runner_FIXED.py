#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ADIM36 / ADIM50 full surface-library stress runner.

Fixed version of the previous ADIM36 runner.

Main fixes:
- Finds uXBasic root from all common layouts:
    root/src
    root/uxb/src
    root/UXBc/uxb/src
- Does not count timeout / runner exception as a valid negative-test PASS.
- Reads expected_exit from the plan CSV when present.
- Cleans only the per-test/per-step output directory before each run, preventing stale artifacts.
- Requires negative diagnostic outputs by default, so fail-close tests cannot silently pass.
- Handles bytes/None safely in subprocess timeout/error paths.
- Produces clearer notes and first-fail logs.
"""
from __future__ import annotations

import argparse
import csv
import json
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple

PLACEHOLDER_MARKERS = [
    "GENERATED_PLACEHOLDER",
    "placeholder artifact",
    "uxb-placeholder-artifact-1",
]

RESULT_COLUMNS = [
    "test_id",
    "category",
    "step_no",
    "step_name",
    "polarity",
    "source",
    "command",
    "expected_exit",
    "actual_exit",
    "result",
    "required_outputs",
    "missing_outputs",
    "placeholder_outputs",
    "bad_json_outputs",
    "notes",
    "duration_sec",
    "log_file",
]

STEP_NAMES = {
    "LEX": "01_LEXER",
    "PAR": "02_PARSER",
    "AST": "03_AST_CONTRACT",
    "SEM": "04_SEMANTIC_TYPE_LAYOUT",
    "MIR": "05_MIR_LOWER",
    "VERIFY": "06_MIR_VERIFY",
    "INTERP_AST": "07A_INTERPRETER_AST",
    "INTERP_MIR": "07B_INTERPRETER_MIR",
    "X64": "08_X64_BACKEND",
    "JS": "09A_JS_BACKEND",
    "WAT": "09B_WAT_BACKEND",
    "BROWSER": "09C_BROWSER_BACKEND",
    "EXPECTED": "10_EXPECTED_ACTUAL",
    "NEG_PARSER": "NEG_PARSER",
    "NEG_SEM": "NEG_SEMANTIC",
    "NEG_NATIVE_JS": "NEG_NATIVE_JS",
    "NEG_NATIVE_WASM": "NEG_NATIVE_WASM",
    "NEG_LEXER": "NEG_LEXER",
    "NEG_PREPROCESSOR": "NEG_PREPROCESSOR",
}

NEGATIVE_TEXT_RULES = {
    "NEG_NATIVE_JS": ["NATIVE", "DLL", "API", "IMPORT", "UNSUPPORTED", "REQUIRES", "ERROR", "FAIL"],
    "NEG_NATIVE_WASM": ["NATIVE", "DLL", "API", "IMPORT", "UNSUPPORTED", "REQUIRES", "ERROR", "FAIL"],
    "NEG_SEM": ["SEMANTIC", "TYPE", "UNKNOWN", "ERROR", "FAIL", "MISMATCH"],
    "NEG_PREPROCESSOR": ["META", "PREPROCESS", "UNKNOWN", "ASSERT", "SAFE", "PATH", "ERROR", "FAIL"],
    "NEG_LEXER": ["LEXER", "TOKEN", "UNKNOWN", "ERROR", "FAIL", "INVALID"],
    "NEG_PARSER": ["PARSER", "SYNTAX", "END", "UNKNOWN", "ERROR", "FAIL", "INVALID"],
}


def safe_text(value: Any) -> str:
    """Convert subprocess stdout/stderr payloads to text safely."""
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return str(value)


def find_root(start: Path) -> Path:
    """Find the canonical uXBasic root.

    Supports the real working layouts seen in this project:
    - <root>/src + <root>/compiler
    - <root>/uxb/src
    - <root>/UXBc/uxb/src
    """
    p = start.resolve()
    candidates: List[Path] = []
    for c in [p] + list(p.parents):
        candidates.extend([
            c,
            c / "uxb",
            c / "UXBc" / "uxb",
            c / "UXB" / "uxb",
        ])

    seen = set()
    for c in candidates:
        key = str(c).lower()
        if key in seen:
            continue
        seen.add(key)
        if (c / "src").is_dir():
            # compiler is preferred but not mandatory; some source zips only contain src.
            if (c / "compiler").is_dir() or (c / "tests").is_dir() or (c / "src" / "parser").is_dir():
                return c

    raise SystemExit(
        "uXBasic root not found. Expected one of: <root>/src, <root>/uxb/src, <root>/UXBc/uxb/src"
    )


def read_csv(path: Path) -> List[Dict[str, str]]:
    if not path.exists():
        raise SystemExit(f"Plan CSV not found: {path}")
    with path.open("r", encoding="utf-8-sig", errors="ignore", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise SystemExit(f"Plan CSV is empty: {path}")
    return rows


def write_csv(path: Path, rows: List[Dict[str, Any]], cols: List[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in cols})
    tmp.replace(path)


def resolve_exe(root: Path, requested: str) -> str:
    if requested:
        return requested
    candidates = [
        root / "compiler" / "wrappers" / "uxb_main_wrapper_64.exe",
        root / "build" / "uxb_main_64.exe",
        root / "uxb_main_64.exe",
        root.parent / "compiler" / "wrappers" / "uxb_main_wrapper_64.exe",
        root.parent / "build" / "uxb_main_64.exe",
    ]
    for c in candidates:
        if c.exists():
            return str(c)
    return "uxb_main_64.exe"


def q(s: str) -> str:
    return '"' + s.replace('"', r'\"') + '"'


def rel(p: Path, root: Path) -> str:
    try:
        return str(p.relative_to(root)).replace("\\", "/")
    except Exception:
        return str(p).replace("\\", "/")


def path_from_report(value: str, root: Path) -> Path:
    p = Path(value)
    return p if p.is_absolute() else root / value


def clean_step_dir(outdir: Path, out_root: Path, enabled: bool) -> None:
    if not enabled or not outdir.exists():
        return
    try:
        outdir_resolved = outdir.resolve()
        out_root_resolved = out_root.resolve()
        if outdir_resolved == out_root_resolved:
            raise RuntimeError("Refusing to delete the whole output root")
        if out_root_resolved not in outdir_resolved.parents:
            raise RuntimeError(f"Refusing to delete outside output root: {outdir}")
        shutil.rmtree(outdir)
    except Exception as exc:
        raise SystemExit(f"Could not clean step output directory {outdir}: {exc}") from exc


def run_cmd(root: Path, cmd: str, log_path: Path, timeout: int) -> int:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(root),
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
        stdout = safe_text(proc.stdout)
        stderr = safe_text(proc.stderr)
        out = stdout + ("\n" if stdout and stderr else "") + stderr
        log_path.write_text(out, encoding="utf-8", errors="ignore")
        return proc.returncode
    except subprocess.TimeoutExpired as exc:
        out = safe_text(exc.stdout) + "\n" + safe_text(exc.stderr) + f"\nTIMEOUT after {timeout}s"
        log_path.write_text(out, encoding="utf-8", errors="ignore")
        return -777
    except Exception as exc:
        log_path.write_text("RUNNER_EXCEPTION: " + str(exc), encoding="utf-8", errors="ignore")
        return -999


def file_placeholder(path: Path) -> bool:
    if not path.exists() or path.is_dir():
        return False
    try:
        txt = path.read_text(encoding="utf-8", errors="ignore")[:8192]
    except Exception:
        return False
    return any(m in txt for m in PLACEHOLDER_MARKERS)


def json_ok(path: Path) -> bool:
    if path.suffix.lower() != ".json":
        return True
    try:
        json.loads(path.read_text(encoding="utf-8", errors="ignore"))
        return True
    except Exception:
        return False


def check_outputs(root: Path, outputs: List[Path]) -> Tuple[List[str], List[str], List[str]]:
    missing: List[str] = []
    placeholders: List[str] = []
    badjson: List[str] = []
    for p in outputs:
        if not p.exists() or p.stat().st_size == 0:
            missing.append(rel(p, root))
            continue
        if file_placeholder(p):
            placeholders.append(rel(p, root))
        if not json_ok(p):
            badjson.append(rel(p, root))
    return missing, placeholders, badjson


def specs(root: Path, exe: str, source: Path, outdir: Path) -> Dict[str, Tuple[str, List[Path], int]]:
    s = q(rel(source, root))
    e = q(exe)
    r = lambda n: outdir / n
    return {
        "LEX": (
            f'{e} {s} --tokens-json-out {q(rel(r("01_tokens.json"), root))} '
            f'--lexer-diagnostics-json-out {q(rel(r("01_lexer_diagnostics.json"), root))} '
            f'--preprocessed-out {q(rel(r("01_preprocessed.bas"), root))}',
            [r("01_tokens.json"), r("01_lexer_diagnostics.json"), r("01_preprocessed.bas")],
            0,
        ),
        "PAR": (
            f'{e} {s} --ast-json-out {q(rel(r("02_ast.json"), root))} '
            f'--parser-diagnostics-json-out {q(rel(r("02_parser_diagnostics.json"), root))}',
            [r("02_ast.json"), r("02_parser_diagnostics.json")],
            0,
        ),
        "AST": (
            f'{e} {s} --ast-contract-check --ast-json-out {q(rel(r("03_ast.json"), root))} '
            f'--ast-contract-json-out {q(rel(r("03_ast_contract.json"), root))}',
            [r("03_ast.json"), r("03_ast_contract.json")],
            0,
        ),
        "SEM": (
            f'{e} {s} --semantic '
            f'--symbol-table-json-out {q(rel(r("04_symbol_table.json"), root))} '
            f'--type-table-json-out {q(rel(r("04_type_table.json"), root))} '
            f'--layout-report-json-out {q(rel(r("04_layout_report.json"), root))} '
            f'--hir-inventory-json-out {q(rel(r("04_hir_inventory.json"), root))} '
            f'--semantic-diagnostics-json-out {q(rel(r("04_semantic_diagnostics.json"), root))}',
            [
                r("04_symbol_table.json"),
                r("04_type_table.json"),
                r("04_layout_report.json"),
                r("04_hir_inventory.json"),
                r("04_semantic_diagnostics.json"),
            ],
            0,
        ),
        "MIR": (
            f'{e} {s} --semantic --mir-json-out {q(rel(r("05_mir.json"), root))} '
            f'--mir-opt-report-json-out {q(rel(r("05_mir_opt_report.json"), root))}',
            [r("05_mir.json"), r("05_mir_opt_report.json")],
            0,
        ),
        "VERIFY": (
            f'{e} {s} --semantic --mir-verify --mir-verify-json-out {q(rel(r("06_mir_verify.json"), root))}',
            [r("06_mir_verify.json")],
            0,
        ),
        "INTERP_AST": (
            f'{e} {s} --execmem --interpreter-backend AST --console-mode CAPTURE '
            f'--program-output-out {q(rel(r("07a_stdout.txt"), root))} '
            f'--program-output-json-out {q(rel(r("07a_output.json"), root))} '
            f'--artifact-report-json-out {q(rel(r("07a_run_report.json"), root))}',
            [r("07a_stdout.txt"), r("07a_output.json"), r("07a_run_report.json")],
            0,
        ),
        "INTERP_MIR": (
            f'{e} {s} --execmem --interpreter-backend MIR --console-mode CAPTURE '
            f'--program-output-out {q(rel(r("07b_stdout.txt"), root))} '
            f'--program-output-json-out {q(rel(r("07b_output.json"), root))} '
            f'--artifact-report-json-out {q(rel(r("07b_run_report.json"), root))}',
            [r("07b_stdout.txt"), r("07b_output.json"), r("07b_run_report.json")],
            0,
        ),
        "X64": (
            f'{e} {s} --semantic --emit-x64-nasm --emit-x64-nasm-out {q(rel(r("08_program_x64.asm"), root))} '
            f'--x64-codegen-policy-json-out {q(rel(r("08_x64_policy.json"), root))}',
            [r("08_program_x64.asm"), r("08_x64_policy.json")],
            0,
        ),
        "JS": (
            f'{e} {s} --semantic --emit-js --js-out {q(rel(r("09a_program.js"), root))} '
            f'--backend-report-json-out {q(rel(r("09a_js_report.json"), root))}',
            [r("09a_program.js"), r("09a_js_report.json")],
            0,
        ),
        "WAT": (
            f'{e} {s} --semantic --emit-wat --wat-out {q(rel(r("09b_program.wat"), root))} '
            f'--backend-report-json-out {q(rel(r("09b_wat_report.json"), root))}',
            [r("09b_program.wat"), r("09b_wat_report.json")],
            0,
        ),
        "BROWSER": (
            f'{e} {s} --semantic --target-browser --js-out {q(rel(r("09c_program.js"), root))} '
            f'--html-out {q(rel(r("09c_index.html"), root))} '
            f'--manifest-out {q(rel(r("09c_manifest.json"), root))} '
            f'--backend-report-json-out {q(rel(r("09c_browser_report.json"), root))}',
            [r("09c_program.js"), r("09c_index.html"), r("09c_manifest.json"), r("09c_browser_report.json")],
            0,
        ),
        "NEG_PARSER": (
            f'{e} {s} --ast-json-out {q(rel(r("neg_ast.json"), root))} '
            f'--parser-diagnostics-json-out {q(rel(r("neg_parser_diagnostics.json"), root))}',
            [r("neg_parser_diagnostics.json")],
            1,
        ),
        "NEG_SEM": (
            f'{e} {s} --semantic --semantic-diagnostics-json-out {q(rel(r("neg_semantic_diagnostics.json"), root))}',
            [r("neg_semantic_diagnostics.json")],
            1,
        ),
        "NEG_NATIVE_JS": (
            f'{e} {s} --semantic --emit-js --js-out {q(rel(r("neg_native.js"), root))} '
            f'--backend-report-json-out {q(rel(r("neg_native_js_report.json"), root))}',
            [r("neg_native_js_report.json")],
            1,
        ),
        "NEG_NATIVE_WASM": (
            f'{e} {s} --semantic --emit-wat --wat-out {q(rel(r("neg_native.wat"), root))} '
            f'--backend-report-json-out {q(rel(r("neg_native_wasm_report.json"), root))}',
            [r("neg_native_wasm_report.json")],
            1,
        ),
        "NEG_LEXER": (
            f'{e} {s} --tokens-json-out {q(rel(r("neg_tokens.json"), root))} '
            f'--lexer-diagnostics-json-out {q(rel(r("neg_lexer_diagnostics.json"), root))}',
            [r("neg_lexer_diagnostics.json")],
            1,
        ),
        "NEG_PREPROCESSOR": (
            f'{e} {s} --tokens-json-out {q(rel(r("neg_pp_tokens.json"), root))} '
            f'--lexer-diagnostics-json-out {q(rel(r("neg_pp_diagnostics.json"), root))}',
            [r("neg_pp_diagnostics.json")],
            1,
        ),
    }


def expand(chain: str) -> List[str]:
    c = (chain or "").upper().strip()
    presets = {
        "ALL": ["LEX", "PAR", "AST", "SEM", "MIR", "VERIFY", "INTERP_AST", "INTERP_MIR", "X64", "JS", "WAT", "BROWSER"],
        "CORE": ["LEX", "PAR", "AST", "SEM", "MIR", "VERIFY"],
        "NATIVE": ["LEX", "PAR", "AST", "SEM", "MIR", "VERIFY", "X64"],
        "WEB": ["LEX", "PAR", "AST", "SEM", "MIR", "VERIFY", "JS", "WAT", "BROWSER"],
        "INTERP": ["LEX", "PAR", "AST", "SEM", "MIR", "VERIFY", "INTERP_AST", "INTERP_MIR"],
        "NATIVE_ONLY_WEB_NEG": ["NEG_NATIVE_JS", "NEG_NATIVE_WASM"],
    }
    if c in presets:
        return presets[c]
    out: List[str] = []
    for part in c.split(","):
        part = part.strip()
        if part in presets:
            out += presets[part]
        elif part:
            out.append(part)
    return out


def parse_expected_exit(row: Dict[str, str], default: int) -> int:
    for key in ("expected_exit", "exit", "expect_exit"):
        raw = (row.get(key) or "").strip()
        if raw:
            try:
                return int(raw)
            except ValueError:
                return default
    pol = (row.get("polarity") or "").strip().lower()
    if pol == "negative" and default == 0:
        return 1
    return default


def eval_exit(expected_exit: int, actual_exit: int) -> Tuple[bool, str]:
    if actual_exit == -777:
        return False, "RUNNER_TIMEOUT"
    if actual_exit == -999:
        return False, "RUNNER_EXCEPTION"
    if expected_exit != 0:
        if actual_exit == 0:
            return False, "NEGATIVE_FAIL_CLOSE: test unexpectedly passed"
        return True, ""
    if actual_exit != 0:
        return False, "POSITIVE_STEP_EXIT_NONZERO"
    return True, ""


def text_rule_ok(step: str, log_text: str) -> Tuple[bool, str]:
    rules = NEGATIVE_TEXT_RULES.get(step)
    if not rules:
        return True, ""
    upper = log_text.upper()
    if any(x in upper for x in rules):
        return True, ""
    return False, "NEGATIVE_DIAGNOSTIC_TEXT_NOT_FOUND"


def abi_symbol_map(root: Path) -> List[Dict[str, str]]:
    """S-029 (Mete's decision, 2026-09-20): the C ABI symbol `uxb_parallel_run` stays.
    The language surface is `PARALEL`; the mapping surface -> ABI const -> C symbol is
    declared in manifests/abi_symbol_surface_map.csv, so the surface verifier does not
    count the sanctioned ABI names as a forbidden `PARALLEL` surface word."""
    path = root / "manifests" / "abi_symbol_surface_map.csv"
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", newline="") as fh:
        return [dict(r) for r in csv.DictReader(fh)]


def abi_map_violations(root: Path, rows: List[Dict[str, str]]) -> List[str]:
    """Each manifest row must be real: the const declares exactly that symbol string and
    the C header exports it. Returns human-readable problems (empty = consistent)."""
    problems: List[str] = []
    for r in rows:
        decl = root / r.get("declared_in", "")
        exp = root / r.get("exported_in", "")
        const, sym = r.get("abi_const", ""), r.get("abi_symbol", "")
        try:
            decl_txt = decl.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            problems.append(f"{const}: declared_in not readable: {r.get('declared_in')}")
            continue
        if const not in decl_txt or '"' + sym + '"' not in decl_txt:
            problems.append(f"{const}: {r.get('declared_in')} does not declare {const} = \"{sym}\"")
        try:
            exp_txt = exp.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            problems.append(f"{const}: exported_in not readable: {r.get('exported_in')}")
            continue
        if sym not in exp_txt:
            problems.append(f"{const}: {r.get('exported_in')} does not export {sym}")
    return problems


def inventory(root: Path) -> List[Dict[str, str]]:
    # PARALEL is valid. PARALLEL/THREAT/SIHIRLIMETOT are intentionally tracked as forbidden surface words.
    symbols = [
        "BIGINIT",
        "BIGI",
        "BIGINT",
        "BIGF",
        "BIGD",
        "BALL",
        "PEEK",
        "POKE",
        "SADD",
        "VARPTR",
        "IMPORT",
        "CALL_DLL_STMT",
        "CALL_API_STMT",
        "PRINT_FILE_STMT",
        "SQRT",
        "SQR",
        "THREAD",
        "PARALEL",
        "MAGIC",
        "PARALLEL",
        "THREAT",
        "SIHIRLIMETOT",
    ]
    rows: List[Dict[str, str]] = []
    abi_rows = abi_symbol_map(root)
    src_root = root / "src"
    for sym in symbols:
        occ = 0
        files: List[str] = []
        if src_root.exists():
            for f in src_root.rglob("*"):
                if not f.is_file():
                    continue
                if f.suffix.lower() not in [".fbs", ".bas", ".bi", ".c", ".h", ".cpp", ".asm", ".ps1", ".bat", ".py", ".csv", ".md", ".json"]:
                    continue
                try:
                    txt = f.read_text(encoding="utf-8", errors="ignore").upper()
                except Exception:
                    continue
                if sym == "PARALLEL":
                    for _m in abi_rows:
                        txt = txt.replace(_m.get("abi_const", "").upper(), "").replace(_m.get("abi_symbol", "").upper(), "")
                if sym in txt:
                    occ += txt.count(sym)
                    if len(files) < 10:
                        files.append(rel(f, root))
        rows.append({"symbol": sym, "occurrences": occ, "sample_files": " | ".join(files)})
    _abi_problems = abi_map_violations(root, abi_rows)
    rows.append({"symbol": "ABI_SURFACE_MAP", "occurrences": len(_abi_problems), "sample_files": " | ".join(_abi_problems) if _abi_problems else "consistent: " + ", ".join(r.get("surface", "") + "->" + r.get("abi_symbol", "") for r in abi_rows)})
    return rows


def row_id(row: Dict[str, str], index: int) -> str:
    raw = (row.get("test_id") or row.get("id") or f"TEST_{index:03d}").strip()
    safe = "".join(ch if ch.isalnum() or ch in "_-.@" else "_" for ch in raw)
    return safe or f"TEST_{index:03d}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--plan", default="tests/adim36_full_surface/expected/adim36_full_surface_plan.csv")
    ap.add_argument("--out-dir", default="reports/control/current/adim36_full_surface_chain")
    ap.add_argument("--uxb-exe", default="")
    ap.add_argument("--timeout", type=int, default=90)
    ap.add_argument("--max-tests", type=int, default=0)
    ap.add_argument("--allow-negative-missing-diagnostics", action="store_true")
    ap.add_argument("--keep-step-output", action="store_true")
    args = ap.parse_args()

    root = find_root(Path(args.root))
    exe = resolve_exe(root, args.uxb_exe)
    rows = read_csv(root / args.plan)
    if args.max_tests > 0:
        rows = rows[: args.max_tests]

    out_root = root / args.out_dir
    out_root.mkdir(parents=True, exist_ok=True)

    results: List[Dict[str, Any]] = []
    fail = 0
    missing_total = 0
    placeholder_total = 0
    badjson_total = 0

    for row_index, row in enumerate(rows, 1):
        tid = row_id(row, row_index)
        cat = row.get("category", "")
        src = root / (row.get("source") or "")

        if not src.exists() or src.is_dir():
            fail += 1
            results.append({
                "test_id": tid,
                "category": cat,
                "step_no": 0,
                "step_name": "SOURCE_CHECK",
                "polarity": row.get("polarity", ""),
                "source": rel(src, root),
                "command": "",
                "expected_exit": "",
                "actual_exit": "",
                "result": "FAIL",
                "required_outputs": "",
                "missing_outputs": rel(src, root),
                "placeholder_outputs": "",
                "bad_json_outputs": "",
                "notes": "source file not found",
                "duration_sec": 0,
                "log_file": "",
            })
            continue

        for idx, step in enumerate(expand(row.get("chain", "CORE")), 1):
            outdir = out_root / tid / step
            clean_step_dir(outdir, out_root, enabled=not args.keep_step_output)

            sp = specs(root, exe, src, outdir)
            if step not in sp:
                fail += 1
                results.append({
                    "test_id": tid,
                    "category": cat,
                    "step_no": idx,
                    "step_name": step,
                    "polarity": row.get("polarity", ""),
                    "source": rel(src, root),
                    "command": "",
                    "expected_exit": "",
                    "actual_exit": "",
                    "result": "FAIL",
                    "required_outputs": "",
                    "missing_outputs": "",
                    "placeholder_outputs": "",
                    "bad_json_outputs": "",
                    "notes": "unknown step",
                    "duration_sec": 0,
                    "log_file": "",
                })
                continue

            cmd, outputs, default_expected = sp[step]
            expected = parse_expected_exit(row, default_expected)
            log = outdir / "run.log"
            t0 = time.time()
            rc = run_cmd(root, cmd, log, args.timeout)
            dur = round(time.time() - t0, 3)

            exit_ok, note = eval_exit(expected, rc)
            missing: List[str] = []
            placeholders: List[str] = []
            badjson: List[str] = []

            if expected == 0:
                missing, placeholders, badjson = check_outputs(root, outputs)
                ok = exit_ok and not missing and not placeholders and not badjson
                if badjson:
                    note = (note + "; " if note else "") + "bad_json=" + "|".join(badjson)
            else:
                if not args.allow_negative_missing_diagnostics:
                    missing, placeholders, badjson = check_outputs(root, outputs)
                log_text = log.read_text(encoding="utf-8", errors="ignore") if log.exists() else ""
                text_ok, text_note = text_rule_ok(step, log_text)
                ok = exit_ok and text_ok and not placeholders and not badjson
                if not args.allow_negative_missing_diagnostics:
                    ok = ok and not missing
                if text_note:
                    note = (note + "; " if note else "") + text_note
                if badjson:
                    note = (note + "; " if note else "") + "bad_json=" + "|".join(badjson)

            missing_total += len(missing)
            placeholder_total += len(placeholders)
            badjson_total += len(badjson)
            if not ok:
                fail += 1

            results.append({
                "test_id": tid,
                "category": cat,
                "step_no": idx,
                "step_name": STEP_NAMES.get(step, step),
                "polarity": row.get("polarity", ""),
                "source": rel(src, root),
                "command": cmd,
                "expected_exit": expected,
                "actual_exit": rc,
                "result": "PASS" if ok else "FAIL",
                "required_outputs": "|".join(rel(o, root) for o in outputs),
                "missing_outputs": "|".join(missing),
                "placeholder_outputs": "|".join(placeholders),
                "bad_json_outputs": "|".join(badjson),
                "notes": note,
                "duration_sec": dur,
                "log_file": rel(log, root),
            })

    cur = root / "reports" / "control" / "current"
    cur.mkdir(parents=True, exist_ok=True)

    write_csv(cur / "adim36_full_surface_results.csv", results, RESULT_COLUMNS)

    expected_rows = [
        {
            "test_id": r["test_id"],
            "category": r["category"],
            "step_name": r["step_name"],
            "expected_result": "PASS",
            "actual_result": r["result"],
            "match": "YES" if r["result"] == "PASS" else "NO",
            "actual_exit": r["actual_exit"],
            "missing_outputs": r["missing_outputs"],
            "placeholder_outputs": r["placeholder_outputs"],
            "bad_json_outputs": r["bad_json_outputs"],
            "log_file": r["log_file"],
        }
        for r in results
    ]
    write_csv(
        cur / "adim36_expected_actual.csv",
        expected_rows,
        [
            "test_id",
            "category",
            "step_name",
            "expected_result",
            "actual_result",
            "match",
            "actual_exit",
            "missing_outputs",
            "placeholder_outputs",
            "bad_json_outputs",
            "log_file",
        ],
    )

    inv = inventory(root)
    write_csv(cur / "adim36_source_inventory.csv", inv, ["symbol", "occurrences", "sample_files"])

    first_fails = [r for r in results if r["result"] == "FAIL"][:40]
    lines: List[str] = []
    for r in first_fails:
        lines.append(f"## {r['test_id']} / {r['step_name']} / {r['source']}")
        lines.append(f"log: {r['log_file']}")
        lp = path_from_report(str(r["log_file"]), root) if r.get("log_file") else None
        if lp and lp.exists():
            lines.append(lp.read_text(encoding="utf-8", errors="ignore")[:4000])
        lines.append("")
    (cur / "adim36_first_fail_logs.txt").write_text("\n".join(lines), encoding="utf-8")

    summary = f"""# ADIM36 / ADIM50 Full Surface Chain Summary

Status: {'PASS' if fail == 0 else 'FAIL'}

- Tests: {len(rows)}
- Step runs: {len(results)}
- Fail count: {fail}
- Missing outputs: {missing_total}
- Placeholder outputs: {placeholder_total}
- Bad JSON outputs: {badjson_total}
- uXBasic root: {root}
- uXBasic exe: {exe}

This fixed runner fails closed on timeout/runner exception and does not allow stale artifacts to satisfy output checks.
"""
    (cur / "adim36_10_chain_summary.md").write_text(summary, encoding="utf-8")

    gate = {
        "schema": "uxb-adim36-full-surface-library-gate-2-fixed",
        "status": "PASS" if fail == 0 else "FAIL",
        "test_case_count": len(rows),
        "step_run_count": len(results),
        "fail_count": fail,
        "missing_output_count": missing_total,
        "placeholder_count": placeholder_total,
        "bad_json_count": badjson_total,
        "uxb_root": str(root),
        "uxb_exe": exe,
        "reports": [
            "reports/control/current/adim36_full_surface_results.csv",
            "reports/control/current/adim36_expected_actual.csv",
            "reports/control/current/adim36_source_inventory.csv",
            "reports/control/current/adim36_first_fail_logs.txt",
            "reports/control/current/adim36_10_chain_summary.md",
        ],
    }
    (cur / "adim36_full_surface_gate.json").write_text(
        json.dumps(gate, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(gate, indent=2, ensure_ascii=False))
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
