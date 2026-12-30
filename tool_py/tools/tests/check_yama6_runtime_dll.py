import ctypes
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DLL = ROOT / "native" / "uxb_runtime" / "build" / "uxb_runtime.dll"
BUILD_BAT = ROOT / "native" / "uxb_runtime" / "build_runtime_dll.bat"

REQUIRED = [
    "uxb_rt_init",
    "uxb_task_register",
    "uxb_slot_bind",
    "uxb_task_on",
    "uxb_task_off",
    "uxb_slot_on",
    "uxb_slot_off",
    "uxb_task_trigger",
    "uxb_shell_run",
    "uxb_thread_start",
    "uxb_pipe_run",
    "uxb_parallel_run",
    "uxb_last_error",
]

def main() -> int:
    if not DLL.exists():
        print("INFO: DLL yok, build_runtime_dll.bat calistiriliyor...")
        rc = subprocess.call([str(BUILD_BAT)], cwd=str(BUILD_BAT.parent))
        if rc != 0:
            print("ERROR: DLL derlenemedi")
            return rc

    if not DLL.exists():
        print(f"ERROR: DLL bulunamadi: {DLL}")
        return 1

    dll = ctypes.CDLL(str(DLL))
    for name in REQUIRED:
        try:
            getattr(dll, name)
        except AttributeError:
            print(f"ERROR: eksik export: {name}")
            return 1
    print("OK: C ABI exportlari bulundu.")

    dll.uxb_rt_init.argtypes = [ctypes.c_int]
    dll.uxb_rt_init.restype = ctypes.c_int

    dll.uxb_task_register.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_char_p, ctypes.c_char_p]
    dll.uxb_task_register.restype = ctypes.c_int

    dll.uxb_slot_bind.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_char_p]
    dll.uxb_slot_bind.restype = ctypes.c_int

    dll.uxb_task_trigger.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
    dll.uxb_task_trigger.restype = ctypes.c_int

    dll.uxb_shell_run.argtypes = [
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int,
        ctypes.c_char_p, ctypes.c_int,
        ctypes.c_char_p, ctypes.c_int,
        ctypes.POINTER(ctypes.c_int),
    ]
    dll.uxb_shell_run.restype = ctypes.c_int

    assert dll.uxb_rt_init(2) == 0
    assert dll.uxb_task_register(1, 1, b"VeriGeldi", b"__SLOTLANE_EVENT_VERIGELDI") == 0
    assert dll.uxb_slot_bind(5, b"Kaydet", 1, 1, 1, b"VeriGeldi") == 0
    assert dll.uxb_task_trigger(b"VeriGeldi", b"42") == 0
    print("OK: task_register + slot_bind + task_trigger smoke gecti.")

    out = ctypes.create_string_buffer(4096)
    err = ctypes.create_string_buffer(4096)
    code = ctypes.c_int(-999)
    rc = dll.uxb_shell_run(b"echo UXB_SHELL_OK", b"", 30000, out, len(out), err, len(err), ctypes.byref(code))
    if rc != 0:
        print(f"ERROR: shell_run rc={rc}")
        return 1
    if b"UXB_SHELL_OK" not in out.value:
        print(f"ERROR: shell_run output beklenen metni icermiyor: {out.value!r}")
        return 1
    print("OK: shell_run capture smoke gecti.")
    print("OK: Yama-6 uxb_runtime.dll C ABI testleri gecti.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
