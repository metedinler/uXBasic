#!/usr/bin/env python3
from __future__ import annotations
import argparse, csv, json, re, sys
from pathlib import Path

HANDLER_BY_FAMILY = {
    'CONSOLE': 'UXBRuntimeConsoleDispatch',
    'STRING': 'UXBRuntimeStringDispatch',
    'MATH': 'UXBRuntimeMathDispatch',
    'MEMORY': 'UXBRuntimeMemoryDispatch',
    'FILE': 'UXBRuntimeFileDispatch',
    'FFI': 'UXBRuntimeFfiDispatch',
    'LIBRARY': 'UXBRuntimeLibraryDispatch',
    'EXTFP': 'UXBRuntimeLibraryDispatch',
    'BROWSER': 'UXBRuntimeBrowserDispatch',
    'WASM_BRIDGE': 'UXBRuntimeBrowserDispatch',
    'HOST': 'UXBRuntimeBrowserDispatch',
}

def read(path: Path) -> str:
    return path.read_text(encoding='utf-8-sig', errors='ignore') if path.exists() else ''

def service_family(sid: str) -> str:
    s = sid.upper().strip()
    if s.startswith('RT_STR'): return 'STRING'
    if s.startswith('RT_MATH') or s in {'RT_RANDOMIZE','RT_RND','RT_TIMER'}: return 'MATH'
    if s.startswith('RT_MEM') or s in {'RT_PEEK','RT_POKE'}: return 'MEMORY'
    if s.startswith('RT_FILE'): return 'FILE'
    if 'DLL' in s or 'API' in s or 'INLINE' in s: return 'FFI'
    if s == 'RT_HOST_CALL': return 'HOST'
    if 'BROWSER' in s or 'WEBGPU' in s: return 'BROWSER'
    if 'WASM' in s: return 'WASM_BRIDGE'
    if s == 'RT_LIBRARY_CALL' or any(x in s for x in ['JSON','REGEX','HTTP','LLAMA','LUA','PROLOG','SQLITE','OS','ARCHIVE','AUDIO','CRYPTO','CURL','GRAPHICS','IMAGE','ONNX','SERVER','STRINGX']): return 'LIBRARY'
    if s in {'RT_PRINT','RT_INPUT','RT_CLS','RT_COLOR','RT_LOCATE','RT_GETKEY','RT_INKEY'}: return 'CONSOLE'
    if s == 'RT_EXTFP_CALL': return 'EXTFP'
    return 'DIAGNOSTIC'

def parse_consts(src: Path) -> dict[str, str]:
    text = read(src / 'runtime/services/runtime_service_ids.fbs')
    out = {}
    for name, value in re.findall(r'Const\s+(RT_[A-Z0-9_]+)\s+As\s+String\s*=\s*"([^"]+)"', text, re.I):
        out[name.upper()] = value.upper()
    return out

def parse_catalog(src: Path, consts: dict[str, str]) -> list[dict[str, str]]:
    text = read(src / 'runtime/services/runtime_service_catalog.fbs')
    rows = []
    pat = re.compile(r'UXBRuntimeServiceCatalogAdd\s+cat,\s*([^,\s]+)\s*,\s*"([^"]*)"\s*,\s*"([^"]*)"', re.I)
    for m in pat.finditer(text):
        token = m.group(1).strip().upper()
        sid = consts.get(token, token.strip('"'))
        fam = service_family(sid)
        rows.append({'service_id': sid, 'family': fam, 'handler': HANDLER_BY_FAMILY.get(fam, ''), 'signature': m.group(2), 'targets': m.group(3)})
    return rows

def declared_handlers(src: Path) -> set[str]:
    names = set()
    rx = re.compile(r'^\s*(?:Private\s+|Public\s+)?(?:Declare\s+)?(?:Function|Sub)\s+([A-Za-z_][A-Za-z0-9_]*)\b', re.I | re.M)
    for base in [src / 'runtime', src / 'codegen/x64/runtime']:
        if not base.exists():
            continue
        for p in base.rglob('*.fbs'):
            if 'retired' in p.parts:
                continue
            for m in rx.finditer(read(p)):
                names.add(m.group(1).upper())
    return names

def parse_x64_symbols(src: Path) -> set[str]:
    text = read(src / 'codegen/x64/runtime/x64_runtime_symbols.fbs') + '\n' + read(src / 'codegen/x64/mir_x64_runtime_call_contract.fbs')
    return {m.upper() for m in re.findall(r'"(__uxb_[A-Za-z0-9_]+)"', text)}

def expected_symbol_names(service_id: str) -> set[str]:
    s = service_id.upper()
    mapping = {
        'RT_PRINT': {'__UXB_RT_PRINT_I64','__UXB_RT_PRINT_CSTR'},
        'RT_INPUT': {'__UXB_RT_INPUT_I64'},
        'RT_CLS': {'__UXB_RT_CLS'},
        'RT_COLOR': {'__UXB_RT_COLOR'},
        'RT_LOCATE': {'__UXB_RT_LOCATE'},
        'RT_GETKEY': {'__UXB_RT_GETKEY_I64'},
        'RT_INKEY': {'__UXB_RT_INKEY_I64'},
        'RT_RND': {'__UXB_RT_RND_I64'},
        'RT_TIMER': {'__UXB_RT_TIMER_I64'},
        'RT_RANDOMIZE': {'__UXB_RT_RANDOMIZE'},
        'RT_FILE_OPEN': {'__UXB_RT_FILE_OPEN'},
        'RT_FILE_CLOSE': {'__UXB_RT_FILE_CLOSE'},
        'RT_FILE_READ': {'__UXB_RT_FILE_GET'},
        'RT_FILE_WRITE': {'__UXB_RT_FILE_PUT'},
        'RT_FILE_SEEK': {'__UXB_RT_FILE_SEEK'},
        'RT_FILE_DELETE': {'__UXB_RT_FILE_DELETE'},
        'RT_FILE_EOF': {'__UXB_RT_FILE_EOF'},
        'RT_FILE_LOF': {'__UXB_RT_FILE_LOF'},
        'RT_MEM_COPY': {'__UXB_RT_MEMCOPY'},
        'RT_MEM_FILL': {'__UXB_RT_MEMFILL'},
        'RT_PEEK': {'__UXB_RT_PEEK_I64'},
        'RT_POKE': {'__UXB_RT_POKE_I64'},
        'RT_STR_LEN': {'__UXB_RT_STRLEN'},
        'RT_STR_CONCAT': {'__UXB_RT_STR_CONCAT'},
        'RT_STR_COMPARE': {'__UXB_RT_STR_COMPARE'},
        'RT_STR_LEFT': {'__UXB_RT_LEFT'},
        'RT_STR_RIGHT': {'__UXB_RT_RIGHT'},
        'RT_STR_MID': {'__UXB_RT_MID'},
        'RT_STR_VAL': {'__UXB_RT_VAL_I64'},
        'RT_STR_STR': {'__UXB_RT_STR_I64'},
    }
    return mapping.get(s, set())

def run(src: Path) -> dict:
    consts = parse_consts(src)
    rows = parse_catalog(src, consts)
    handlers = declared_handlers(src)
    x64_symbols = parse_x64_symbols(src)
    out_rows = []
    missing_handler = 0
    for row in rows:
        handler = row['handler']
        handler_status = 'FOUND' if handler.upper() in handlers else 'MISSING'
        if handler_status == 'MISSING':
            missing_handler += 1
        expected = expected_symbol_names(row['service_id']) if 'X64' in row['targets'].upper() else set()
        if expected:
            have = sorted(expected & x64_symbols)
            missing = sorted(expected - x64_symbols)
            sym_status = 'FOUND' if not missing else 'MISSING'
        else:
            have, missing, sym_status = [], [], 'NOT_REQUIRED_OR_BRIDGED'
        out_rows.append({**row, 'handler_status': handler_status, 'x64_symbol_status': sym_status, 'x64_symbols_found': ';'.join(have), 'x64_symbols_missing': ';'.join(missing)})
    return {'schema': 'uxb.runtime_handler_existence_check.v1', 'status': 'PASS' if missing_handler == 0 else 'FAIL', 'missing_handler_count': missing_handler, 'record_count': len(out_rows), 'rows': out_rows}

def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ['service_id','family','handler','handler_status','signature','targets','x64_symbol_status','x64_symbols_found','x64_symbols_missing']
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, '') for k in fields})

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default='src')
    ap.add_argument('--out-json', default='json/validate_all/runtime/runtime_handler_existence_check.json')
    ap.add_argument('--out-csv', default='json/validate_all/runtime/runtime_handler_existence_check.csv')
    args = ap.parse_args()
    result = run(Path(args.src))
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    write_csv(Path(args.out_csv), result['rows'])
    return 0 if result['status'] == 'PASS' else 1

if __name__ == '__main__':
    raise SystemExit(main())
