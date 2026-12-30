#!/usr/bin/env python3
"""Static MIR x64 required opcode route gate.

This Python gate mirrors the FreeBASIC required opcode registry so validate-all
can run without compiling the compiler first.
"""
from __future__ import annotations
import argparse, csv, json, re
from pathlib import Path

CASE_RE = re.compile(r'Case\s+(.+?)(?::|\n)', re.IGNORECASE)
QUOTED_RE = re.compile(r'"([^"]+)"')
RETURN_QUOTED_RE = re.compile(r'Return\s+"([^"]+)"', re.IGNORECASE)

def read(path: Path) -> str:
    return path.read_text(encoding='utf-8-sig', errors='ignore')

def extract_required(registry_text: str) -> list[str]:
    m = re.search(r'Function\s+UXBMIRX64RequiredOpcodeSet\(\).*?End Function', registry_text, re.I | re.S)
    if not m:
        return []
    body = m.group(0)
    parts = []
    for line in body.splitlines():
        if 's =' in line or 's &=' in line:
            parts.extend(QUOTED_RE.findall(line))
    ops = []
    seen = set()
    for chunk in parts:
        for item in chunk.split(','):
            op = item.strip().upper()
            if op and op not in seen:
                seen.add(op)
                ops.append(op)
    return ops

def extract_route_set(cap_text: str) -> set[str]:
    m = re.search(r'Function\s+MIRX64OpcodeHasEmitterRoute\(.*?End Function', cap_text, re.I | re.S)
    if not m:
        return set()
    body = m.group(0)
    routes: set[str] = set()
    for line in body.splitlines():
        s = line.strip()
        if not s.lower().startswith('case '):
            continue
        for q in QUOTED_RE.findall(s):
            routes.add(q.strip().upper())
    return routes

def extract_canonical_map(cap_text: str) -> dict[str, str]:
    m = re.search(r'Function\s+MIRX64CanonicalEmitterOpcode\(.*?End Function', cap_text, re.I | re.S)
    if not m:
        return {}
    body = m.group(0)
    mapping: dict[str, str] = {}
    for line in body.splitlines():
        s = line.strip()
        if not s.lower().startswith('case '):
            continue
        keys = [q.strip().upper() for q in QUOTED_RE.findall(s)]
        ret = RETURN_QUOTED_RE.search(s)
        if ret:
            val = ret.group(1).strip().upper()
            for k in keys:
                mapping[k] = val
        elif 'Return op' in s:
            for k in keys:
                mapping[k] = k
    return mapping

def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default='src')
    ap.add_argument('--out-json', default='build/json/validate_all/backend/mir_x64_required_opcode_gate.json')
    ap.add_argument('--out-csv', default='build/json/validate_all/backend/mir_x64_required_opcode_gate.csv')
    args = ap.parse_args()
    src = Path(args.src)
    registry_path = src / 'codegen/x64/mir_x64_emit_registry_adim13.fbs'
    cap_path = src / 'codegen/x64/mir_x64_capability.fbs'
    registry = read(registry_path)
    cap = read(cap_path)
    required = extract_required(registry)
    routes = extract_route_set(cap)
    cmap = extract_canonical_map(cap)

    rows = []
    failures = []
    for op in required:
        canonical = cmap.get(op, op)
        routable = canonical in routes or op in routes
        status = 'PASS' if routable else 'FAIL'
        code = '' if routable else 'UXB_MIR_X64_OPCODE_EMITTER_MISSING'
        row = {'opcode': op, 'canonical': canonical, 'routable': '1' if routable else '0', 'status': status, 'code': code}
        rows.append(row)
        if not routable:
            failures.append(row)

    result = {
        'schema': 'uxb.mir_x64_required_opcode_gate.static.v1',
        'status': 'PASS' if not failures else 'FAIL',
        'code': '' if not failures else 'UXB_MIR_X64_OPCODE_EMITTER_MISSING',
        'required_count': len(required),
        'failure_count': len(failures),
        'failures': failures,
    }
    ensure_parent(Path(args.out_json))
    Path(args.out_json).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    ensure_parent(Path(args.out_csv))
    with Path(args.out_csv).open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['opcode', 'canonical', 'routable', 'status', 'code'])
        w.writeheader()
        for row in rows:
            w.writerow(row)
    return 0 if result['status'] == 'PASS' else 1

if __name__ == '__main__':
    raise SystemExit(main())
