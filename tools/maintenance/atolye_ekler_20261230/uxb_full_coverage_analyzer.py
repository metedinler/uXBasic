#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uXBasic Full Coverage Analyzer
==============================

Bu araç uXBasic kaynak klasörünü tarar ve lexer/surface/preprocessor/parser/AST/
semantic/MIR/interpreter/backend/runtime/JS/WASM/browser katmanlarında her yüzey
öğesinin gerçekten karşılığı var mı sorusuna kanıtlı CSV cevabı üretir.

Temel amaç:
- Lexer ve surface registry içinde görünen keyword/operator/type/library/file-extension öğelerini çıkarmak.
- Kaynak ağacındaki tüm dosyaları envanterlemek.
- Her öğeyi her mimari katmanda aramak.
- Sadece "bulundu/bulunmadı" demek yerine, hedef katmanın doğasına göre
  DIRECT / RUNTIME_SHIM / HOST_BRIDGE / COMPILE_TIME_ONLY / UNSUPPORTED gibi
  açıklamalı sonuç üretmek.
- JS, WAT ve WASM için ayrı referans sözlüğü de yazmak.

Kullanım örnekleri:
    python uxb_full_coverage_analyzer.py --src C:\\uxb
    python uxb_full_coverage_analyzer.py --src C:\\uxb\\src --out C:\\raporlar\\coverage
    python uxb_full_coverage_analyzer.py --zip src.zip --out coverage_out

Not:
- Bu bir derleyici değildir; statik analiz ve kanıt matrisi üretir.
- Kanıtlar regex ve kaynak metin eşleşmesine dayanır; sonuçlar "tasarım/uygulama
  kokusu" verir, son hüküm için derleme/test kapısı ile birlikte okunmalıdır.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# 1) Sabitler: durum sözlüğü ve katman tanımları
# ---------------------------------------------------------------------------

TEXT_EXTS = {
    ".fbs", ".bas", ".bi", ".c", ".cpp", ".cc", ".h", ".hpp",
    ".py", ".js", ".ts", ".json", ".csv", ".md", ".txt", ".bat",
    ".ps1", ".uxb", ".uxbasic", ".uxm", ".uxmh", ".hx", ".wat",
    ".wasm", ".html", ".css", ".yml", ".yaml", ".toml", ".ini",
}

SKIP_DIR_NAMES = {
    ".git", ".vscode", ".idea", "node_modules", "__pycache__", ".pytest_cache",
    "dist", "build", "tmp", "temp", "_work", "_retired", "release", "out",
}

# Katmanların aranacağı kaynak yolları. Bu liste hem son src yapısına hem de eski uxb/ köklü yapıya dayanır.
LAYER_SPECS: Dict[str, Tuple[str, ...]] = {
    "file_inventory": (".",),
    "lexer": ("src/parser/lexer", "src/parser/lexer.fbs", "parser/lexer", "parser/lexer.fbs"),
    "preprocessor": ("src/preprocessor", "src/parser/lexer/lexer_preprocess.fbs", "src/parser/lexer_preprocess.fbs"),
    "parser": ("src/parser/parser", "src/parser/parser.fbs"),
    "ast_contract": ("src/parser/ast.fbs", "src/parser/ast_contract.fbs", "src/parser/ast_contract_validate.fbs", "src/parser"),
    "semantic": ("src/semantic",),
    "type_binding": ("src/semantic/type", "src/semantic/type_binding", "src/semantic/mir_type", "src/semantic/mir_type_layout_bridge.fbs"),
    "layout": ("src/semantic/layout", "src/semantic/type_layout", "src/semantic/mir_type_layout_bridge.fbs"),
    "mir_lowering": ("src/mir", "src/semantic/mir", "src/semantic/mir_model.fbs"),
    "mir_registry": ("src/mir/mir_surface_registry.fbs", "src/mir/mir_surface_closure.fbs", "src/semantic/mir_model.fbs"),
    "mir_verify_json": ("src/semantic/mir_verify", "src/semantic/mir_export", "src/semantic/mir_json", "src/semantic/mir_model.fbs"),
    "ast_interpreter": ("src/interpreter/ast", "src/interpreter", "src/runtime/exec"),
    "mir_interpreter": ("src/interpreter/mir", "src/interpreter", "src/semantic/mir_evaluator"),
    "runtime_service": ("src/runtime", "runtime", "runtime_ext"),
    "x64_ast": ("src/codegen/x64/code_generator.fbs", "src/codegen/x64/x64_codegen", "src/codegen/x64"),
    "x64_mir": ("src/codegen/x64/mir_x64", "src/codegen/x64"),
    "x86_backend": ("src/codegen/x86",),
    "js_transpiler": ("src/codegen/js", "tools/uxb_json_to_js.py", "tools/uxb_js_transpiler_wasm_backend.py"),
    "wasm_wat": ("src/codegen/wasm", "tools/uxb_json_to_wasm.py", "tools/uxb_js_transpiler_wasm_backend.py"),
    "browser_runtime": ("runtime/browser", "src/runtime/browser", "src/codegen/js", "src/codegen/wasm"),
    "ffi_bridge": ("src/codegen/x64/ffi", "src/codegen/x86/ffi", "src/build/interop", "src/codegen/x64", "src/codegen/x86"),
    "cli_build": ("src/cli", "src/backend", "src/build", "compiler/scripts", "tools"),
    "vscode_ide": ("vscode-extension", ".vscode", "ide"),
    "tests": ("tests", "src/tests"),
    "docs": ("docs", "README.md", "readme.md"),
}

RUNTIME_LAYERS = {"ast_interpreter", "mir_interpreter", "runtime_service", "x64_ast", "x64_mir", "x86_backend", "js_transpiler", "wasm_wat", "browser_runtime", "ffi_bridge"}
COMPILE_TIME_LAYERS = {"preprocessor", "parser", "ast_contract", "semantic", "type_binding", "layout", "mir_lowering", "mir_registry", "mir_verify_json"}
TARGET_LAYERS = {"x64_ast", "x64_mir", "x86_backend", "js_transpiler", "wasm_wat", "browser_runtime"}

STATUSES = [
    "DIRECT",              # katmanda doğal/doğrudan karşılık var
    "RUNTIME_SHIM",        # runtime çağrısı veya helper ile karşılanır
    "HOST_BRIDGE",         # host/browser/DLL/API/OS köprüsü gerekir
    "COMPILE_TIME_ONLY",   # derleme zamanı metadata/yönlendirme, runtime karşılığı beklenmez
    "CONTRACT_ONLY",       # sadece sözleşme/policy/matrix var, gerçek yürütme kanıtı zayıf
    "DIAGNOSTIC_ONLY",     # fail-closed veya diagnostic olarak tutulmuş
    "UNSUPPORTED",         # hedefin doğasına göre desteklenmemeli/desteklenemez
    "NOT_APPLICABLE",      # bu katmanda anlamlı beklenti yok
    "MISSING",             # beklenen iz/kanıt bulunmadı
]

# Bu sınıflar hedefe göre yorum üretmek için kullanılır.
COMPILE_TIME_NAMES = {
    "IMPORT", "INCLUDE", "USING", "ALIAS", "NAMESPACE", "MODULE", "MAIN",
    "DECLARE", "AS", "PUBLIC", "PRIVATE", "PROTECTED", "RESTRICTED", "FRIEND",
    "READONLY", "MUTABLE", "IMMUTABLE", "ABSTRACT", "FINAL", "SEALED", "STATIC",
    "BYREF", "BYVAL", "CDECL", "STDCALL", "DEFBYT", "DEFDBL", "DEFEXT",
    "DEFINT", "DEFLNG", "DEFSNG", "DEFSTR", "CONST",
}
TYPE_NAMES = {
    "BOOLEAN", "BYTE", "I8", "I16", "I32", "I64", "U8", "U16", "U32", "U64",
    "F32", "F64", "F80", "F128", "BALL", "BIGD", "BIGF", "BIGINT", "OBJECT",
    "PTR", "STRING", "STRPTR", "ANY", "VARIANT", "VOID",
}
DATA_STRUCTURE_NAMES = {"ARRAY", "LIST", "DICT", "SET", "TYPE", "CLASS", "INTERFACE", "ENUM"}
CONTROL_NAMES = {"IF", "THEN", "ELSE", "ELSEIF", "END", "SELECT", "CASE", "FOR", "TO", "STEP", "NEXT", "DO", "LOOP", "WHILE", "WEND", "UNTIL", "EXIT", "EACH", "IN", "GOTO", "GOSUB", "RETURN", "TRY", "CATCH", "FINALLY", "THROW", "ASSERT"}
IO_NAMES = {"PRINT", "INPUT", "OPEN", "CLOSE", "GET", "PUT", "SEEK", "CLS", "COLOR", "LOCATE", "EOF", "LOF", "PRINT_FILE", "INPUT_FILE", "LINE_INPUT_FILE"}
MEMORY_NAMES = {"PEEK", "PEEKB", "PEEKW", "PEEKD", "POKE", "POKEB", "POKEW", "POKED", "POKES", "MEMCOPY", "MEMCOPYB", "MEMCOPYW", "MEMCOPYD", "MEMFILL", "MEMFILLB", "MEMFILLW", "MEMFILLD", "SETNEWOFFSET", "VARPTR", "SADD", "LPTR", "CODEPTR", "SIZEOF", "OFFSETOF"}
HOST_LIBRARY_NAMES = {"JSON", "REGEX", "HTTP", "OS", "STRINGX", "LLAMA", "LUA", "PROLOG", "SQLITE", "CURL", "CRYPTO", "ARCHIVE", "IMAGE", "AUDIO", "MATH", "GRAPHICS", "SERVER", "ONNX", "WEBGPU", "BROWSER", "CANVAS"}
CONCURRENCY_NAMES = {"EVENT", "THREAD", "PARALEL", "PIPE", "SLOT", "TRIGGER", "ON", "OFF"}
OOP_NAMES = {"CLASS", "INTERFACE", "IMPLEMENTS", "METHOD", "MAGIC", "VIRTUAL", "OVERRIDE", "CONSTRUCTOR", "DESTRUCTOR", "NEW", "DELETE", "PROPERTY", "OPERATOR", "MIXIN", "DECORATOR", "THIS", "ME", "SUPER"}
DECLARATION_NAMES = {"DIM", "REDIM", "LOCAL_DECL", "GLOBAL_DECL", "PARAM_DECL"}
FFI_NAMES = {"DLL", "API", "CALL_DLL", "CALL_API", "CALL_RUNTIME", "CALL_BUILTIN", "CALL_EXTERNAL", "HOST_CALL", "LIBRARY_CALL", "EXTFP_CALL", "INLINE", "WIN64_ABI", "X86_ABI"}

STATIC_OPERATORS = [
    "=", "+", "-", "*", "/", "\\", "%", "^", "&", "|", "@", ".", ",", ":",
    "(", ")", "[", "]", "<", ">", "<=", ">=", "<>", "==", "!=", "+=", "-=",
    "*=", "/=", "\\=", "%=", "&=", "|=", "^=", "<<", ">>", "<<=", ">>=",
    "++", "--", "AND", "OR", "XOR", "NOT", "MOD", "SHL", "SHR", "ROL", "ROR", "IS", "IN",
]
STATIC_FILE_EXTS = [".BAS", ".UXB", ".UXBASIC", ".UXM", ".UXMH", ".BI", ".H", ".HX", ".JSON", ".MIR.JSON", ".AST.JSON", ".WAT", ".WASM", ".JS"]
STATIC_PREPROCESSOR = ["#IF", "#ELSE", "#ELSEIF", "#ENDIF", "#DEFINE", "#UNDEF", "#INCLUDE", "#PRAGMA", "#ERROR", "#WARNING", "DEFINE", "UNDEF", "PRAGMA"]

DIRECT_WASM_CORE = {
    "+", "-", "*", "/", "\\", "%", "=", "<>", "<", ">", "<=", ">=", "AND", "OR", "XOR", "NOT", "SHL", "SHR",
    "IF", "ELSE", "ELSEIF", "FOR", "NEXT", "DO", "LOOP", "WHILE", "UNTIL", "RETURN", "FUNCTION", "SUB",
    "DIM", "REDIM", "I8", "U8", "I16", "U16", "I32", "U32", "I64", "U64", "F32", "F64", "BOOLEAN", "BYTE", "PTR",
}
DIRECT_JS_CORE = DIRECT_WASM_CORE | {"STRING", "ARRAY", "LIST", "DICT", "SET", "CLASS", "NEW", "DELETE", "TRY", "CATCH", "FINALLY", "THROW", "JSON", "HTTP", "REGEX", "BROWSER", "CANVAS", "AUDIO", "WEBGPU"}

NEGATIVE_MARKERS = ["not supported", "unsupported", "not implemented", "pending", "beklemede", "diagnostic", "fail-closed", "blocked", "missing"]
CONTRACT_MARKERS = ["contract", "policy", "matrix", "registry", "surface", "capability", "gate", "decision"]
RUNTIME_MARKERS = ["runtime", "__uxb_rt", "host_call", "extern", "ffi", "call", "bridge", "shim"]

# ---------------------------------------------------------------------------
# 2) Veri sınıfları
# ---------------------------------------------------------------------------

@dataclass
class SourceFile:
    path: Path
    relpath: str
    size: int
    suffix: str
    line_count: int
    sha1: str
    text: str = ""

@dataclass
class Evidence:
    layer: str
    path: str
    line_no: int
    snippet: str
    evidence_kind: str

@dataclass
class SurfaceItem:
    name: str
    category: str
    kind: str
    origin: str
    token_name: str = ""
    syntax: str = ""
    example: str = ""
    group: str = ""
    aliases: List[str] = field(default_factory=list)

# ---------------------------------------------------------------------------
# 3) Dosya okuma, kök bulma, index hazırlama
# ---------------------------------------------------------------------------

def read_text(path: Path) -> str:
    for enc in ("utf-8-sig", "utf-8", "cp1254", "latin-1"):
        try:
            return path.read_text(encoding=enc, errors="ignore")
        except Exception:
            continue
    return ""


def norm_rel(root: Path, path: Path) -> str:
    try:
        return str(path.relative_to(root)).replace("\\", "/")
    except Exception:
        return str(path).replace("\\", "/")


def find_project_root(start: Path) -> Path:
    """Kullanıcının verdiği yer src olabilir, proje kökü olabilir, eski uxb/ yapısı olabilir."""
    p = start.resolve()
    if p.is_file() and p.suffix.lower() == ".zip":
        raise ValueError("ZIP için --zip kullan veya dosyayı önce aç.")
    candidates = [p] + list(p.parents)
    for c in candidates:
        if (c / "src" / "parser").is_dir() and (c / "src" / "codegen").is_dir():
            return c
        if c.name.lower() == "src" and (c / "parser").is_dir() and (c / "codegen").is_dir():
            return c.parent
        if (c / "uxb" / "src" / "parser").is_dir():
            return c / "uxb"
    # En kötü durumda verilen klasörü kök say; araç yine dosya envanteri çıkarır.
    return p


def iter_source_files(root: Path, include_dist: bool = False) -> List[SourceFile]:
    out: List[SourceFile] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        parts = set(path.parts)
        if not include_dist and any(x in parts for x in SKIP_DIR_NAMES):
            continue
        suffix = path.suffix.lower()
        if suffix not in TEXT_EXTS:
            continue
        try:
            size = path.stat().st_size
        except OSError:
            continue
        if size > 3_000_000:
            continue
        text = read_text(path)
        rel = norm_rel(root, path)
        sha1 = hashlib.sha1(text.encode("utf-8", errors="ignore")).hexdigest()
        out.append(SourceFile(path=path, relpath=rel, size=size, suffix=suffix, line_count=text.count("\n") + 1, sha1=sha1, text=text))
    out.sort(key=lambda f: f.relpath.lower())
    return out


def layer_files(root: Path, all_files: Sequence[SourceFile], layer: str) -> List[SourceFile]:
    specs = LAYER_SPECS[layer]
    selected: List[SourceFile] = []
    seen: set[str] = set()
    for spec in specs:
        p = (root / spec).resolve()
        for sf in all_files:
            try:
                sp = sf.path.resolve()
            except Exception:
                continue
            ok = False
            if p.is_file() and sp == p:
                ok = True
            elif p.is_dir():
                try:
                    sp.relative_to(p)
                    ok = True
                except Exception:
                    ok = False
            else:
                # spec yolu yoksa relpath içinde arama yap.
                spec_norm = spec.replace("\\", "/").lower().strip("/")
                if spec_norm and spec_norm in sf.relpath.lower():
                    ok = True
            if ok and sf.relpath not in seen:
                selected.append(sf)
                seen.add(sf.relpath)
    return selected

# ---------------------------------------------------------------------------
# 4) Surface çıkarımı
# ---------------------------------------------------------------------------

def add_item(items: Dict[str, SurfaceItem], item: SurfaceItem) -> None:
    key = item.name.upper().strip()
    if not key:
        return
    item.name = key
    if not item.syntax:
        item.syntax = key
    if not item.example:
        item.example = example_for(key, item.category)
    if not item.group:
        item.group = classify_group(key, item.category)
    old = items.get(key)
    if old is None:
        items[key] = item
        return
    # Aynı yüzey farklı kaynaklarda bulunursa origin/alias bilgisini birleştir.
    origins = set(filter(None, old.origin.split("|")))
    origins.add(item.origin)
    old.origin = "|".join(sorted(origins))
    if item.token_name and not old.token_name:
        old.token_name = item.token_name
    for a in item.aliases:
        if a not in old.aliases:
            old.aliases.append(a)


def classify_group(name: str, category: str = "") -> str:
    n = name.upper()
    if category == "file_extension" or n.startswith("."):
        return "FILE_TYPE"
    if n in STATIC_OPERATORS:
        return "OPERATOR"
    if n in TYPE_NAMES:
        return "TYPE"
    if n in DATA_STRUCTURE_NAMES:
        return "DATA_STRUCTURE"
    if n in DECLARATION_NAMES:
        return "DECLARATION"
    if n in FFI_NAMES:
        return "FFI"
    if n in COMPILE_TIME_NAMES:
        return "COMPILE_TIME"
    if n in CONTROL_NAMES:
        return "CONTROL_FLOW"
    if n in IO_NAMES:
        return "IO"
    if n in MEMORY_NAMES:
        return "MEMORY"
    if n in HOST_LIBRARY_NAMES:
        return "HOST_LIBRARY"
    if n in CONCURRENCY_NAMES:
        return "CONCURRENCY"
    if n in OOP_NAMES:
        return "OOP"
    if category == "preprocessor_command":
        return "PREPROCESSOR"
    if category == "mir_opcode":
        return "MIR"
    if category == "runtime_symbol":
        return "RUNTIME"
    return "BUILTIN_OR_KEYWORD"


def classify_kind(name: str, category: str = "") -> str:
    group = classify_group(name, category)
    if group == "OPERATOR":
        return "operator"
    if group == "TYPE":
        return "data_type"
    if group == "DATA_STRUCTURE":
        return "data_structure"
    if group == "FILE_TYPE":
        return "file_extension"
    if group == "PREPROCESSOR":
        return "preprocessor_command"
    if group == "DECLARATION":
        return "declaration_statement"
    if group == "FFI":
        return "ffi_or_external_call_surface"
    if group in {"HOST_LIBRARY", "RUNTIME"}:
        return "runtime_or_library_surface"
    if group == "COMPILE_TIME":
        return "compile_time_directive"
    if group == "CONTROL_FLOW":
        return "control_statement"
    if group == "IO":
        return "io_statement"
    if group == "MEMORY":
        return "memory_intrinsic"
    if group == "OOP":
        return "oop_surface"
    if group == "CONCURRENCY":
        return "concurrency_surface"
    return "keyword_or_builtin"


def example_for(name: str, category: str = "") -> str:
    n = name.upper()
    examples = {
        "PRINT": 'PRINT "merhaba"',
        "INPUT": "INPUT x",
        "IF": "IF x > 0 THEN PRINT x",
        "FOR": "FOR i = 1 TO 10 : NEXT i",
        "DO": "DO WHILE x < 10 : LOOP",
        "SELECT": "SELECT CASE x",
        "DIM": "DIM x AS I32",
        "REDIM": "REDIM a(100)",
        "FUNCTION": "FUNCTION Topla(a AS I32, b AS I32) AS I32",
        "SUB": "SUB Main()",
        "CLASS": "CLASS Nokta",
        "TYPE": "TYPE Kayit",
        "IMPORT": 'IMPORT(C, "file.c")',
        "INCLUDE": 'INCLUDE "core.uxmh"',
        "CALL": 'CALL(DLL, "user32.dll", "MessageBoxA", ...)',
        "OPEN": 'OPEN "a.dat" FOR BINARY AS #1',
        "GET": "GET #1, , x",
        "PUT": "PUT #1, , x",
        "JSON": 'JSON.stringify veya host JSON çağrısı',
        "CANVAS": "CANVAS.RECT x,y,w,h",
        "WEBGPU": "WEBGPU pipeline host/browser köprüsü",
    }
    if n in examples:
        return examples[n]
    if n in STATIC_OPERATORS:
        if n in {"(", ")", "[", "]", ".", ",", ":"}:
            return f"syntax işareti {n}"
        return f"a {n} b"
    if n.startswith("."):
        return f"program{n.lower()}"
    if category == "preprocessor_command" or n.startswith("#"):
        return f"{n} ..."
    return n


def extract_case_strings_from_function(text: str, function_name: str) -> List[str]:
    pat = re.compile(r"Function\s+" + re.escape(function_name) + r"\b.*?End\s+Function", re.IGNORECASE | re.DOTALL)
    m = pat.search(text)
    scope = m.group(0) if m else text
    found: List[str] = []
    for line in scope.splitlines():
        if re.search(r"\bCase\b", line, re.IGNORECASE):
            for s in re.findall(r'"([^"]+)"', line):
                found.append(s)
    return found


def extract_lexer_items(root: Path, all_files: Sequence[SourceFile]) -> Dict[str, SurfaceItem]:
    items: Dict[str, SurfaceItem] = {}
    # Lexer keyword table canonical kaynak.
    candidates = [root / "src/parser/lexer/lexer_keyword_table.fbs", root / "src/parser/lexer_keyword_table.fbs"]
    for p in candidates:
        if not p.exists():
            continue
        text = read_text(p)
        for word in extract_case_strings_from_function(text, "IsKeyword"):
            if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", word):
                n = word.upper()
                add_item(items, SurfaceItem(n, "lexer_keyword", classify_kind(n), f"lexer:{norm_rel(root,p)}"))
        for word in extract_case_strings_from_function(text, "KeywordRequiresIdentifierAfter"):
            n = word.upper()
            if re.match(r"^[A-Z_][A-Z0-9_]*$", n):
                add_item(items, SurfaceItem(n, "lexer_keyword", classify_kind(n), f"lexer_identifier_context:{norm_rel(root,p)}"))
    # Surface registry daha geniş kanonik yüzeydir.
    for p in [root / "src/surface/uxb_surface_registry.fbs", root / "surface/uxb_surface_registry.fbs"]:
        if not p.exists():
            continue
        text = read_text(p)
        for word in extract_case_strings_from_function(text, "UXBSurfaceKnown"):
            n = word.upper().strip()
            if n:
                cat = "file_extension" if n.startswith(".") else "surface_registry"
                add_item(items, SurfaceItem(n, cat, classify_kind(n, cat), f"surface_registry:{norm_rel(root,p)}"))
    # Statik operatörler ve dosya türleri, lexer okuyucusunda saklı kalmış olsa da matrise alınır.
    for op in STATIC_OPERATORS:
        add_item(items, SurfaceItem(op, "operator", "operator", "static_operator_seed"))
    for ext in STATIC_FILE_EXTS:
        add_item(items, SurfaceItem(ext, "file_extension", "file_extension", "static_file_extension_seed"))
    for pp in STATIC_PREPROCESSOR:
        add_item(items, SurfaceItem(pp, "preprocessor_command", "preprocessor_command", "static_preprocessor_seed"))
    for ff in sorted(FFI_NAMES):
        add_item(items, SurfaceItem(ff, "ffi_surface", classify_kind(ff, "ffi_surface"), "static_ffi_seed"))
    # Preprocessor dosyalarından # komutları ekle.
    for sf in all_files:
        if "preprocess" not in sf.relpath.lower() and "preprocessor" not in sf.relpath.lower():
            continue
        for m in re.finditer(r'"(#[A-Za-z_][A-Za-z0-9_]*|[A-Z_]{3,})"', sf.text):
            n = m.group(1).upper()
            if n in {"TRUE", "FALSE"}:
                continue
            add_item(items, SurfaceItem(n, "preprocessor_command", classify_kind(n, "preprocessor_command"), f"preprocessor:{sf.relpath}"))
    # MIR opcode çıkarımı.
    for sf in all_files:
        if "mir" not in sf.relpath.lower():
            continue
        for m in re.finditer(r'\bConst\s+(MIR_[A-Z0-9_]+|MIR_OP_[A-Z0-9_]+)\s+(?:As\s+String\s*)?=\s*"([A-Za-z0-9_]+)"', sf.text, re.IGNORECASE):
            n = m.group(2).upper()
            add_item(items, SurfaceItem(n, "mir_opcode", "mir_opcode", f"mir_const:{sf.relpath}", token_name=m.group(1).upper()))
        # Select Case op içindeki büyük MIR/surface opcode dizgileri.
        for m in re.finditer(r'Case\s+"([A-Z][A-Z0-9_]{1,})"', sf.text):
            n = m.group(1).upper()
            if n not in {"OK", "PASS", "FAIL", "TRUE", "FALSE"}:
                add_item(items, SurfaceItem(n, "mir_or_surface_opcode", classify_kind(n, "mir_opcode"), f"mir_case:{sf.relpath}"))
    # Runtime sembolleri.
    for sf in all_files:
        if "runtime" not in sf.relpath.lower() and "codegen" not in sf.relpath.lower():
            continue
        for m in re.finditer(r'(__uxb_[A-Za-z0-9_]+)', sf.text):
            sym = m.group(1)
            n = sym.upper()
            add_item(items, SurfaceItem(n, "runtime_symbol", "runtime_symbol", f"runtime_symbol:{sf.relpath}", syntax=sym, example=sym))
    return items

# ---------------------------------------------------------------------------
# 5) Kanıt arama ve durum çıkarımı
# ---------------------------------------------------------------------------

def surface_candidate_strings(item: SurfaceItem) -> List[str]:
    names = [item.name] + item.aliases
    if item.token_name:
        names.append(item.token_name)
    # Runtime sembolü uzun olduğunda kısa kök adını da aday yap.
    if item.name.startswith("__UXB_"):
        short = item.name.replace("__UXB_RT_", "").replace("__UXB_RUNTIME_", "").replace("__UXB_BUILTIN_", "")
        if short:
            names.append(short)
    out: List[str] = []
    for x in names:
        lx = x.lower().strip()
        if lx and lx not in out:
            out.append(lx)
    return out


def surface_patterns(item: SurfaceItem) -> List[re.Pattern[str]]:
    names = [item.name] + item.aliases
    if item.token_name:
        names.append(item.token_name)
    pats: List[re.Pattern[str]] = []
    for raw in names:
        n = raw.strip()
        if not n:
            continue
        # Operator gibi semboller için basit kaçış; keyword için kelime sınırı.
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", n):
            pats.append(re.compile(r"(?<![A-Za-z0-9_])" + re.escape(n) + r"(?![A-Za-z0-9_])", re.IGNORECASE))
            pats.append(re.compile(r"(?<![A-Za-z0-9_])MIR_" + re.escape(n) + r"(?![A-Za-z0-9_])", re.IGNORECASE))
            pats.append(re.compile(r"(?<![A-Za-z0-9_])" + re.escape(n) + r"_STMT(?![A-Za-z0-9_])", re.IGNORECASE))
        elif n.startswith("."):
            pats.append(re.compile(re.escape(n), re.IGNORECASE))
        else:
            pats.append(re.compile(re.escape(n), re.IGNORECASE))
    # Runtime sembolünden yüzey adı çıkarma: __uxb_rt_file_open -> FILE_OPEN / OPEN gibi.
    if item.name.startswith("__UXB_"):
        short = item.name.replace("__UXB_RT_", "").replace("__UXB_RUNTIME_", "").replace("__UXB_BUILTIN_", "")
        if short:
            pats.append(re.compile(re.escape(short), re.IGNORECASE))
    return pats


def find_evidence(item: SurfaceItem, files: Sequence[SourceFile], layer: str, max_hits: int = 4, layer_text_lower: str = "") -> List[Evidence]:
    # Hızlı ön eleme: aday kelime/sembol katman metninde yoksa regex taraması yapma.
    candidates = surface_candidate_strings(item)
    if layer_text_lower and not any(c in layer_text_lower for c in candidates):
        return []

    pats = surface_patterns(item)
    hits: List[Evidence] = []
    for sf in files:
        # Dosya düzeyi ön eleme pahalı satır taramasını azaltır.
        low_file = sf.text.lower()
        if not any(c in low_file for c in candidates):
            continue
        lines = sf.text.splitlines()
        for i, line in enumerate(lines, 1):
            low_line = line.lower()
            if not any(c in low_line for c in candidates):
                continue
            if any(rx.search(line) for rx in pats):
                low = line.lower()
                if any(x in low for x in NEGATIVE_MARKERS):
                    kind = "negative_or_diagnostic"
                elif any(x in low for x in RUNTIME_MARKERS):
                    kind = "runtime_or_bridge"
                elif any(x in low for x in CONTRACT_MARKERS):
                    kind = "contract_or_policy"
                else:
                    kind = "direct_text"
                snippet = re.sub(r"\s+", " ", line.strip())[:220]
                hits.append(Evidence(layer=layer, path=sf.relpath, line_no=i, snippet=snippet, evidence_kind=kind))
                if len(hits) >= max_hits:
                    return hits
    return hits

def has_real_implementation_evidence(hits: Sequence[Evidence]) -> bool:
    return any(h.evidence_kind in {"direct_text", "runtime_or_bridge"} and not re.search(r"contract|policy|matrix|diagnostic|unsupported|pending", h.snippet, re.I) for h in hits)


def infer_target_decision(item: SurfaceItem, layer: str, hits: Sequence[Evidence]) -> Tuple[str, str, str]:
    """Döndürür: status, support_mode, rationale."""
    n = item.name.upper()
    group = item.group or classify_group(n, item.category)
    hit_text = " | ".join(h.snippet for h in hits[:2])
    evidence_path = hits[0].path if hits else ""

    # Lexer ve kaynak yüzeyi.
    if layer == "lexer":
        if hits or item.origin.startswith("static_") or "lexer" in item.origin or "surface_registry" in item.origin:
            return "DIRECT", "LEXER_TOKEN_OR_SURFACE", f"{n} lexer yüzeyinde tanınan bir öğe olarak listelenmiş; kaynak {item.origin} olduğu için token/keyword/operator adayıdır."
        return "MISSING", "EXPECTED_SCAN", f"{n} lexer/surface kaynaklarında açık iz vermedi; eğer dil yüzeyinde kalacaksa lexer tablosunda veya surface registry içinde tekil kanıt üretilmelidir."

    # Dosya uzantısı runtime'da çalışmaz, parser/build politikasıdır.
    if group == "FILE_TYPE":
        if layer in {"preprocessor", "parser", "cli_build", "docs"}:
            st = "COMPILE_TIME_ONLY" if hits else "CONTRACT_ONLY"
            return st, "FILE_ROUTE", f"{n} bir kaynak/çıktı dosya türüdür; {layer} katmanında amaç çalıştırmak değil dosya yolunu, parser modunu veya çıktı rotasını belirlemektir."
        return "NOT_APPLICABLE", "FILE_ARTIFACT", f"{n} dosya uzantısı çalışma zamanı komutu değildir; {layer} katmanında makine kodu veya JS/WASM instruction beklenmez."

    # Preprocessor komutları.
    if group == "PREPROCESSOR":
        if layer == "preprocessor":
            return ("DIRECT" if hits else "MISSING", "PREPROCESSOR_DIRECT", f"{n} preprocessor komutudur; bu katmanda koşullu derleme/include/define akışını yöneten gerçek kural aranır.")
        if layer in RUNTIME_LAYERS:
            return "COMPILE_TIME_ONLY", "NO_RUNTIME_EXPECTED", f"{n} kaynak derlenmeden önce tüketilir; runtime veya backend tarafında opcode olarak taşınması gerekmez."
        return ("CONTRACT_ONLY" if hits else "NOT_APPLICABLE", "PREPROCESSOR_METADATA", f"{n} için {layer} katmanı yalnızca metadata veya kaynak konumu taşıyabilir; asıl icra preprocessor katmanındadır.")

    # Compile-time direktifleri ve type metadata.
    if group in {"COMPILE_TIME", "TYPE"}:
        if layer in {"parser", "ast_contract", "semantic", "type_binding", "layout", "mir_lowering", "mir_registry", "mir_verify_json", "docs", "tests"}:
            if hits:
                kind_status = "DIRECT" if layer in {"parser", "semantic", "type_binding", "layout"} else "CONTRACT_ONLY"
                return kind_status, "COMPILE_TIME_CONTRACT", f"{n} çalışma zamanı komutu değildir; {layer} katmanında tip/sözleşme/metadata bilgisinin taşınması yeterlidir ve kanıt bulundu: {evidence_path}."
            return "MISSING", "EXPECTED_CONTRACT", f"{n} runtime istemez ama {layer} katmanında tip/metadata izi beklenir; bulunmadıysa parser-semantik sözleşmesi kopabilir."
        if layer in TARGET_LAYERS or layer in {"runtime_service", "ast_interpreter", "mir_interpreter", "ffi_bridge", "browser_runtime"}:
            return "COMPILE_TIME_ONLY", "NO_NATIVE_EMIT", f"{n} derleme zamanı kararıdır; {layer} içinde gerçek instruction beklenmez, yalnızca rapor/diagnostic veya metadata izi olabilir."

    # Değişken/alan bildirimi: runtime komutu değil ama bellek ve local/global slot üretimini etkiler.
    if group == "DECLARATION":
        if layer in {"parser", "ast_contract", "semantic", "type_binding", "layout", "mir_lowering", "mir_registry", "mir_verify_json"}:
            return ("DIRECT" if hits else "MISSING", "DECLARATION_PIPELINE", f"{n} bildirim/storage yüzeyidir; {layer} içinde ad, tip, slot veya MIR storage rotası beklenir.")
        if layer in {"x64_ast", "x64_mir", "x86_backend", "js_transpiler", "wasm_wat"}:
            return ("DIRECT" if hits else "MISSING", "STORAGE_EMIT", f"{n} hedefte doğrudan komut olmayabilir ama local/global storage üretimini etkiler; backend içinde slot/local/global kanıtı aranır.")
        if layer in {"runtime_service", "browser_runtime", "ffi_bridge"}:
            return "NOT_APPLICABLE", "DECLARATION_NO_RUNTIME_CALL", f"{n} çalışma anında çağrılan servis değildir; runtime yerine semantic/layout/backend storage aşamasında tüketilir."

    # FFI / dış çağrı yüzeyi: native ve web hedeflerinde farklı davranır.
    if group == "FFI":
        if layer in {"parser", "ast_contract", "semantic", "mir_lowering", "mir_registry", "mir_verify_json"}:
            return ("CONTRACT_ONLY" if hits else "MISSING", "FFI_CONTRACT", f"{n} dış çağrı yüzeyidir; {layer} katmanında imza, çağrı sözleşmesi veya host-call rotası korunmalıdır.")
        if layer in {"x64_ast", "x64_mir", "x86_backend", "ffi_bridge", "runtime_service"}:
            return ("HOST_BRIDGE" if hits else "MISSING", "NATIVE_FFI_BRIDGE", f"{n} native tarafta doğrudan dil komutu değil DLL/API/ABI köprüsüdür; stub, resolver veya runtime sembolü kanıtı gerekir.")
        if layer == "js_transpiler":
            return "HOST_BRIDGE", "JS_CANNOT_NATIVE_DLL", f"{n} JS içinde Win32 DLL gibi doğrudan çalışmaz; Node native addon, server köprüsü veya izinli host bridge gerekir."
        if layer == "wasm_wat":
            return "HOST_BRIDGE", "WASM_IMPORT_REQUIRED", f"{n} saf WASM opcode değildir; dış fonksiyon ancak import edilmiş host fonksiyonu olarak bağlanabilir."
        if layer == "browser_runtime":
            return "UNSUPPORTED", "BROWSER_NATIVE_FFI_BLOCKED", f"{n} tarayıcı sandbox içinde native DLL/API çağrısı yapamaz; güvenli tasarımda blocked/unsupported kalmalıdır."

    # Data structure ve OOP: bazı hedeflerde native, bazılarında runtime/model gerekir.
    if group in {"DATA_STRUCTURE", "OOP"}:
        if layer in {"parser", "ast_contract", "semantic", "type_binding", "layout", "mir_lowering"}:
            return ("DIRECT" if hits else "MISSING", "STRUCTURAL_SEMANTIC", f"{n} yapısal bir dil öğesidir; {layer} katmanında AST/semantik/layout karşılığı gerekir çünkü alan, yöntem veya koleksiyon modeli burada kurulur.")
        if layer in {"x64_ast", "x64_mir", "runtime_service"}:
            if hits:
                mode = "RUNTIME_SHIM" if any(h.evidence_kind == "runtime_or_bridge" for h in hits) else "DIRECT"
                return mode, "NATIVE_OR_RUNTIME_OBJECT", f"{n} x64/native hatta ya doğrudan bellek modeliyle ya da runtime helper ile taşınır; kanıt {evidence_path} içinde bulundu."
            return "MISSING", "OBJECT_MODEL_EXPECTED", f"{n} için native hatta layout veya runtime nesne modeli beklenir; kanıt yoksa bu yüzey sadece parser seviyesinde kalmış olabilir."
        if layer == "js_transpiler":
            return ("DIRECT" if n in DIRECT_JS_CORE and hits else "RUNTIME_SHIM" if hits else "HOST_BRIDGE"), "JS_OBJECT_MODEL", f"{n} JS tarafında class/Array/Map/Set veya runtime wrapper ile temsil edilebilir; birebir BASIC bellek modeli için ara katman gerekebilir."
        if layer == "wasm_wat":
            return ("RUNTIME_SHIM" if hits else "HOST_BRIDGE"), "WASM_OBJECT_RUNTIME", f"{n} saf WAT instruction değildir; WASM içinde lineer bellek + runtime tablo/allocator ile temsil edilmelidir."

    # Host/library/platform yüzeyleri.
    if group in {"HOST_LIBRARY", "CONCURRENCY"}:
        if layer in {"parser", "ast_contract", "semantic", "mir_lowering", "mir_registry"}:
            return ("CONTRACT_ONLY" if hits else "MISSING", "HOST_SURFACE_ROUTE", f"{n} platform/host yüzeyidir; {layer} katmanında amaç doğrudan çalıştırmak değil host-call rotasını kaybetmemektir.")
        if layer in {"x64_ast", "x64_mir", "runtime_service", "ffi_bridge"}:
            return ("HOST_BRIDGE" if hits else "MISSING", "NATIVE_HOST_BRIDGE", f"{n} native tarafta OS/DLL/runtime servisi gerektirir; doğrudan aritmetik instruction gibi çevrilmez, köprü kanıtı aranır.")
        if layer == "js_transpiler":
            if n in {"JSON", "HTTP", "REGEX", "BROWSER", "CANVAS", "AUDIO", "WEBGPU"}:
                return ("DIRECT" if hits else "HOST_BRIDGE", "JS_WEB_API", f"{n} JS/browser ortamında Web API veya JS kütüphanesiyle karşılanabilir; kaynakta JS bağlayıcı varsa doğrudan sayılır, yoksa bridge gerekir.")
            return "HOST_BRIDGE", "JS_EXTERNAL_BRIDGE", f"{n} JS çekirdek instruction değildir; Node/browser eklentisi, wasm importu veya özel JS runtime modülü gerekir."
        if layer == "wasm_wat":
            return "HOST_BRIDGE", "WASM_IMPORT", f"{n} saf WASM opcode değildir; WAT tarafında import edilmiş host fonksiyonu veya JS glue kodu ile çağrılmalıdır."
        if layer == "browser_runtime":
            return ("HOST_BRIDGE" if hits or n in {"BROWSER", "CANVAS", "WEBGPU", "AUDIO", "HTTP", "JSON"} else "MISSING", "BROWSER_RUNTIME", f"{n} tarayıcıda güvenlik ve API izinleri nedeniyle browser runtime modülüne bağlanmalıdır; native DLL gibi davranamaz.")

    # IO ve memory.
    if group in {"IO", "MEMORY"}:
        if layer in {"parser", "ast_contract", "semantic", "mir_lowering", "mir_registry"}:
            return ("DIRECT" if hits else "MISSING", "LANGUAGE_CORE_ROUTE", f"{n} dil yüzeyinde gerçek bir komut/intrinsic olduğu için {layer} içinde AST/MIR rotası beklenir.")
        if layer in {"x64_ast", "x64_mir", "runtime_service"}:
            if hits:
                return "RUNTIME_SHIM", "NATIVE_RUNTIME_SERVICE", f"{n} native hedefte çoğunlukla runtime/helper çağrısıyla çalışır; kanıt {evidence_path} içinde bulunduğu için shim yolu vardır."
            return "MISSING", "RUNTIME_SERVICE_EXPECTED", f"{n} native makine kodunda tek instruction olmayabilir; runtime helper veya backend emitter kanıtı yoksa çalıştırma hattı eksiktir."
        if layer == "js_transpiler":
            mode = "DIRECT" if (n in {"PRINT", "INPUT", "CLS", "COLOR", "LOCATE"} and hits) else "HOST_BRIDGE"
            return mode, "JS_RUNTIME_OR_WEB_API", f"{n} JS tarafında console/DOM/IndexedDB/TypedArray gibi runtime karşılık ister; dosya ve bellek işlemleri çoğu zaman bridge gerektirir."
        if layer == "wasm_wat":
            if n in DIRECT_WASM_CORE and hits:
                return "DIRECT", "WASM_MEMORY_CORE", f"{n} lineer bellek/load-store modeliyle WAT tarafında doğrudan veya çok yakın karşılanabilir."
            return "HOST_BRIDGE", "WASM_IMPORT_OR_LINEAR_MEMORY", f"{n} saf WASM içinde OS dosya/console yoktur; import fonksiyonu veya lineer bellek runtime hilesi gerekir."

    # Operator ve kontrol akışı.
    if group in {"OPERATOR", "CONTROL_FLOW"}:
        if layer in {"parser", "ast_contract", "semantic", "mir_lowering", "mir_registry", "x64_ast", "x64_mir", "x86_backend"}:
            return ("DIRECT" if hits else "MISSING", "PORTABLE_CORE", f"{n} taşınabilir çekirdek öğesidir; {layer} katmanında doğrudan karşılık beklenir çünkü akış/ifade üretimi burada yapılır.")
        if layer == "js_transpiler":
            return ("DIRECT" if n in DIRECT_JS_CORE and hits else "MISSING" if n in DIRECT_JS_CORE else "HOST_BRIDGE", "JS_CORE", f"{n} JS dilinde doğal bir ifade/akış karşılığına sahip olabilir; kaynakta emitter izi varsa doğrudan sayılır.")
        if layer == "wasm_wat":
            return ("DIRECT" if n in DIRECT_WASM_CORE and hits else "MISSING" if n in DIRECT_WASM_CORE else "RUNTIME_SHIM", "WASM_CORE", f"{n} WAT tarafında blok/branch veya i32/i64/f32/f64 instruction ailesine indirilebilir; emitter izi yoksa core backend eksiktir.")
        if layer in {"runtime_service", "browser_runtime", "ffi_bridge"}:
            return "NOT_APPLICABLE", "CORE_NO_RUNTIME_EXPECTED", f"{n} temel ifade/akış öğesidir; normalde runtime servisi değil backend instruction üretimi beklenir."

    # Builtin/math/string.
    if group == "BUILTIN_OR_KEYWORD":
        if layer in {"parser", "ast_contract", "semantic", "mir_lowering", "mir_registry"}:
            return ("DIRECT" if hits else "MISSING", "BUILTIN_ROUTE", f"{n} builtin/keyword olarak dil modelinde rotalanmalıdır; {layer} içinde adı veya MIR karşılığı aranır.")
        if layer in {"x64_ast", "x64_mir", "runtime_service"}:
            if hits:
                return ("RUNTIME_SHIM" if any(h.evidence_kind == "runtime_or_bridge" for h in hits) else "DIRECT", "BUILTIN_NATIVE_OR_RUNTIME", f"{n} native hatta küçük builtin ise doğrudan, string/math runtime ise helper ile karşılanır; kanıt bulundu.")
            return "MISSING", "BUILTIN_IMPLEMENTATION_EXPECTED", f"{n} builtin olarak tanındıysa native/runtime yürütme izi beklenir; bulunmadıysa lexer yüzeyi uygulamaya bağlanmamış olabilir."
        if layer == "js_transpiler":
            return ("DIRECT" if n in DIRECT_JS_CORE and hits else "RUNTIME_SHIM", "JS_BUILTIN_OR_RUNTIME", f"{n} JS Math/String/Array fonksiyonuna veya uxb JS runtime fonksiyonuna indirilebilir; doğal JS karşılığı yoksa shim gerekir.")
        if layer == "wasm_wat":
            return ("DIRECT" if n in DIRECT_WASM_CORE and hits else "HOST_BRIDGE", "WASM_BUILTIN_IMPORT", f"{n} saf WAT çekirdeğinde yoksa host importu veya runtime fonksiyonu gerekir; özellikle string/math geniş yüzeyleri böyle taşınır.")

    # MIR ve runtime symbol satırları.
    if item.category == "mir_opcode":
        if layer in {"mir_lowering", "mir_registry", "mir_verify_json", "x64_mir", "wasm_wat", "js_transpiler"}:
            return ("DIRECT" if hits else "MISSING", "MIR_OPCODE_ROUTE", f"{n} MIR opcode olduğu için {layer} katmanında lowering/verify/emitter izi beklenir.")
        return ("CONTRACT_ONLY" if hits else "NOT_APPLICABLE", "MIR_METADATA", f"{n} MIR iç temsil adıdır; frontend keyword gibi lexer zorunluluğu yoktur ama dokümantasyon/diagnosticte görünebilir.")
    if item.category == "runtime_symbol":
        if layer in {"runtime_service", "x64_ast", "x64_mir", "ffi_bridge", "browser_runtime"}:
            return ("RUNTIME_SHIM" if hits else "MISSING", "RUNTIME_SYMBOL_BINDING", f"{item.syntax or n} runtime sembolüdür; çağrı üreten backend ve gerçek runtime servisi aynı sembolde buluşmalıdır.")
        return "NOT_APPLICABLE", "RUNTIME_INTERNAL", f"{item.syntax or n} iç runtime sembolüdür; lexer/parser yüzeyi olarak kullanılmaz."

    # Varsayılan.
    if hits:
        if any(h.evidence_kind == "negative_or_diagnostic" for h in hits):
            return "DIAGNOSTIC_ONLY", "NEGATIVE_EVIDENCE", f"{n} için {layer} içinde diagnostic/unsupported izi bulundu; bu bilinçli kapatma olabilir."
        if any(h.evidence_kind == "runtime_or_bridge" for h in hits):
            return "RUNTIME_SHIM", "RUNTIME_OR_BRIDGE_EVIDENCE", f"{n} için {layer} içinde runtime/bridge çağrısı görüldü; doğrudan değil yardımcı hatla karşılanıyor."
        if any(h.evidence_kind == "contract_or_policy" for h in hits):
            return "CONTRACT_ONLY", "CONTRACT_EVIDENCE", f"{n} için {layer} içinde policy/registry kanıtı var; gerçek yürütme dosyasında ayrıca kontrol edilmelidir."
        return "DIRECT", "TEXT_EVIDENCE", f"{n} için {layer} içinde doğrudan metinsel kanıt bulundu: {evidence_path}."
    return "MISSING", "NO_EVIDENCE", f"{n} için {layer} taramasında kanıt bulunmadı; bu katmanda beklenen bir öğeyse ilgili handler veya sözleşme eklenmelidir."

# ---------------------------------------------------------------------------
# 6) JS/WAT/WASM referansı
# ---------------------------------------------------------------------------

def target_reference_rows() -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    def add(target: str, name: str, family: str, direct: str, note: str, example: str = "") -> None:
        rows.append({
            "target": target,
            "name": name,
            "family": family,
            "directness": direct,
            "example": example,
            "note_tr": note,
        })
    # JavaScript dil/runtime yüzeyi.
    js = [
        ("let/const/var", "declaration", "DIRECT", "Değişken bağlama için JS doğal sözdizimidir.", "let x = 1;"),
        ("function", "procedure", "DIRECT", "SUB/FUNCTION alt kümesi JS fonksiyonuna indirilebilir.", "function f(a){return a+1}"),
        ("class", "oop", "DIRECT_OR_SHIM", "Basit class JS class ile karşılanır; destructor/operator overload gibi BASIC yüzeyleri shim ister.", "class C {}"),
        ("if/else/switch", "control", "DIRECT", "Koşullu akış JS dilinde doğrudan vardır.", "if (x) {} else {}"),
        ("for/while/do", "control", "DIRECT", "Döngü çekirdeği JS dilinde doğal karşılık bulur.", "for(let i=0;i<n;i++){}"),
        ("try/catch/finally", "exception", "DIRECT", "Hata yakalama JS içinde doğal sözdizimidir.", "try{}catch(e){}"),
        ("Array/Map/Set/Object", "data_structure", "DIRECT_OR_SHIM", "LIST/DICT/SET genellikle Array/Map/Set ile, BASIC uyumluluğu için wrapper ile taşınır.", "new Map()"),
        ("Math.*", "math", "DIRECT", "SIN/COS/LOG gibi fonksiyonlar JS Math ailesine indirilebilir.", "Math.sin(x)"),
        ("BigInt", "integer", "DIRECT_OR_SHIM", "64 bit üstü tamsayıda JS BigInt kullanılabilir; F80/F128 için ayrı runtime gerekir.", "123n"),
        ("console.log", "io", "RUNTIME_SHIM", "PRINT console veya DOM output üzerinden shim ile çalışır.", "console.log(x)"),
        ("prompt/input element", "io", "HOST_BRIDGE", "INPUT tarayıcı UI veya async form köprüsü ister.", "await ux.input()"),
        ("fetch", "network", "DIRECT_OR_BRIDGE", "HTTP yüzeyi browser/Node fetch ile bağlanabilir.", "fetch(url)"),
        ("CanvasRenderingContext2D", "graphics", "DIRECT_OR_BRIDGE", "CANVAS komutları JS Canvas API’ye çevrilebilir veya runtime wrapper çağırır.", "ctx.fillRect(x,y,w,h)"),
        ("WebAssembly.instantiate", "wasm_bridge", "HOST_BRIDGE", "WASM modül yükleme JS tarafında yapılır.", "WebAssembly.instantiate(bytes, imports)"),
        ("Worker", "thread", "HOST_BRIDGE", "THREAD/PARALEL JS Worker ile modellenebilir; paylaşımlı bellek kuralları gerekir.", "new Worker('w.js')"),
        ("import/export", "module", "COMPILE_TIME_OR_JS_MODULE", "uXBasic IMPORT ile JS module import birebir aynı değildir; manifest/preload kararı gerekir.", "import x from './x.js'"),
    ]
    for r in js:
        add("JS", *r)
    # WAT instruction aileleri.
    wat = [
        ("module", "module", "DIRECT", "WAT dosyası module ile başlar; uXBasic programı bir modül haline gelir.", "(module ...)"),
        ("func/call/return", "procedure", "DIRECT", "SUB/FUNCTION çekirdeği WAT func/call/return ile temsil edilir.", "(func $f (result i32) ...)"),
        ("param/result/local/global", "storage", "DIRECT", "Basit değişken ve fonksiyon imzası için WAT yerel/global alanları kullanılır.", "(local $x i32)"),
        ("block/loop/if/br/br_if", "control", "DIRECT", "IF/FOR/DO gibi akışlar structured control flow ile indirilir.", "(if (then ...) (else ...))"),
        ("i32.add/i64.add/f32.add/f64.add", "arith", "DIRECT", "Temel sayısal aritmetik WAT instruction ailesidir.", "i32.add"),
        ("i32.sub/i64.sub/f32.sub/f64.sub", "arith", "DIRECT", "Çıkarma işlemleri WAT instruction olarak vardır.", "i64.sub"),
        ("i32.mul/i64.mul/f32.mul/f64.mul", "arith", "DIRECT", "Çarpma işlemleri doğrudan opcode ailesidir.", "f64.mul"),
        ("i32.div_s/i32.div_u/i64.div_s/i64.div_u", "arith", "DIRECT", "Tamsayı bölme signed/unsigned ayrımıyla verilir; BASIC DIV semantiği seçilmelidir.", "i32.div_s"),
        ("f32.div/f64.div", "arith", "DIRECT", "Float bölme WAT içinde doğrudan vardır.", "f64.div"),
        ("i32.rem_s/i64.rem_s", "arith", "DIRECT", "MOD tamsayı remainder opcode ailesine iner.", "i64.rem_s"),
        ("i32.and/or/xor/shl/shr_s/shr_u/rotl/rotr", "bitwise", "DIRECT", "AND/OR/XOR/SHL/SHR/ROL/ROR bit işlemleri WAT içinde vardır.", "i32.shl"),
        ("i32.eq/ne/lt_s/le_s/gt_s/ge_s", "compare", "DIRECT", "Karşılaştırmalar bool için 0/1 sonucu verir.", "i32.lt_s"),
        ("i32.load/i32.store/i64.load/i64.store/f64.load/f64.store", "memory", "DIRECT_OR_RUNTIME", "PEEK/POKE veya array erişimi lineer memory ile yapılabilir; güvenlik sınırı runtime ister.", "i32.load"),
        ("memory/table/import/export/data/elem", "module_runtime", "HOST_BRIDGE", "Dosya, console, browser ve harici servisler import/export tablolarıyla bağlanır.", "(import \"env\" \"print\" (func ...))"),
    ]
    for r in wat:
        add("WAT", *r)
    # WASM binary kavramları.
    wasm = [
        ("Type section", "binary_section", "DIRECT", "Fonksiyon imzaları binary type section içinde tutulur.", "section 1"),
        ("Import section", "binary_section", "HOST_BRIDGE", "Runtime/host çağrıları import section ile dışarı bağlanır.", "section 2"),
        ("Function/Code sections", "binary_section", "DIRECT", "Çevrilen BASIC çekirdeğinin fonksiyon gövdeleri burada yer alır.", "section 3/10"),
        ("Memory/Data sections", "binary_section", "DIRECT_OR_RUNTIME", "Array/string/bellek modeli lineer memory ve data segmentleriyle taşınır.", "memory 0"),
        ("Export section", "binary_section", "DIRECT", "Dışarı açılacak fonksiyonlar export edilir.", "section 7"),
        ("Custom name/debug sections", "diagnostic", "CONTRACT_ONLY", "Kaynak haritası ve debug isimleri custom section ile taşınabilir.", "name section"),
        ("Host environment", "execution", "HOST_BRIDGE", "WASM tek başına dosya/console/DOM yapmaz; JS/host ortamı gerekir.", "imports.env"),
    ]
    for r in wasm:
        add("WASM", *r)
    return rows

# ---------------------------------------------------------------------------
# 7) Benzer/aynı amaçlı dosya tespiti
# ---------------------------------------------------------------------------

def function_names(text: str) -> List[str]:
    return re.findall(r"\b(?:Private\s+)?(?:Function|Sub)\s+([A-Za-z_][A-Za-z0-9_]*)", text, re.IGNORECASE)


def make_duplicate_report(files: Sequence[SourceFile]) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    by_hash: Dict[str, List[SourceFile]] = defaultdict(list)
    by_stem: Dict[str, List[SourceFile]] = defaultdict(list)
    by_functions: Dict[str, List[SourceFile]] = defaultdict(list)
    for sf in files:
        by_hash[sf.sha1].append(sf)
        stem_key = re.sub(r"[_\-]?(adim|step|phase|v)?\d+", "", sf.path.stem.lower())
        by_stem[stem_key].append(sf)
        funcs = sorted(set(function_names(sf.text)))
        if funcs:
            key = ",".join(funcs[:25])
            by_functions[key].append(sf)
    for sha, group in by_hash.items():
        if len(group) > 1:
            rows.append({
                "duplicate_type": "exact_same_text",
                "score": "1.00",
                "files": " | ".join(sf.relpath for sf in group[:8]),
                "reason_tr": "Bu dosyaların metin SHA1 değeri aynıdır; biri aktif, diğeri eski/kopya olabilir.",
            })
    for stem, group in by_stem.items():
        if len(group) > 1 and stem:
            rows.append({
                "duplicate_type": "similar_name",
                "score": "0.60",
                "files": " | ".join(sf.relpath for sf in group[:10]),
                "reason_tr": "Dosya adları aynı görevi çağrıştırıyor; wrapper mı yoksa eski-yeni çakışması mı diye mimari karar verilmelidir.",
            })
    for key, group in by_functions.items():
        if len(group) > 1:
            rows.append({
                "duplicate_type": "same_function_set",
                "score": "0.75",
                "files": " | ".join(sf.relpath for sf in group[:8]),
                "reason_tr": "Aynı fonksiyon/prosedür adları birden fazla dosyada geçiyor; tek kanonik sahip veya bilinçli facade ayrımı belirlenmelidir.",
            })
    # Önce önemli alanları öne al.
    rows.sort(key=lambda r: (r["duplicate_type"], r["files"]))
    return rows

# ---------------------------------------------------------------------------
# 8) Çıktı yazıcıları
# ---------------------------------------------------------------------------

def csv_write(path: Path, rows: Sequence[Dict[str, object]], fieldnames: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(fieldnames), lineterminator="\n")
        wr.writeheader()
        for row in rows:
            wr.writerow({k: row.get(k, "") for k in fieldnames})


def write_file_inventory(outdir: Path, files: Sequence[SourceFile]) -> None:
    rows = []
    for sf in files:
        rows.append({
            "relpath": sf.relpath,
            "suffix": sf.suffix,
            "size_bytes": sf.size,
            "line_count": sf.line_count,
            "sha1": sf.sha1,
        })
    csv_write(outdir / "uxb_file_inventory.csv", rows, ["relpath", "suffix", "size_bytes", "line_count", "sha1"])


def build_coverage(root: Path, all_files: Sequence[SourceFile], items: Dict[str, SurfaceItem]) -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
    layer_file_map = {layer: layer_files(root, all_files, layer) for layer in LAYER_SPECS if layer != "file_inventory"}
    layer_text_map = {layer: "\n".join(sf.text.lower() for sf in flist) for layer, flist in layer_file_map.items()}
    rows: List[Dict[str, object]] = []
    evidence_rows: List[Dict[str, object]] = []
    for item in sorted(items.values(), key=lambda x: (x.group, x.kind, x.name)):
        base: Dict[str, object] = {
            "surface_name": item.name,
            "surface_group": item.group,
            "surface_kind": item.kind,
            "category": item.category,
            "origin": item.origin,
            "token_name": item.token_name,
            "syntax": item.syntax,
            "example": item.example,
        }
        status_counts = Counter()
        for layer in [l for l in LAYER_SPECS if l != "file_inventory"]:
            hits = find_evidence(item, layer_file_map.get(layer, []), layer, layer_text_lower=layer_text_map.get(layer, ""))
            status, mode, rationale = infer_target_decision(item, layer, hits)
            status_counts[status] += 1
            base[f"{layer}_status"] = status
            base[f"{layer}_mode"] = mode
            base[f"{layer}_evidence_count"] = len(hits)
            base[f"{layer}_evidence"] = " || ".join(f"{h.path}:{h.line_no}:{h.snippet}" for h in hits[:2])
            base[f"{layer}_explanation_tr"] = rationale
            for h in hits:
                evidence_rows.append({
                    "surface_name": item.name,
                    "surface_group": item.group,
                    "surface_kind": item.kind,
                    "layer": h.layer,
                    "evidence_kind": h.evidence_kind,
                    "path": h.path,
                    "line_no": h.line_no,
                    "snippet": h.snippet,
                })
        # Genel karar: taşınabilir çekirdekte parser+semantic+MIR+bir backend bulunursa güçlü; host/compile-time ayrı değerlendirilir.
        if item.group in {"COMPILE_TIME", "TYPE", "FILE_TYPE", "PREPROCESSOR"}:
            final = "COMPILE_TIME_TRACKED" if status_counts["MISSING"] < len(LAYER_SPECS) // 2 else "COMPILE_TIME_GAP"
        elif item.group in {"HOST_LIBRARY", "CONCURRENCY"}:
            final = "BRIDGE_TRACKED" if (base.get("mir_lowering_status") != "MISSING" or base.get("runtime_service_status") != "MISSING" or base.get("browser_runtime_status") != "MISSING") else "BRIDGE_GAP"
        else:
            core_ok = base.get("parser_status") != "MISSING" and base.get("semantic_status") != "MISSING" and base.get("mir_lowering_status") != "MISSING"
            target_ok = any(base.get(x + "_status") in {"DIRECT", "RUNTIME_SHIM", "HOST_BRIDGE", "CONTRACT_ONLY"} for x in ["x64_ast", "x64_mir", "js_transpiler", "wasm_wat", "browser_runtime"])
            if core_ok and target_ok:
                final = "COVERED_OR_ROUTE_EXISTS"
            elif core_ok:
                final = "FRONTEND_ONLY_TARGET_GAP"
            else:
                final = "FRONTEND_OR_MIR_GAP"
        base["final_decision"] = final
        base["missing_layer_count"] = status_counts["MISSING"]
        base["direct_layer_count"] = status_counts["DIRECT"]
        base["shim_bridge_layer_count"] = status_counts["RUNTIME_SHIM"] + status_counts["HOST_BRIDGE"]
        base["contract_layer_count"] = status_counts["CONTRACT_ONLY"] + status_counts["COMPILE_TIME_ONLY"]
        rows.append(base)
    return rows, evidence_rows


def write_layer_summary(outdir: Path, rows: Sequence[Dict[str, object]]) -> List[Dict[str, object]]:
    summary: List[Dict[str, object]] = []
    for layer in [l for l in LAYER_SPECS if l != "file_inventory"]:
        c = Counter(str(r.get(f"{layer}_status", "")) for r in rows)
        total = sum(c.values())
        summary.append({
            "layer": layer,
            "total_items": total,
            **{s: c.get(s, 0) for s in STATUSES},
        })
    csv_write(outdir / "uxb_layer_summary.csv", summary, ["layer", "total_items"] + STATUSES)
    return summary


def write_target_reference(outdir: Path) -> None:
    rows = target_reference_rows()
    csv_write(outdir / "uxb_js_wat_wasm_reference.csv", rows, ["target", "name", "family", "directness", "example", "note_tr"])


def write_duplicate_report(outdir: Path, files: Sequence[SourceFile]) -> None:
    rows = make_duplicate_report(files)
    csv_write(outdir / "uxb_possible_duplicate_files.csv", rows, ["duplicate_type", "score", "files", "reason_tr"])


def make_markdown_summary(outdir: Path, root: Path, rows: Sequence[Dict[str, object]], layer_summary: Sequence[Dict[str, object]], duplicate_count: int) -> None:
    final_counts = Counter(str(r.get("final_decision", "")) for r in rows)
    group_counts = Counter(str(r.get("surface_group", "")) for r in rows)
    lines = [
        "# uXBasic Full Coverage Analizi",
        "",
        f"- Kaynak kök: `{root}`",
        f"- Üretilme zamanı: `{datetime.now().isoformat(timespec='seconds')}`",
        f"- Toplam yüzey öğesi: `{len(rows)}`",
        f"- Benzer/mükerrer dosya bulgusu: `{duplicate_count}`",
        "",
        "## Genel karar dağılımı",
    ]
    for k, v in sorted(final_counts.items()):
        lines.append(f"- `{k}`: `{v}`")
    lines += ["", "## Yüzey grupları"]
    for k, v in sorted(group_counts.items()):
        lines.append(f"- `{k}`: `{v}`")
    lines += ["", "## Katman özeti", "", "| Katman | DIRECT | RUNTIME_SHIM | HOST_BRIDGE | COMPILE_TIME_ONLY | CONTRACT_ONLY | DIAGNOSTIC_ONLY | UNSUPPORTED | NOT_APPLICABLE | MISSING |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for s in layer_summary:
        lines.append("| {layer} | {DIRECT} | {RUNTIME_SHIM} | {HOST_BRIDGE} | {COMPILE_TIME_ONLY} | {CONTRACT_ONLY} | {DIAGNOSTIC_ONLY} | {UNSUPPORTED} | {NOT_APPLICABLE} | {MISSING} |".format(**{k: s.get(k, 0) for k in ["layer"] + STATUSES}))
    lines += [
        "",
        "## Dosya açıklamaları",
        "",
        "- `uxb_full_surface_coverage.csv`: Her lexer/surface/preprocessor/MIR/runtime öğesinin her katmanda durumu, kanıtı ve açıklaması.",
        "- `uxb_layer_evidence_long.csv`: Kanıtlar uzun formatta; hangi dosyada hangi satırda bulunduğunu gösterir.",
        "- `uxb_file_inventory.csv`: Taranan kaynak dosyalarının listesi, boyutları ve SHA1 özetleri.",
        "- `uxb_layer_summary.csv`: Katman bazında kaç DIRECT/RUNTIME_SHIM/MISSING vb. var.",
        "- `uxb_js_wat_wasm_reference.csv`: JS, WAT ve WASM için doğal komut/API/instruction aileleri ve açıklamaları.",
        "- `uxb_possible_duplicate_files.csv`: Aynı amaçlı veya benzer görünen dosya adayları.",
        "",
        "## Okuma kuralı",
        "",
        "`DIRECT` her zaman 'tam bitti' demek değildir; kaynakta doğrudan handler/emitter/metin kanıtı var demektir. `CONTRACT_ONLY` policy/registry var ama gerçek icra hattı ayrıca doğrulanmalı demektir. `HOST_BRIDGE` JS/WASM/browser/OS gibi dış ortamı zorunlu kılar. `COMPILE_TIME_ONLY` runtime karşılığı beklenmeyen derleyici-yüzeyi öğesidir.",
    ]
    (outdir / "UXB_FULL_COVERAGE_ANALYSIS_SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_json_summary(outdir: Path, root: Path, rows: Sequence[Dict[str, object]], layer_summary: Sequence[Dict[str, object]]) -> None:
    data = {
        "schema_version": "uxb_full_coverage_analyzer.v1",
        "source_root": str(root),
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "surface_count": len(rows),
        "final_decision_counts": dict(Counter(str(r.get("final_decision", "")) for r in rows)),
        "surface_group_counts": dict(Counter(str(r.get("surface_group", "")) for r in rows)),
        "layer_summary": list(layer_summary),
    }
    (outdir / "uxb_full_coverage_summary.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

# ---------------------------------------------------------------------------
# 9) Ana çalışma akışı
# ---------------------------------------------------------------------------

def analyze(src: Path, outdir: Path, include_dist: bool = False) -> int:
    root = find_project_root(src)
    outdir.mkdir(parents=True, exist_ok=True)

    all_files = iter_source_files(root, include_dist=include_dist)
    write_file_inventory(outdir, all_files)

    items = extract_lexer_items(root, all_files)
    rows, evidence_rows = build_coverage(root, all_files, items)

    # Kolonları dinamik üret: sabit alanlar + her katmanın status/mode/evidence_count/evidence/explanation.
    base_cols = ["surface_name", "surface_group", "surface_kind", "category", "origin", "token_name", "syntax", "example", "final_decision", "missing_layer_count", "direct_layer_count", "shim_bridge_layer_count", "contract_layer_count"]
    layer_cols: List[str] = []
    for layer in [l for l in LAYER_SPECS if l != "file_inventory"]:
        layer_cols += [f"{layer}_status", f"{layer}_mode", f"{layer}_evidence_count", f"{layer}_evidence", f"{layer}_explanation_tr"]
    csv_write(outdir / "uxb_full_surface_coverage.csv", rows, base_cols + layer_cols)
    csv_write(outdir / "uxb_layer_evidence_long.csv", evidence_rows, ["surface_name", "surface_group", "surface_kind", "layer", "evidence_kind", "path", "line_no", "snippet"])
    layer_summary = write_layer_summary(outdir, rows)
    write_target_reference(outdir)
    dup_rows = make_duplicate_report(all_files)
    csv_write(outdir / "uxb_possible_duplicate_files.csv", dup_rows, ["duplicate_type", "score", "files", "reason_tr"])
    make_markdown_summary(outdir, root, rows, layer_summary, len(dup_rows))
    write_json_summary(outdir, root, rows, layer_summary)

    print(f"UXB_FULL_COVERAGE_OUT={outdir}")
    print(f"SOURCE_ROOT={root}")
    print(f"FILE_COUNT={len(all_files)}")
    print(f"SURFACE_COUNT={len(rows)}")
    print(f"EVIDENCE_COUNT={len(evidence_rows)}")
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="uXBasic lexer/surface/full-layer coverage matrix analyzer")
    ap.add_argument("--src", type=Path, help="uXBasic kaynak/proje klasörü. src klasörü de verilebilir.")
    ap.add_argument("--zip", type=Path, help="Kaynak zip dosyası. Geçici klasöre açılarak analiz edilir.")
    ap.add_argument("--out", type=Path, default=None, help="Çıktı klasörü. Varsayılan: <project>/dist/full_coverage/<timestamp>")
    ap.add_argument("--include-dist", action="store_true", help="dist/build/release gibi klasörleri de tara. Normalde kapalıdır.")
    args = ap.parse_args(argv)

    temp_dir: Optional[tempfile.TemporaryDirectory[str]] = None
    if args.zip:
        if not args.zip.exists():
            print(f"ZIP bulunamadı: {args.zip}", file=sys.stderr)
            return 2
        temp_dir = tempfile.TemporaryDirectory(prefix="uxb_cov_zip_")
        with zipfile.ZipFile(args.zip) as z:
            z.extractall(temp_dir.name)
        src = Path(temp_dir.name)
    elif args.src:
        src = args.src
    else:
        src = Path.cwd()

    root = find_project_root(src)
    outdir = args.out
    if outdir is None:
        outdir = root / "dist" / "full_coverage" / datetime.now().strftime("%Y%m%d_%H%M%S")
    rc = analyze(src, outdir, include_dist=args.include_dist)
    if temp_dir is not None:
        temp_dir.cleanup()
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
