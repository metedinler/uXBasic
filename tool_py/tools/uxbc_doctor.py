#!/usr/bin/env python3
from pathlib import Path
import json, os
root=Path(__file__).resolve().parents[2]
checks={
 'uxb/src/main.bas': (root/'uxb/src/main.bas').exists(),
 'build_64.bat': (root/'build_64.bat').exists(),
 'fbc.exe': (root/'tools/FreeBASIC-1.10.1-win64/fbc.exe').exists(),
 'fbc.global': Path('C:/Program Files (x86)/FreeBASIC/fbc.exe').exists(),
 'nasm.codeblocks': Path('C:/Program Files/CodeBlocks/MinGW/bin/nasm.exe').exists(),
 'vscode extension': (root/'uxb/vscode-extension/package.json').exists(),
 'fp80 source': (root/'uxb/runtime_ext/fp80/uxb_fp80_fb.bas').exists(),
 'fp128 source': (root/'uxb/runtime_ext/fp128/uxb_fp128_quad.c').exists(),
 'msys2 gcc': Path('C:/msys64/ucrt64/bin/gcc.exe').exists(),
 'msys2 g++': Path('C:/msys64/ucrt64/bin/g++.exe').exists(),
 'msys2 pacman': Path('C:/msys64/usr/bin/pacman.exe').exists(),
}
print(json.dumps(checks,indent=2,ensure_ascii=False))
