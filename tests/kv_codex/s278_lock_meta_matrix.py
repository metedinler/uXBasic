"""S-278: LOCK_META rejects later SET/DEFINE writes on all product routes."""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import tempfile
from pathlib import Path


def invoke(cmd: list[str], cwd: Path, env: dict[str, str]) -> tuple[int, str]:
    p = subprocess.run(cmd, cwd=cwd, env=env, text=True, encoding="utf-8", errors="replace",
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
    return p.returncode, p.stdout


def route(engine: str, compiler: str, source: Path, work: Path, env: dict[str, str], wat2wasm: str) -> tuple[int, str]:
    if engine == "MIR":
        return invoke([compiler, "run", str(source), "--interpreter-backend", "MIR"], work, env)
    if engine == "x64":
        rc, out = invoke([compiler, "bld", str(source)], work, env)
        match = re.search(r"build tamamlandi:\s*(\S+)", out)
        if rc == 0 and match:
            exe = Path(match.group(1))
            if not exe.is_absolute():
                exe = work / exe
            if not exe.exists():
                exe = Path(__file__).resolve().parents[2] / match.group(1)
            rc2, out2 = invoke([str(exe)], work, env)
            return rc2, out + out2
        return rc, out
    if engine == "JS":
        js = work / "out.js"
        rc, out = invoke([compiler, "jsw", str(source), "--js-out", str(js)], work, env)
        if rc == 0 and js.exists():
            rc2, out2 = invoke(["node", str(js)], work, env)
            return rc2, out + out2
        return rc, out
    wd = work / "wasm"
    wd.mkdir()
    rc, out = invoke([compiler, "wat", str(source), "--emit-wasm", "--wasm-out", str(wd / "out.wasm"),
                      "--wat-out", str(wd / "out.wat"), "--wat2wasm=" + wat2wasm], work, env)
    if rc == 0 and (wd / "run_wasm.js").exists():
        rc2, out2 = invoke(["node", str(wd / "run_wasm.js")], work, env)
        return rc2, out + out2
    return rc, out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--uxb", required=True)
    ap.add_argument("--runtime", required=True)
    ap.add_argument("--wat2wasm", required=True)
    a = ap.parse_args()
    compiler = str(Path(a.uxb).resolve())
    env = os.environ.copy()
    env["UXB_NATIVE_RUNTIME_DIR"] = str(Path(a.runtime).resolve())
    engines = ["MIR", "x64", "JS", "WASM"]
    errors: list[str] = []
    with tempfile.TemporaryDirectory(prefix="uxb_s278_") as td:
        root = Path(td)
        cases = {
            "positive": ('%%DEFINE LOCKED_VALUE 1\n%%LOCK_META LOCKED_VALUE\nPRINT LOCKED_VALUE\n', None),
            "set_negative": ('%%DEFINE LOCKED_VALUE 1\n%%LOCK_META LOCKED_VALUE\n%%SET LOCKED_VALUE = 2\nPRINT "s278-bad"\n',
                             "PREPROCESSOR_LOCKED_META_WRITE"),
            "define_negative": ('%%DEFINE LOCKED_VALUE 1\n%%LOCK_META LOCKED_VALUE\n%%DEFINE LOCKED_VALUE 2\nPRINT "s278-bad"\n',
                                "PREPROCESSOR_LOCKED_META_WRITE"),
        }
        for name, (text, diagnostic) in cases.items():
            source = root / (name + ".uxb")
            source.write_text(text, encoding="utf-8")
            for engine in engines:
                work = root / (name + "_" + engine)
                work.mkdir()
                rc, out = route(engine, compiler, source, work, env, str(Path(a.wat2wasm).resolve()))
                if diagnostic is None:
                    if rc != 0 or "1" not in out:
                        errors.append(f"{name}/{engine}: rc={rc}: {out[-400:]}")
                elif rc == 0 or diagnostic not in out:
                    errors.append(f"{name}/{engine}: rc={rc}: {out[-400:]}")
    if errors:
        print("FAIL S-278 lock matrix")
        print("\n".join(errors))
        return 1
    print("PASS S-278 lock matrix: positive 4/4 + SET negative 4/4 + DEFINE negative 4/4")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
