#!/usr/bin/env python3
"""uXBasic required validation-test manifest gate."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

REQUIRED = [
    ('enum_to_x64_ast', 'tests/validation/enum_to_x64_ast.bas', 'ENUM parser/AST/semantic -> x64 AST route'),
    ('enum_to_mir_x64', 'tests/validation/enum_to_mir_x64.bas', 'ENUM semantic -> MIR -> x64 route'),
    ('enum_to_js', 'tests/validation/enum_to_js.bas', 'ENUM semantic -> JS route'),
    ('numeric_literals_bigint', 'tests/validation/numeric_literals_bigint.bas', 'numeric literal prefixes and BIGINT recovery'),
    # S-754: the four programs are run and value-checked on five routes; a negative case is required too.
    ('enum_implicit_assign_reject', 'tests/validation/enum_implicit_assign_reject.bas', 'negative: nominal ENUM needs an explicit cast'),
    ('validation_runner', 'tests/validation/run_validation_tests.ps1', 'runs every program above on AST/MIR/AST-x64/MIR-x64/JS'),
]

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default='src')
    ap.add_argument('--out-json', default='dist/validation_required_tests_check.json')
    ap.add_argument('--out-csv', default='dist/validation_required_tests_check.csv')
    args = ap.parse_args()
    root = Path(args.src).resolve()
    rows = []
    missing = []
    # S-754: the paths are repository-relative (tests/ sits next to src/); --src names
    # the src folder, so its parent is tried first.  The old layout (tests under src)
    # is still accepted.
    for name, rel, purpose in REQUIRED:
        path = root.parent / rel
        if not path.exists():
            path = root / rel
        ok = path.exists() and path.is_file() and path.read_text(encoding='utf-8', errors='ignore').strip() != ''
        row = {'name': name, 'path': rel, 'purpose': purpose, 'status': 'PASS' if ok else 'FAIL'}
        rows.append(row)
        if not ok:
            missing.append(row)
    result = {
        'schema': 'uxb.validation_required_tests.v1',
        'status': 'PASS' if not missing else 'FAIL',
        'code': '' if not missing else 'UXB_REQUIRED_VALIDATION_TEST_MISSING',
        'required_count': len(REQUIRED),
        'missing_count': len(missing),
        'tests': rows,
    }
    out_json = Path(args.out_json); out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    out_csv = Path(args.out_csv); out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open('w', encoding='utf-8', newline='') as f:
        f.write('name,path,status,purpose\n')
        for r in rows:
            purpose = r['purpose'].replace('"','""')
            f.write(f'{r["name"]},{r["path"]},{r["status"]},"{purpose}"\n')
    return 0 if result['status'] == 'PASS' else 1

if __name__ == '__main__':
    raise SystemExit(main())
