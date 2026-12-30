#!/usr/bin/env python3
"""Package uXBasic retired candidates into a timestamped zip.

This tool never deletes or moves original files. It only copies selected files
into a zip together with RETIRED_REASON.txt.
"""
from __future__ import annotations
import argparse, csv, datetime as dt, zipfile, json
from pathlib import Path

def safe_rows(csv_path: Path) -> list[dict]:
    if not csv_path.exists():
        raise FileNotFoundError(f'candidate csv not found: {csv_path}')
    with csv_path.open('r', encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default='src')
    ap.add_argument('--candidates-csv', required=True)
    ap.add_argument('--out-dir', default='build/retired')
    ap.add_argument('--include-retired', action='store_true', help='also package rows already classified RETIRED')
    ap.add_argument('--out-json', default='')
    args = ap.parse_args()

    src = Path(args.src).resolve()
    rows = safe_rows(Path(args.candidates_csv))
    selected = []
    for row in rows:
        cls = (row.get('classification') or '').upper().strip()
        if cls in {'LEGACY', 'TO_REVIEW'} or (args.include_retired and cls == 'RETIRED'):
            selected.append(row)

    ts = dt.datetime.now().strftime('%Y-%m-%d_%H%M%S')
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / f'retired_uxbasic_{ts}.zip'
    root_name = f'retired_uxbasic_{ts}'
    packaged = []
    missing = []

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
        reason_lines = [
            'UYGULAYICI YAPAY ZEKA RETIRED PAKET RAPORU',
            'Bu zip dosyasi sadece kopya icerir. Orijinal kaynak dosyalar silinmedi veya tasinmadi.',
            '',
        ]
        for row in selected:
            rel = (row.get('path') or '').replace('\\', '/').strip()
            if not rel:
                continue
            source = src / rel
            reason = row.get('reason') or 'Aktif include grafiginden erisilmeyen kaynak; kullanici incelemesi icin paketlendi.'
            reason_lines.append(rel)
            reason_lines.append('Neden: ' + reason)
            reason_lines.append('')
            if source.exists() and source.is_file():
                z.write(source, f'{root_name}/src/{rel}')
                packaged.append(rel)
            else:
                missing.append(rel)
        z.writestr(f'{root_name}/RETIRED_REASON.txt', '\n'.join(reason_lines))

    result = {
        'schema': 'uxb.package_retired_sources.v1',
        'status': 'PASS',
        'zip_path': str(zip_path),
        'packaged_count': len(packaged),
        'missing_count': len(missing),
        'packaged': packaged,
        'missing': missing,
        'note': 'Original files were not deleted or moved.',
    }
    if args.out_json:
        out_json = Path(args.out_json)
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not missing else 1

if __name__ == '__main__':
    raise SystemExit(main())
