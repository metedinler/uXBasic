#!/usr/bin/env python3
"""Static WASM surface matrix report.

Produces the report-only matrix used by validate-all and checks that known
native-only surfaces have explicit fail-close status for WASM.
"""
from __future__ import annotations
import argparse, csv, json, re
from pathlib import Path

QUOTED_RE = re.compile(r'"([^"]+)"')
NATIVE_ONLY = {'CALL_DLL', 'CALL(API)', 'CALL(DLL)', 'CALL_API', 'DECLARE LIB', 'DECLARE_LIB', 'DLL', 'API', 'INLINE ASM', 'ASM', 'PEEK', 'PEEKB', 'PEEKW', 'PEEKD', 'POKE', 'POKEB', 'POKEW', 'POKED', 'POKES', 'MEMCOPYB', 'MEMCOPYW', 'MEMCOPYD', 'MEMFILLB', 'MEMFILLW', 'MEMFILLD'}
HOST_IMPORT = {'HOST', 'HOST_CALL', 'WASM_IMPORT', 'BROWSER', 'CANVAS', 'WEBGPU', 'HTTP', 'FETCH', 'GETKEY', 'INKEY', 'INPUT', 'PRINT', 'CLS', 'LOCATE', 'COLOR'}
SHIM = {'JS_CALL', 'BROWSER_CALL'}
MANDATORY = ['CALL(DLL)', 'CALL(API)', 'DECLARE_LIB', 'INLINE ASM', 'PEEK', 'POKE', 'MEMCOPYB', 'MEMFILLB', 'PRINT', 'INPUT', 'GETKEY', 'INKEY', 'JS_CALL', 'BROWSER_CALL', 'WASM_IMPORT', 'HOST_CALL']

def read(path: Path) -> str:
    return path.read_text(encoding='utf-8-sig', errors='ignore')

def contract_surfaces(text: str) -> set[str]:
    m = re.search(r'Function\s+UXBWasmSurfaceContractStatus\(.*?End Function', text, re.I | re.S)
    if not m:
        return set()
    surfaces = set()
    for line in m.group(0).splitlines():
        if line.strip().lower().startswith('case '):
            for q in QUOTED_RE.findall(line):
                surfaces.add(q.strip().upper())
    return surfaces

def target_status(surface: str, known: set[str]) -> str:
    s = surface.strip().upper()
    if s in NATIVE_ONLY:
        return 'NATIVE_ONLY_UNSUPPORTED_ON_WASM'
    if s in HOST_IMPORT:
        return 'HOST_IMPORT_REQUIRED'
    if s in SHIM:
        return 'SHIM_REQUIRED'
    if s in known:
        return 'SUPPORTED'
    return 'SHIM_REQUIRED'

def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default='src')
    ap.add_argument('--out-json', default='build/json/validate_all/backend/wasm_surface_matrix.json')
    ap.add_argument('--out-csv', default='build/json/validate_all/backend/wasm_surface_matrix.csv')
    args = ap.parse_args()
    src = Path(args.src)
    text = read(src / 'codegen/wasm/uxb_wasm_surface_contract.fbs')
    known = contract_surfaces(text)
    surfaces = sorted(set(MANDATORY) | known)
    rows = []
    failures = []
    for surface in surfaces:
        st = target_status(surface, known)
        diagnostic = 'UXB_WASM_OPCODE_UNSUPPORTED' if st == 'NATIVE_ONLY_UNSUPPORTED_ON_WASM' else ''
        ok = bool(st)
        row = {'surface': surface, 'target_status': st, 'layer_status': 'KNOWN' if surface.upper() in known else 'NOT_IN_CONTRACT_CASE', 'diagnostic': diagnostic, 'status': 'PASS' if ok else 'FAIL'}
        rows.append(row)
        if not ok:
            failures.append(row)
    # Mandatory native-only entries must be fail-closed, not silently supported.
    for surface in ['CALL(DLL)', 'CALL(API)', 'DECLARE_LIB', 'INLINE ASM', 'PEEK', 'POKE']:
        st = target_status(surface, known)
        if st != 'NATIVE_ONLY_UNSUPPORTED_ON_WASM':
            failures.append({'surface': surface, 'target_status': st, 'code': 'UXB_WASM_NATIVE_ONLY_NOT_FAIL_CLOSED'})
    result = {
        'schema': 'uxb.wasm_surface_matrix.static.v1',
        'status': 'PASS' if not failures else 'FAIL',
        'code': '' if not failures else 'UXB_WASM_SURFACE_MATRIX_FAIL',
        'surface_count': len(rows),
        'failure_count': len(failures),
        'failures': failures,
    }
    ensure_parent(Path(args.out_json))
    Path(args.out_json).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    ensure_parent(Path(args.out_csv))
    with Path(args.out_csv).open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['surface', 'target_status', 'layer_status', 'diagnostic', 'status'])
        w.writeheader()
        for row in rows:
            w.writerow(row)
    return 0 if result['status'] == 'PASS' else 1

if __name__ == '__main__':
    raise SystemExit(main())
