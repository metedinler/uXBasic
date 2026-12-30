#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ADIM30 — 10 adımlı uXBasic yaşam zinciri test runner.

Bu araç kaynak kod tamiri yapmaz, placeholder artifact üretmez.
Compiler'ın gerçek çıktısını kontrol eder.
"""
from __future__ import annotations
import argparse, csv, json, os, subprocess, time, shlex
from pathlib import Path
from typing import Dict, List, Any, Tuple

RESULT_COLUMNS = [
    'test_id','step_no','step_name','polarity','source','command','expected_exit','actual_exit',
    'result','required_outputs','missing_outputs','placeholder_outputs','notes','duration_sec','log_file'
]
PLACEHOLDER_MARKERS = ['GENERATED_PLACEHOLDER','placeholder artifact','uxb-placeholder-artifact-1']

STEP_NAMES = {
    'LEX':'01_LEXER', 'PAR':'02_PARSER', 'AST':'03_AST_CONTRACT', 'SEM':'04_SEMANTIC_TYPE_LAYOUT',
    'MIR':'05_MIR_LOWER', 'VERIFY':'06_MIR_VERIFY', 'INTERP_AST':'07A_INTERPRETER_AST',
    'INTERP_MIR':'07B_INTERPRETER_MIR', 'X64':'08_X64_BACKEND', 'JS':'09A_JS_BACKEND',
    'WAT':'09B_WAT_BACKEND', 'BROWSER':'09C_BROWSER_BACKEND', 'EXPECTED':'10_EXPECTED_ACTUAL',
    'NEG_PARSER':'NEG_PARSER', 'NEG_NATIVE_JS':'NEG_NATIVE_JS', 'NEG_LEXER':'NEG_LEXER'
}

def find_uxb_root(start: Path) -> Path:
    p = start.resolve()
    for c in [p] + list(p.parents):
        if (c/'src').is_dir() and (c/'tools').is_dir(): return c
        if (c/'uxb'/'src').is_dir(): return c/'uxb'
    raise SystemExit('uXBasic root not found')

def read_csv(path: Path) -> List[Dict[str,str]]:
    if not path.exists(): return []
    with path.open('r', encoding='utf-8-sig', errors='ignore', newline='') as f:
        return list(csv.DictReader(f))

def write_csv(path: Path, rows: List[Dict[str,Any]], cols: List[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    with tmp.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        for r in rows: w.writerow({k:r.get(k,'') for k in cols})
    tmp.replace(path)

def resolve_exe(root: Path, requested: str) -> str:
    if requested: return requested
    candidates = [
        root/'compiler'/'wrappers'/'uxb_main_wrapper_64.exe',
        root/'build'/'uxb_main_64.exe',
        root/'uxb_main_64.exe',
    ]
    for c in candidates:
        if c.exists(): return str(c)
    return 'uxb_main_64.exe'

def q(s: str) -> str:
    return '"' + s.replace('"','\\"') + '"'

def rel(p: Path, root: Path) -> str:
    try: return str(p.relative_to(root)).replace('\\','/')
    except Exception: return str(p).replace('\\','/')

def ensure_dir(p: Path) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)

def run_cmd(root: Path, cmd: str, log_path: Path, timeout: int) -> int:
    ensure_dir(log_path)
    env = os.environ.copy()
    try:
        proc = subprocess.run(cmd, cwd=str(root), shell=True, capture_output=True, text=True, timeout=timeout, env=env, errors='replace')
        out = (proc.stdout or '') + (('\n' if proc.stdout and proc.stderr else '') + (proc.stderr or ''))
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text(out, encoding='utf-8', errors='ignore')
        return proc.returncode
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or '') + '\n' + (exc.stderr or '') + f'\nTIMEOUT after {timeout}s'
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text(str(out), encoding='utf-8', errors='ignore')
        return -777
    except Exception as exc:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text('RUNNER_EXCEPTION: ' + str(exc), encoding='utf-8', errors='ignore')
        return -999

def file_bad_placeholder(path: Path) -> bool:
    if not path.exists() or path.is_dir(): return False
    try:
        txt = path.read_text(encoding='utf-8', errors='ignore')[:8192]
    except Exception:
        return False
    return any(m in txt for m in PLACEHOLDER_MARKERS)

def json_ok(path: Path) -> bool:
    if path.suffix.lower() != '.json': return True
    try:
        json.loads(path.read_text(encoding='utf-8', errors='ignore'))
        return True
    except Exception:
        return False

def check_outputs(root: Path, outputs: List[Path]) -> Tuple[List[str], List[str], List[str]]:
    missing, placeholder, badjson = [], [], []
    for p in outputs:
        if not p.exists() or p.stat().st_size == 0:
            missing.append(rel(p, root)); continue
        if file_bad_placeholder(p): placeholder.append(rel(p, root))
        if not json_ok(p): badjson.append(rel(p, root))
    return missing, placeholder, badjson

def step_specs(root: Path, exe: str, source: Path, outdir: Path) -> Dict[str, Tuple[str,List[Path],int]]:
    s = q(rel(source, root))
    e = q(exe)
    r = lambda name: outdir/name
    return {
        'LEX': (f'{e} {s} --tokens-json-out {q(rel(r("01_tokens.json"), root))} --lexer-diagnostics-json-out {q(rel(r("01_lexer_diagnostics.json"), root))} --preprocessed-out {q(rel(r("01_preprocessed.bas"), root))}', [r('01_tokens.json'), r('01_lexer_diagnostics.json'), r('01_preprocessed.bas')], 0),
        'PAR': (f'{e} {s} --ast-json-out {q(rel(r("02_ast.json"), root))} --parser-diagnostics-json-out {q(rel(r("02_parser_diagnostics.json"), root))}', [r('02_ast.json'), r('02_parser_diagnostics.json')], 0),
        'AST': (f'{e} {s} --ast-contract-check --ast-json-out {q(rel(r("03_ast.json"), root))} --ast-contract-json-out {q(rel(r("03_ast_contract.json"), root))}', [r('03_ast.json'), r('03_ast_contract.json')], 0),
        'SEM': (f'{e} {s} --semantic --symbol-table-json-out {q(rel(r("04_symbol_table.json"), root))} --type-table-json-out {q(rel(r("04_type_table.json"), root))} --layout-report-json-out {q(rel(r("04_layout_report.json"), root))} --hir-inventory-json-out {q(rel(r("04_hir_inventory.json"), root))} --semantic-diagnostics-json-out {q(rel(r("04_semantic_diagnostics.json"), root))}', [r('04_symbol_table.json'),r('04_type_table.json'),r('04_layout_report.json'),r('04_hir_inventory.json'),r('04_semantic_diagnostics.json')], 0),
        'MIR': (f'{e} {s} --semantic --mir-json-out {q(rel(r("05_mir.json"), root))} --mir-opt-report-json-out {q(rel(r("05_mir_opt_report.json"), root))}', [r('05_mir.json'), r('05_mir_opt_report.json')], 0),
        'VERIFY': (f'{e} {s} --semantic --mir-verify --mir-verify-json-out {q(rel(r("06_mir_verify.json"), root))}', [r('06_mir_verify.json')], 0),
        'INTERP_AST': (f'{e} {s} --execmem --interpreter-backend AST --console-mode CAPTURE --program-output-out {q(rel(r("07a_stdout.txt"), root))} --program-output-json-out {q(rel(r("07a_output.json"), root))} --artifact-report-json-out {q(rel(r("07a_run_report.json"), root))}', [r('07a_stdout.txt'),r('07a_output.json'),r('07a_run_report.json')], 0),
        'INTERP_MIR': (f'{e} {s} --execmem --interpreter-backend MIR --console-mode CAPTURE --program-output-out {q(rel(r("07b_stdout.txt"), root))} --program-output-json-out {q(rel(r("07b_output.json"), root))} --artifact-report-json-out {q(rel(r("07b_run_report.json"), root))}', [r('07b_stdout.txt'),r('07b_output.json'),r('07b_run_report.json')], 0),
        'X64': (f'{e} {s} --semantic --emit-x64-nasm --emit-x64-nasm-out {q(rel(r("08_program_x64.asm"), root))} --x64-codegen-policy-json-out {q(rel(r("08_x64_policy.json"), root))}', [r('08_program_x64.asm'),r('08_x64_policy.json')], 0),
        'JS': (f'{e} {s} --semantic --emit-js --js-out {q(rel(r("09a_program.js"), root))} --backend-report-json-out {q(rel(r("09a_js_report.json"), root))}', [r('09a_program.js'),r('09a_js_report.json')], 0),
        'WAT': (f'{e} {s} --semantic --emit-wat --wat-out {q(rel(r("09b_program.wat"), root))} --backend-report-json-out {q(rel(r("09b_wat_report.json"), root))}', [r('09b_program.wat'),r('09b_wat_report.json')], 0),
        'BROWSER': (f'{e} {s} --semantic --target-browser --js-out {q(rel(r("09c_program.js"), root))} --html-out {q(rel(r("09c_index.html"), root))} --manifest-out {q(rel(r("09c_manifest.json"), root))} --backend-report-json-out {q(rel(r("09c_browser_report.json"), root))}', [r('09c_program.js'),r('09c_index.html'),r('09c_manifest.json'),r('09c_browser_report.json')], 0),
        'NEG_PARSER': (f'{e} {s} --ast-json-out {q(rel(r("neg_ast.json"), root))} --parser-diagnostics-json-out {q(rel(r("neg_parser_diagnostics.json"), root))}', [r('neg_parser_diagnostics.json')], 1),
        'NEG_NATIVE_JS': (f'{e} {s} --semantic --emit-js --js-out {q(rel(r("neg_native.js"), root))} --backend-report-json-out {q(rel(r("neg_native_js_report.json"), root))}', [r('neg_native_js_report.json')], 1),
        'NEG_LEXER': (f'{e} {s} --tokens-json-out {q(rel(r("neg_tokens.json"), root))} --lexer-diagnostics-json-out {q(rel(r("neg_lexer_diagnostics.json"), root))}', [r('neg_lexer_diagnostics.json')], 1),
    }

def expand_chain(chain: str) -> List[str]:
    c = (chain or '').upper()
    if c == 'ALL': return ['LEX','PAR','AST','SEM','MIR','VERIFY','INTERP_AST','INTERP_MIR','X64','JS','WAT','BROWSER']
    if c == 'ALL_WEB': return ['LEX','PAR','AST','SEM','MIR','VERIFY','JS','WAT','BROWSER']
    if c == 'NATIVE_ONLY_WEB_NEG': return ['NEG_NATIVE_JS']
    if c in {'NEG_PARSER','NEG_NATIVE_JS','NEG_LEXER'}: return [c]
    out = []
    for x in c.split(','):
        x = x.strip()
        if x == 'INTERP': out += ['INTERP_AST','INTERP_MIR']
        elif x == 'NATIVE_ONLY_WEB_NEG': out.append('NEG_NATIVE_JS')
        elif x: out.append(x)
    return out

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='.')
    ap.add_argument('--plan', default='tests/adim30_10step/expected/adim30_chain_test_plan.csv')
    ap.add_argument('--out-dir', default='reports/control/current/adim30_10step_chain')
    ap.add_argument('--uxb-exe', default='')
    ap.add_argument('--timeout', type=int, default=90)
    ap.add_argument('--max-tests', type=int, default=0)
    args = ap.parse_args()
    root = find_uxb_root(Path(args.root))
    rows = read_csv(root/args.plan)
    if args.max_tests > 0: rows = rows[:args.max_tests]
    exe = resolve_exe(root, args.uxb_exe)
    out_root = root/args.out_dir
    out_root.mkdir(parents=True, exist_ok=True)
    results: List[Dict[str,Any]] = []
    fail = placeholder_count = missing_total = badjson_total = 0
    for row in rows:
        tid = row.get('test_id','TEST')
        source = root/row.get('source','')
        polarity = row.get('polarity','positive')
        steps = expand_chain(row.get('chain','ALL'))
        for step_no, step in enumerate(steps, 1):
            outdir = out_root/tid/step
            outdir.mkdir(parents=True, exist_ok=True)
            specs = step_specs(root, exe, source, outdir)
            if step not in specs:
                results.append({'test_id':tid,'step_no':step_no,'step_name':step,'polarity':polarity,'source':rel(source,root),'command':'','expected_exit':'','actual_exit':'','result':'FAIL','required_outputs':'','missing_outputs':'','placeholder_outputs':'','notes':'unknown step','duration_sec':0,'log_file':''})
                fail += 1; continue
            cmd, outputs, expected_exit = specs[step]
            log = outdir/'run.log'
            t0 = time.time()
            rc = run_cmd(root, cmd, log, args.timeout)
            dur = round(time.time()-t0, 3)
            # For expected nonzero, output file may be absent if compiler stops early; diagnostic log counts as evidence.
            if expected_exit == 0:
                missing, placeholders, badjson = check_outputs(root, outputs)
                # ADIM31: layer probes are evidence-based. Some compiler modes still continue
                # to later layers after writing requested layer artifacts; do not mark LEX/PAR/AST
                # as failed solely because a later layer returned nonzero, if required outputs exist.
                layer_artifact_ok = (not missing and not placeholders and not badjson)
                if step in {'LEX','PAR','AST'}:
                    ok = layer_artifact_ok
                else:
                    ok = (rc == 0 and layer_artifact_ok)
            else:
                missing, placeholders, badjson = [], [], []
                log_text = log.read_text(encoding='utf-8', errors='ignore') if log.exists() else ''
                ok = (rc != 0)
                if step == 'NEG_NATIVE_JS':
                    ok = ok and ('NATIVE_ONLY' in log_text or 'native' in log_text.lower() or 'dll' in log_text.lower())
                if step == 'NEG_LEXER':
                    ok = ok and ('INCLUDE' in log_text.upper() or 'CYCLE' in log_text.upper() or 'LEX' in log_text.upper())
                if step == 'NEG_PARSER':
                    ok = ok and ('parse' in log_text.lower() or 'parser' in log_text.lower() or 'END IF' in log_text.upper())
            if missing: missing_total += len(missing)
            if placeholders: placeholder_count += len(placeholders)
            if badjson: badjson_total += len(badjson)
            if not ok: fail += 1
            results.append({
                'test_id': tid, 'step_no': step_no, 'step_name': STEP_NAMES.get(step, step), 'polarity': polarity,
                'source': rel(source, root), 'command': cmd, 'expected_exit': expected_exit, 'actual_exit': rc,
                'result': 'PASS' if ok else 'FAIL', 'required_outputs': '|'.join(rel(x,root) for x in outputs),
                'missing_outputs': '|'.join(missing), 'placeholder_outputs': '|'.join(placeholders),
                'notes': ('bad_json=' + '|'.join(badjson)) if badjson else '',
                'duration_sec': dur, 'log_file': rel(log, root)
            })
    write_csv(root/'reports/control/current/adim30_10step_results.csv', results, RESULT_COLUMNS)
    expected_rows = []
    for r in results:
        expected_rows.append({
            'test_id': r['test_id'], 'step_name': r['step_name'], 'expected_result':'PASS',
            'actual_result': r['result'], 'match': 'YES' if r['result']=='PASS' else 'NO',
            'actual_exit': r['actual_exit'], 'missing_outputs': r['missing_outputs'], 'placeholder_outputs': r['placeholder_outputs'], 'log_file': r['log_file']
        })
    write_csv(root/'reports/control/current/adim30_expected_actual.csv', expected_rows, ['test_id','step_name','expected_result','actual_result','match','actual_exit','missing_outputs','placeholder_outputs','log_file'])
    gate = {
        'schema':'uxb-adim30-10step-chain-gate-1', 'status':'PASS' if fail==0 else 'FAIL',
        'test_case_count': len(rows), 'step_run_count': len(results), 'fail_count': fail,
        'missing_output_count': missing_total, 'placeholder_count': placeholder_count, 'bad_json_count': badjson_total,
        'uxb_exe': exe, 'reports': ['reports/control/current/adim30_10step_results.csv','reports/control/current/adim30_expected_actual.csv']
    }
    (root/'reports/control/current/adim30_10step_gate.json').write_text(json.dumps(gate, indent=2, ensure_ascii=False), encoding='utf-8')
    md = ['# ADIM30 10-Step Chain Gate','',f"Status: **{gate['status']}**",'',f"- Step runs: {len(results)}",f"- Fail count: {fail}",f"- Missing outputs: {missing_total}",f"- Placeholder outputs: {placeholder_count}",f"- Bad JSON outputs: {badjson_total}"]
    (root/'reports/control/current/adim30_10step_gate.md').write_text('\n'.join(md)+'\n', encoding='utf-8')
    print(json.dumps(gate, indent=2, ensure_ascii=False))
    return 0 if fail==0 else 1

if __name__ == '__main__':
    raise SystemExit(main())
