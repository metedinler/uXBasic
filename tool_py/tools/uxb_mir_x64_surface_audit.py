#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate MIR-x64 keyword/native surface audit from lexer/parser keywords.
This is report-only. Keyword count is extracted from lexer_keyword_table.fbs.
"""
from __future__ import annotations
import csv, json, re
from pathlib import Path
NATIVE_CONTROL=set('IF THEN ELSE ELSEIF END SELECT CASE IS FOR TO STEP NEXT DO LOOP WHILE UNTIL EXIT GOTO GOSUB RETURN CALL SUB FUNCTION MAIN'.split())
NATIVE_DATA=set('DIM REDIM CONST AS TYPE SETSTRINGSIZE DEFINT DEFLNG DEFSNG DEFDBL DEFEXT DEFSTR DEFBYT'.split())
NATIVE_IO=set('PRINT INPUT CLS COLOR LOCATE GETKEY INKEY'.split())
NATIVE_OPS=set('AND OR NOT XOR MOD SHL SHR ROL ROR ABS INT FIX SGN CINT CLNG CSNG CDBL VAL STR ASC CHR LEN LCASE UCASE LTRIM RTRIM MID SPACE SQRT SQR SIN COS TAN ATN LOG EXP RND RANDOMIZE TIMER'.split())
NATIVE_MEM=set('PEEKB PEEKW PEEKD POKE POKEB POKEW POKED POKES MEMCOPYB MEMCOPYW MEMCOPYD MEMFILLB MEMFILLW MEMFILLD VARPTR SADD LPTR OFFSETOF SIZEOF CODEPTR'.split())
COMPILE_NOEMIT=set('PUBLIC PRIVATE PROTECTED RESTRICTED FRIEND READONLY MUTABLE IMMUTABLE STATIC ABSTRACT FINAL SEALED VIRTUAL OVERRIDE PROPERTY OPERATOR CONSTRUCTOR DESTRUCTOR METHOD INTERFACE IMPLEMENTS CLASS NAMESPACE MODULE USING ALIAS INCLUDE DECLARE IMPORT INLINE BYREF BYVAL CDECL STDCALL PTR STRPTR OBJECT STRING BOOLEAN BYTE I8 U8 I16 U16 I32 U32 I64 U64 F32 F64 ARRAY LIST DICT SET EACH IN'.split())
EXTFP=set('F80 F128 BIGF BIGD BALL'.split())
FILEIO=set('OPEN CLOSE GET PUT SEEK LOF EOF'.split())
CONC=set('EVENT THREAD THREAT PARALEL PARALLEL PIPE SLOT ON OFF TRIGGER'.split())
EXC=set('TRY CATCH FINALLY THROW ASSERT'.split())
OOP=set('NEW DELETE MIXIN DECORATOR MAGIC SIHIRLIMETOT'.split())
def repo_root():
    p=Path.cwd().resolve()
    for c in [p]+list(p.parents):
        if (c/'uxb/src/parser/lexer/lexer_keyword_table.fbs').exists(): return c
    raise SystemExit('repo root not found')
def status(k):
    if k in NATIVE_CONTROL: return 'native_controlflow_or_call'
    if k in NATIVE_DATA: return 'native_storage_or_compiletime'
    if k in NATIVE_IO: return 'native_runtime_call'
    if k in NATIVE_OPS: return 'native_builtin_or_integer_op'
    if k in NATIVE_MEM: return 'native_memory_or_builtin'
    if k in COMPILE_NOEMIT: return 'compiletime_no_emit_or_type'
    if k in EXTFP: return 'external_fp_runtime'
    if k in FILEIO: return 'diagnostic_fileio_pending'
    if k in CONC: return 'diagnostic_concurrency_pending'
    if k in EXC: return 'diagnostic_exception_pending'
    if k in OOP: return 'diagnostic_oop_pending'
    return 'diagnostic_native_pending'
def main():
    r=repo_root()
    text=(r/'uxb/src/parser/lexer/lexer_keyword_table.fbs').read_text(encoding='utf-8',errors='ignore')
    keys=sorted(set(m.group(1).upper() for m in re.finditer(r'"([A-Za-z_][A-Za-z0-9_]*)"', text) if len(m.group(1))>1))
    rows=[]; counts={}
    for k in keys:
        st=status(k); counts[st]=counts.get(st,0)+1
        rows.append({'keyword':k,'mir_x64_counterpart_status':st,'has_counterpart':st!='missing'})
    out=r/'uxb/dist'; out.mkdir(parents=True,exist_ok=True)
    data={'schema_version':'uxb-mir-x64-keyword-surface-audit-1','producer':'uXBasiC','keyword_count':len(keys),'status_counts':counts,'keywords':rows}
    (out/'mir_x64_keyword_surface_audit.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')
    with (out/'mir_x64_keyword_surface_audit.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['keyword','mir_x64_counterpart_status','has_counterpart']); w.writeheader(); w.writerows(rows)
    md=['# MIR x64 Keyword Surface Audit','',f'- keyword_count: `{len(keys)}`','']
    for k,v in sorted(counts.items()): md.append(f'- {k}: `{v}`')
    md += ['','| keyword | status |','|---|---|']
    for row in rows: md.append(f"| {row['keyword']} | {row['mir_x64_counterpart_status']} |")
    (out/'mir_x64_keyword_surface_audit.md').write_text('\n'.join(md),encoding='utf-8')
    print('KEYWORD_COUNT='+str(len(keys)))
    print('OUT_JSON=uxb/dist/mir_x64_keyword_surface_audit.json')
    print('OUT_CSV=uxb/dist/mir_x64_keyword_surface_audit.csv')
    print('OUT_MD=uxb/dist/mir_x64_keyword_surface_audit.md')
if __name__=='__main__': raise SystemExit(main())
