"""S-432 collection/array bounds: positive and negative execution on four engines."""
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMPILER = Path(os.environ.get("UXB_TEST_COMPILER", ROOT / "bin" / "uxb_codex_g8.exe"))
POSITIVE = Path(__file__).with_name("s432_bounds_positive.uxb")
NEGATIVES = [Path(__file__).with_name(n) for n in (
    "s432_bounds_array_negative.uxb",
    "s432_bounds_list_negative.uxb",
    "s432_bounds_dict_negative.uxb",
)]
WAT2WASM = ROOT / "tools" / "wabt" / "bin" / "wat2wasm.exe"

def run(cmd, cwd):
    return subprocess.run([str(x) for x in cmd], cwd=cwd, text=True,
                          capture_output=True, timeout=120)

def stages(source, engine, folder):
    if engine == "MIR":
        return [run([COMPILER, "run", source, "--interpreter-backend", "MIR", "--out-root", folder], ROOT)]
    if engine == "x64":
        exe = folder / "program.exe"
        result = [run([COMPILER, "bld", source, "--out-root", folder, "-o", exe], ROOT)]
        if result[0].returncode == 0 and exe.is_file(): result.append(run([exe], folder))
        return result
    if engine == "JS":
        js = folder / "program.js"
        result = [run([COMPILER, "jsw", source, "--out-root", folder, "--js-out", js], ROOT)]
        if result[0].returncode == 0 and js.is_file(): result.append(run(["node", js], folder))
        return result
    wasm = folder / "program.wasm"
    result = [run([COMPILER, "wat", source, "--out-root", folder, "--emit-wasm",
                   "--wat-out", folder / "program.wat", "--wasm-out", wasm,
                   "--wat2wasm", WAT2WASM], ROOT)]
    runner = folder / "run_wasm.js"
    if result[0].returncode == 0 and runner.is_file(): result.append(run(["node", runner], folder))
    return result

def output(results):
    return "\n".join((r.stdout + r.stderr) for r in results)

def main():
    passed = total = 0
    with tempfile.TemporaryDirectory(prefix="uxb_s432_bounds_") as td:
        root = Path(td)
        for engine in ("MIR", "x64", "JS", "WASM"):
            total += 1
            result = stages(POSITIVE, engine, root / "positive" / engine)
            text = output(result)
            clean = "\n".join(x.strip() for x in text.splitlines()
                               if x.strip() and not x.startswith(("INFO:", "WARN:")))
            ok = all(r.returncode == 0 for r in result) and clean == "8\n42\n9"
            passed += int(ok)
            print(f"{'PASS' if ok else 'FAIL'} positive/{engine}")
            if not ok: print(text[:1600])
        for source in NEGATIVES:
            for engine in ("MIR", "x64", "JS", "WASM"):
                total += 1
                result = stages(source, engine, root / source.stem / engine)
                text = output(result)
                ok = any(r.returncode != 0 for r in result) and any(token in text for token in (
                    "UXB_COLLECTION_INDEX", "array index out of bounds", "UXB_COLLECTION_KEY",
                    "DICT key not found", "LIST index out of range"))
                passed += int(ok)
                print(f"{'PASS' if ok else 'FAIL'} {source.stem}/{engine}")
                if not ok: print(text[:1600])
    print(f"S432_JS_BOUNDS {passed}/{total} PASS")
    return 0 if passed == total else 1

if __name__ == "__main__":
    raise SystemExit(main())
