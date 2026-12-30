#!/usr/bin/env python3
"""uXBasic artifact contract gate (S-759, option A).

The canonical artifact layout is the one the compiler itself declares: default
output paths are built in the FreeBASIC sources as ``<root> & "/<relative>"``
(``p.artifactRoot & "/frontend/lexer/tokens.json"``, ``asmRoot & "/x64/output.asm"``)
where every root is ``<out-root>/<run_id>/<kind>`` (src/common/artifact_standard.fbs,
src/main_output_contract_bridge.fbs).  This tool reads that contract from the
sources instead of keeping its own list.

--mode source (validate-all gate, no compiler needed)
    * the contract can be read and every R2 core artifact is declared in it;
    * every per-run root (json/asm/obj/exe/dll/web) is created from the run root;
    * the standard artifact header fields are written by artifact_standard.fbs.

--mode run --uxb <uxb.exe>
    runs each verb on a sample program with --out-root in a scratch folder and
    checks that the declared files are really produced, that every produced
    .json parses, and that a failing program produces diagnostics and an
    error summary with status FAIL.  Positive and negative cases.
    S-768 (decision B): json/run_manifest.json carries the nine standard header
    fields (status PASS, or FAIL for the failing program); every other JSON
    object carries schema/schema_version/trace_version/ir_version; top-level
    arrays are accepted only for the listed external formats (ARRAY_FORMATS).
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT_KINDS = {
    'artifactRoot': 'json', 'jsonRoot': 'json', 'asmRoot': 'asm', 'objRoot': 'obj',
    'exeRoot': 'exe', 'dllRoot': 'dll', 'webRoot': 'web', 'buildRoot': '',
}
ROOT_PATH_RE = re.compile(r'\b(artifactRoot|jsonRoot|asmRoot|objRoot|exeRoot|dllRoot|webRoot|buildRoot)\s*&\s*"(/[^"]+)"')
SUBROOT_RE = re.compile(r'UXBArtifactSubRootForBaseAndRun\s*\([^,]+,\s*"([a-z]+)"', re.IGNORECASE)
HEADER_FIELDS = ['schema_version', 'run_id', 'source_hash', 'tool_version', 'layer_name',
                 'status', 'diagnostics_count', 'started_at', 'ended_at']
# S-768 (decision B): the run manifest carries the standard header; every other JSON
# object names its format with one of these keys.  Top-level arrays are external
# formats read as arrays (token stream, lexer diagnostic list, VS Code problems).
MANIFEST = 'json/run_manifest.json'
SCHEMA_KEYS = ('schema', 'schema_version', 'trace_version', 'ir_version', 'format')
ARRAY_FORMATS = {'json/frontend/lexer/tokens.json', 'json/frontend/lexer/lexer_diagnostics.json',
                 'json/live/vscode_diagnostics.json'}

# Files every compiler run writes (front end + diagnostics), relative to <out-root>/<run_id>/.
COMMON = [
    'json/run_manifest.json', 'json/diagnostics/all_diagnostics.json', 'json/diagnostics/error_summary.json',
    'json/frontend/source/original_source.uxb', 'json/frontend/preprocess/preprocessed.uxb',
    'json/frontend/preprocess/preprocess_result.json', 'json/frontend/lexer/tokens.json',
    'json/frontend/lexer/lexer_diagnostics.json', 'json/frontend/parser/ast.json',
    'json/frontend/parser/parser_diagnostics.json', 'json/frontend/parser/surface_contract.json',
    'json/semantic/symbols.json', 'json/semantic/types.json', 'json/semantic/layouts.json',
    'json/semantic/enums.json', 'json/semantic/semantic_diagnostics.json',
    'json/live/session_live.json', 'json/live/vscode_diagnostics.json',
]
MIR = ['json/mir/semantic_mir.json', 'json/mir/canonical_mir.json', 'json/mir/mir_verify_semantic.json',
       'json/mir/mir_verify_canonical.json', 'json/mir/mir_opt_report.json']
AST_EXEC = ['json/execution/ast_exec_result.json', 'json/live/ast_interpreter_live.json']
MIR_EXEC = ['json/execution/mir_exec_result.json', 'json/live/mir_interpreter_live.json']

# R2 core: what the contract must declare (each is produced by at least one verb below).
CORE_CONTRACT = sorted(set(COMMON + MIR + AST_EXEC + MIR_EXEC + [
    'json/execution/interpreter_compare.json', 'json/backend/backend_matrix.json',
    'json/backend/x64_ast/report.json', 'json/backend/x64_mir/report.json',
    'json/backend/js/report.json', 'json/backend/wasm/report.json',
    'asm/x64/output.asm', 'asm/x64_ast/output.asm', 'asm/x64_mir/output.asm',
    'web/js/output.js', 'web/wasm/output.wat', 'web/browser/index.html', 'web/browser/manifest.json',
    'exe/x64_build',
]))

# verb label, arguments after the source, files that must exist in the run folder.
RUN_CASES = [
    ('run_ast', ['run', '{src}', '-e', 'AST'], COMMON + AST_EXEC),
    ('run_mir', ['run', '{src}', '-e', 'MIR'], COMMON + MIR + MIR_EXEC),
    ('cmp', ['cmp', '{src}'], COMMON + MIR + AST_EXEC + MIR_EXEC + ['json/execution/interpreter_compare.json']),
    ('bld', ['bld', '{src}'], COMMON + MIR + ['json/backend/backend_matrix.json', 'json/backend/x64_mir/report.json',
                                              'asm/x64_mir/output.asm', 'exe/x64_build/program.exe']),
    ('asm_ast', ['asm', '{src}', '-x', 'AST'], COMMON + ['asm/x64/output.asm', 'json/backend/x64_ast/report.json']),
    ('asm_both', ['asm', '{src}', '-x', 'BOTH'], COMMON + MIR + ['asm/x64_ast/output.asm', 'asm/x64_mir/output.asm',
                                                              'json/backend/x64_ast/report.json', 'json/backend/x64_mir/report.json']),
    ('js', ['js', '{src}'], COMMON + MIR + ['json/backend/js/report.json', 'web/js/output.js']),
    ('wat', ['wat', '{src}'], COMMON + MIR + ['json/backend/wasm/report.json', 'web/wasm/output.wat']),
    ('web', ['web', '{src}'], COMMON + MIR + ['web/browser/index.html', 'web/browser/manifest.json', 'web/js/output.js']),
]
NEGATIVE_CASE = ('chk_negative', ['chk', '{src}'], ['json/run_manifest.json', 'json/diagnostics/all_diagnostics.json',
                                                     'json/diagnostics/error_summary.json'])


def read(path: Path) -> str:
    return path.read_text(encoding='utf-8-sig', errors='ignore') if path.exists() else ''


def active_sources(src: Path):
    for p in src.rglob('*.fbs'):
        if any(part.lower() in {'retired', '_retired'} for part in p.parts):
            continue
        yield p
    for p in src.glob('*.bas'):
        yield p


def read_contract(src: Path) -> tuple[dict, set]:
    """relative path -> first source location declaring it; set of sub-root kinds."""
    declared: dict[str, str] = {}
    subroots: set[str] = set()
    for p in active_sources(src):
        text = read(p)
        for lineno, line in enumerate(text.splitlines(), 1):
            for m in ROOT_PATH_RE.finditer(line):
                kind = ROOT_KINDS[m.group(1)]
                rel = (kind + m.group(2)) if kind else m.group(2).lstrip('/')
                declared.setdefault(rel, f'{p.relative_to(src).as_posix()}:{lineno}')
            for m in SUBROOT_RE.finditer(line):
                subroots.add(m.group(1).lower())
    return declared, subroots


def is_declared(rel: str, declared: dict) -> bool:
    if rel in declared:
        return True
    return any(rel.startswith(d + '/') for d in declared)


def scan_source(src: Path) -> dict:
    findings = []
    declared, subroots = read_contract(src)
    if not declared:
        findings.append({'code': 'UXB_ARTIFACT_CONTRACT_NOT_FOUND', 'path': str(src),
                         'detail': 'no <root> & "/<path>" default output path found in the sources'})
    for rel in CORE_CONTRACT:
        if declared and not is_declared(rel, declared):
            findings.append({'code': 'UXB_ARTIFACT_CORE_PATH_NOT_DECLARED', 'path': rel,
                             'detail': 'R2 core artifact is not a default output path of the compiler'})
    for kind in ('asm', 'obj', 'exe', 'dll', 'web'):
        if kind not in subroots:
            findings.append({'code': 'UXB_ARTIFACT_ROOT_NOT_DECLARED', 'path': kind,
                             'detail': f'UXBArtifactSubRootForBaseAndRun(..., "{kind}", ...) not found'})
    standard = read(src / 'common' / 'artifact_standard.fbs')
    if '& "/json"' not in standard:
        findings.append({'code': 'UXB_BUILD_JSON_ROOT_POLICY_NOT_REFERENCED', 'path': 'common/artifact_standard.fbs',
                         'detail': '<out-root>/<run_id>/json root is not built by artifact_standard.fbs'})
    for field in HEADER_FIELDS:
        if f'"{field}"' not in standard:
            findings.append({'code': 'UXB_ARTIFACT_HEADER_FIELD_NOT_REFERENCED', 'path': 'common/artifact_standard.fbs',
                             'field': field, 'detail': 'standard artifact header field is not written'})
    return {'declared_count': len(declared), 'declared': dict(sorted(declared.items())),
            'core_count': len(CORE_CONTRACT), 'findings': findings}


def run_one(uxb: Path, label: str, argv: list, src_file: Path, work: Path, timeout: int):
    out_root = work / label
    if out_root.exists():
        shutil.rmtree(out_root)
    args = [str(uxb)] + [a.replace('{src}', str(src_file)) for a in argv] + ['--out-root', str(out_root)]
    try:
        cp = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout,
                            cwd=str(work))
        rc, tail = cp.returncode, (cp.stdout + cp.stderr).strip().splitlines()[-3:]
    except subprocess.TimeoutExpired:
        return None, -1, ['timeout']
    runs = [d for d in out_root.iterdir() if d.is_dir()] if out_root.exists() else []
    return (runs[0] if len(runs) == 1 else None), rc, tail


def check_run_folder(label: str, run_dir: Path, expected: list, declared: dict, findings: list,
                     manifest_status: str = 'PASS') -> int:
    produced = 0
    for rel in expected:
        target = run_dir / rel
        if not target.exists() or (target.is_file() and target.stat().st_size == 0):
            findings.append({'code': 'UXB_ARTIFACT_NOT_PRODUCED', 'case': label, 'path': rel})
        else:
            produced += 1
        if declared and not is_declared(rel, declared):
            findings.append({'code': 'UXB_ARTIFACT_PRODUCED_BUT_UNDECLARED', 'case': label, 'path': rel})
    for jf in run_dir.rglob('*.json'):
        rel = jf.relative_to(run_dir).as_posix()
        try:
            data = json.loads(jf.read_text(encoding='utf-8-sig', errors='strict'))
        except (ValueError, UnicodeDecodeError) as exc:
            findings.append({'code': 'UXB_ARTIFACT_JSON_INVALID', 'case': label, 'path': rel, 'detail': str(exc)[:160]})
            continue
        if rel == MANIFEST:
            missing = [f for f in HEADER_FIELDS if not isinstance(data, dict) or f not in data]
            if missing:
                findings.append({'code': 'UXB_RUN_MANIFEST_HEADER_MISSING', 'case': label, 'path': rel,
                                 'detail': 'missing ' + ','.join(missing)})
            elif data.get('status') != manifest_status:
                findings.append({'code': 'UXB_RUN_MANIFEST_STATUS_WRONG', 'case': label, 'path': rel,
                                 'detail': f"status {data.get('status')!r}, expected {manifest_status!r}"})
        elif isinstance(data, dict):
            if not any(k in data for k in SCHEMA_KEYS):
                findings.append({'code': 'UXB_ARTIFACT_SCHEMA_MISSING', 'case': label, 'path': rel,
                                 'detail': 'top-level object has none of ' + '/'.join(SCHEMA_KEYS)})
        elif rel not in ARRAY_FORMATS:
            findings.append({'code': 'UXB_ARTIFACT_SCHEMA_MISSING', 'case': label, 'path': rel,
                             'detail': f'top-level {type(data).__name__} is not a listed array format'})
    return produced


def scan_run(src: Path, uxb: Path, sample: Path, negative: Path, work: Path, timeout: int) -> dict:
    declared, _ = read_contract(src)
    findings, cases = [], []
    for label, argv, expected in RUN_CASES:
        run_dir, rc, tail = run_one(uxb, label, argv, sample, work, timeout)
        case = {'case': label, 'exit_code': rc, 'expected': len(expected), 'produced': 0}
        if rc != 0 or run_dir is None:
            findings.append({'code': 'UXB_ARTIFACT_RUN_FAILED', 'case': label, 'path': ' '.join(argv),
                             'detail': f'exit {rc}; ' + ' | '.join(tail)})
        else:
            case['produced'] = check_run_folder(label, run_dir, expected, declared, findings)
        cases.append(case)
    # negative: a program with a compile error must fail and still leave the diagnostics contract behind.
    label, argv, expected = NEGATIVE_CASE
    run_dir, rc, tail = run_one(uxb, label, argv, negative, work, timeout)
    case = {'case': label, 'exit_code': rc, 'expected': len(expected), 'produced': 0}
    if rc == 0:
        findings.append({'code': 'UXB_ARTIFACT_NEGATIVE_ACCEPTED', 'case': label, 'path': negative.name,
                         'detail': 'a program with a compile error returned exit 0'})
    if run_dir is None:
        findings.append({'code': 'UXB_ARTIFACT_RUN_FAILED', 'case': label, 'path': negative.name,
                         'detail': 'no run folder for the failing program; ' + ' | '.join(tail)})
    else:
        case['produced'] = check_run_folder(label, run_dir, expected, declared, findings, manifest_status='FAIL')
        summary_path = run_dir / 'json/diagnostics/error_summary.json'
        diag_path = run_dir / 'json/diagnostics/all_diagnostics.json'
        try:
            summary = json.loads(read(summary_path)) if summary_path.exists() else {}
            diags = json.loads(read(diag_path)) if diag_path.exists() else {}
        except ValueError:
            summary, diags = {}, {}
        if summary.get('schema') != 'uxb.error_summary.v1' or summary.get('status') != 'FAIL' \
                or int(summary.get('error_count', 0)) + int(summary.get('fatal_count', 0)) < 1 \
                or not summary.get('first_error', {}).get('code'):
            findings.append({'code': 'UXB_ERROR_SUMMARY_WRONG', 'case': label, 'path': 'json/diagnostics/error_summary.json',
                             'detail': json.dumps(summary, ensure_ascii=False)[:200]})
        if int(diags.get('error_count', 0)) < 1:
            findings.append({'code': 'UXB_ALL_DIAGNOSTICS_EMPTY', 'case': label, 'path': 'json/diagnostics/all_diagnostics.json'})
    cases.append(case)
    return {'cases': cases, 'findings': findings}


def write_csv(path: Path, findings: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['code', 'case', 'path', 'field', 'detail'])
        w.writeheader()
        for x in findings:
            w.writerow({k: x.get(k, '') for k in ['code', 'case', 'path', 'field', 'detail']})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--src', default='src', help='uxb/src folder (contract source)')
    ap.add_argument('--mode', default='source', choices=['source', 'run'])
    ap.add_argument('--uxb', help='compiler to run (--mode run)')
    ap.add_argument('--sample', help='positive sample program (--mode run)')
    ap.add_argument('--negative', help='program with a compile error (--mode run)')
    ap.add_argument('--work', help='scratch folder for --mode run (default: a new temp folder, removed afterwards)')
    ap.add_argument('--timeout', type=int, default=300, help='seconds per compiler run')
    ap.add_argument('--out-json', default='json/validate_all/artifact_schema_check.json')
    ap.add_argument('--out-csv', default='json/validate_all/artifact_schema_check.csv')
    args = ap.parse_args()

    src = Path(args.src).resolve()
    result = {'schema': 'uxb.artifact_schema_check.v2', 'mode': args.mode, 'src': str(src)}
    source = scan_source(src)
    findings = list(source['findings'])
    result.update({'declared_count': source['declared_count'], 'core_count': source['core_count']})
    if args.mode == 'source':
        result['declared'] = source['declared']
    else:
        if not args.uxb or not args.sample or not args.negative:
            ap.error('--mode run needs --uxb, --sample and --negative')
        temp_work = args.work is None
        work = Path(args.work).resolve() if args.work else Path(tempfile.mkdtemp(prefix='uxb_artifact_'))
        work.mkdir(parents=True, exist_ok=True)
        try:
            run = scan_run(src, Path(args.uxb).resolve(), Path(args.sample).resolve(), Path(args.negative).resolve(),
                           work, args.timeout)
        finally:
            if temp_work:
                shutil.rmtree(work, ignore_errors=True)
        result['cases'] = run['cases']
        findings += run['findings']
    result['status'] = 'PASS' if not findings else 'FAIL'
    result['finding_count'] = len(findings)
    result['findings'] = findings
    out_json = Path(args.out_json)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    write_csv(Path(args.out_csv), findings)
    print(f"artifact_schema_check {args.mode}: {result['status']} ({len(findings)} bulgu, "
          f"sozlesmede {source['declared_count']} yol)")
    for x in findings[:20]:
        print(f"  {x['code']} {x.get('case', '')} {x.get('path', '')} {x.get('field', '')} {x.get('detail', '')}".rstrip())
    return 0 if result['status'] == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main())
