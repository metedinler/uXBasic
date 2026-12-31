#!/usr/bin/env python3
"""uXBasic no-placeholder validation gate.
Active code paths fail on TODO/placeholder/dummy/not implemented/experimental markers.
Retired/docs/tools are not failed by this gate.
"""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path

ACTIVE_EXTS = {'.bas', '.bi', '.fbs', '.ps1', '.py'}
EXCLUDED_DIRS = {'retired', 'docs', 'tools', 'tests', 'tmp', 'dist', '__pycache__'}
FORBIDDEN = [
    ('TODO', re.compile(r'\bTODO\b', re.I)),
    ('PLACEHOLDER', re.compile(r'\bplaceholder\b', re.I)),
    ('DUMMY', re.compile(r'\bdummy\b', re.I)),
    ('NOT_IMPLEMENTED', re.compile(r'not\s+implemented', re.I)),
    ('EXPERIMENTAL', re.compile(r'\bexperimental\b', re.I)),
]

def is_active(path: Path, root: Path) -> bool:
    if path.suffix.lower() not in ACTIVE_EXTS:
        return False
    parts = set(path.resolve().relative_to(root.resolve()).parts)
    if parts & EXCLUDED_DIRS:
        return False
    return True

# S-757 (2026-12-11, Claude): audited explanatory comments.  Each entry was read in its
# source context: the line documents a placeholder that is avoided, a past bug that was
# fixed, or the reason for an explicit rejection; none is a stub.  Matching is on the
# exact stripped line text per file, so any edit to such a line, or any new marker
# elsewhere, fails the gate again and needs a fresh review.
AUDITED_LINES = {
    ('common/json_builder.fbs', "' them with a printable placeholder."):
        'control bytes are escaped as \\u00XX instead of being replaced by a placeholder',
    ('preprocessor/preprocess_engine.fbs', "' Fills the {{NAME}} placeholders of a template from the macro table; a placeholder with no macro is an error."):
        '{{NAME}} template slots are a preprocessor feature; a missing macro is an error',
    ('semantic/library_type_contract.fbs', "' checked, so RATIONAL silently fell through to scalar placeholder"):
        'describes the fixed RATIONAL bug',
    ('semantic/mir_lower_expr.fbs', "' HOST_CALL(\"CODEPTR\", ...) that always returns a fixed dummy"):
        'describes the old CODEPTR fall-through; the explicit case below replaces it',
    ('semantic/mir_tail.fbs', "' routine (a placeholder stub): it gets its function entry and the default return below, exactly like an empty METHOD."):
        'S-597: an empty user SUB/FUNCTION body is lowered as a real routine',
    ('semantic/type_binding.fbs', "' UXB_C_ABI_RECORDS_20260728: replace the old pointer-sized user TYPE placeholder"):
        'describes the replaced pointer-sized TYPE stand-in',
    ('codegen/x64/code_generator.fbs', "' whose inline copy/drop ABI is not implemented in AST-x64."):
        'reason for the explicit legacy AST-x64 rejection that follows (errText + Return 0)',
    ('codegen/x64/code_generator.fbs', "' scalar placeholder. Class elements retain their reference ABI."):
        'R2/S-031: the element bytes are copied instead of a zero scalar',
    ('codegen/x64/mir_x64_opcode_surface_emitters.fbs', "' placeholder. Scan the module's function table by name (same"):
        'LPTR resolves the real code label instead of storing 0',
    ('interpreter/mir/mir_interp_builtin.fbs', "Return UXBInterpValueError(UXB_INTERP_ERR_NATIVE_ONLY, \"MIR OFFSETOF requires bound type-layout metadata; zero placeholder is forbidden\")"):
        'explicit error text that forbids a zero placeholder',
    ('interpreter/mir/mir_interp_task.fbs', "' Faz 1 siniri (acikca belgelenmis, placeholder degil): TASK_SPAWN gorev govdesini"):
        'documented S-030 phase limit, states it is not a placeholder',
    ('runtime/exec/exec_eval_builtin_categories.fbs', "' value pointed at nothing (a placeholder); refuse exactly like the MIR"):
        'describes the old pointer bug; the code refuses explicitly',
    ('runtime/exec/exec_stmt_flow.fbs', "' placeholder.  Bind the loop TYPE variable to the selected element"):
        'FOR EACH over TYPE arrays binds the real element',
    ('runtime/exec/exec_stmt_flow.fbs', "' of the zero placeholder.  Scalar and class arrays keep their"):
        'same comment as the previous line',
    ('runtime/exec/exec_task_handle.fbs', "' (bkz. ai_koordinasyon/SORUN_TAKIP.md \"## S-030\"), placeholder DEGILDIR: her"):
        'states the task handle is a real implementation',
    ('runtime/memory/runtime_memory.fbs', "' the exact same \"not implemented at all\" gap the AST interpreter had before"):
        'describes the gap that this file closed',
    ('preprocessor/preprocess_engine.fbs', "' S-275: replace a loop placeholder only when its full identifier ends here."):
        'documents the real loop placeholder token handled by S-275',
    ('preprocessor/preprocess_engine.fbs', "' %%TEMPLATE_PARAM template key = value: bind a placeholder value for a named template."):
        'documents the real template parameter feature',
    ('semantic/semantic_lambda.fbs', 'Dim dummy As Integer = SemLamSigIndex(sig)'):
        'local carries the lambda signature index; it is not a dummy implementation',
    ('semantic/semantic_tuple.fbs', 'Dim dummy As Integer = SemTupSigIndex(sig)'):
        'local carries the tuple signature index; it is not a dummy implementation',
}

def is_audited_line(rel: str, line: str) -> bool:
    return (rel, line.strip()) in AUDITED_LINES

def is_allowed_marker_line(line: str) -> bool:
    l = line.lower()
    allowed_phrases = [
        'placeholder yasak',
        'placeholder yok',
        'placeholder olmayacak',
        'placeholder üretmek yasaktır',
        'placeholder uretmek yasaktir',
        'no placeholder',
    ]
    return any(p in l for p in allowed_phrases)

def scan(src: Path) -> dict:
    src = src.resolve()
    findings = []
    for p in src.rglob('*'):
        if not p.is_file() or not is_active(p, src):
            continue
        try:
            lines = p.read_text(encoding='utf-8-sig', errors='ignore').splitlines()
        except Exception:
            continue
        rel = p.resolve().relative_to(src).as_posix()
        for ln, line in enumerate(lines, 1):
            if is_allowed_marker_line(line) or is_audited_line(rel, line):
                continue
            for code, rx in FORBIDDEN:
                if rx.search(line):
                    findings.append({'file': rel, 'line': ln, 'code': f'UXB_NO_PLACEHOLDER_{code}', 'text': line.strip()[:240]})
    return {
        'schema': 'uxb.no_placeholder_check.v1',
        'status': 'PASS' if not findings else 'FAIL',
        'code': '' if not findings else 'UXB_NO_PLACEHOLDER_ACTIVE_MARKER',
        'finding_count': len(findings),
        'findings': findings,
    }

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default='src')
    ap.add_argument('--out-json', default='dist/no_placeholder_check.json')
    ap.add_argument('--out-csv', default='dist/no_placeholder_check.csv')
    args = ap.parse_args()
    result = scan(Path(args.src))
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    Path(args.out_csv).parent.mkdir(parents=True, exist_ok=True)
    with Path(args.out_csv).open('w', encoding='utf-8', newline='') as f:
        f.write('file,line,code,text\n')
        for x in result['findings']:
            safe = x['text'].replace('"','""')
            f.write(f'{x["file"]},{x["line"]},{x["code"]},"{safe}"\n')
    return 0 if result['status'] == 'PASS' else 1

if __name__ == '__main__':
    raise SystemExit(main())
