#!/usr/bin/env python3
from __future__ import annotations
import argparse, csv, json, re
from pathlib import Path

from runtime_handler_existence_check import parse_consts, parse_catalog, service_family

REAL_BY_FAMILY = {
    'CONSOLE': 'runtime/console/runtime_console.fbs',
    'STRING': 'runtime/string/runtime_string.fbs',
    'MEMORY': 'runtime/memory/runtime_memory.fbs',
    'MATH': 'runtime/runtime_service_dispatch.fbs',
    'FILE': 'runtime/file/runtime_file.fbs',
    'FFI': 'runtime/ffi/runtime_ffi.fbs',
    'LIBRARY': 'runtime/library/runtime_library.fbs',
    'EXTFP': 'runtime/library/runtime_library.fbs',
    'BROWSER': 'runtime/browser/runtime_browser_hook.fbs',
    'WASM_BRIDGE': 'runtime/browser/runtime_browser_hook.fbs',
    'HOST': 'runtime/browser/runtime_browser_hook.fbs',
}

def read(path: Path) -> str:
    return path.read_text(encoding='utf-8-sig', errors='ignore') if path.exists() else ''

def service_case_present(src: Path, service_id: str, family: str) -> bool:
    rel = REAL_BY_FAMILY.get(family)
    if not rel:
        return False
    text = read(src / rel)
    return service_id in text

def service_realization(src: Path, row: dict[str, str]) -> tuple[str, str]:
    sid = row['service_id']
    fam = row['family']
    targets = row['targets'].upper()
    if not service_case_present(src, sid, fam):
        return 'FAIL_CLOSE_UNSUPPORTED', 'service has catalog record but no direct dispatch case in runtime family file'
    if fam in {'BROWSER', 'WASM_BRIDGE', 'HOST'}:
        return 'HOST_BRIDGE', 'service is routed to browser/host output event bridge'
    if fam == 'FFI' and sid != 'RT_DLL_LOAD':
        return 'NATIVE_BACKEND_BRIDGE', 'service is intentionally handled by native backend bridge, not interpreter runtime'
    if sid in {'RT_GETKEY', 'RT_INKEY'}:
        return 'DETERMINISTIC_RUNTIME_STUB', 'interpreter runtime returns 0; native/browser targets may bind host keyboard events'
    if fam == 'LIBRARY' or fam == 'EXTFP':
        return 'RUNTIME_BRIDGE', 'service emits runtime/host payload for external library binding'
    return 'REAL_RUNTIME_IMPLEMENTATION', 'service has a concrete dispatch case in runtime source'

def scan_ret_only_x64(src: Path) -> list[dict[str, str]]:
    findings = []
    base = src / 'codegen/x64'
    if not base.exists():
        return findings
    rx = re.compile(r'Function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\([^\n]*?\).*?End\s+Function', re.I | re.S)
    for p in base.rglob('*.fbs'):
        if 'retired' in p.parts:
            continue
        text = read(p)
        for m in rx.finditer(text):
            body = m.group(0)
            emit_lines = re.findall(r'X64EmitText\s+[^,]+,\s*"\s*([^"\r\n]+)"', body, re.I)
            normalized = [x.strip().lower() for x in emit_lines]
            interesting = [x for x in normalized if x and not x.startswith(';')]
            if interesting in (['ret'], ['xor rax, rax', 'ret'], ['xor eax, eax', 'ret']):
                findings.append({'file': p.relative_to(src).as_posix(), 'function': m.group(1), 'pattern': ';'.join(interesting)})
    return findings

def run(src: Path) -> dict:
    rows = []
    catalog = parse_catalog(src, parse_consts(src))
    deterministic_count = 0
    fail_close_count = 0
    for r in catalog:
        status, note = service_realization(src, r)
        if status == 'DETERMINISTIC_RUNTIME_STUB':
            deterministic_count += 1
        if status == 'FAIL_CLOSE_UNSUPPORTED':
            fail_close_count += 1
        rows.append({**r, 'realization_status': status, 'notes': note})
    ret_only = scan_ret_only_x64(src)
    return {
        'schema': 'uxb.runtime_dummy_services_report.v1',
        'status': 'PASS' if fail_close_count == 0 else 'WARN',
        'service_count': len(rows),
        'dummy_count': deterministic_count,
        'fail_close_count': fail_close_count,
        'x64_ret_only_helper_count': len(ret_only),
        'rows': rows,
        'x64_ret_only_helpers': ret_only,
    }

def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ['service_id','family','handler','signature','targets','realization_status','notes']
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, '') for k in fields})

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default='src')
    ap.add_argument('--out-json', default='json/validate_all/runtime/runtime_dummy_services_report.json')
    ap.add_argument('--out-csv', default='json/validate_all/runtime/runtime_dummy_services_report.csv')
    args = ap.parse_args()
    result = run(Path(args.src))
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    write_csv(Path(args.out_csv), result['rows'])
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
