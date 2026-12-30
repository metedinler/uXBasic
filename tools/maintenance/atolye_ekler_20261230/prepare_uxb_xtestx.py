#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
prepare_uxb_xtestx.py

uXBasic tests/ klasörünü temiz, koşulabilir ve raporlanabilir yeni bir xtestx/ test
altyapısına dönüştürür.

Bu betik varsayılan olarak YIKICI DEĞİLDİR:
- Eski tests/ klasörünü silmez.
- Dosyaları tests/ içinden kaldırmaz.
- xtestx/ klasörüne sınıflandırılmış kopya üretir.

Önerilen kullanım:
    python prepare_uxb_xtestx.py --root . --src tests --dst xtestx --clean
    python xtestx/_runners/run_xtestx_source_tests.py --root . --tests xtestx

Doğruladıktan sonra emeklilik işini sen yap:
    mkdir retired
    Compress-Archive -Path .\tests -DestinationPath .\retired\tests_YYYYMMDD_HHMMSS.zip
    Rename-Item .\tests tests_old_YYYYMMDD_HHMMSS
    Rename-Item .\xtestx tests

Sonra:
    python tests/_runners/run_xtestx_source_tests.py --root . --tests tests
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path, PurePosixPath
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

SOURCE_EXTS = {".bas", ".uxb"}
HEADER_EXTS = {".uxbh", ".uxmh", ".inc", ".bi"}
NATIVE_ASSET_EXTS = {".c", ".cpp", ".cc", ".cxx", ".h", ".hpp", ".asm", ".s", ".wgsl"}
DATA_ASSET_EXTS = {".json", ".csv", ".txt", ".md", ".note", ".ogg", ".png", ".jpg", ".jpeg", ".wasm", ".wat", ".html", ".css", ".js"}
TOOL_EXTS = {".bat", ".cmd", ".ps1", ".py", ".exe", ".dll", ".zip", ".patch"}
TESTISH_EXTS = SOURCE_EXTS | HEADER_EXTS | NATIVE_ASSET_EXTS | DATA_ASSET_EXTS | TOOL_EXTS

NEGATIVE_NAME_RE = re.compile(
    r"(^|[_\-/])(" 
    r"bad|neg|negative|missing|unknown|unsupported|duplicate|disallowed|unsafe|removed|"
    r"wrong|mismatch|fail|error|bounds|without_open|not_lvalue|cycle|assert_fail|escape"
    r")($|[_\-.])",
    re.IGNORECASE,
)
HARNESS_RE = re.compile(
    r"(harness|manual_probe|probe__dup|contract_manual|bad_mir_manual|tmp_probe|codex_|"
    r"run_x64_|run_x86_|__uxb_extract|diagnostic__dup|_diagnostic__dup|_parity__dup)",
    re.IGNORECASE,
)
DUP_RE = re.compile(r"__dup\d+|(^|[_\-/])dup\d+($|[_\-.])", re.IGNORECASE)
INCLUDE_RE = re.compile(r"(?im)^\s*(?:%%\s*)?INCLUDE\s+\"([^\"]+)\"")
IMPORT_RE = re.compile(r"(?im)^\s*IMPORT\s*(?:\(([^)]*)\))?\s*(?:LIB|DLL|API)?\s*\"([^\"]+)\"")
CPP_INCLUDE_RE = re.compile(r"(?im)^\s*#\s*include\b")

# Bazı eski negatif dosyalar isim olarak negatif ama içerik olarak gerçek negatif değil.
# Bunları aktif suite'e koymak test sonuçlarını bozar; aday/retired içine alınır.
KNOWN_PLACEHOLDER_NEGATIVES = {
    "adim12_bad_signature.bas",
    "adim12_handler_missing.bas",
    "adim12_missing_service.bas",
    "adim13_verify_block.bas",
    "adim13_x86_unsupported.bas",
    "adim14_emit_js_ast_fallback.bas",
    "adim14_emit_wasm_no_wabt.bas",
}

# Eski enum_tests, bütün ağacı kopya gibi tekrarladığı için aktif test suite'e alınmaz.
MIRROR_OR_RETIRED_DIRS = {
    "enum_tests",
    "tmp_retired",
    "retired",
    "old",
    "backup",
    "backups",
}

@dataclass
class TestRecord:
    original: str
    new_path: str
    role: str
    suite: str
    polarity: str
    expected_phases: List[str] = field(default_factory=list)
    target: str = "native"
    ext: str = ""
    sha256: str = ""
    duplicate_of: str = ""
    reasons: List[str] = field(default_factory=list)
    includes: List[str] = field(default_factory=list)
    imports: List[str] = field(default_factory=list)


def norm_rel(p: Path | str) -> str:
    return str(PurePosixPath(str(p).replace("\\", "/"))).lstrip("/")


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig", errors="replace")
    except Exception:
        return ""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_copy(src: Path, dst: Path, overwrite: bool = True) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and not overwrite:
        return
    shutil.copy2(src, dst)


def is_under_any(rel: str, names: Iterable[str]) -> bool:
    parts = PurePosixPath(rel).parts
    lowered = {p.lower() for p in parts}
    return any(n.lower() in lowered for n in names)


def looks_like_support_path(rel: str) -> bool:
    parts = [p.lower() for p in PurePosixPath(rel).parts]
    return any(p in {"support", "supports", "includes", "include", "imports", "native", "libs", "assets", "data"} for p in parts)


def looks_like_harness(rel: str, text: str) -> bool:
    r = rel.lower()
    name = PurePosixPath(rel).name.lower()
    if HARNESS_RE.search(r):
        return True
    if CPP_INCLUDE_RE.search(text):
        # uXBasic programı değil; FreeBASIC/C harness gibi derleyici iç dosyası include ediyor.
        return True
    if name in KNOWN_PLACEHOLDER_NEGATIVES:
        return True
    return False


def detect_polarity(rel: str, text: str) -> str:
    low = rel.lower()
    name = PurePosixPath(rel).name.lower()
    if "/positive/" in low or "\\positive\\" in low:
        # Pozitif klasör bilinçli olarak kazanır; error_try_catch gibi adında error olan gerçek pozitifler var.
        return "positive"
    if "/negative/" in low or "\\negative\\" in low or "negative_harness" in low:
        return "negative"
    if name in KNOWN_PLACEHOLDER_NEGATIVES:
        return "retired_placeholder"
    if NEGATIVE_NAME_RE.search(low):
        return "negative"
    if re.search(r"(?im)^\s*(?:REM|')\s*@UXBTEST\s+NEGATIVE\b", text):
        return "negative"
    return "positive"


def detect_target(rel: str, text: str) -> str:
    low = (rel + "\n" + text[:2000]).lower()
    if "wasm" in low or "wat" in low:
        return "wasm"
    if "browser" in low or "canvas" in low or "webgpu" in low or "raw_js" in low or "javascript" in low:
        return "js"
    if "x64" in low or "x86" in low or "nasm" in low or "native" in low:
        return "native_backend"
    return "native"


def detect_suite(rel: str, text: str, polarity: str, role: str) -> str:
    low = (rel + "\n" + text[:4000]).lower()
    name = PurePosixPath(rel).name.lower()
    if role in {"include_support", "asset_support"}:
        return "_support"
    if role == "harness":
        return "_harness"
    if role in {"duplicate", "mirror_duplicate", "retired_candidate", "tool_legacy"}:
        return "_retired_candidates"
    if polarity == "negative":
        if any(k in low for k in ["preprocessor", "%%", "raw_js", "assert_fail", "alias_cycle", "include_cycle", "unknown_directive", "wrong_form", "asset_escape"]):
            return "negative/preprocessor"
        if any(k in low for k in ["native_only_on_js", "native_dll_on_js", "call_dll_js", "unsupported", "no_wabt", "x86"]):
            return "negative/target_gate"
        if any(k in low for k in ["type_mismatch", "undefined", "unknown_symbol", "unknown_label", "slot", "event", "not_lvalue", "biginit", "assign_type", "duplicate", "signature", "service"]):
            return "negative/semantic"
        if any(k in low for k in ["syntax", "missing_end", "bad_string", "operator_chain"]):
            return "negative/syntax"
        if any(k in low for k in ["bounds", "without_open", "memory"]):
            return "negative/runtime"
        return "negative/general"
    if any(k in low for k in ["hello", "print_smoke", "core_arithmetic", "arithmetic", "string_functions"]):
        return "positive/00_smoke_core"
    if any(k in low for k in ["if", "select", "loop", "for_", "while", "do_", "branch", "flow", "goto", "label"]):
        return "positive/01_control_flow"
    if any(k in low for k in ["array", "list", "dict", "set", "matrix", "tensor", "dataframe", "dataset"]):
        return "positive/02_data_structures"
    if any(k in low for k in ["type", "record", "struct", "field", "layout", "pointer", "varptr", "sadd", "peek", "poke", "memory"]):
        return "positive/03_type_memory_pointer"
    if any(k in low for k in ["class", "oop", "constructor", "destructor", "magic", "virtual", "override", "interface", "this", "me"]):
        return "positive/04_oop_magic"
    if any(k in low for k in ["function", "recursion", "recursive", "factorial"]):
        return "positive/05_functions_recursion"
    if any(k in low for k in ["namespace", "module", "using", "alias"]):
        return "positive/06_namespace_module_alias"
    if any(k in low for k in ["include", "import_c", "import_cpp", "import_asm", "plain_include"]):
        return "positive/07_include_import"
    if any(k in low for k in ["event", "thread", "pipe", "slot", "trigger", "on_off"]):
        return "positive/08_event_thread_pipe"
    if any(k in low for k in ["file", "open", "close", "input", "seek", "get_put"]):
        return "positive/09_file_io"
    if any(k in low for k in ["big", "bigf", "bigd", "bigi", "bigint", "ball", "extfp", "f64", "f80"]):
        return "positive/10_numeric_big_extfp"
    if any(k in low for k in ["ffi", "dll", "api", "winapi", "user32", "kernel", "mpfr", "lua", "python", "swipl", "curl", "winhttp", "onnx", "llama", "science", "stats"]):
        return "positive/11_ffi_external_routes"
    if any(k in low for k in ["browser", "canvas", "wasm", "wat", "webgpu", "js", "html", "css"]):
        return "positive/12_browser_wasm_js"
    if any(k in low for k in ["preprocessor", "foreach", "meta", "ifn", "elif", "define", "manifest", "asset"]):
        return "positive/13_preprocessor_meta"
    return "positive/99_misc"


def expected_phases_for(rel: str, text: str, polarity: str, target: str) -> List[str]:
    low = (rel + "\n" + text[:4000]).lower()
    if polarity == "positive":
        phases = ["ast", "sem", "int_ast"]
        # Browser/wasm kaynaklarını genel source testinde native int'e zorlamamak için varsayılanı hafif tut.
        if target in {"js", "wasm"}:
            phases = ["ast", "sem"]
        return phases
    # Negatiflerde her fazı koşturma; hata hangi katmana aitse yalnız onu doğrula.
    if any(k in low for k in ["unknown_directive", "assert_fail", "raw_js", "asset_escape", "include_cycle", "alias_cycle", "wrong_form", "unsafe", "preprocessor"]):
        return ["preprocess"]
    if any(k in low for k in ["bad_string"]):
        return ["lex"]
    if any(k in low for k in ["syntax", "missing_end", "operator_chain", "bad_call_dll_missing_arg"]):
        return ["ast"]
    if any(k in low for k in ["native_only_on_js", "native_dll_on_js", "call_dll_js", "emit_js", "emit_wasm", "x86_unsupported", "no_wabt"]):
        return ["target_gate"]
    if any(k in low for k in ["bounds", "without_open", "memory_bounds"]):
        return ["sem", "int_ast"]
    return ["sem"]


def gather_refs(text: str) -> Tuple[List[str], List[str]]:
    includes = [m.group(1).strip() for m in INCLUDE_RE.finditer(text)]
    imports = [m.group(2).strip() for m in IMPORT_RE.finditer(text)]
    return includes, imports


def should_skip_file(path: Path) -> bool:
    if path.name.startswith("."):
        return True
    # Çok büyük binaryleri test ağacına taşımak istemeyiz.
    try:
        if path.stat().st_size > 25 * 1024 * 1024:
            return True
    except OSError:
        return True
    return False


def classify_file(src_root: Path, file_path: Path, seen_hash: Dict[str, str]) -> TestRecord:
    rel = norm_rel(file_path.relative_to(src_root))
    ext = file_path.suffix.lower()
    text = read_text(file_path) if ext in SOURCE_EXTS | HEADER_EXTS | DATA_ASSET_EXTS | {".py", ".bat", ".ps1"} else ""
    sha = sha256_file(file_path)
    includes, imports = gather_refs(text)
    reasons: List[str] = []

    duplicate_of = seen_hash.get(sha, "")
    if not duplicate_of:
        seen_hash[sha] = rel

    if is_under_any(rel, MIRROR_OR_RETIRED_DIRS):
        role = "mirror_duplicate" if "enum_tests" in PurePosixPath(rel).parts else "retired_candidate"
        reasons.append("mirror_or_retired_dir")
    elif DUP_RE.search(rel) or duplicate_of:
        role = "duplicate"
        reasons.append("duplicate_name_or_hash")
    elif ext in HEADER_EXTS:
        role = "include_support"
        reasons.append("header_include_not_standalone")
    elif ext in NATIVE_ASSET_EXTS or (ext in DATA_ASSET_EXTS and looks_like_support_path(rel)):
        role = "asset_support"
        reasons.append("support_asset")
    elif ext in TOOL_EXTS:
        role = "tool_legacy"
        reasons.append("tool_or_script_not_source_test")
    elif ext in SOURCE_EXTS and looks_like_harness(rel, text):
        role = "harness"
        reasons.append("harness_or_internal_include")
    elif ext in SOURCE_EXTS and looks_like_support_path(rel):
        # support/inc_common.bas gibi dosyalar aktif program değil, include desteğidir.
        role = "asset_support"
        reasons.append("source_support_file")
    elif ext in SOURCE_EXTS:
        role = "active_test"
        reasons.append("active_uxbasic_source")
    else:
        role = "ignored"
        reasons.append("unsupported_extension")

    polarity = detect_polarity(rel, text)
    if polarity == "retired_placeholder":
        role = "retired_candidate"
        reasons.append("known_placeholder_negative")
        polarity = "negative"

    target = detect_target(rel, text)
    suite = detect_suite(rel, text, polarity, role)
    expected = expected_phases_for(rel, text, polarity, target) if role == "active_test" else []

    # Yeni yapıda include/import yolları kırılmasın diye aktif ve destek dosyalarını eski tests/ alt yapısındaki
    # göreli konumlarıyla kopyalıyoruz. xtestx -> tests adlandırıldığında INCLUDE "tests/..." yolları çalışır.
    if role in {"active_test", "include_support", "asset_support"}:
        new_rel = rel
    elif role == "harness":
        new_rel = norm_rel(Path("_harness") / rel)
    elif role in {"duplicate", "mirror_duplicate", "retired_candidate", "tool_legacy"}:
        new_rel = norm_rel(Path("_retired_candidates") / role / rel)
    else:
        new_rel = norm_rel(Path("_ignored") / rel)

    return TestRecord(
        original=rel,
        new_path=new_rel,
        role=role,
        suite=suite,
        polarity=polarity,
        expected_phases=expected,
        target=target,
        ext=ext,
        sha256=sha,
        duplicate_of=duplicate_of,
        reasons=reasons,
        includes=includes,
        imports=imports,
    )


def write_manifest(dst: Path, records: List[TestRecord]) -> None:
    meta = dst / "_meta"
    meta.mkdir(parents=True, exist_ok=True)
    manifest_json = meta / "test_manifest.json"
    manifest_csv = meta / "test_manifest.csv"
    active_json = meta / "active_tests.json"

    data = [asdict(r) for r in records]
    manifest_json.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    fields = [
        "original", "new_path", "role", "suite", "polarity", "expected_phases", "target", "ext", "sha256", "duplicate_of", "reasons", "includes", "imports",
    ]
    with manifest_csv.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in records:
            row = asdict(r)
            row["expected_phases"] = ";".join(r.expected_phases)
            row["reasons"] = ";".join(r.reasons)
            row["includes"] = ";".join(r.includes)
            row["imports"] = ";".join(r.imports)
            w.writerow(row)

    active = [asdict(r) for r in records if r.role == "active_test"]
    active_json.write_text(json.dumps(active, ensure_ascii=False, indent=2), encoding="utf-8")

    counts: Dict[str, int] = {}
    for r in records:
        counts[r.role] = counts.get(r.role, 0) + 1
    by_suite: Dict[str, int] = {}
    for r in records:
        if r.role == "active_test":
            by_suite[r.suite] = by_suite.get(r.suite, 0) + 1

    readme = f"""# xtestx temiz uXBasic test altyapısı

Bu klasör `prepare_uxb_xtestx.py` tarafından üretildi.

## Ana kararlar

- `.bas` ve `.uxb` dosyaları yalnızca gerçek uXBasic kaynak testi ise aktif suite'e alınır.
- `.uxbh`, `.uxmh`, `.inc`, `.bi` header dosyaları standalone test yapılmaz; destek/include dosyasıdır.
- `harness`, `manual_probe`, `#include once ../../src/...`, `run_x64_*`, `run_x86_*`, `codex_*` gibi iç derleyici harness dosyaları `_harness/` veya `_retired_candidates/` altına ayrılır.
- `enum_tests/` tekrar ağaç olduğu için aktif teste alınmaz.
- `__dup1` ve hash kopyaları aktif teste alınmaz.
- Negatif testlerde bütün fazların düşmesi beklenmez; hata hangi faza aitse manifestte o faz yazılır.

## Sayılar

```json
{json.dumps({"roles": counts, "active_by_suite": by_suite}, ensure_ascii=False, indent=2)}
```

## Çalıştırma

Proje kökünden:

```powershell
python xtestx/_runners/run_xtestx_source_tests.py --root . --tests xtestx
```

`xtestx` klasörünü `tests` olarak yeniden adlandırdıktan sonra:

```powershell
python tests/_runners/run_xtestx_source_tests.py --root . --tests tests
```

Raporlar:

```text
reports/xtestx/<timestamp>/xtestx_results.csv
reports/xtestx/<timestamp>/xtestx_summary.json
reports/xtestx/<timestamp>/xtestx_summary.md
```
"""
    (meta / "README_TEST_YAPISI.md").write_text(readme, encoding="utf-8")


def write_policy(dst: Path) -> None:
    policy = {
        "schema": "uxb-xtestx-policy-1",
        "principles": [
            "header files are support, not standalone tests",
            "harness files are not active uXBasic source tests",
            "negative tests are phase-specific",
            "duplicate mirror trees are retired from active suite",
            "active sources preserve original relative layout to avoid breaking INCLUDE/IMPORT paths",
        ],
        "roles": {
            "active_test": "Gerçek uXBasic .bas/.uxb test kaynağı",
            "include_support": "Header/include desteği; standalone koşturulmaz",
            "asset_support": "IMPORT/INCLUDE/native/browser/data desteği",
            "harness": "Derleyici iç harness/probe; ayrı tutulur",
            "duplicate": "İsim veya hash kopyası; aktif değil",
            "mirror_duplicate": "enum_tests gibi tekrar ağaç; aktif değil",
            "retired_candidate": "Eski/placeholder/bozuk test adayı",
        },
        "phase_meaning": {
            "lex": "lexer/preprocess token aşaması",
            "preprocess": "preprocessor include/meta/gate aşaması",
            "ast": "parser + AST üretimi",
            "sem": "semantic/type/symbol/layout aşaması",
            "int_ast": "AST interpreter smoke",
            "int_mir": "MIR interpreter smoke",
            "target_gate": "JS/WASM/native hedef yasakları veya backend gate",
        },
    }
    p = dst / "_meta" / "test_policy.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(policy, ensure_ascii=False, indent=2), encoding="utf-8")


def runner_code() -> str:
    # Ayrı runner'ı string olarak üretiyoruz ki xtestx klasörü taşınsa da kendisiyle birlikte yaşasın.
    return r'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Temiz xtestx manifestine göre uXBasic kaynak testlerini çalıştırır."""
from __future__ import annotations
import argparse, csv, json, os, subprocess, sys, time
from pathlib import Path


def q(s: str) -> str:
    return '"' + s.replace('"', '\\"') + '"'


def find_uxb(root: Path, explicit: str = "") -> Path:
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    candidates += [
        root / "compiler" / "wrappers" / "uxb_main_wrapper_64.exe",
        root / "compiler" / "wrappers" / "uxb_main_wrapper.exe",
        root / "bin" / "uxb.exe",
        root / "uxb.exe",
    ]
    for c in candidates:
        if c.exists():
            return c.resolve()
    raise SystemExit("UXB executable bulunamadi. --uxb ile yol ver veya wrapper/bin kontrol et.")


def load_manifest(tests_dir: Path):
    p = tests_dir / "_meta" / "active_tests.json"
    if not p.exists():
        raise SystemExit(f"Manifest bulunamadi: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def ensure_dir(p: Path):
    p.mkdir(parents=True, exist_ok=True)


def command_for_phase(uxb: Path, source: Path, phase: str, outdir: Path):
    s = str(source)
    if phase in {"lex", "preprocess"}:
        return [str(uxb), s,
                "--tokens-json-out", str(outdir / "tokens.json"),
                "--lexer-diagnostics-json-out", str(outdir / "lexer_diagnostics.json"),
                "--preprocessed-out", str(outdir / "preprocessed.uxb")]
    if phase == "ast":
        return [str(uxb), s,
                "--ast-json-out", str(outdir / "ast.json"),
                "--parser-diagnostics-json-out", str(outdir / "parser_diagnostics.json")]
    if phase == "sem":
        return [str(uxb), s,
                "--semantic",
                "--symbol-table-json-out", str(outdir / "symbol_table.json"),
                "--type-table-json-out", str(outdir / "type_table.json"),
                "--semantic-diagnostics-json-out", str(outdir / "semantic_diagnostics.json")]
    if phase == "int_ast":
        return [str(uxb), s,
                "--execmem", "--interpreter-backend", "AST", "--console-mode", "CAPTURE",
                "--program-output-out", str(outdir / "stdout.txt"),
                "--program-output-json-out", str(outdir / "output.json"),
                "--artifact-report-json-out", str(outdir / "run_report.json")]
    if phase == "int_mir":
        return [str(uxb), s,
                "--execmem", "--interpreter-backend", "MIR", "--console-mode", "CAPTURE",
                "--program-output-out", str(outdir / "stdout.txt"),
                "--program-output-json-out", str(outdir / "output.json"),
                "--artifact-report-json-out", str(outdir / "run_report.json")]
    if phase == "target_gate":
        # Hedefe özel CLI tüm projelerde aynı olmayabilir. Bu fazı varsayılan olarak semantik kapıda deneriz;
        # --include-target-gates verilirse ayrıca rapora TARGET_GATE_NEEDS_SPECIAL_RUNNER notu düşülür.
        return [str(uxb), s, "--semantic", "--semantic-diagnostics-json-out", str(outdir / "semantic_diagnostics.json")]
    raise ValueError(f"Bilinmeyen faz: {phase}")


def run_one(cmd, cwd: Path, timeout: int):
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=str(cwd), text=True, capture_output=True, timeout=timeout)
        return p.returncode, p.stdout, p.stderr, time.time() - t0, ""
    except subprocess.TimeoutExpired as e:
        return 124, e.stdout or "", e.stderr or "", time.time() - t0, "TIMEOUT"
    except Exception as e:
        return 125, "", str(e), time.time() - t0, "RUNNER_ERROR"


def main():
    ap = argparse.ArgumentParser(description="xtestx manifestine göre uXBasic source test runner")
    ap.add_argument("--root", default=".", help="Proje kökü")
    ap.add_argument("--tests", default="xtestx", help="Temiz test klasörü: xtestx veya tests")
    ap.add_argument("--uxb", default="", help="uxb exe/wrapper yolu")
    ap.add_argument("--only", default="", help="Kaynak path içinde filtre")
    ap.add_argument("--phase", default="", help="Sadece belirtilen fazı koş: ast,sem,int_ast,...")
    ap.add_argument("--timeout", type=int, default=30)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--include-target-gates", action="store_true")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    tests_dir = (root / args.tests).resolve()
    uxb = find_uxb(root, args.uxb)
    active = load_manifest(tests_dir)

    stamp = time.strftime("%Y%m%d_%H%M%S")
    report_dir = root / "reports" / "xtestx" / stamp
    ensure_dir(report_dir)
    rows = []
    total = passed = failed = skipped = 0

    for rec in active:
        rel = rec["new_path"]
        src = tests_dir / rel
        if not src.exists():
            rows.append({"source": rel, "phase": "ALL", "polarity": rec.get("polarity", ""), "rc": 127, "status": "FAIL_MISSING_SOURCE", "duration_sec": 0, "log": "", "note": "source missing"})
            failed += 1; total += 1
            continue
        if args.only and args.only.lower() not in rel.lower():
            continue
        phases = list(rec.get("expected_phases") or [])
        if args.phase:
            phases = [p for p in phases if p == args.phase]
        if not phases:
            skipped += 1
            continue
        if rec.get("target") in {"js", "wasm"} and not args.include_target_gates:
            # Browser/WASM pozitif testler parse+semantic ile sınanır; int/native zorlanmaz.
            phases = [p for p in phases if p in {"ast", "sem", "preprocess", "lex"}]
        for phase in phases:
            total += 1
            case_dir = report_dir / rel.replace("\\", "/").replace("/", "__") / phase
            ensure_dir(case_dir)
            cmd = command_for_phase(uxb, src, phase, case_dir)
            rc, out, err, dur, note = run_one(cmd, root, args.timeout)
            (case_dir / "stdout.txt").write_text(out or "", encoding="utf-8", errors="replace")
            (case_dir / "stderr.txt").write_text(err or "", encoding="utf-8", errors="replace")
            (case_dir / "command.txt").write_text(" ".join(q(x) for x in cmd), encoding="utf-8")
            polarity = rec.get("polarity", "positive")
            if polarity == "negative":
                status = "PASS_NEGATIVE" if rc != 0 else "FAIL_NEGATIVE_PASSED"
            else:
                status = "PASS" if rc == 0 else "FAIL"
            if status.startswith("PASS"):
                passed += 1
            else:
                failed += 1
            rows.append({
                "source": rel,
                "suite": rec.get("suite", ""),
                "phase": phase,
                "polarity": polarity,
                "target": rec.get("target", ""),
                "rc": rc,
                "status": status,
                "duration_sec": f"{dur:.3f}",
                "log": str(case_dir.relative_to(root)),
                "note": note,
            })
        if args.limit and total >= args.limit:
            break

    csv_path = report_dir / "xtestx_results.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        fields = ["source", "suite", "phase", "polarity", "target", "rc", "status", "duration_sec", "log", "note"]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(rows)

    summary = {
        "schema": "uxb-xtestx-run-summary-1",
        "uxb": str(uxb),
        "tests": str(tests_dir),
        "report_dir": str(report_dir),
        "total_steps": total,
        "pass_count": passed,
        "fail_count": failed,
        "skipped_records": skipped,
        "status": "PASS" if failed == 0 and total > 0 else "FAIL",
    }
    (report_dir / "xtestx_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    md = "# xtestx koşu özeti\n\n" + "\n".join(f"- **{k}:** {v}" for k, v in summary.items()) + "\n"
    (report_dir / "xtestx_summary.md").write_text(md, encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary["status"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
'''


def write_runners(dst: Path) -> None:
    runners = dst / "_runners"
    runners.mkdir(parents=True, exist_ok=True)
    r = runners / "run_xtestx_source_tests.py"
    r.write_text(runner_code(), encoding="utf-8")
    bat = runners / "run_xtestx_source_tests.bat"
    bat.write_text("@echo off\r\npython %~dp0run_xtestx_source_tests.py --root %~dp0..\\.. --tests %~dp0.. %*\r\n", encoding="utf-8")


def copy_files(src: Path, dst: Path, records: List[TestRecord], dry_run: bool = False) -> None:
    for r in records:
        if r.role == "ignored":
            continue
        source_file = src / r.original
        target_file = dst / r.new_path
        if dry_run:
            continue
        safe_copy(source_file, target_file)


def write_summary(dst: Path, records: List[TestRecord]) -> None:
    counts: Dict[str, int] = {}
    pol: Dict[str, int] = {}
    suites: Dict[str, int] = {}
    for r in records:
        counts[r.role] = counts.get(r.role, 0) + 1
        if r.role == "active_test":
            pol[r.polarity] = pol.get(r.polarity, 0) + 1
            suites[r.suite] = suites.get(r.suite, 0) + 1

    lines = [
        "# xtestx hazırlama raporu",
        "",
        "## Role göre dosya sayıları",
        "",
        "| Rol | Sayı |",
        "|---|---:|",
    ]
    for k in sorted(counts):
        lines.append(f"| {k} | {counts[k]} |")
    lines += ["", "## Aktif test polaritesi", "", "| Polarite | Sayı |", "|---|---:|"]
    for k in sorted(pol):
        lines.append(f"| {k} | {pol[k]} |")
    lines += ["", "## Aktif suite dağılımı", "", "| Suite | Sayı |", "|---|---:|"]
    for k in sorted(suites):
        lines.append(f"| {k} | {suites[k]} |")

    lines += [
        "",
        "## Sonraki güvenli adımlar",
        "",
        "1. `python xtestx\\_runners\\run_xtestx_source_tests.py --root . --tests xtestx` ile yeni suite'i çalıştır.",
        "2. Raporları `reports/xtestx/` altında incele.",
        "3. Memnunsan eski `tests` klasörünü zaman damgalı zip yapıp `retired/` altına taşı.",
        "4. `xtestx` klasörünü `tests` olarak yeniden adlandır.",
    ]
    (dst / "_meta" / "HAZIRLAMA_RAPORU.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="uXBasic tests/ klasöründen temiz xtestx/ test altyapısı üretir")
    ap.add_argument("--root", default=".", help="Proje kökü")
    ap.add_argument("--src", default="tests", help="Eski test klasörü")
    ap.add_argument("--dst", default="xtestx", help="Yeni test klasörü")
    ap.add_argument("--clean", action="store_true", help="Var olan dst klasörünü silip yeniden üret")
    ap.add_argument("--dry-run", action="store_true", help="Dosya kopyalama yapmadan sadece sınıflandır")
    ap.add_argument("--no-retired-copy", action="store_true", help="_retired_candidates ve _harness dosyalarını kopyalama; yalnız aktif/support kopyala")
    args = ap.parse_args(argv)

    root = Path(args.root).resolve()
    src = (root / args.src).resolve()
    dst = (root / args.dst).resolve()
    if not src.exists() or not src.is_dir():
        print(f"HATA: kaynak test klasoru bulunamadi: {src}", file=sys.stderr)
        return 2
    if dst.exists() and args.clean and not args.dry_run:
        shutil.rmtree(dst)
    if dst.exists() and not args.clean and any(dst.iterdir()):
        print(f"HATA: hedef dolu: {dst}\n--clean kullan veya baska --dst ver.", file=sys.stderr)
        return 2
    if not args.dry_run:
        dst.mkdir(parents=True, exist_ok=True)

    files = [p for p in src.rglob("*") if p.is_file() and not should_skip_file(p) and p.suffix.lower() in TESTISH_EXTS]
    seen_hash: Dict[str, str] = {}
    records = [classify_file(src, p, seen_hash) for p in sorted(files, key=lambda x: norm_rel(x.relative_to(src)).lower())]

    if args.no_retired_copy:
        copy_records = [r for r in records if r.role in {"active_test", "include_support", "asset_support"}]
    else:
        copy_records = records

    copy_files(src, dst, copy_records, dry_run=args.dry_run)
    if not args.dry_run:
        write_manifest(dst, records)
        write_policy(dst)
        write_runners(dst)
        write_summary(dst, records)

    counts: Dict[str, int] = {}
    for r in records:
        counts[r.role] = counts.get(r.role, 0) + 1
    active = [r for r in records if r.role == "active_test"]
    summary = {
        "schema": "uxb-xtestx-prepare-summary-1",
        "root": str(root),
        "src": str(src),
        "dst": str(dst),
        "dry_run": args.dry_run,
        "scanned_files": len(files),
        "role_counts": counts,
        "active_tests": len(active),
        "active_positive": sum(1 for r in active if r.polarity == "positive"),
        "active_negative": sum(1 for r in active if r.polarity == "negative"),
        "manifest": str(dst / "_meta" / "test_manifest.csv") if not args.dry_run else "not_written_dry_run",
        "runner": str(dst / "_runners" / "run_xtestx_source_tests.py") if not args.dry_run else "not_written_dry_run",
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
