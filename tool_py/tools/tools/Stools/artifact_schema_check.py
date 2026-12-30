#!/usr/bin/env python3
"""uXBasic artifact schema/path source gate."""
from __future__ import annotations
import argparse, csv, json, re, sys
from pathlib import Path

JSON_REQUIRED_PATHS = [
 'run_manifest.json','diagnostics/all_diagnostics.json','diagnostics/error_summary.json',
 'frontend/source/original_source.uxb','frontend/preprocess/preprocessed.uxb','frontend/preprocess/preprocess_result.json',
 'frontend/lexer/tokens.json','frontend/lexer/lexer_diagnostics.json','frontend/lexer/lexer_surface_manifest.csv',
 'frontend/parser/ast.json','frontend/parser/parser_diagnostics.json','frontend/parser/surface_contract.json',
 'semantic/symbols.json','semantic/types.json','semantic/layouts.json','semantic/enums.json','semantic/semantic_diagnostics.json',
 'mir/semantic_mir.json','mir/canonical_mir.json','mir/mir_verify_semantic.json','mir/mir_verify_canonical.json','mir/mir_opt_report.json',
 'execution/ast_exec_result.json','execution/mir_exec_result.json','execution/interpreter_compare.json','execution/runtime_trace.json',
 'backend/x64_ast/report.json','backend/x64_mir/report.json','backend/js/report.json','backend/wasm/report.json',
 'backend/backend_matrix.json','live/session_live.json','live/vscode_diagnostics.json',
 'surface/full_surface_lifecycle_matrix.csv','surface/full_surface_lifecycle_matrix.json'
]

BUILD_OUTPUT_PATHS = [
 'asm/x64/output.asm','asm/x64_ast/output.asm','asm/x64_mir/output.asm',
 'web/js/output.js','web/wasm/output.wat','web/browser/index.html','web/browser/manifest.json',
 'exe/x64_build','obj','dll'
]
HEADER_FIELDS = ['schema_version','run_id','source_hash','tool_version','layer_name','status','diagnostics_count','started_at','ended_at']

def read(path: Path) -> str:
    return path.read_text(encoding='utf-8-sig', errors='ignore') if path.exists() else ''

def source_mentions(src: Path, rel: str) -> bool:
    needle = rel.replace('\\','/').lower()
    alt = rel.replace('/','\\').lower()
    for p in src.rglob('*'):
        if p.suffix.lower() not in {'.fbs','.bas','.py','.ps1'} or 'retired' in p.parts:
            continue
        text = read(p).lower()
        if needle in text or alt in text:
            return True
    return False

def scan(src: Path) -> dict:
    findings=[]
    for rel in JSON_REQUIRED_PATHS:
        if not source_mentions(src, rel):
            findings.append({'path': rel, 'code': 'UXB_JSON_PATH_NOT_REFERENCED'})
    for rel in BUILD_OUTPUT_PATHS:
        if not source_mentions(src, rel):
            findings.append({'path': rel, 'code': 'UXB_BUILD_OUTPUT_PATH_NOT_REFERENCED'})
    common = read(src/'common'/'artifact_standard.fbs') + read(src/'main_output_contract_bridge.fbs')
    if '/json' not in common.lower() and 'build/<run_id>/json' not in common.lower():
        findings.append({'path': '<build_json_root>', 'code': 'UXB_BUILD_JSON_ROOT_POLICY_NOT_REFERENCED'})
    common = read(src/'common'/'artifact_standard.fbs') + read(src/'main_output_contract_bridge.fbs')
    for field in HEADER_FIELDS:
        if field.lower() not in common.lower():
            findings.append({'path': '<artifact_header>', 'field': field, 'code': 'UXB_ARTIFACT_HEADER_FIELD_NOT_REFERENCED'})
    return {'schema':'uxb.artifact_schema_check.v1','status':'PASS' if not findings else 'FAIL','finding_count':len(findings),'findings':findings}

def write_csv(path: Path, result: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as f:
        w=csv.DictWriter(f, fieldnames=['code','path','field'])
        w.writeheader()
        for x in result['findings']:
            w.writerow({'code':x.get('code',''),'path':x.get('path',''),'field':x.get('field','')})

def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument('--src', default='src')
    ap.add_argument('--out-json', default='reports/current/artifact_schema_check.json')
    ap.add_argument('--out-csv', default='reports/current/artifact_schema_check.csv')
    ap.add_argument('--mode', default='source')
    args=ap.parse_args()
    result=scan(Path(args.src).resolve())
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    write_csv(Path(args.out_csv), result)
    return 0 if result['status']=='PASS' else 1
if __name__=='__main__':
    sys.exit(main())
