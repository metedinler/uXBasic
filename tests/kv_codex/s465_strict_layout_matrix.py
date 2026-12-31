"""S-465 strict MAIN layout: positive and negative checks on four engines."""
import subprocess
import tempfile
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMPILER = Path(os.environ.get("UXB_TEST_COMPILER", str(ROOT / "bin" / "uxb.exe")))
POSITIVE = Path(__file__).with_name("s465_strict_positive.uxb")
ROUTINE_POSITIVE = Path(__file__).with_name("s465_strict_routine_local_dim.uxb")
NEGATIVE = Path(__file__).with_name("s465_strict_negative_top_level.uxb")
ROUTINE_NEGATIVE = Path(__file__).with_name("s465_strict_routine_use_before_dim.uxb")
CALL_NEGATIVE = Path(__file__).with_name("s465_strict_routine_use_before_definition.uxb")
CALL_DECLARED = Path(__file__).with_name("s465_strict_declared_forward_call.uxb")
WAT2WASM = ROOT / "tools" / "wabt" / "bin" / "wat2wasm.exe"

def run(cmd, cwd):
    return subprocess.run([str(x) for x in cmd], cwd=cwd, text=True,
                          capture_output=True, timeout=120)

def main():
    passed = total = 0
    with tempfile.TemporaryDirectory(prefix="uxb_s465_strict_") as td:
        out = Path(td)
        for name, source, positive, expected in (("positive", POSITIVE, True, "7"),
                                                ("routine-positive", ROUTINE_POSITIVE, True, "3"),
                                                ("negative", NEGATIVE, False, ""),
                                                ("routine-negative", ROUTINE_NEGATIVE, False, ""),
                                                ("call-negative", CALL_NEGATIVE, False, ""),
                                                ("call-declared", CALL_DECLARED, True, "3")):
            for engine in ("MIR", "x64", "JS", "WASM"):
                total += 1
                folder = out / name / engine
                folder.mkdir(parents=True)
                if engine == "MIR":
                    stages = [run([COMPILER, "run", source, "--strict", "--interpreter-backend", "MIR", "--out-root", folder], ROOT)]
                elif engine == "x64":
                    exe = folder / "program.exe"
                    stages = [run([COMPILER, "bld", source, "--strict", "--out-root", folder, "-o", exe], ROOT)]
                    if stages[0].returncode == 0 and exe.is_file(): stages.append(run([exe], folder))
                elif engine == "JS":
                    js = folder / "program.js"
                    stages = [run([COMPILER, "jsw", source, "--strict", "--out-root", folder, "--js-out", js], ROOT)]
                    if stages[0].returncode == 0 and js.is_file(): stages.append(run(["node", js], folder))
                else:
                    wasm = folder / "program.wasm"
                    stages = [run([COMPILER, "wat", source, "--strict", "--out-root", folder, "--emit-wasm", "--wat-out", folder / "program.wat", "--wasm-out", wasm, "--wat2wasm", WAT2WASM], ROOT)]
                    runner = folder / "run_wasm.js"
                    if stages[0].returncode == 0 and runner.is_file(): stages.append(run(["node", runner], folder))
                actual = "\n".join((s.stdout + s.stderr) for s in stages)
                ok = all(s.returncode == 0 for s in stages) if positive else any(s.returncode != 0 for s in stages)
                if positive:
                    clean = "\n".join(x.strip() for x in actual.splitlines() if x.strip() and not x.startswith(("INFO:", "WARN:")))
                    ok = ok and clean == expected
                passed += int(ok)
                print(f"{'PASS' if ok else 'FAIL'} {name}/{engine}")
                if not ok: print(actual[:1600])
    print(f"S465_STRICT_LAYOUT {passed}/{total} PASS")
    return 0 if passed == total else 1

if __name__ == "__main__":
    raise SystemExit(main())
