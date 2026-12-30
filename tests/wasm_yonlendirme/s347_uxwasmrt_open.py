from __future__ import annotations
import argparse, ctypes, os, pathlib, sys

ap = argparse.ArgumentParser()
ap.add_argument('--root', required=True)
ap.add_argument('--wasm', required=True)
ap.add_argument('--expect-unsupported', action='store_true')
ns = ap.parse_args()
root = pathlib.Path(ns.root).resolve()
dll_path = root / 'bin' / 'uxwasmrt.dll'
if not dll_path.is_file():
    raise SystemExit(f'missing {dll_path}')
if hasattr(os, 'add_dll_directory'):
    os.add_dll_directory(str(root / 'bin'))
lib = ctypes.CDLL(str(dll_path))
lib.uxwasm_open_file.argtypes = [ctypes.c_char_p]
lib.uxwasm_open_file.restype = ctypes.c_int32
lib.uxwasm_call_i32_2.argtypes = [ctypes.c_int32, ctypes.c_char_p, ctypes.c_int32, ctypes.c_int32]
lib.uxwasm_call_i32_2.restype = ctypes.c_int32
lib.uxwasm_last_ok.argtypes = [ctypes.c_int32]
lib.uxwasm_last_ok.restype = ctypes.c_int32
lib.uxwasm_last_error.argtypes = [ctypes.c_int32]
lib.uxwasm_last_error.restype = ctypes.c_char_p
lib.uxwasm_close.argtypes = [ctypes.c_int32]
lib.uxwasm_close.restype = ctypes.c_int32
h = lib.uxwasm_open_file(os.fsencode(ns.wasm))
if ns.expect_unsupported:
    if h:
        lib.uxwasm_close(h)
        raise SystemExit('unsupported import was accepted')
    err = lib.uxwasm_last_error(0) or b''
    text = err.decode('utf-8', 'replace')
    if 'Unsupported WASM import' not in text:
        raise SystemExit('wrong unsupported-import error: ' + text)
    print('UXWASMRT_S347_NEGATIVE_PASS')
    raise SystemExit(0)
if not h:
    err = lib.uxwasm_last_error(0) or b''
    raise SystemExit('open failed: ' + err.decode('utf-8', 'replace'))
try:
    value = lib.uxwasm_call_i32_2(h, b'ADD', 10, 20)
    err = lib.uxwasm_last_error(h) or b''
    if lib.uxwasm_last_ok(h) != 1 or value != 30:
        raise SystemExit(f'call failed value={value}: {err.decode("utf-8", "replace")}')
finally:
    lib.uxwasm_close(h)
print('UXWASMRT_S347_PASS')
