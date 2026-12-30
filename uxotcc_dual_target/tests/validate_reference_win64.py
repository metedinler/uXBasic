from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
asm = ROOT / "build/reference_fib.asm"
gas = ROOT / "build/reference_fib_gas.s"
obj = ROOT / "build/reference_fib.obj"
dll = ROOT / "build/reference_fib.dll"

clang = shutil.which("clang")
lld = shutil.which("lld-link")
if not clang or not lld:
    print("SKIP: clang or lld-link unavailable")
    raise SystemExit(0)

lines = []
for line in asm.read_text(encoding="utf-8").splitlines():
    if line.startswith("bits ") or line.startswith("default "):
        continue
    if line == "section .text":
        lines += [".intel_syntax noprefix", ".text"]
    elif line.startswith("global "):
        lines.append(".globl " + line.split(None, 1)[1])
    else:
        lines.append(line.replace("dword [", "DWORD PTR ["))
gas.write_text("\n".join(lines) + "\n", encoding="utf-8")

subprocess.run([clang, "-target", "x86_64-w64-windows-gnu", "-c", str(gas), "-o", str(obj)], check=True)
subprocess.run([lld, "/dll", "/noentry", "/machine:x64", f"/out:{dll}", "/export:main", "/export:fib", str(obj)], check=True)
assert obj.stat().st_size > 0
assert dll.stat().st_size > 0
print("WIN64_COFF_ASSEMBLE_PASS")
print("WIN64_PE_LINK_PASS")
