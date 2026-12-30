#!/usr/bin/env python3
"""Run compiler-generated uXBasic JavaScript through uxjsrt.dll/QuickJS."""
from __future__ import annotations
import argparse, ctypes, json, os, sys
from pathlib import Path


def cstr(value: str) -> bytes:
    return str(value).encode('utf-8')


def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument('--dll', required=True)
    ap.add_argument('--core', required=True)
    ap.add_argument('--provider', required=True)
    ap.add_argument('--js', required=True)
    ap.add_argument('--function', default='uxbMain')
    ap.add_argument('--args-json', default='[]')
    ap.add_argument('--max-jobs', type=int, default=10000)
    ap.add_argument('--memory-mb', type=int, default=256)
    ap.add_argument('--time-ms', type=int, default=30000)
    ns=ap.parse_args()
    for value in [ns.dll,ns.core,ns.provider,ns.js]:
        if not Path(value).is_file():
            print(f'ERROR missing file: {value}', file=sys.stderr); return 2
    if hasattr(os,'add_dll_directory'):
        os.add_dll_directory(str(Path(ns.dll).resolve().parent))
    dll=ctypes.CDLL(str(Path(ns.dll).resolve()))
    dll.uxjs_runtime_create.restype=ctypes.c_int32
    dll.uxjs_runtime_free.argtypes=[ctypes.c_int32]; dll.uxjs_runtime_free.restype=ctypes.c_int32
    dll.uxjs_runtime_set_memory_limit_mb.argtypes=[ctypes.c_int32,ctypes.c_int32]; dll.uxjs_runtime_set_memory_limit_mb.restype=ctypes.c_int32
    dll.uxjs_runtime_set_time_limit_ms.argtypes=[ctypes.c_int32,ctypes.c_int32]; dll.uxjs_runtime_set_time_limit_ms.restype=ctypes.c_int32
    dll.uxjs_context_create.argtypes=[ctypes.c_int32]; dll.uxjs_context_create.restype=ctypes.c_int32
    dll.uxjs_context_free.argtypes=[ctypes.c_int32]; dll.uxjs_context_free.restype=ctypes.c_int32
    dll.uxjs_bootstrap_uxb.argtypes=[ctypes.c_int32,ctypes.c_char_p,ctypes.c_char_p]; dll.uxjs_bootstrap_uxb.restype=ctypes.c_int32
    dll.uxjs_eval_file.argtypes=[ctypes.c_int32,ctypes.c_char_p,ctypes.c_int32]; dll.uxjs_eval_file.restype=ctypes.c_int32
    dll.uxjs_call_json_await.argtypes=[ctypes.c_int32,ctypes.c_char_p,ctypes.c_char_p,ctypes.c_int32]; dll.uxjs_call_json_await.restype=ctypes.c_int32
    dll.uxjs_result_json.argtypes=[ctypes.c_int32,ctypes.c_int32]; dll.uxjs_result_json.restype=ctypes.c_char_p
    dll.uxjs_result_free.argtypes=[ctypes.c_int32,ctypes.c_int32]; dll.uxjs_result_free.restype=ctypes.c_int32
    dll.uxjs_last_error.argtypes=[ctypes.c_int32]; dll.uxjs_last_error.restype=ctypes.c_char_p
    runtime=dll.uxjs_runtime_create()
    if runtime <= 0: print('ERROR uxjs_runtime_create failed',file=sys.stderr); return 3
    context=0
    try:
        dll.uxjs_runtime_set_memory_limit_mb(runtime,ns.memory_mb)
        dll.uxjs_runtime_set_time_limit_ms(runtime,ns.time_ms)
        context=dll.uxjs_context_create(runtime)
        if context <= 0: print('ERROR uxjs_context_create failed',file=sys.stderr); return 4
        def last_error():
            raw=dll.uxjs_last_error(context); return raw.decode('utf-8','replace') if raw else 'unknown QuickJS error'
        if not dll.uxjs_bootstrap_uxb(context,cstr(ns.core),cstr(ns.provider)):
            print('ERROR bootstrap: '+last_error(),file=sys.stderr); return 5
        # Drain pending jobs after evaluating the generated module/script.
        if not dll.uxjs_eval_file(context,cstr(ns.js),2):
            print('ERROR eval: '+last_error(),file=sys.stderr); return 6
        handle=dll.uxjs_call_json_await(context,cstr(ns.function),cstr(ns.args_json),ns.max_jobs)
        if handle <= 0:
            print('ERROR call: '+last_error(),file=sys.stderr); return 7
        try:
            raw=dll.uxjs_result_json(context,handle)
            text=raw.decode('utf-8','replace') if raw else 'null'
            print(text)
            try: json.loads(text)
            except json.JSONDecodeError: pass
        finally:
            dll.uxjs_result_free(context,handle)
        return 0
    finally:
        if context>0: dll.uxjs_context_free(context)
        dll.uxjs_runtime_free(runtime)

if __name__=='__main__': raise SystemExit(main())
