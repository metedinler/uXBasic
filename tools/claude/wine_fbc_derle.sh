#!/usr/bin/env bash
# uXBasic Windows x64 derleyicisini Linux sandbox'ta Wine + FreeBASIC 1.10.1 win64 (gas64) ile derler.
# Codex V4 logundaki argumanlarin aynisi. Hedef: Windows x64 PE (Linux surumu URETMEZ).
# Kullanim: wine_fbc_derle.sh <cikti_exe_adi>     (kaynak: C:\uxbb\src, fbc: C:\fbc)
set -euo pipefail
unset MALLOC_TRIM_THRESHOLD_ MALLOC_MMAP_THRESHOLD_ TMPDIR   # TMPDIR wineserver'i "free(): invalid pointer" ile cokertir
export WINEPREFIX=/home/claude/.wine WINEDEBUG=-all
OUT="${1:-uxb_cand.exe}"
cd "$WINEPREFIX/drive_c/uxbb" && mkdir -p out
timeout 590 wine 'C:\fbc\fbc64.exe' -v -lang fb -gen gas64 -w all -exx -mt -t 65536 -O 2 -strip \
  -x "C:\\uxbb\\out\\$OUT" 'C:\uxbb\src\wrappers\uxb_main_wrapper.bas' > "out/${OUT%.exe}.log" 2>&1
sha256sum "out/$OUT"
