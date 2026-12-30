from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path


def main() -> int:
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd().resolve()
    checks = [
        ('root', root),
        ('src/main.bas', root / 'src' / 'main.bas'),
        ('legacy wrapper', root / 'uxb' / 'compiler' / 'wrappers' / 'uxb_main_wrapper.bas'),
        ('build_64.bat', root / 'build_64.bat'),
        ('build_64.ps1', root / 'build_64.ps1'),
        ('bin directory', root / 'bin'),
    ]
    print('uXBasic build path diagnosis')
    print('=' * 36)
    print(f'cwd: {Path.cwd()}')
    print(f'root: {root}')
    print(f'fbc: {shutil.which("fbc") or "NOT FOUND"}')
    print()
    ok = True
    for label, path in checks:
        exists = path.exists()
        print(f'{label:18} : {"OK" if exists else "MISSING"} -> {path}')
        if label == 'src/main.bas' and not exists:
            ok = False
    print()
    if ok:
        print('SONUC: Yeni kaynak yapisi icin src/main.bas bulundu. build_64.bat bunu derlemeli.')
        return 0
    print('SONUC: src/main.bas bulunamadi. Betigi dogru klasorde calistirdiginizi kontrol edin.')
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
