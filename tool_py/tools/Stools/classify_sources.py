#!/usr/bin/env python3
"""uXBasic source classification report tool.

Report-only: this tool never moves or deletes files. It classifies source files
so the user can decide what to retire later.
"""
from __future__ import annotations
import argparse, csv, json, re
from collections import deque
from pathlib import Path

INCLUDE_RE = re.compile(r'^\s*#include\s+(?:once\s+)?["<](.*?)[">]', re.IGNORECASE)
API_RE = re.compile(r'^\s*(Public\s+|Private\s+)?(Function|Sub|Type|Enum|Const)\s+([A-Za-z_][A-Za-z0-9_]*)', re.IGNORECASE)
SOURCE_EXTS = {'.fbs', '.bas', '.bi'}
GENERATED_PARTS = {'tmp', 'generated', 'dist', 'json', '__pycache__'}
RETIRED_PARTS = {'retired'}
LEGACY_PARTS = {'legacy'}
NON_ACTIVE_PARTS = {'docs', 'tests'}
BRIDGE_DIRS = {'build', 'artifacts'}

def norm_rel(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()

def read_text(path: Path) -> str:
    return path.read_text(encoding='utf-8-sig', errors='ignore')

def resolve_include(current: Path, inc: str, root: Path) -> Path | None:
    inc = inc.replace('\\', '/')
    candidates = [current.parent / inc, root / inc]
    for c in candidates:
        if c.exists():
            return c.resolve()
    return None

def build_include_graph(root: Path) -> tuple[set[Path], list[dict], list[dict]]:
    entry = (root / 'main.bas').resolve()
    reachable: set[Path] = set()
    edges: list[dict] = []
    missing: list[dict] = []
    q: deque[Path] = deque([entry])
    while q:
        cur = q.popleft().resolve()
        if cur in reachable or not cur.exists():
            continue
        reachable.add(cur)
        try:
            lines = read_text(cur).splitlines()
        except Exception as exc:
            missing.append({'from': norm_rel(cur, root), 'line': 0, 'include': '<read failed>', 'error': str(exc)})
            continue
        for line_no, line in enumerate(lines, 1):
            m = INCLUDE_RE.match(line)
            if not m:
                continue
            inc = m.group(1).strip()
            target = resolve_include(cur, inc, root)
            if target is None:
                missing.append({'from': norm_rel(cur, root), 'line': line_no, 'include': inc, 'error': 'include target not found'})
                continue
            edges.append({'from': norm_rel(cur, root), 'to': norm_rel(target, root), 'line': line_no, 'include': inc})
            if target.suffix.lower() in SOURCE_EXTS:
                q.append(target)
    return reachable, edges, missing

def classify_file(path: Path, root: Path, reachable: set[Path]) -> tuple[str, str]:
    rel_parts = set(path.resolve().relative_to(root.resolve()).parts)
    rel = norm_rel(path, root)
    if rel_parts & RETIRED_PARTS:
        return 'RETIRED', 'Dosya src/retired agaci altinda; aktif hatta fail sebebi degildir.'
    if rel_parts & GENERATED_PARTS:
        return 'GENERATED', 'Uretilmis/gecici cikti klasoru altinda; kaynak kararina esas aktif dosya sayilmaz.'
    if path.resolve() in reachable:
        first = path.resolve().relative_to(root.resolve()).parts[0]
        if first in BRIDGE_DIRS or rel.endswith('_bundle.fbs') or 'bridge' in path.name.lower():
            return 'BRIDGE', 'main.bas include grafiginden erisiliyor ve katman/bundle/bridge gorevi goruyor.'
        return 'ACTIVE', 'main.bas include grafiginden erisiliyor; aktif derleyici kaynagi.'
    if rel_parts & LEGACY_PARTS:
        return 'LEGACY', 'legacy agaci altinda ve aktif include grafiginden erisilmiyor.'
    if rel_parts & NON_ACTIVE_PARTS:
        return 'TO_REVIEW', 'test/belge destek kaynagi; aktif derleyici include grafiginde degil.'
    return 'TO_REVIEW', 'Aktif include grafiginden erisilmiyor; emekli/bridge/aktif karari icin kullanici incelemesi gerekir.'

def collect_public_api(path: Path, root: Path) -> list[dict]:
    rows: list[dict] = []
    try:
        lines = read_text(path).splitlines()
    except Exception:
        return rows
    for line_no, line in enumerate(lines, 1):
        m = API_RE.match(line)
        if m:
            rows.append({
                'file': norm_rel(path, root),
                'line': line_no,
                'kind': m.group(2).upper(),
                'name': m.group(3),
                'visibility': (m.group(1) or '').strip().upper() or 'DEFAULT',
            })
    return rows

def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    ensure_parent(path)
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, '') for k in fieldnames})

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default='src')
    ap.add_argument('--out-json', default='build/json/validate_all/repo/source_classification.json')
    ap.add_argument('--out-csv', default='build/json/validate_all/repo/source_classification.csv')
    ap.add_argument('--include-graph-csv', default='build/json/validate_all/repo/include_graph.csv')
    ap.add_argument('--retired-candidates-csv', default='build/json/validate_all/repo/retired_candidates.csv')
    ap.add_argument('--active-public-api-csv', default='build/json/validate_all/repo/active_public_api.csv')
    args = ap.parse_args()

    root = Path(args.src).resolve()
    reachable, edges, missing = build_include_graph(root)
    files = sorted([p for p in root.rglob('*') if p.is_file() and p.suffix.lower() in SOURCE_EXTS], key=lambda p: norm_rel(p, root))

    rows: list[dict] = []
    retired_candidates: list[dict] = []
    api_rows: list[dict] = []
    counts: dict[str, int] = {}
    for p in files:
        status, reason = classify_file(p, root, reachable)
        counts[status] = counts.get(status, 0) + 1
        rel = norm_rel(p, root)
        row = {'path': rel, 'classification': status, 'reason': reason, 'reachable': '1' if p.resolve() in reachable else '0'}
        rows.append(row)
        if status in {'LEGACY', 'TO_REVIEW'}:
            retired_candidates.append({'path': rel, 'classification': status, 'reason': reason})
        if p.resolve() in reachable:
            api_rows.extend(collect_public_api(p, root))

    write_csv(Path(args.out_csv), ['path', 'classification', 'reason', 'reachable'], rows)
    write_csv(Path(args.include_graph_csv), ['from', 'to', 'line', 'include'], edges)
    write_csv(Path(args.retired_candidates_csv), ['path', 'classification', 'reason'], retired_candidates)
    write_csv(Path(args.active_public_api_csv), ['file', 'line', 'kind', 'name', 'visibility'], api_rows)

    result = {
        'schema': 'uxb.source_classification.v1',
        'status': 'PASS',
        'code': '',
        'file_count': len(files),
        'reachable_count': len([p for p in files if p.resolve() in reachable]),
        'classification_counts': counts,
        'retired_candidate_count': len(retired_candidates),
        'missing_include_count': len(missing),
        'note': 'Report-only. No file is moved or deleted.',
        'outputs': {
            'source_classification_csv': str(Path(args.out_csv)),
            'include_graph_csv': str(Path(args.include_graph_csv)),
            'retired_candidates_csv': str(Path(args.retired_candidates_csv)),
            'active_public_api_csv': str(Path(args.active_public_api_csv)),
        },
        'missing_includes': missing,
    }
    ensure_parent(Path(args.out_json))
    Path(args.out_json).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
