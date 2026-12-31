"""S-277: CONFIG_FILE is a fail-closed preprocessor directive on all product engines."""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


def run(cmd: list[str], cwd: Path, env: dict[str, str]) -> tuple[int, str]:
    p = subprocess.run(cmd, cwd=cwd, env=env, text=True, encoding="utf-8", errors="replace",
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
    return p.returncode, p.stdout


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--uxb", required=True)
    ap.add_argument("--runtime", required=True)
    ap.add_argument("--wat2wasm", required=True)
    args = ap.parse_args()
    compiler = str(Path(args.uxb).resolve())
    env = os.environ.copy()
    env["UXB_NATIVE_RUNTIME_DIR"] = str(Path(args.runtime).resolve())
    engines = ["MIR", "x64", "JS", "WASM"]
    failures: list[str] = []
    with tempfile.TemporaryDirectory(prefix="uxb_s277_") as td:
        root = Path(td)
        cfg = root / "present.cfg"
        cfg.write_text("CFGVALUE=277\n", encoding="utf-8")
        present = root / "present.uxb"
        present.write_text('%%CONFIG_FILE "present.cfg"\nPRINT CFGVALUE\n', encoding="utf-8")
        missing = root / "missing.uxb"
        missing.write_text('%%CONFIG_FILE "does_not_exist.cfg"\nPRINT 277\n', encoding="utf-8")

        for engine in engines:
            work = root / ("positive_" + engine)
            work.mkdir()
            shutil.copy2(cfg, work / "present.cfg")
            if engine == "MIR":
                rc, out = run([compiler, "run", str(present), "--interpreter-backend", "MIR"], work, env)
            elif engine == "x64":
                rc, out = run([compiler, "bld", str(present)], work, env)
                m = re.search(r"build tamamlandi:\s*(\S+)", out)
                if rc == 0 and m:
                    exe = Path(m.group(1))
                    if not exe.is_absolute():
                        exe = work / exe
                    rc, out = run([str(exe)], work, env)
            elif engine == "JS":
                js = work / "out.js"
                rc, out = run([compiler, "jsw", str(present), "--js-out", str(js)], work, env)
                if rc == 0 and js.exists():
                    rc, out = run(["node", str(js)], work, env)
            else:
                wd = work / "wasm"
                wd.mkdir()
                rc, out = run([compiler, "wat", str(present), "--emit-wasm", "--wasm-out", str(wd / "out.wasm"),
                               "--wat-out", str(wd / "out.wat"), "--wat2wasm=" + str(Path(args.wat2wasm).resolve())], work, env)
                if rc == 0 and (wd / "run_wasm.js").exists():
                    rc, out = run(["node", str(wd / "run_wasm.js")], work, env)
            if rc != 0 or "277" not in out:
                detail = out[-500:]
                for log_name in ("build_all.stderr.txt", "build_all.stdout.txt"):
                    matches = re.findall(r"(?:stdout|stderr)=([^\s]+" + re.escape(log_name) + r")", out)
                    if matches:
                        lp = Path(matches[-1])
                        if lp.exists():
                            detail += "\n" + log_name + ":\n" + lp.read_text(encoding="utf-8", errors="replace")[-1000:]
                failures.append(f"positive/{engine}: rc={rc}: {detail}")

        for engine in engines:
            work = root / ("negative_" + engine)
            work.mkdir()
            if engine == "MIR":
                rc, out = run([compiler, "run", str(missing), "--interpreter-backend", "MIR"], work, env)
            elif engine == "x64":
                rc, out = run([compiler, "bld", str(missing), "-o", "out.exe"], work, env)
            elif engine == "JS":
                rc, out = run([compiler, "jsw", str(missing), "--js-out", str(work / "out.js")], work, env)
            else:
                wd = work / "wasm"
                wd.mkdir()
                rc, out = run([compiler, "wat", str(missing), "--emit-wasm", "--wasm-out", str(wd / "out.wasm"),
                               "--wat-out", str(wd / "out.wat"), "--wat2wasm=" + str(Path(args.wat2wasm).resolve())], work, env)
            if rc == 0 or "PREPROCESSOR_CONFIG_FILE_NOT_FOUND" not in out:
                failures.append(f"negative/{engine}: rc={rc}: {out[-500:]}")

    if failures:
        print("FAIL S-277 config matrix")
        print("\n".join(failures))
        return 1
    print("PASS S-277 config matrix: positive 4/4 + negative 4/4")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
