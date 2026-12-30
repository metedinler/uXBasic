from __future__ import annotations
import sys
from pathlib import Path


def find_src(root: Path) -> Path:
    if (root / 'uxb' / 'src' / 'main.bas').exists():
        return root / 'uxb' / 'src'
    if (root / 'src' / 'main.bas').exists():
        return root / 'src'
    raise SystemExit('ERROR: uxb/src/main.bas veya src/main.bas bulunamadi')


def main() -> int:
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd().resolve()
    src = find_src(root)
    checks = []
    def read(rel: str) -> str:
        return (src / rel).read_text(encoding='utf-8', errors='replace')
    checks.append(('On Error Resume Next temizlendi', 'On Error Resume Next' not in read('runtime/file/runtime_file.fbs') + read('common/report_writer.fbs')))
    checks.append(('runtime route json escape adi ayrildi', 'UXBRuntimeRouteMatrixJsonEscape' in read('runtime/runtime_route_matrix_writer.fbs')))
    checks.append(('catalog handler declare var', 'Declare Function UXBRuntimeServiceHandlerName' in read('runtime/services/runtime_service_catalog.fbs')))
    checks.append(('preprocessor B aktif End If kapandi', 'If bScanStatus > 0 Then\n                    lineNo += 1\n                    Continue Do\n                End If\n            End If' in read('preprocessor/preprocess_engine.fbs')))
    checks.append(('file io error label var', '_uxb_runtime_file_io_error:' in read('runtime/file/runtime_file.fbs')))
    ok = True
    for name, passed in checks:
        print(('PASS' if passed else 'FAIL') + ': ' + name)
        ok = ok and passed
    return 0 if ok else 1

if __name__ == '__main__':
    raise SystemExit(main())
