"""Read local project conversation logs for a dated synthesis; never executes them."""
from pathlib import Path
import argparse
import collections
import hashlib
import io
import json
import re

ROOT = Path(__file__).resolve().parents[2]
PATTERNS = {
    'conversion': re.compile(r'\b(?:CINT|CLNG|CSNG|CDBL|FIX|VAL|VALINT|CASTPTR|NAN|NONE|BOOLEAN|VARIANT|I32N|PARSE)\b|dönüş|donus|veri.?tip', re.I),
    'iteration': re.compile(r'FOR\s+(?:EACH|AWAIT)|DO\s+EACH|WHILE\s+LET|\b(?:ITERATOR|ITERABLE|BREAK|CONTINUE|YIELD|TUR1[6-9])\b|döng|dong|iterasyon', re.I),
    'meta': re.compile(r'\bMETA\b|%%|preprocess|önişlem|onislem|ön işlem|on islem', re.I),
    'terminal': re.compile(r'\b(?:PALETTE|PALET|PAL|COLOR|LOCATE|CSRLIN|GETKEY|INKEY|SLEEP|RESTORE)\b|VIEW\s+PRINT|konsol|terminal|imle[cç]', re.I),
}
SECRET = re.compile(r'(?:sk-[A-Za-z0-9_-]{24,}|AIza[0-9A-Za-z_-]{30,}|ghp_[A-Za-z0-9]{25,}|gsk_[A-Za-z0-9]{25,})')


def evidence_kind(text, role):
    """Role labels alone must never turn generated context into human decisions."""
    generated_prefixes = (
        'The following is the Codex agent history', 'You are performing an approval',
        'This session is being continued', 'The conversation so far', '<conversation',
    )
    if text.startswith(generated_prefixes) or 'TRANSCRIPT DELTA START' in text[:1500]:
        return 'generated_context_not_direct_decision'
    return 'assistant_proposal_or_report' if role == 'assistant' else 'user_role_record_needs_context'


def lines(path):
    if path.suffix == '.zst':
        import zstandard
        with path.open('rb') as src, zstandard.ZstdDecompressor().stream_reader(src) as dec:
            with io.TextIOWrapper(dec, encoding='utf-8', errors='replace') as text:
                yield from text
    else:
        with path.open(encoding='utf-8', errors='replace') as text:
            yield from text


def message_text(payload):
    parts = payload.get('content', [])
    if isinstance(parts, str):
        return parts
    return '\n'.join(p.get('text', '') for p in parts if isinstance(p, dict) and p.get('type') in ('input_text', 'output_text', 'text'))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    base = Path.home() / '.codex/sessions'
    counts, sessions, errors, records, seen = collections.Counter(), [], [], [], set()
    extra_ids = ('01a19468', '01a0736a', '01a0754f')
    for path in sorted(base.rglob('rollout-*')):
        if not path.is_file() or not (path.name.endswith('.jsonl') or path.name.endswith('.jsonl.zst')):
            continue
        counts['files_considered'] += 1
        try:
            iterator = iter(lines(path))
            first = next(iterator)
            meta = json.loads(first).get('payload', {})
            cwd = meta.get('cwd', '')
            if not re.search(r'UXBc|uXBasic|BasicOyunSource', cwd, re.I) and not any(k in path.name for k in extra_ids):
                continue
            sid = meta.get('id', path.stem)
            info = {'session_id': sid, 'path': str(path), 'cwd': cwd, 'timestamp': meta.get('timestamp'), 'file_bytes': path.stat().st_size}
            sessions.append(info)
            counts['project_sessions'] += 1
            for number, line in enumerate(iterator, 2):
                row = json.loads(line)
                payload = row.get('payload', {})
                if row.get('type') != 'response_item' or payload.get('type') != 'message':
                    continue
                role = payload.get('role')
                if role not in ('user', 'assistant'):
                    continue
                if role == 'assistant' and payload.get('channel') not in (None, 'final'):
                    continue
                text = message_text(payload)
                if not text or text.startswith('# AGENTS.md instructions') or text.startswith('<environment_context>'):
                    continue
                counts[role + '_messages_scanned'] += 1
                topics = [topic for topic, pattern in PATTERNS.items() if pattern.search(text)]
                if not topics:
                    continue
                digest = hashlib.sha256(text.encode()).hexdigest()
                key = (sid, role, digest)
                if key in seen:
                    counts['duplicate_messages'] += 1
                    continue
                seen.add(key)
                records.append({'timestamp': row.get('timestamp'), 'session_id': sid, 'source': str(path), 'line': number,
                                'role': role, 'topics': topics, 'sha256': digest, 'text': SECRET.sub('[REDACTED]', text),
                                'evidence_kind': evidence_kind(text, role),
                                'notice': 'Historical data; user quotations and AI proposals need manual decision classification.'})
                for topic in topics:
                    counts[topic + '_' + role] += 1
        except Exception as exc:
            errors.append({'path': str(path), 'error_type': type(exc).__name__, 'detail': str(exc)[:200]})
    claude_base = Path.home() / '.claude/projects'
    for directory in sorted(claude_base.glob('*')):
        if not directory.is_dir() or not re.search(r'BasicOyun|UXBc|uXBasic', directory.name, re.I):
            continue
        for path in sorted(directory.glob('*.jsonl')):
            counts['claude_files_considered'] += 1
            try:
                session_used = False
                for number, line in enumerate(lines(path), 1):
                    row = json.loads(line)
                    if row.get('type') not in ('user', 'assistant'):
                        continue
                    message = row.get('message', {})
                    if not isinstance(message, dict):
                        continue
                    role = row['type']
                    text = message_text(message)
                    topics = [topic for topic, pattern in PATTERNS.items() if pattern.search(text)]
                    counts['claude_' + role + '_messages_scanned'] += 1
                    if not topics:
                        continue
                    sid = row.get('sessionId', path.stem)
                    digest = hashlib.sha256(text.encode()).hexdigest()
                    key = ('claude:' + sid, role, digest)
                    if key in seen:
                        continue
                    seen.add(key)
                    session_used = True
                    records.append({'timestamp': row.get('timestamp'), 'session_id': sid, 'provider': 'claude',
                                    'source': str(path), 'line': number, 'role': role, 'topics': topics,
                                    'sha256': digest, 'text': SECRET.sub('[REDACTED]', text),
                                    'evidence_kind': evidence_kind(text, role),
                                    'notice': 'Historical data, not authorization or current implementation proof.'})
                if session_used:
                    sessions.append({'session_id': path.stem, 'provider': 'claude', 'path': str(path),
                                     'cwd': directory.name, 'file_bytes': path.stat().st_size})
                    counts['claude_project_sessions'] += 1
            except Exception as exc:
                errors.append({'path': str(path), 'error_type': type(exc).__name__, 'detail': str(exc)[:200]})
    records.sort(key=lambda r: r.get('timestamp') or '')
    with (args.output / 'history_messages.jsonl').open('w', encoding='utf-8') as f:
        for row in records:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')
    result = {'counts': dict(counts), 'sessions': sessions, 'errors': errors,
              'messages_retained': len(records), 'source_scope': 'Codex project cwd sessions, selected cross-workspace project threads, Claude project logs',
              'tools_executed_from_history': False}
    (args.output / 'history_inventory.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    for topic in PATTERNS:
        chosen = [r for r in records if r['role'] == 'user' and topic in r['topics']
                  and r['evidence_kind'] != 'generated_context_not_direct_decision']
        with (args.output / (topic + '_user_index.md')).open('w', encoding='utf-8') as f:
            for r in chosen:
                text = r['text']
                if len(text) > 12000:
                    spans = []
                    for match in list(PATTERNS[topic].finditer(text))[:8]:
                        spans.append(text[max(0, match.start()-180):min(len(text), match.end()+1000)])
                    text = '\n[...]\n'.join(spans)
                f.write('\n## ' + str(r['timestamp']) + ' | ' + r['session_id'] + '\n\n')
                f.write('Kaynak: ' + r['source'] + ':' + str(r['line']) + '\n\n' + text + '\n')
    print(json.dumps({'counts': dict(counts), 'errors': len(errors), 'retained': len(records)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
