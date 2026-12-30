#!/usr/bin/env python3
"""uXBasic include graph validation gate.
Fails when an active FreeBASIC source file is not reachable from main.bas through #include once edges.
"""
from __future__ import annotations
import argparse, json, os, re, sys
from pathlib import Path

INCLUDE_RE = re.compile(r'^\s*#include\s+(?:once\s+)?["<](.*?)[">]', re.IGNORECASE)
ACTIVE_EXTS = {'.bas', '.bi', '.fbs'}
EXCLUDED_DIRS = {'retired', 'docs', 'tools', 'tests', 'tmp', 'dist', '__pycache__'}

def norm_rel(p: Path, root: Path) -> str:
    return p.resolve().relative_to(root.resolve()).as_posix()

def is_active(path: Path, root: Path) -> bool:
    if path.suffix.lower() not in ACTIVE_EXTS:
        return False
    rel_parts = set(path.resolve().relative_to(root.resolve()).parts)
    return not bool(rel_parts & EXCLUDED_DIRS)

def resolve_include(current: Path, inc: str, root: Path) -> Path | None:
    inc = inc.replace('\\', '/').replace('\\', '/')
    candidates = [current.parent / inc, root / inc]
    for c in candidates:
        if c.exists():
            return c.resolve()
    return None

def entry_roots(src: Path) -> list[Path]:
    # S-756: the compiler is built from wrappers/uxb_main_wrapper.bas (tools/claude/uxb_build.ps1,
    # build_64.ps1), which includes hooks/uxb_global_noop_hook.fbs and then main.bas; every other
    # wrappers/* file is a declared per-layer bundle entry with its own hook.  Walking from main.bas
    # alone reported those 13 entry files as unreachable.  main.bas stays the first root.
    roots = [src / 'main.bas']
    wrappers = src / 'wrappers'
    if wrappers.is_dir():
        roots += sorted(p for p in wrappers.iterdir() if p.is_file() and p.suffix.lower() in ACTIVE_EXTS)
    return roots

def scan(src: Path) -> dict:
    src = src.resolve()
    roots = entry_roots(src)
    reachable: set[Path] = set()
    missing = []
    edges = []
    stack = list(roots)
    while stack:
        f = stack.pop().resolve()
        if f in reachable or not f.exists():
            continue
        reachable.add(f)
        try:
            lines = f.read_text(encoding='utf-8-sig', errors='ignore').splitlines()
        except Exception as e:
            missing.append({'from': norm_rel(f, src), 'include': '<read failed>', 'error': str(e)})
            continue
        for ln, line in enumerate(lines, 1):
            m = INCLUDE_RE.match(line)
            if not m:
                continue
            inc = m.group(1).strip()
            target = resolve_include(f, inc, src)
            if target is None:
                missing.append({'from': norm_rel(f, src), 'line': ln, 'include': inc, 'code': 'UXB_INCLUDE_GRAPH_MISSING_INCLUDE'})
                continue
            edges.append({'from': norm_rel(f, src), 'to': norm_rel(target, src), 'line': ln})
            if target.suffix.lower() in ACTIVE_EXTS:
                stack.append(target)
    active = {p.resolve() for p in src.rglob('*') if p.is_file() and is_active(p, src)}
    unreachable = sorted(norm_rel(p, src) for p in active - reachable)
    return {
        'schema': 'uxb.include_graph_check.v1',
        'status': 'PASS' if not unreachable and not missing else 'FAIL',
        'code': '' if not unreachable and not missing else 'UXB_INCLUDE_GRAPH_UNREACHABLE_ACTIVE',
        'entry': 'main.bas',
        'entry_roots': [norm_rel(p, src) for p in roots if p.exists()],
        'active_file_count': len(active),
        'reachable_file_count': len(reachable & active),
        'unreachable_count': len(unreachable),
        'missing_include_count': len(missing),
        'unreachable_active_files': unreachable,
        'missing_includes': missing,
        'edge_count': len(edges),
        'edges': edges,
    }

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default='src')
    ap.add_argument('--out-json', default='dist/include_graph_check.json')
    ap.add_argument('--out-csv', default='dist/include_graph_check.csv')
    args = ap.parse_args()
    src = Path(args.src)
    result = scan(src)
    out_json = Path(args.out_json)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    out_csv = Path(args.out_csv)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open('w', encoding='utf-8', newline='') as f:
        f.write('kind,path,detail\n')
        for p in result['unreachable_active_files']:
            f.write(f'unreachable,{p},UXB_INCLUDE_GRAPH_UNREACHABLE_ACTIVE\n')
        for m in result['missing_includes']:
            f.write(f'missing_include,{m.get("from","")},{m.get("include","")}\n')
    return 0 if result['status'] == 'PASS' else 1

if __name__ == '__main__':
    raise SystemExit(main())
