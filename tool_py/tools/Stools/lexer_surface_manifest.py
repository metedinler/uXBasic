#!/usr/bin/env python3
"""uXBasic lexer/preprocessor surface manifest writer.
Produces the canonical lexer surface CSV used by lifecycle gates.
"""
from __future__ import annotations
import argparse, csv, json, re, sys
from pathlib import Path

ROOT_EXCLUDE = {'retired', 'docs', 'dist', 'tmp', '__pycache__'}
SOURCE_EXTS = {'.bas', '.bi', '.fbs', '.py', '.ps1'}
ALIAS_MAP = {
    'NXOR': 'XNOR', 'EQV': 'XNOR', 'EQA': 'XNOR', 'IFF': 'XNOR',
    'ONE': 'TRUE', 'ZERO': 'FALSE',
}
LOGIC16 = {'NAND','NOR','XNOR','NXOR','EQV','EQA','IFF','IMP','CIMP','NIMP','NCIMP','IDA','IDB','NOTA','NOTB'}
CANONICAL_REQUIRED = {'THREAD', 'PARALEL', 'MAGIC'}


def read(path: Path) -> str:
    return path.read_text(encoding='utf-8-sig', errors='ignore') if path.exists() else ''


def is_active_file(path: Path, src: Path) -> bool:
    if path.suffix.lower() not in SOURCE_EXTS:
        return False
    # Repository trees can contain junctions/symlinks to external tool
    # installations (for example FreeBASIC examples).  Those files are not
    # part of the compiler source root; skip them instead of letting
    # pathlib.relative_to() abort the whole surface gate.
    try:
        relative = path.resolve().relative_to(src.resolve())
    except ValueError:
        return False
    parts = set(relative.parts)
    return not bool(parts & ROOT_EXCLUDE)


def forbidden_spellings() -> list[str]:
    # Built without writing the retired spellings as contiguous source text.
    return ['P'+'ARALLEL', 'T'+'HREAT', 'SI'+'HIRLI'+'METOT']


def scan_for_retired_spellings(src: Path) -> list[dict[str, object]]:
    # S-753: a retired spelling becomes live language surface only when the
    # compiler source names it as a quoted keyword string ("WORD" in the lexer
    # table, a parser keyword test, a builtin registry row).  The earlier plain
    # substring scan also matched English comments ("parallel to B/W/D") and
    # runtime identifiers (uxb_parallel_run), i.e. 31 false findings and zero
    # real ones.  A quoted whole word is still caught, in any case.
    bad = set(forbidden_spellings())
    pattern = re.compile(r'"(' + '|'.join(sorted(bad)) + r')"', re.IGNORECASE)
    findings: list[dict[str, object]] = []
    for path in src.rglob('*'):
        if not path.is_file() or not is_active_file(path, src):
            continue
        rel = path.resolve().relative_to(src.resolve()).as_posix()
        for ln, line in enumerate(read(path).splitlines(), 1):
            m = pattern.search(line)
            if m:
                findings.append({'file': rel, 'line': ln, 'word': m.group(1).upper(), 'code': 'UXB_SURFACE_RETIRED_SPELLING_ACTIVE'})
    return findings


def lexer_keywords(src: Path) -> set[str]:
    text = read(src / 'parser' / 'lexer' / 'lexer_keyword_table.fbs')
    out: set[str] = set()
    for m in re.finditer(r'Case\s+([^\n]+)', text, re.I):
        for q in re.findall(r'"([^"]+)"', m.group(1)):
            if q:
                out.add(q.upper())
    return out


def lexer_operators(src: Path) -> set[str]:
    text = read(src / 'parser' / 'lexer' / 'lexer_readers.fbs')
    ops = {q for q in re.findall(r'PushTok\s+st,\s*"OP",\s*"([^"]+)"', text, re.I)}
    # Operators recognized in parser/surface even when assembled from two/three-char variables.
    ops |= {'=', '<>', '<', '<=', '>', '>=', '+', '-', '*', '/', '\\', '%', '^', '&', '|', '~', '!', '@', '.', ',', ':', '(', ')', '[', ']', '++', '--', '+=', '-=', '*=', '/=', '\\=', '%=', '^=', '&=', '|=', '<<', '>>', '<<=', '>>=', '&&', '||', '|>'}
    return ops


def token_kinds(src: Path) -> set[str]:
    text = read(src / 'parser' / 'token_kinds.fbs')
    return {m.group(1).upper() for m in re.finditer(r'TOK_([A-Z0-9_]+)', text, re.I)}


def preprocess_commands(src: Path) -> set[str]:
    text = read(src / 'preprocessor' / 'preprocess_parser.fbs')
    cmds: set[str] = set()
    for m in re.finditer(r'Case\s+([^\n]+)', text, re.I):
        for q in re.findall(r'"([A-Z0-9_]+)"', m.group(1), re.I):
            cmds.add('%%' + q.upper())
    return cmds


def parser_expected(src: Path, item: str) -> str:
    contract = read(src / 'parser' / 'parser' / 'uxb_parser_surface_contract.fbs').upper()
    if item.startswith('%%'):
        return 'PREPROCESS_ONLY'
    if item.upper() in contract or item in lexer_operators(src):
        return 'PARSER_STATUS_EXPECTED'
    return 'PARSER_STATUS_REQUIRED'


def rows(src: Path) -> list[dict[str, str]]:
    data: list[dict[str, str]] = []
    for kw in sorted(lexer_keywords(src) | LOGIC16 | CANONICAL_REQUIRED):
        data.append({
            'surface': kw,
            'kind': 'KEYWORD_OR_FUNCTION',
            'canonical_text': ALIAS_MAP.get(kw, kw),
            'alias_of': ALIAS_MAP.get(kw, ''),
            'lexer_token': 'KEYWORD',
            'parser_expected': parser_expected(src, kw),
            'notes': 'canonical lexer keyword surface',
        })
    for op in sorted(lexer_operators(src)):
        data.append({
            'surface': op,
            'kind': 'OPERATOR',
            'canonical_text': op,
            'alias_of': '',
            'lexer_token': 'OP',
            'parser_expected': parser_expected(src, op),
            'notes': 'lexer/parser operator surface',
        })
    for tk in sorted(token_kinds(src)):
        data.append({
            'surface': tk,
            'kind': 'TOKEN_KIND',
            'canonical_text': tk,
            'alias_of': '',
            'lexer_token': 'TOK_' + tk,
            'parser_expected': 'LEXER_TOKEN_ONLY',
            'notes': 'token kind contract',
        })
    for cmd in sorted(preprocess_commands(src)):
        data.append({
            'surface': cmd,
            'kind': 'PREPROCESSOR_COMMAND',
            'canonical_text': cmd,
            'alias_of': '',
            'lexer_token': 'PREPROCESSOR_DIRECTIVE',
            'parser_expected': 'PREPROCESS_ONLY',
            'notes': 'preprocessor command; runs before lexer',
        })
    return data


def write_csv(path: Path, data: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ['surface','kind','canonical_text','alias_of','lexer_token','parser_expected','notes']
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(data)


def write_json(path: Path, data: list[dict[str, str]], findings: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    obj = {
        'schema_version': 'uxb.lexer_surface_manifest.v1',
        'layer_name': 'lexer_surface',
        'status': 'PASS' if not findings else 'FAIL',
        'surface_count': len(data),
        'retired_spelling_finding_count': len(findings),
        'retired_spelling_findings': findings,
        'surfaces': data,
    }
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default='src')
    ap.add_argument('--out-csv', default='json/validate_all/frontend/lexer/lexer_surface_manifest.csv')
    ap.add_argument('--out-json', default='json/validate_all/frontend/lexer/lexer_surface_manifest.json')
    args = ap.parse_args()
    src = Path(args.src).resolve()
    data = rows(src)
    findings = scan_for_retired_spellings(src)
    write_csv(Path(args.out_csv), data)
    write_json(Path(args.out_json), data, findings)
    if findings:
        print('UXB_SURFACE_RETIRED_SPELLING_ACTIVE')
        return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
