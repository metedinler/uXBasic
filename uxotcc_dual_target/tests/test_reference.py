from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "reference"))
from uxotcc_reference import compile_source, MirInterpreter

CASES = {
    "return42.c": 42,
    "arithmetic.c": 42,
    "locals.c": 42,
    "fib.c": 55,
    "while_sum.c": 55,
    "break.c": 7,
}

def main():
    for name, expected in CASES.items():
        source = (ROOT / "examples" / name).read_text(encoding="utf-8")
        funcs, asm, wat = compile_source(source)
        actual = MirInterpreter(funcs).call("main")
        assert actual == expected, (name, actual, expected)
        assert "bits 64" in asm and "global main" in asm
        assert '(module' in wat and '(export "main")' in wat
        assert wat.count("(") == wat.count(")"), name
        print(f"PASS {name}: {actual}")

if __name__ == "__main__":
    main()
