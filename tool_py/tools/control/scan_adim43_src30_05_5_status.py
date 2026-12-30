#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, re
from pathlib import Path

def read(p: Path) -> str:
    return p.read_text(encoding='utf-8', errors='ignore') if p.exists() else ''

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default='.')
    ap.add_argument('--out-json', default='reports/control/current/adim43_src_status.json')
    args = ap.parse_args()
    root = Path(args.repo).resolve()
    if (root/'src').exists() and (root/'src/main.bas').exists():
        root = root/'src'
    entry = read(root/'main_program_entry.fbs')
    lex = read(root/'parser/lexer/lexer_preprocess.fbs')
    text = read(root/'runtime/exec/exec_eval_text_helpers.fbs')
    bad = []
    for kw in ['THREAT','PARALLEL','SIHIRLIMETOT']:
        rx = re.compile(r'\b' + re.escape(kw) + r'\b', re.I)
        for p in root.rglob('*'):
            if p.is_file() and p.suffix.lower() in ['.fbs','.bas','.bi'] and rx.search(read(p)):
                bad.append(f'{kw}:{p.relative_to(root)}')
    result = {
        'schema':'uxb-adim43-src-status-1',
        'adim41_files_exist': all((root/p).exists() for p in ['cli/cli_registry_adim41.fbs','cli/cli_output_contract_adim41.fbs','main_cli_bridge_adim41.fbs','main_output_contract_bridge_adim41_ext.fbs']),
        'adim41_in_main':'cli_registry_adim41.fbs' in read(root/'main.bas'),
        'turkish_cli_aliases_present':[x for x in ['--ayikla','--sessiz','--semantik'] if x in entry],
        'plain_include_hook':'LexerIsPlainIncludeLine43' in lex and 'plainIncludeRest43' in lex,
        'enforeach_reserved':'ENDFOREACH' in lex,
        'file_input_line':'Function UxbFileInputLine' in read(root/'runtime/file_io.fbs'),
        'exec_input_line_route':'inputReadLine43' in read(root/'runtime/exec/exec_stmt_io_file.fbs'),
        'ast_text_builtins':{k:(f'Case "{k}"' in text) for k in ['UCASE','LCASE','LEFT','RIGHT','MID','INSTR','TRIM']},
        'type_precision_strip_type_rules':'precisionPos43' in read(root/'type_binding/type_rules.fbs'),
        'type_precision_strip_parser':'precisionPos43' in read(root/'parser/parser/parser_shared.fbs'),
        'biginit_inference':'UXBStep3BigInitReturnType43' in read(root/'type_binding/type_infer_expr.fbs'),
        'wrong_keyword_hits':bad,
    }
    result['ok_basic'] = result['adim41_in_main'] and not result['turkish_cli_aliases_present'] and result['plain_include_hook'] and result['file_input_line'] and result['exec_input_line_route'] and result['biginit_inference'] and not bad
    out = Path(args.out_json)
    if not out.is_absolute():
        out = root.parent/out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result['ok_basic'] else 1
if __name__ == '__main__':
    raise SystemExit(main())
