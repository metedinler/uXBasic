from pathlib import Path
import difflib
import sys

root = Path(__file__).resolve().parent
pairs = [
    (root / "build/program.asm", root / "build/reference_fib.asm"),
    (root / "build/program.wat", root / "build/reference_fib.wat"),
]
failed = False
for actual, expected in pairs:
    if not actual.exists():
        print(f"MISSING {actual}")
        failed = True
        continue
    a = actual.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n").splitlines()
    e = expected.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n").splitlines()
    if a != e:
        print(f"DIFF {actual.name}")
        print("\n".join(difflib.unified_diff(e, a, fromfile=str(expected), tofile=str(actual), lineterm="")))
        failed = True
    else:
        print(f"MATCH {actual.name}")
sys.exit(1 if failed else 0)
