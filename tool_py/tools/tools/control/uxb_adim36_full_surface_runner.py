#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ADIM36 full surface/library stress runner.

Runs the same 10-step chain model as ADIM30, but with a larger plan and stronger
negative tests. It does not generate placeholder artifacts.
"""
from __future__ import annotations
import argparse, csv, json, os, subprocess, time
from pathlib import Path
from typing import Dict, List, Any, Tuple

TOOLS_DIR = Path(__file__).resolve().parents[1]
if str(TOOLS_DIR) not in os.sys.path:
    os.sys.path.insert(0, str(TOOLS_DIR))
try:
    from report_current_archive import archive_reports_current
except Exception:
    archive_reports_current = None

PLACEHOLDER_MARKERS = ['GENERATED_PLACEHOLDER','placeholder artifact','uxb-placeholder-artifact-1']
RESULT_COLUMNS = ['test_id','category','step_no','step_name','polarity','source','command','expected_exit','actual_exit','result','required_outputs','missing_outputs','placeholder_outputs','notes','duration_sec','log_file']
STEP_NAMES = {
 'LEX':'01_LEXER','PAR':'02_PARSER','AST':'03_AST_CONTRACT','SEM':'04_SEMANTIC_TYPE_LAYOUT','MIR':'05_MIR_LOWER','VERIFY':'06_MIR_VERIFY','INTERP_AST':'07A_INTERPRETER_AST','INTERP_MIR':'07B_INTERPRETER_MIR','X64':'08_X64_BACKEND','JS':'09A_JS_BACKEND','WAT':'09B_WAT_BACKEND','BROWSER':'09C_BROWSER_BACKEND','EXPECTED':'10_EXPECTED_ACTUAL',
 'NEG_PARSER':'NEG_PARSER','NEG_SEM':'NEG_SEMANTIC','NEG_NATIVE_JS':'NEG_NATIVE_JS','NEG_NATIVE_WASM':'NEG_NATIVE_WASM','NEG_LEXER':'NEG_LEXER','NEG_PREPROCESSOR':'NEG_PREPROCESSOR'
}

def adim44_eval_expected_exit(expected_exit: int, actual_exit: int, polarity: str) -> tuple[bool,str]:
    pol = (polarity or '').strip().lower()
    expected = expected_exit
    if pol == 'negative' and expected == 0:
        expected = 1
    if expected != 0:
        if actual_exit == 0:
            return False, 'ADIM44_NEGATIVE_FAIL_CLOSE: negative test unexpectedly passed'
        return True, ''
    return (actual_exit == 0), ''

def find_root(start: Path) -> Path:
    p=start.resolve()
    for c in [p]+list(p.parents):
        if (c/'src').is_dir() and (c/'compiler').is_dir(): return c
        if (c/'uxb'/'src').is_dir(): return c/'uxb'
    raise SystemExit('uXBasic root not found')

def read_csv(path: Path) -> List[Dict[str,str]]:
    with path.open('r',encoding='utf-8-sig',errors='ignore',newline='') as f: return list(csv.DictReader(f))

def write_csv(path: Path, rows: List[Dict[str,Any]], cols: List[str]) -> None:
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.tmp')
    with tmp.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore'); w.writeheader()
        for r in rows: w.writerow({k:r.get(k,'') for k in cols})
    tmp.replace(path)

def resolve_exe(root: Path, requested: str) -> str:
    if requested: return requested
    for c in [root/'compiler'/'wrappers'/'uxb_main_wrapper_64.exe',root/'build'/'uxb_main_64.exe',root/'uxb_main_64.exe']:
        if c.exists(): return str(c)
    return 'uxb_main_64.exe'

def q(s: str) -> str: return '"'+s.replace('"','\\"')+'"'
def rel(p: Path, root: Path) -> str:
    try: return str(p.relative_to(root)).replace('\\','/')
    except Exception: return str(p).replace('\\','/')

def run_cmd(root: Path, cmd: str, log_path: Path, timeout: int) -> int:
    log_path.parent.mkdir(parents=True,exist_ok=True)
    try:
        proc=subprocess.run(cmd,cwd=str(root),shell=True,capture_output=True,text=True,timeout=timeout,errors='replace')
        out=(proc.stdout or '') + ('\n' if proc.stdout and proc.stderr else '') + (proc.stderr or '')
        log_path.write_text(out,encoding='utf-8',errors='ignore')
        return proc.returncode
    except subprocess.TimeoutExpired as exc:
        log_path.write_text(str((exc.stdout or '')+'\n'+(exc.stderr or '')+f'\nTIMEOUT after {timeout}s'),encoding='utf-8',errors='ignore')
        return -777
    except Exception as exc:
        log_path.write_text('RUNNER_EXCEPTION: '+str(exc),encoding='utf-8',errors='ignore')
        return -999

def file_placeholder(path: Path) -> bool:
    if not path.exists() or path.is_dir(): return False
    try: txt=path.read_text(encoding='utf-8',errors='ignore')[:8192]
    except Exception: return False
    return any(m in txt for m in PLACEHOLDER_MARKERS)

def json_ok(path: Path) -> bool:
    if path.suffix.lower()!='.json': return True
    try: json.loads(path.read_text(encoding='utf-8',errors='ignore')); return True
    except Exception: return False

def check_outputs(root: Path, outputs: List[Path]) -> Tuple[List[str],List[str],List[str]]:
    missing=[]; placeholders=[]; badjson=[]
    for p in outputs:
        if not p.exists() or p.stat().st_size==0:
            missing.append(rel(p,root)); continue
        if file_placeholder(p): placeholders.append(rel(p,root))
        if not json_ok(p): badjson.append(rel(p,root))
    return missing, placeholders, badjson

def specs(root: Path, exe: str, source: Path, outdir: Path) -> Dict[str,Tuple[str,List[Path],int]]:
    s=q(rel(source,root)); e=q(exe); r=lambda n: outdir/n
    return {
      'LEX': (f'{e} {s} --tokens-json-out {q(rel(r("01_tokens.json"),root))} --lexer-diagnostics-json-out {q(rel(r("01_lexer_diagnostics.json"),root))} --preprocessed-out {q(rel(r("01_preprocessed.bas"),root))}', [r('01_tokens.json'),r('01_lexer_diagnostics.json'),r('01_preprocessed.bas')], 0),
      'PAR': (f'{e} {s} --ast-json-out {q(rel(r("02_ast.json"),root))} --parser-diagnostics-json-out {q(rel(r("02_parser_diagnostics.json"),root))}', [r('02_ast.json'),r('02_parser_diagnostics.json')], 0),
      'AST': (f'{e} {s} --ast-contract-check --ast-json-out {q(rel(r("03_ast.json"),root))} --ast-contract-json-out {q(rel(r("03_ast_contract.json"),root))}', [r('03_ast.json'),r('03_ast_contract.json')], 0),
      'SEM': (f'{e} {s} --semantic --symbol-table-json-out {q(rel(r("04_symbol_table.json"),root))} --type-table-json-out {q(rel(r("04_type_table.json"),root))} --layout-report-json-out {q(rel(r("04_layout_report.json"),root))} --hir-inventory-json-out {q(rel(r("04_hir_inventory.json"),root))} --semantic-diagnostics-json-out {q(rel(r("04_semantic_diagnostics.json"),root))}', [r('04_symbol_table.json'),r('04_type_table.json'),r('04_layout_report.json'),r('04_hir_inventory.json'),r('04_semantic_diagnostics.json')], 0),
      'MIR': (f'{e} {s} --semantic --mir-json-out {q(rel(r("05_mir.json"),root))} --mir-opt-report-json-out {q(rel(r("05_mir_opt_report.json"),root))}', [r('05_mir.json'),r('05_mir_opt_report.json')], 0),
      'VERIFY': (f'{e} {s} --semantic --mir-verify --mir-verify-json-out {q(rel(r("06_mir_verify.json"),root))}', [r('06_mir_verify.json')], 0),
      'INTERP_AST': (f'{e} {s} --execmem --interpreter-backend AST --console-mode CAPTURE --program-output-out {q(rel(r("07a_stdout.txt"),root))} --program-output-json-out {q(rel(r("07a_output.json"),root))} --artifact-report-json-out {q(rel(r("07a_run_report.json"),root))}', [r('07a_stdout.txt'),r('07a_output.json'),r('07a_run_report.json')], 0),
      'INTERP_MIR': (f'{e} {s} --execmem --interpreter-backend MIR --console-mode CAPTURE --program-output-out {q(rel(r("07b_stdout.txt"),root))} --program-output-json-out {q(rel(r("07b_output.json"),root))} --artifact-report-json-out {q(rel(r("07b_run_report.json"),root))}', [r('07b_stdout.txt'),r('07b_output.json'),r('07b_run_report.json')], 0),
      'X64': (f'{e} {s} --semantic --emit-x64-nasm --emit-x64-nasm-out {q(rel(r("08_program_x64.asm"),root))} --x64-codegen-policy-json-out {q(rel(r("08_x64_policy.json"),root))}', [r('08_program_x64.asm'),r('08_x64_policy.json')], 0),
      'JS': (f'{e} {s} --semantic --emit-js --js-out {q(rel(r("09a_program.js"),root))} --backend-report-json-out {q(rel(r("09a_js_report.json"),root))}', [r('09a_program.js'),r('09a_js_report.json')], 0),
      'WAT': (f'{e} {s} --semantic --emit-wat --wat-out {q(rel(r("09b_program.wat"),root))} --backend-report-json-out {q(rel(r("09b_wat_report.json"),root))}', [r('09b_program.wat'),r('09b_wat_report.json')], 0),
      'BROWSER': (f'{e} {s} --semantic --target-browser --js-out {q(rel(r("09c_program.js"),root))} --html-out {q(rel(r("09c_index.html"),root))} --manifest-out {q(rel(r("09c_manifest.json"),root))} --backend-report-json-out {q(rel(r("09c_browser_report.json"),root))}', [r('09c_program.js'),r('09c_index.html'),r('09c_manifest.json'),r('09c_browser_report.json')], 0),
      'NEG_PARSER': (f'{e} {s} --ast-json-out {q(rel(r("neg_ast.json"),root))} --parser-diagnostics-json-out {q(rel(r("neg_parser_diagnostics.json"),root))}', [r('neg_parser_diagnostics.json')], 1),
      'NEG_SEM': (f'{e} {s} --semantic --semantic-diagnostics-json-out {q(rel(r("neg_semantic_diagnostics.json"),root))}', [r('neg_semantic_diagnostics.json')], 1),
      'NEG_NATIVE_JS': (f'{e} {s} --semantic --emit-js --js-out {q(rel(r("neg_native.js"),root))} --backend-report-json-out {q(rel(r("neg_native_js_report.json"),root))}', [r('neg_native_js_report.json')], 1),
      'NEG_NATIVE_WASM': (f'{e} {s} --semantic --emit-wat --wat-out {q(rel(r("neg_native.wat"),root))} --backend-report-json-out {q(rel(r("neg_native_wasm_report.json"),root))}', [r('neg_native_wasm_report.json')], 1),
      'NEG_LEXER': (f'{e} {s} --tokens-json-out {q(rel(r("neg_tokens.json"),root))} --lexer-diagnostics-json-out {q(rel(r("neg_lexer_diagnostics.json"),root))}', [r('neg_lexer_diagnostics.json')], 1),
      'NEG_PREPROCESSOR': (f'{e} {s} --tokens-json-out {q(rel(r("neg_pp_tokens.json"),root))} --lexer-diagnostics-json-out {q(rel(r("neg_pp_diagnostics.json"),root))}', [r('neg_pp_diagnostics.json')], 1),
    }

def expand(chain: str) -> List[str]:
    c=(chain or '').upper().strip()
    presets={
      'ALL':['LEX','PAR','AST','SEM','MIR','VERIFY','INTERP_AST','INTERP_MIR','X64','JS','WAT','BROWSER'],
      'CORE':['LEX','PAR','AST','SEM','MIR','VERIFY'],
      'NATIVE':['LEX','PAR','AST','SEM','MIR','VERIFY','X64'],
      'WEB':['LEX','PAR','AST','SEM','MIR','VERIFY','JS','WAT','BROWSER'],
      'INTERP':['LEX','PAR','AST','SEM','MIR','VERIFY','INTERP_AST','INTERP_MIR'],
      'NATIVE_ONLY_WEB_NEG':['NEG_NATIVE_JS','NEG_NATIVE_WASM'],
    }
    if c in presets: return presets[c]
    out=[]
    for part in c.split(','):
        part=part.strip()
        if part in presets: out += presets[part]
        elif part: out.append(part)
    return out

def inventory(root: Path) -> List[Dict[str,str]]:
    symbols=['BIGINIT','BIGI','BIGINT','BIGF','BIGD','BALL','PEEK','POKE','SADD','VARPTR','IMPORT','CALL_DLL_STMT','CALL_API_STMT','PRINT_FILE_STMT','SQRT','SQR','PARALEL','PARALLEL']
    rows=[]
    for sym in symbols:
        occ=0; files=[]
        for f in (root/'src').rglob('*'):
            if not f.is_file(): continue
            if f.suffix.lower() not in ['.fbs','.bas','.bi','.c','.h','.cpp','.asm','.ps1','.bat','.py','.csv','.md','.json']: continue
            try: txt=f.read_text(encoding='utf-8',errors='ignore').upper()
            except Exception: continue
            if sym in txt:
                occ += txt.count(sym)
                if len(files)<10: files.append(rel(f,root))
        rows.append({'symbol':sym,'occurrences':occ,'sample_files':' | '.join(files)})
    return rows

def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument('--root',default='.')
    ap.add_argument('--plan',default='tests/adim36_full_surface/expected/adim36_full_surface_plan.csv')
    ap.add_argument('--out-dir',default='reports/current/adim36_full_surface_chain')
    ap.add_argument('--uxb-exe',default='')
    ap.add_argument('--timeout',type=int,default=90)
    ap.add_argument('--max-tests',type=int,default=0)
    args=ap.parse_args(); root=find_root(Path(args.root)); exe=resolve_exe(root,args.uxb_exe)
    rows=read_csv(root/args.plan)
    if args.max_tests>0: rows=rows[:args.max_tests]
    out_root=root/args.out_dir
    if archive_reports_current is not None:
        archive_reports_current(root, "adim36_full_surface_runner", clear_current=False)
    out_root.mkdir(parents=True,exist_ok=True)
    results=[]; fail=missing_total=placeholder_total=badjson_total=0
    for row in rows:
        tid=row.get('test_id','TEST'); cat=row.get('category',''); src=root/row.get('source','')
        for idx,step in enumerate(expand(row.get('chain','CORE')),1):
            outdir=out_root/tid/step; sp=specs(root,exe,src,outdir)
            if step not in sp:
                results.append({'test_id':tid,'category':cat,'step_no':idx,'step_name':step,'polarity':row.get('polarity',''),'source':rel(src,root),'command':'','expected_exit':'','actual_exit':'','result':'FAIL','required_outputs':'','missing_outputs':'','placeholder_outputs':'','notes':'unknown step','duration_sec':0,'log_file':''}); fail+=1; continue
            cmd,outputs,expected=sp[step]
            log=outdir/'run.log'; t0=time.time(); rc=run_cmd(root,cmd,log,args.timeout); dur=round(time.time()-t0,3)
            if expected==0:
                missing,placeholders,badjson=check_outputs(root,outputs)
                ok=(rc==0 and not missing and not placeholders and not badjson)
                note = 'bad_json='+'|'.join(badjson) if badjson else ''
            else:
                missing=[]; placeholders=[]; badjson=[]
                txt=log.read_text(encoding='utf-8',errors='ignore') if log.exists() else ''
                ok,note = adim44_eval_expected_exit(expected, rc, row.get('polarity',''))
                if step in ('NEG_NATIVE_JS','NEG_NATIVE_WASM'):
                    ok=ok and any(x in txt.upper() for x in ['NATIVE','DLL','API','IMPORT','UNSUPPORTED','REQUIRES'])
                if step=='NEG_SEM':
                    ok=ok and any(x in txt.upper() for x in ['SEMANTIC','TYPE','UNKNOWN','ERROR','FAIL'])
                if step=='NEG_PREPROCESSOR':
                    ok=ok and any(x in txt.upper() for x in ['META','PREPROCESS','UNKNOWN','ASSERT','SAFE','PATH','ERROR','FAIL'])
                if ok and note.startswith('ADIM44_NEGATIVE_FAIL_CLOSE'):
                    note = ''
            missing_total += len(missing); placeholder_total += len(placeholders); badjson_total += len(badjson)
            if not ok: fail += 1
            results.append({'test_id':tid,'category':cat,'step_no':idx,'step_name':STEP_NAMES.get(step,step),'polarity':row.get('polarity',''),'source':rel(src,root),'command':cmd,'expected_exit':expected,'actual_exit':rc,'result':'PASS' if ok else 'FAIL','required_outputs':'|'.join(rel(o,root) for o in outputs),'missing_outputs':'|'.join(missing),'placeholder_outputs':'|'.join(placeholders),'notes':note,'duration_sec':dur,'log_file':rel(log,root)})
    cur=root/'reports'/'current'/'adim36_summary'; cur.mkdir(parents=True,exist_ok=True)
    write_csv(cur/'adim36_full_surface_results.csv',results,RESULT_COLUMNS)
    expected_rows=[{'test_id':r['test_id'],'category':r['category'],'step_name':r['step_name'],'expected_result':'PASS','actual_result':r['result'],'match':'YES' if r['result']=='PASS' else 'NO','actual_exit':r['actual_exit'],'missing_outputs':r['missing_outputs'],'placeholder_outputs':r['placeholder_outputs'],'log_file':r['log_file']} for r in results]
    write_csv(cur/'adim36_expected_actual.csv',expected_rows,['test_id','category','step_name','expected_result','actual_result','match','actual_exit','missing_outputs','placeholder_outputs','log_file'])
    inv=inventory(root); write_csv(cur/'adim36_source_inventory.csv',inv,['symbol','occurrences','sample_files'])
    first_fails=[r for r in results if r['result']=='FAIL'][:40]
    lines=[]
    for r in first_fails:
        lines.append(f"## {r['test_id']} / {r['step_name']} / {r['source']}")
        lines.append(f"log: {r['log_file']}")
        lp=root/r['log_file'] if r['log_file'] else None
        if lp and lp.exists(): lines.append(lp.read_text(encoding='utf-8',errors='ignore')[:2000])
        lines.append('')
    (cur/'adim36_first_fail_logs.txt').write_text('\n'.join(lines),encoding='utf-8')
    summary=f"""# ADIM36 10 Chain Summary\n\nStatus: {'PASS' if fail==0 else 'FAIL'}\n\n- Tests: {len(rows)}\n- Step runs: {len(results)}\n- Fail count: {fail}\n- Missing outputs: {missing_total}\n- Placeholder outputs: {placeholder_total}\n- Bad JSON outputs: {badjson_total}\n\nThis suite intentionally expands negative coverage and may expose unsupported surfaces.\n"""
    (cur/'adim36_10_chain_summary.md').write_text(summary,encoding='utf-8')
    gate={'schema':'uxb-adim36-full-surface-library-gate-1','status':'PASS' if fail==0 else 'FAIL','test_case_count':len(rows),'step_run_count':len(results),'fail_count':fail,'missing_output_count':missing_total,'placeholder_count':placeholder_total,'bad_json_count':badjson_total,'uxb_exe':exe,'reports':['reports/current/adim36_summary/adim36_full_surface_results.csv','reports/current/adim36_summary/adim36_expected_actual.csv','reports/current/adim36_summary/adim36_source_inventory.csv','reports/current/adim36_summary/adim36_first_fail_logs.txt']}
    (cur/'adim36_full_surface_gate.json').write_text(json.dumps(gate,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(gate,indent=2,ensure_ascii=False))
    return 0 if fail==0 else 1
if __name__=='__main__': raise SystemExit(main())
