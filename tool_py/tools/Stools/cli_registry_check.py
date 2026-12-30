#!/usr/bin/env python3
# uXBasic CLI registry consistency gate.
# It checks literal HasArg/GetArgValue uses against cli_registry_adim41.fbs.

from __future__ import annotations
import argparse
import csv
import json
import re
from pathlib import Path

CALL_RE = re.compile(r'(?:HasArg|GetArgValue)\s*(?:\(\s*)?"([^"]+)"', re.IGNORECASE)
REG_RE = re.compile(r'\.longName\s*=\s*"([^"]+)"', re.IGNORECASE)

SCAN_FILES = [
    'main.bas',
    'build/main_cli_runtime_helpers.fbs',
    'main_program_entry.fbs',
    'main_program_entry_part2.fbs',
    'main_output_contract_bridge.fbs',
]

def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding='utf-8')
    except UnicodeDecodeError:
        return path.read_text(encoding='latin-1')

def collect_used(src: Path) -> dict[str, list[str]]:
    used: dict[str, list[str]] = {}
    for rel in SCAN_FILES:
        p = src / rel
        if not p.exists():
            continue
        text = read_text(p)
        for m in CALL_RE.finditer(text):
            opt = m.group(1).strip()
            if not opt.startswith('-'):
                continue
            used.setdefault(opt, []).append(rel)
    return used

def collect_registry(src: Path) -> set[str]:
    p = src / 'cli' / 'cli_registry_adim41.fbs'
    if not p.exists():
        return set()
    return set(REG_RE.findall(read_text(p)))

def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ['option', 'status', 'sources']
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow(r)

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default='src')
    ap.add_argument('--out-json', default='')
    ap.add_argument('--out-csv', default='')
    args = ap.parse_args()

    src = Path(args.src).resolve()
    used = collect_used(src)
    registry = collect_registry(src)
    rows: list[dict[str, str]] = []
    missing: list[str] = []
    for opt in sorted(used):
        ok = opt in registry
        if not ok:
            missing.append(opt)
        rows.append({'option': opt, 'status': 'OK' if ok else 'MISSING', 'sources': ';'.join(sorted(set(used[opt])))})

    result = {
        'schema_version': 'uxb.cli_registry_check.v1',
        'status': 'PASS' if not missing else 'FAIL',
        'used_option_count': len(used),
        'registry_option_count': len(registry),
        'missing_count': len(missing),
        'missing_options': missing,
    }
    if args.out_json:
        out = Path(args.out_json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    if args.out_csv:
        write_csv(Path(args.out_csv), rows)
    if missing:
        print('UXB_CLI_REGISTRY_MISSING:', ', '.join(missing))
        return 1
    print('UXB_CLI_REGISTRY_CHECK_PASS used=%d registry=%d' % (len(used), len(registry)))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
