#!/usr/bin/env python3
"""Validate and call an i32 export through uxwasmrt.dll."""
from __future__ import annotations
import argparse, ctypes, os, sys
from pathlib import Path


def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument('--dll', required=True)
    ap.add_argument('--wasm', required=True)
    ap.add_argument('--export', default='MAIN')
    ap.add_argument('args', nargs='*', type=int)
    ns=ap.parse_args()
    if len(ns.args)>4: print('ERROR at most four i32 arguments are supported',file=sys.stderr); return 2
    for value in [ns.dll,ns.wasm]:
        if not Path(value).is_file(): print(f'ERROR missing file: {value}',file=sys.stderr); return 2
    if hasattr(os,'add_dll_directory'):
        os.add_dll_directory(str(Path(ns.dll).resolve().parent))
    d=ctypes.CDLL(str(Path(ns.dll).resolve()))
    d.uxwasm_validate_file.argtypes=[ctypes.c_char_p]; d.uxwasm_validate_file.restype=ctypes.c_int32
    d.uxwasm_open_file.argtypes=[ctypes.c_char_p]; d.uxwasm_open_file.restype=ctypes.c_int32
    d.uxwasm_close.argtypes=[ctypes.c_int32]; d.uxwasm_close.restype=ctypes.c_int32
    d.uxwasm_has_export.argtypes=[ctypes.c_int32,ctypes.c_char_p]; d.uxwasm_has_export.restype=ctypes.c_int32
    d.uxwasm_last_ok.argtypes=[ctypes.c_int32]; d.uxwasm_last_ok.restype=ctypes.c_int32
    d.uxwasm_last_error.argtypes=[ctypes.c_int32]; d.uxwasm_last_error.restype=ctypes.c_char_p
    p=str(Path(ns.wasm).resolve()).encode(); name=ns.export.encode()
    if not d.uxwasm_validate_file(p): print('ERROR WASM validation failed',file=sys.stderr); return 3
    h=d.uxwasm_open_file(p)
    if h<=0: print('ERROR WASM open failed',file=sys.stderr); return 4
    try:
        if not d.uxwasm_has_export(h,name): print(f'ERROR export not found: {ns.export}',file=sys.stderr); return 5
        fn=getattr(d,f'uxwasm_call_i32_{len(ns.args)}')
        fn.argtypes=[ctypes.c_int32,ctypes.c_char_p]+[ctypes.c_int32]*len(ns.args); fn.restype=ctypes.c_int32
        value=fn(h,name,*ns.args)
        if not d.uxwasm_last_ok(h):
            raw=d.uxwasm_last_error(h); print('ERROR '+(raw.decode('utf-8','replace') if raw else 'WASM call failed'),file=sys.stderr); return 6
        print(value); return 0
    finally: d.uxwasm_close(h)

if __name__=='__main__': raise SystemExit(main())
