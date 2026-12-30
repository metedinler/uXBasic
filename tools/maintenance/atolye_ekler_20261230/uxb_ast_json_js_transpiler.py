#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uXBasic AST JSON -> JavaScript Transpiler
=========================================

Amaç
----
Bu araç, uXBasic compiler'ın `--ast-json-out` çıktısını okuyup çalıştırılabilir
JavaScript üretir. Tasarım ilkesi şudur:

1. Parser/AST yüzeyindeki her node türü transpile edilir.
2. Tam JS karşılığı güvenli olan komutlar doğrudan JS'e indirilir.
3. Platforma, runtime'a veya native davranışa bağlı komutlar `__ux` runtime çağrısına
   indirilir; yani hiçbir parser komutu "unsupported" bırakılmaz.
4. AST JSON sözleşmesindeki `left/right/children/role/type/symbol` alanları birlikte
   desteklenir.
5. Çıktı tarayıcıda veya Node.js'te çalışabilir.

Kullanım
--------
    python uxb_ast_json_js_transpiler.py input.ast.json -o program.js
    node program.js

Opsiyonel:
    python uxb_ast_json_js_transpiler.py input.ast.json -o program.mjs --module esm
    python uxb_ast_json_js_transpiler.py input.ast.json -o program.js --no-runtime

Not
---
Bu dosya uXBasic kaynak ağacına şu konumla eklenebilir:
    uxb/tools/uxb_ast_json_js_transpiler.py

Compiler çağrısı tipik olarak:
    uxb_main_wrapper_64.exe program.bas --ast-json-out dist/program.ast.json
    python uxb/tools/uxb_ast_json_js_transpiler.py dist/program.ast.json -o dist/program.js
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
#  Parser / AST surface registry
# ---------------------------------------------------------------------------

# `src/parser/ast.fbs` içindeki ASTK_* yüzeyinin tamamı ve parser registry'de
# görülen ek legacy node adları. Bu liste bilinçli olarak geniş tutulur.
PARSER_AST_KINDS: Tuple[str, ...] = (
    # root / primitive
    "PROGRAM", "BLOCK", "IDENT", "NUMBER", "STRING", "BOOLEAN", "TYPE_REF",
    "PARAM_DECL", "RETURN_TYPE", "PRINT_ITEM", "PROMPT_EXPR", "INIT_EXPR",
    "SLOT_HEADER_ARGS",

    # expressions
    "BINARY", "UNARY", "TERNARY_EXPR", "CALL_EXPR", "FIELD_EXPR", "MEMBER_EXPR",
    "NEW_EXPR", "RANGE_EXPR", "INCDEC_EXPR", "INDEX_EXPR", "CAST_EXPR", "SIZEOF_EXPR",

    # declarations
    "DIM_STMT", "DIM_DECL", "DIM_BOUNDS", "REDIM_STMT", "REDIM_DECL",
    "CONST_STMT", "CONST_DECL", "TYPE_STMT", "TYPE_FIELD", "CLASS_STMT",
    "CLASS_FIELD", "CLASS_PROPERTY_DECL", "CLASS_PROPERTY_GET_STMT",
    "CLASS_PROPERTY_SET_STMT", "CLASS_METHOD_DECL", "CLASS_CONSTRUCTOR_DECL",
    "CLASS_DESTRUCTOR_DECL", "CLASS_OPERATOR_DECL", "CLASS_BASE_REF",
    "CLASS_IMPLEMENTS_REF", "INTERFACE_STMT", "INTERFACE_METHOD_DECL",
    "SUB_STMT", "FUNCTION_STMT", "DECLARE_SUB_STMT", "DECLARE_FUNCTION_STMT",
    "MODULE_STMT", "NAMESPACE_STMT", "MAIN_STMT", "IMPORT_STMT", "INCLUDE_STMT",
    "USING_STMT", "ALIAS_STMT",

    # statements
    "ASSIGN_STMT", "EXPR_STMT", "PRINT_STMT", "INPUT_STMT", "INPUTF_STMT",
    "INPUT_FILE_STMT", "IF_STMT", "ELSEIF_PART", "ELSE_PART", "SELECT_STMT",
    "CASE_BLOCK", "CASE_ELSE", "FOR_STMT", "FOR_EACH_STMT", "DO_STMT",
    "DO_EACH_STMT", "EXIT_STMT", "RETURN_STMT", "GOTO_STMT", "GOSUB_STMT",
    "LABEL_STMT", "CALL_STMT", "TRY_STMT", "TRY_BODY", "CATCH_PART",
    "FINALLY_PART", "THROW_STMT", "ASSERT_STMT", "OPEN_STMT", "CLOSE_STMT",
    "GET_STMT", "PUT_STMT", "SEEK_STMT", "DELETE_STMT", "INLINE_STMT",
    "EVENT_STMT", "SLOT_STMT", "PIPE_STMT", "THREAD_STMT", "PARALEL_STMT",
    "PARALLEL_STMT", "ON_STMT", "OFF_STMT", "TRIGGER_STMT", "INCDEC_STMT",

    # console / memory / misc parser commands
    "LOCATE_STMT", "COLOR_STMT", "CLS_STMT", "INC_STMT", "DEC_STMT",
    "RANDOMIZE_STMT", "POKEB_STMT", "POKEW_STMT", "POKED_STMT", "POKE_STMT",
    "POKES_STMT", "MEMCOPYB_STMT", "MEMCOPYW_STMT", "MEMCOPYD_STMT",
    "MEMFILLB_STMT", "MEMFILLW_STMT", "MEMFILLD_STMT", "SETNEWOFFSET_STMT",
    "DEFTYPE_STMT", "DEFINT_STMT", "DEFLNG_STMT", "DEFSNG_STMT", "DEFDBL_STMT",
    "DEFEXT_STMT", "DEFSTR_STMT", "DEFBYT_STMT", "SETSTRINGSIZE_STMT",
)

# Parser statement registry keyword yüzeyi. Bunlar AST kind olarak birebir çıkmayabilir;
# runtime registry ve coverage raporu için tutulur.
PARSER_KEYWORDS: Tuple[str, ...] = (
    "PRINT", "INLINE", "CALL", "IF", "SELECT", "FOR", "FOR EACH", "DO", "DO EACH",
    "GOTO", "GOSUB", "RETURN", "EXIT", "END", "TRY", "THROW", "ASSERT",
    "DELETE", "DECLARE", "SUB", "FUNCTION", "CONST", "DIM", "REDIM", "TYPE",
    "CLASS", "ABSTRACT CLASS", "FINAL CLASS", "SEALED CLASS", "INTERFACE",
    "NAMESPACE", "MODULE", "MAIN", "USING", "ALIAS", "DEFINT", "DEFLNG",
    "DEFSNG", "DEFDBL", "DEFEXT", "DEFSTR", "DEFBYT", "SETSTRINGSIZE",
    "INCLUDE", "IMPORT", "INPUT", "INPUTF", "OPEN", "CLOSE", "GET", "PUT",
    "SEEK", "LOCATE", "COLOR", "CLS", "INC", "DEC", "RANDOMIZE", "POKEB",
    "POKEW", "POKED", "POKE", "MEMCOPYB", "MEMFILLB", "POKES", "MEMCOPYW",
    "MEMCOPYD", "MEMFILLW", "MEMFILLD", "SETNEWOFFSET", "EVENT", "THREAD",
    "PARALEL", "PIPE", "SLOT", "ON", "OFF", "TRIGGER",
)

STATEMENT_KINDS = {k for k in PARSER_AST_KINDS if k.endswith("_STMT") or k in {"CASE_BLOCK", "CASE_ELSE", "ELSEIF_PART", "ELSE_PART", "TRY_BODY", "CATCH_PART", "FINALLY_PART", "CLASS_FIELD", "TYPE_FIELD", "PARAM_DECL"}}
EXPR_KINDS = {"IDENT", "NUMBER", "STRING", "BOOLEAN", "BINARY", "UNARY", "TERNARY_EXPR", "CALL_EXPR", "FIELD_EXPR", "MEMBER_EXPR", "NEW_EXPR", "RANGE_EXPR", "INCDEC_EXPR", "INDEX_EXPR", "CAST_EXPR", "SIZEOF_EXPR", "TYPE_REF"}


# ---------------------------------------------------------------------------
#  Helpers
# ---------------------------------------------------------------------------

_JS_RESERVED = {
    "break", "case", "catch", "class", "const", "continue", "debugger", "default",
    "delete", "do", "else", "export", "extends", "finally", "for", "function",
    "if", "import", "in", "instanceof", "let", "new", "return", "super", "switch",
    "this", "throw", "try", "typeof", "var", "void", "while", "with", "yield",
    "await", "async", "static", "of", "enum", "implements", "interface", "package",
    "private", "protected", "public", "null", "true", "false",
}


def js_string(value: Any) -> str:
    return json.dumps("" if value is None else str(value), ensure_ascii=False)


def js_obj(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def normalize_kind(kind: Any) -> str:
    return str(kind or "").strip().upper()


def normalize_role(role: Any) -> str:
    return str(role or "").strip().upper()


def sanitize_identifier(name: Any) -> str:
    s = str(name or "").strip()
    if not s:
        return "_"
    # uXBasic identifiers can contain dots in qualified names; JS identifier cannot.
    s = re.sub(r"[^0-9A-Za-z_$]", "_", s)
    if re.match(r"^[0-9]", s):
        s = "_" + s
    if s in _JS_RESERVED:
        s = "_" + s
    return s


def indent(text: str, level: int = 1) -> str:
    pad = "  " * level
    if text == "":
        return ""
    return "\n".join(pad + line if line else line for line in text.splitlines())


def strip_stmt_semicolon(text: str) -> str:
    t = text.strip()
    if t.endswith(";"):
        return t[:-1]
    return t


@dataclass
class TranspileOptions:
    module: str = "iife"          # iife | esm | cjs | bare
    runtime: bool = True
    async_main: bool = True
    strict: bool = False          # strict=True => unknown node becomes thrown compile error
    comments: bool = True
    source_name: str = ""
    runtime_name: str = "__ux"
    main_name: str = "main"


@dataclass
class EmitContext:
    opts: TranspileOptions
    declared: set[str] = field(default_factory=set)
    labels: Dict[str, int] = field(default_factory=dict)
    functions: Dict[str, str] = field(default_factory=dict)
    namespaces: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    seen_kinds: set[str] = field(default_factory=set)

    def warn(self, msg: str) -> None:
        self.warnings.add(msg) if hasattr(self.warnings, 'add') else self.warnings.append(msg)


# ---------------------------------------------------------------------------
#  AST access layer
# ---------------------------------------------------------------------------

class ASTNode:
    __slots__ = ("raw", "kind", "value", "op", "line", "column", "type", "symbol", "role", "left", "right", "children")

    def __init__(self, raw: Optional[Dict[str, Any]]):
        raw = raw or {}
        self.raw = raw
        self.kind = normalize_kind(raw.get("kind"))
        self.value = raw.get("value", "")
        self.op = raw.get("op", "")
        self.line = raw.get("line", raw.get("lineNo", 0)) or 0
        self.column = raw.get("column", raw.get("colNo", 0)) or 0
        self.type = raw.get("type", raw.get("typeName", "")) or ""
        self.symbol = raw.get("symbol", raw.get("symbolName", "")) or ""
        self.role = normalize_role(raw.get("role", ""))
        self.left = ASTNode(raw["left"]) if isinstance(raw.get("left"), dict) else None
        self.right = ASTNode(raw["right"]) if isinstance(raw.get("right"), dict) else None
        self.children = [ASTNode(ch) for ch in raw.get("children", []) if isinstance(ch, dict)]

    def loc(self) -> str:
        return f"{self.line}:{self.column}"

    def child_by_role(self, *roles: str) -> Optional["ASTNode"]:
        wanted = {normalize_role(r) for r in roles}
        for ch in self.children:
            if ch.role in wanted:
                return ch
        return None

    def children_by_role(self, *roles: str) -> List["ASTNode"]:
        wanted = {normalize_role(r) for r in roles}
        return [ch for ch in self.children if ch.role in wanted]

    def non_role_children(self) -> List["ASTNode"]:
        return [ch for ch in self.children if not ch.role]

    def payload(self, deep: bool = False) -> Dict[str, Any]:
        # compact node payload for JS runtime fallback
        base = {
            "kind": self.kind,
            "value": self.value,
            "op": self.op,
            "line": self.line,
            "column": self.column,
            "type": self.type,
            "symbol": self.symbol,
            "role": self.role,
        }
        if deep:
            base["left"] = self.left.payload(True) if self.left else None
            base["right"] = self.right.payload(True) if self.right else None
            base["children"] = [c.payload(True) for c in self.children]
        return base

    def text_hint(self) -> str:
        return str(self.value or self.symbol or self.type or self.op or self.kind)


def load_ast_json(path: Path) -> ASTNode:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict) and isinstance(data.get("root"), dict):
        return ASTNode(data["root"])
    if isinstance(data, dict) and data.get("kind"):
        return ASTNode(data)
    raise ValueError(f"AST JSON root not found in {path}")


# ---------------------------------------------------------------------------
#  Runtime JS
# ---------------------------------------------------------------------------

RUNTIME_JS = r'''
class UXBasicRuntime {
  constructor() {
    this.vars = Object.create(null);
    this.consts = Object.create(null);
    this.types = Object.create(null);
    this.classes = Object.create(null);
    this.namespaces = [];
    this.modules = Object.create(null);
    this.aliases = Object.create(null);
    this.files = Object.create(null);
    this.memory = new Uint8Array(1024 * 1024);
    this.offset = 0;
    this.labels = Object.create(null);
    this.gosubStack = [];
    this.eventHandlers = Object.create(null);
    this.slots = Object.create(null);
    this.pipes = Object.create(null);
    this.threads = Object.create(null);
    this.lastInput = "";
    this.stringSize = 0;
    this.colorState = { fg: null, bg: null };
    this.cursor = { row: 1, col: 1 };
    this.randomSeed = 123456789;
  }

  // ---------------- values / identifiers ----------------
  get(name) {
    name = String(name);
    if (Object.prototype.hasOwnProperty.call(this.vars, name)) return this.vars[name];
    if (Object.prototype.hasOwnProperty.call(this.consts, name)) return this.consts[name];
    return undefined;
  }
  set(name, value) { this.vars[String(name)] = value; return value; }
  define(name, value) { if (!Object.prototype.hasOwnProperty.call(this.vars, name)) this.vars[String(name)] = value; return this.vars[String(name)]; }
  defineConst(name, value) { this.consts[String(name)] = value; return value; }
  redim(name, dims) { this.vars[String(name)] = this.makeArray(dims); return this.vars[String(name)]; }
  makeArray(dims) {
    dims = Array.isArray(dims) ? dims.map(x => Math.max(0, Number(x) | 0)) : [Number(dims) | 0];
    const build = (i) => Array.from({ length: dims[i] || 0 }, () => i + 1 < dims.length ? build(i + 1) : 0);
    return build(0);
  }
  index(base, indices) {
    let v = base;
    for (const idx of indices) v = v?.[Number(idx) | 0];
    return v;
  }
  setIndex(nameOrBase, indices, value) {
    let base = typeof nameOrBase === 'string' ? this.get(nameOrBase) : nameOrBase;
    if (base == null) throw new Error('index assignment on null base');
    let ref = base;
    for (let i = 0; i < indices.length - 1; i++) ref = ref[Number(indices[i]) | 0];
    ref[Number(indices[indices.length - 1]) | 0] = value;
    return value;
  }
  field(base, field) { return base == null ? undefined : base[String(field)]; }
  setField(base, field, value) { if (base == null) throw new Error('field assignment on null base'); base[String(field)] = value; return value; }

  // ---------------- console ----------------
  print(...items) { console.log(items.map(v => v == null ? '' : String(v)).join(' ')); }
  input(promptText = '') {
    if (typeof window !== 'undefined' && typeof window.prompt === 'function') {
      this.lastInput = window.prompt(String(promptText || '')) ?? '';
      return this.lastInput;
    }
    // Node sync stdin fallback. Non-interactive runners get empty string.
    try {
      if (promptText) process.stdout.write(String(promptText));
      const fs = require('fs');
      const buf = fs.readFileSync(0, 'utf8');
      this.lastInput = String(buf).split(/\r?\n/)[0] ?? '';
      return this.lastInput;
    } catch (_) { this.lastInput = ''; return ''; }
  }
  cls() { if (console.clear) console.clear(); }
  locate(row, col) { this.cursor = { row: Number(row) || 1, col: Number(col) || 1 }; }
  color(fg, bg = null) { this.colorState = { fg, bg }; }

  // ---------------- math / builtins ----------------
  callBuiltin(name, args) {
    const n = String(name || '').toUpperCase();
    switch (n) {
      case 'ABS': return Math.abs(Number(args[0]));
      case 'SIN': return Math.sin(Number(args[0]));
      case 'COS': return Math.cos(Number(args[0]));
      case 'TAN': return Math.tan(Number(args[0]));
      case 'ATN': case 'ATAN': return Math.atan(Number(args[0]));
      case 'LOG': return Math.log(Number(args[0]));
      case 'EXP': return Math.exp(Number(args[0]));
      case 'SQR': case 'SQRT': return Math.sqrt(Number(args[0]));
      case 'INT': return Math.floor(Number(args[0]));
      case 'FIX': return Number(args[0]) < 0 ? Math.ceil(Number(args[0])) : Math.floor(Number(args[0]));
      case 'SGN': return Math.sign(Number(args[0]));
      case 'RND': return this.rnd(args[0]);
      case 'TIMER': return Date.now() / 1000;
      case 'LEN': return String(args[0] ?? '').length;
      case 'LEFT$': return String(args[0] ?? '').slice(0, Number(args[1]) | 0);
      case 'RIGHT$': { const s = String(args[0] ?? ''); return s.slice(Math.max(0, s.length - (Number(args[1]) | 0))); }
      case 'MID$': { const s = String(args[0] ?? ''); const start = Math.max(0, (Number(args[1]) | 0) - 1); const len = args.length > 2 ? Number(args[2]) | 0 : undefined; return len == null ? s.slice(start) : s.slice(start, start + len); }
      case 'VAL': return Number.parseFloat(String(args[0] ?? '')) || 0;
      case 'STR$': case 'STR': return String(args[0] ?? '');
      case 'CHR$': return String.fromCharCode(Number(args[0]) | 0);
      case 'ASC': return String(args[0] ?? '\0').charCodeAt(0) || 0;
      case 'UCASE$': return String(args[0] ?? '').toUpperCase();
      case 'LCASE$': return String(args[0] ?? '').toLowerCase();
      case 'TRIM$': return String(args[0] ?? '').trim();
      case 'SPACE$': return ' '.repeat(Math.max(0, Number(args[0]) | 0));
      case 'STRING$': return String(args[1] ?? '').slice(0, 1).repeat(Math.max(0, Number(args[0]) | 0));
      case 'PEEK': return this.peek(args[0], 1);
      case 'PEEKB': return this.peek(args[0], 1);
      case 'PEEKW': return this.peek(args[0], 2);
      case 'PEEKD': return this.peek(args[0], 4);
      case 'SIZEOF': return 8;
      case 'OFFSETOF': return 0;
      default:
        if (typeof globalThis[name] === 'function') return globalThis[name](...args);
        throw new Error('Unknown builtin/function: ' + name);
    }
  }
  rnd(seed) {
    if (seed !== undefined && Number(seed) < 0) this.randomSeed = (Math.abs(Number(seed)) | 0) || 1;
    this.randomSeed = (1103515245 * this.randomSeed + 12345) >>> 0;
    return this.randomSeed / 0x100000000;
  }
  randomize(seed = Date.now()) { this.randomSeed = (Number(seed) >>> 0) || 1; }

  // ---------------- memory ----------------
  ensureMemory(addr, bytes = 1) {
    addr = Number(addr) | 0;
    const need = addr + bytes;
    if (need <= this.memory.length) return;
    let n = this.memory.length;
    while (n < need) n *= 2;
    const next = new Uint8Array(n);
    next.set(this.memory);
    this.memory = next;
  }
  poke(addr, value, width = 1) {
    addr = Number(addr) | 0; value = Number(value) | 0; width = Number(width) | 0;
    this.ensureMemory(addr, width);
    for (let i = 0; i < width; i++) this.memory[addr + i] = (value >> (8 * i)) & 0xff;
  }
  peek(addr, width = 1) {
    addr = Number(addr) | 0; width = Number(width) | 0;
    this.ensureMemory(addr, width);
    let v = 0;
    for (let i = 0; i < width; i++) v |= this.memory[addr + i] << (8 * i);
    return v >>> 0;
  }
  memcopy(dst, src, bytes) {
    dst = Number(dst) | 0; src = Number(src) | 0; bytes = Number(bytes) | 0;
    this.ensureMemory(dst, bytes); this.ensureMemory(src, bytes);
    this.memory.copyWithin(dst, src, src + bytes);
  }
  memfill(dst, value, bytes) {
    dst = Number(dst) | 0; bytes = Number(bytes) | 0;
    this.ensureMemory(dst, bytes);
    this.memory.fill(Number(value) & 0xff, dst, dst + bytes);
  }

  // ---------------- file/runtime stubs ----------------
  open(...args) { return this.execRuntime('OPEN', args); }
  close(...args) { return this.execRuntime('CLOSE', args); }
  getFile(...args) { return this.execRuntime('GET', args); }
  putFile(...args) { return this.execRuntime('PUT', args); }
  seek(...args) { return this.execRuntime('SEEK', args); }
  include(path) { return this.execRuntime('INCLUDE', [path]); }
  import(kind, path) { return this.execRuntime('IMPORT', [kind, path]); }
  inline(...args) { return this.execRuntime('INLINE', args); }
  callDll(...args) { return this.execRuntime('CALL_DLL', args); }
  callApi(...args) { return this.execRuntime('CALL_API', args); }

  // ---------------- metadata / OOP / modules ----------------
  defineType(name, fields) { this.types[String(name)] = fields || []; }
  defineClass(name, body) { this.classes[String(name)] = body || {}; }
  newObject(name, args = []) { return { __class: String(name), __args: args }; }
  defineNamespace(name) { if (!this.namespaces.includes(String(name))) this.namespaces.push(String(name)); }
  defineModule(name) { this.modules[String(name)] = this.modules[String(name)] || {}; }
  using(name) { this.namespaces.push(String(name)); }
  alias(name, target) { this.aliases[String(name)] = String(target); }

  // ---------------- events / threading / pipe / slot ----------------
  event(name, payload) { this.eventHandlers[String(name)] = this.eventHandlers[String(name)] || []; return this.execRuntime('EVENT', [name, payload]); }
  slot(name, payload) { this.slots[String(name)] = payload; return payload; }
  pipe(name, payload) { this.pipes[String(name)] = this.pipes[String(name)] || []; if (payload !== undefined) this.pipes[String(name)].push(payload); return this.pipes[String(name)]; }
  thread(name, fn) { this.threads[String(name)] = fn || null; return this.execRuntime('THREAD', [name]); }
  parallel(payload) { return this.execRuntime('PARALLEL', [payload]); }
  trigger(name, payload) { return this.execRuntime('TRIGGER', [name, payload]); }
  on(name, handler) { this.eventHandlers[String(name)] = this.eventHandlers[String(name)] || []; this.eventHandlers[String(name)].push(handler); }
  off(name) { delete this.eventHandlers[String(name)]; }

  // ---------------- generic fallback ----------------
  execRuntime(op, args = []) {
    // Production code can replace this method to connect browser, node, dll bridge,
    // wasm bridge, file system, localhost bridge, etc.
    return { op, args };
  }
  execNode(node) { return this.execRuntime(node.kind || 'NODE', [node]); }
  noop(kind, payload = {}) { return this.execRuntime(kind, [payload]); }
}
'''.strip()


# ---------------------------------------------------------------------------
#  Transpiler
# ---------------------------------------------------------------------------

class JSBuilder:
    def __init__(self, ctx: EmitContext):
        self.ctx = ctx

    # ---------------- generic dispatch ----------------
    def emit_program(self, root: ASTNode) -> str:
        self.collect_labels(root)
        body = self.emit_block(root.children)
        report = self.coverage_report(root)
        if self.ctx.opts.comments:
            body = self.comment("uXBasic AST parser surface coverage: " + report) + "\n" + body
        return self.wrap_output(body)

    def emit_stmt(self, node: ASTNode) -> str:
        k = node.kind
        self.ctx.seen_kinds.add(k)
        method = getattr(self, f"stmt_{k.lower()}", None)
        if method:
            return method(node)
        if k in EXPR_KINDS:
            return self.emit_expr(node) + ";"
        return self.fallback_stmt(node)

    def emit_expr(self, node: Optional[ASTNode]) -> str:
        if node is None:
            return "undefined"
        k = node.kind
        self.ctx.seen_kinds.add(k)
        method = getattr(self, f"expr_{k.lower()}", None)
        if method:
            return method(node)
        # Some parser statement nodes can appear as child metadata; preserve them.
        if k in STATEMENT_KINDS:
            return f"await {self.ctx.opts.runtime_name}.execNode({js_obj(node.payload(True))})"
        return self.fallback_expr(node)

    def emit_block(self, nodes: Sequence[ASTNode]) -> str:
        out: List[str] = []
        for n in nodes:
            s = self.emit_stmt(n)
            if s:
                out.append(s)
        return "\n".join(out)

    def collect_labels(self, node: ASTNode) -> None:
        if node.kind == "LABEL_STMT" and node.value:
            self.ctx.labels[str(node.value)] = len(self.ctx.labels)
        for ch in node.children:
            self.collect_labels(ch)
        if node.left: self.collect_labels(node.left)
        if node.right: self.collect_labels(node.right)

    def coverage_report(self, root: ASTNode) -> str:
        seen = sorted(self.walk_kinds(root))
        missing_handlers = sorted(k for k in seen if not hasattr(self, f"stmt_{k.lower()}") and not hasattr(self, f"expr_{k.lower()}") and k not in {"PROGRAM", "BLOCK"})
        return f"seen={len(seen)} fallback={len(missing_handlers)} parser_surface={len(PARSER_AST_KINDS)}"

    def walk_kinds(self, node: Optional[ASTNode]) -> set[str]:
        if node is None:
            return set()
        s = {node.kind}
        s |= self.walk_kinds(node.left)
        s |= self.walk_kinds(node.right)
        for ch in node.children:
            s |= self.walk_kinds(ch)
        return s

    # ---------------- wrapping ----------------
    def wrap_output(self, body: str) -> str:
        opts = self.ctx.opts
        runtime_decl = RUNTIME_JS + "\n\n" if opts.runtime else ""
        pre = ["'use strict';"]
        if opts.runtime:
            pre.append(f"const {opts.runtime_name} = new UXBasicRuntime();")
            pre.append(f"{opts.runtime_name}.parserKeywords = {js_obj(PARSER_KEYWORDS)};")
            pre.append(f"{opts.runtime_name}.parserAstKinds = {js_obj(PARSER_AST_KINDS)};")
            if opts.source_name:
                pre.append(f"{opts.runtime_name}.sourceName = {js_string(opts.source_name)};")
        main_kw = "async function" if opts.async_main else "function"
        main = f"{main_kw} {sanitize_identifier(opts.main_name)}() {{\n{indent(body)}\n}}"
        call = f"{sanitize_identifier(opts.main_name)}().catch(err => {{ console.error(err); if (typeof process !== 'undefined') process.exitCode = 1; }});" if opts.async_main else f"{sanitize_identifier(opts.main_name)}();"
        code = runtime_decl + "\n".join(pre) + "\n\n" + main + "\n\n" + call + "\n"
        if opts.module == "esm":
            code += f"\nexport {{ {opts.runtime_name}, {sanitize_identifier(opts.main_name)} }};\n"
        elif opts.module == "cjs":
            code += f"\nmodule.exports = {{ {opts.runtime_name}, {sanitize_identifier(opts.main_name)} }};\n"
        elif opts.module == "bare":
            return runtime_decl + body + "\n"
        return code

    def comment(self, text: str) -> str:
        if not self.ctx.opts.comments:
            return ""
        return "// " + text.replace("\n", "\n// ")

    # ---------------- fallback ----------------
    def fallback_stmt(self, node: ASTNode) -> str:
        if self.ctx.opts.strict:
            raise ValueError(f"No JS statement emitter for {node.kind} at {node.loc()}")
        payload = js_obj(node.payload(True))
        return f"await {self.ctx.opts.runtime_name}.execNode({payload});"

    def fallback_expr(self, node: ASTNode) -> str:
        if self.ctx.opts.strict:
            raise ValueError(f"No JS expression emitter for {node.kind} at {node.loc()}")
        payload = js_obj(node.payload(True))
        return f"(await {self.ctx.opts.runtime_name}.execNode({payload}))"

    # ---------------- expressions ----------------
    def expr_number(self, node: ASTNode) -> str:
        s = str(node.value).strip()
        if not s:
            return "0"
        # BASIC hex/octal style guard
        if s.lower().startswith("&h"):
            try: return str(int(s[2:], 16))
            except Exception: return "0"
        if s.lower().startswith("0x"):
            return s
        if re.match(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$", s):
            return s
        return f"Number({js_string(s)})"

    def expr_string(self, node: ASTNode) -> str:
        return js_string(node.value)

    def expr_boolean(self, node: ASTNode) -> str:
        return "true" if str(node.value).strip().lower() in {"true", "1", "yes", "-1"} else "false"

    def expr_ident(self, node: ASTNode) -> str:
        v = str(node.value or node.symbol or "")
        upper = v.upper()
        if upper == "TRUE": return "true"
        if upper == "FALSE": return "false"
        if upper in {"ME", "THIS"}: return "this"
        return f"{self.ctx.opts.runtime_name}.get({js_string(v)})"

    def expr_type_ref(self, node: ASTNode) -> str:
        return js_string(node.value or node.type)

    def js_lvalue(self, node: Optional[ASTNode]) -> Tuple[str, Optional[str]]:
        if node is None:
            return "undefined", None
        if node.kind == "IDENT":
            name = str(node.value or node.symbol or "_")
            return f"{self.ctx.opts.runtime_name}.get({js_string(name)})", name
        if node.kind in {"FIELD_EXPR", "MEMBER_EXPR"}:
            base = node.left or node.child_by_role("BASE") or (node.children[0] if node.children else None)
            field = str(node.value or node.symbol or "")
            return f"{self.ctx.opts.runtime_name}.field({self.emit_expr(base)}, {js_string(field)})", None
        if node.kind == "INDEX_EXPR":
            base = node.left or node.child_by_role("BASE") or (node.children[0] if node.children else None)
            indices = node.children_by_role("INDEX") or node.children[1:] or ([node.right] if node.right else [])
            return f"{self.ctx.opts.runtime_name}.index({self.emit_expr(base)}, [{', '.join(self.emit_expr(i) for i in indices)}])", None
        return self.emit_expr(node), None

    def expr_binary(self, node: ASTNode) -> str:
        op = str(node.op or "").strip().upper()
        left = self.emit_expr(node.left or node.child_by_role("LEFT", "LHS"))
        right = self.emit_expr(node.right or node.child_by_role("RIGHT", "RHS"))
        op_map = {
            "=": "===", "==": "===", "<>": "!==", "!=": "!==",
            "AND": "&&", "OR": "||", "XOR": "^", "MOD": "%",
            "\\": "/", "^": "**",
        }
        if op in {"+", "-", "*", "/", "%", "<", ">", "<=", ">=", "<<", ">>", "&", "|"}:
            return f"({left} {op} {right})"
        if op in op_map:
            mapped = op_map[op]
            if op == "\\":
                return f"Math.trunc({left} / {right})"
            return f"({left} {mapped} {right})"
        if op in {"IS", "ISNOT", "IS NOT"}:
            return f"({left} {'!==' if op != 'IS' else '==='} {right})"
        return f"{self.ctx.opts.runtime_name}.execRuntime('BINARY', [{js_string(op)}, {left}, {right}])"

    def expr_unary(self, node: ASTNode) -> str:
        op = str(node.op or "").strip().upper()
        expr = self.emit_expr(node.left or node.right or node.child_by_role("EXPR", "VALUE") or (node.children[0] if node.children else None))
        if op in {"+", "-"}: return f"({op}{expr})"
        if op in {"NOT", "!"}: return f"(!{expr})"
        return f"{self.ctx.opts.runtime_name}.execRuntime('UNARY', [{js_string(op)}, {expr}])"

    def expr_ternary_expr(self, node: ASTNode) -> str:
        cond = node.child_by_role("CONDITION", "COND") or (node.children[0] if len(node.children) > 0 else node.left)
        a = node.child_by_role("THEN", "TRUE") or (node.children[1] if len(node.children) > 1 else None)
        b = node.child_by_role("ELSE", "FALSE") or (node.children[2] if len(node.children) > 2 else node.right)
        return f"({self.emit_expr(cond)} ? {self.emit_expr(a)} : {self.emit_expr(b)})"

    def expr_call_expr(self, node: ASTNode) -> str:
        name = str(node.value or node.symbol or "")
        args = ", ".join(self.emit_expr(ch) for ch in node.children)
        # Namespaced call: regex.match, llama.chat etc. goes through runtime function bridge if not global.
        if name:
            return f"{self.ctx.opts.runtime_name}.callBuiltin({js_string(name)}, [{args}])"
        return f"{self.ctx.opts.runtime_name}.execRuntime('CALL_EXPR', [{args}])"

    def expr_field_expr(self, node: ASTNode) -> str:
        base = node.left or node.child_by_role("BASE") or (node.children[0] if node.children else None)
        field = str(node.value or node.symbol or "")
        return f"{self.ctx.opts.runtime_name}.field({self.emit_expr(base)}, {js_string(field)})"

    def expr_member_expr(self, node: ASTNode) -> str:
        return self.expr_field_expr(node)

    def expr_index_expr(self, node: ASTNode) -> str:
        base = node.left or node.child_by_role("BASE") or (node.children[0] if node.children else None)
        indices = node.children_by_role("INDEX") or node.children[1:] or ([node.right] if node.right else [])
        return f"{self.ctx.opts.runtime_name}.index({self.emit_expr(base)}, [{', '.join(self.emit_expr(i) for i in indices)}])"

    def expr_new_expr(self, node: ASTNode) -> str:
        args = ", ".join(self.emit_expr(ch) for ch in node.children)
        return f"{self.ctx.opts.runtime_name}.newObject({js_string(node.value or node.type)}, [{args}])"

    def expr_range_expr(self, node: ASTNode) -> str:
        a = self.emit_expr(node.left or (node.children[0] if node.children else None))
        b = self.emit_expr(node.right or (node.children[1] if len(node.children) > 1 else None))
        return f"{self.ctx.opts.runtime_name}.execRuntime('RANGE', [{a}, {b}])"

    def expr_incdec_expr(self, node: ASTNode) -> str:
        target, name = self.js_lvalue(node.left or (node.children[0] if node.children else None))
        delta = "1" if str(node.op).strip() == "++" else "-1"
        if name:
            return f"{self.ctx.opts.runtime_name}.set({js_string(name)}, ({target} || 0) + ({delta}))"
        return f"{self.ctx.opts.runtime_name}.execRuntime('INCDEC_EXPR', [{target}, {js_string(node.op)}])"

    def expr_cast_expr(self, node: ASTNode) -> str:
        inner = node.left or node.child_by_role("EXPR", "VALUE") or (node.children[0] if node.children else None)
        t = str(node.type or node.value or "").upper()
        e = self.emit_expr(inner)
        if t in {"STRING", "STR", "STRPTR"}: return f"String({e})"
        if t in {"BOOLEAN", "BOOL"}: return f"Boolean({e})"
        if t in {"I8", "U8", "I16", "U16", "I32", "U32", "I64", "U64", "F32", "F64", "F80", "F128", "BIGF", "BIGD", "BALL"}: return f"Number({e})"
        return e

    def expr_sizeof_expr(self, node: ASTNode) -> str:
        return f"{self.ctx.opts.runtime_name}.execRuntime('SIZEOF', [{js_string(node.value or node.type)}, {js_obj(node.payload(False))}])"

    # aliases for primitive lowercase dispatch
    expr_identifier = expr_ident

    # ---------------- statements: root / metadata ----------------
    def stmt_program(self, node: ASTNode) -> str:
        return self.emit_block(node.children)

    def stmt_block(self, node: ASTNode) -> str:
        return self.emit_block(node.children)

    def stmt_expr_stmt(self, node: ASTNode) -> str:
        expr = node.left or (node.children[0] if node.children else None)
        return self.emit_expr(expr) + ";"

    def stmt_print_stmt(self, node: ASTNode) -> str:
        items: List[str] = []
        if node.left:
            items.append(self.emit_expr(node.left))
        for ch in node.children:
            if ch.kind == "PRINT_ITEM":
                if ch.left:
                    items.append(self.emit_expr(ch.left))
                elif ch.children:
                    items.extend(self.emit_expr(x) for x in ch.children)
                elif ch.value:
                    items.append(js_string(ch.value))
            else:
                items.append(self.emit_expr(ch))
        if node.right:
            items.append(self.emit_expr(node.right))
        return f"{self.ctx.opts.runtime_name}.print({', '.join(items)});"

    def stmt_assign_stmt(self, node: ASTNode) -> str:
        lhs = node.left or node.child_by_role("LHS", "TARGET") or (node.children[0] if node.children else None)
        rhs = node.right or node.child_by_role("RHS", "VALUE") or (node.children[1] if len(node.children) > 1 else None)
        op = str(node.op or "=").strip()
        rhs_js = self.emit_expr(rhs)
        if lhs and lhs.kind == "IDENT":
            name = str(lhs.value or lhs.symbol or "_")
            if op != "=":
                old = f"{self.ctx.opts.runtime_name}.get({js_string(name)})"
                rhs_js = self.assignment_op_expr(op, old, rhs_js)
            self.ctx.declared.add(name)
            return f"{self.ctx.opts.runtime_name}.set({js_string(name)}, {rhs_js});"
        if lhs and lhs.kind in {"FIELD_EXPR", "MEMBER_EXPR"}:
            base = lhs.left or lhs.child_by_role("BASE") or (lhs.children[0] if lhs.children else None)
            field = str(lhs.value or lhs.symbol or "")
            old = f"{self.ctx.opts.runtime_name}.field({self.emit_expr(base)}, {js_string(field)})"
            if op != "=": rhs_js = self.assignment_op_expr(op, old, rhs_js)
            return f"{self.ctx.opts.runtime_name}.setField({self.emit_expr(base)}, {js_string(field)}, {rhs_js});"
        if lhs and lhs.kind == "INDEX_EXPR":
            base = lhs.left or lhs.child_by_role("BASE") or (lhs.children[0] if lhs.children else None)
            indices = lhs.children_by_role("INDEX") or lhs.children[1:] or ([lhs.right] if lhs.right else [])
            return f"{self.ctx.opts.runtime_name}.execRuntime('INDEX_ASSIGN', [{self.emit_expr(base)}, [{', '.join(self.emit_expr(i) for i in indices)}], {rhs_js}, {js_string(op)}]);"
        return f"{self.ctx.opts.runtime_name}.execRuntime('ASSIGN', [{js_obj(lhs.payload(True) if lhs else None)}, {rhs_js}, {js_string(op)}]);"

    def assignment_op_expr(self, op: str, old: str, rhs: str) -> str:
        op = op.strip()
        table = {"+=": "+", "-=": "-", "*=": "*", "/=": "/", "\\=": "/", "%=": "%", "&=": "&", "|=": "|", "^=": "^", "<<=": "<<", ">>=": ">>"}
        if op in table:
            if op == "\\=": return f"Math.trunc(({old}) / ({rhs}))"
            return f"(({old}) {table[op]} ({rhs}))"
        if op == "=+": return f"(+({rhs}))"
        if op == "=-": return f"(-({rhs}))"
        return rhs

    # ---------------- declarations ----------------
    def stmt_dim_stmt(self, node: ASTNode) -> str:
        lines: List[str] = []
        decls = [ch for ch in node.children if ch.kind in {"DIM_DECL", "REDIM_DECL"}] or node.children
        if not decls and node.value:
            decls = [node]
        for d in decls:
            name = str(d.value or d.symbol or "_")
            init = d.child_by_role("INIT", "VALUE") or d.left or d.child_by_role("INIT_EXPR")
            bounds = [ch for ch in d.children if ch.kind == "DIM_BOUNDS" or ch.role == "BOUNDS"]
            if bounds:
                dims_expr = []
                for b in bounds:
                    dims_expr.extend(self.emit_expr(x) for x in (b.children or ([b.left] if b.left else [])))
                val = f"{self.ctx.opts.runtime_name}.makeArray([{', '.join(dims_expr)}])"
            elif init:
                val = self.emit_expr(init)
            else:
                val = "0"
            self.ctx.declared.add(name)
            lines.append(f"{self.ctx.opts.runtime_name}.define({js_string(name)}, {val});")
        return "\n".join(lines)

    def stmt_redim_stmt(self, node: ASTNode) -> str:
        lines = []
        decls = [ch for ch in node.children if ch.kind in {"REDIM_DECL", "DIM_DECL"}] or node.children or [node]
        for d in decls:
            name = str(d.value or d.symbol or "_")
            dims: List[str] = []
            for b in d.children:
                if b.kind == "DIM_BOUNDS" or b.role == "BOUNDS":
                    dims.extend(self.emit_expr(x) for x in b.children)
            if not dims and d.left:
                dims.append(self.emit_expr(d.left))
            lines.append(f"{self.ctx.opts.runtime_name}.redim({js_string(name)}, [{', '.join(dims)}]);")
        return "\n".join(lines)

    def stmt_const_stmt(self, node: ASTNode) -> str:
        lines = []
        decls = [ch for ch in node.children if ch.kind == "CONST_DECL"] or node.children or [node]
        for d in decls:
            name = str(d.value or d.symbol or "_")
            val_node = d.left or d.child_by_role("VALUE", "INIT") or (d.children[0] if d.children else None)
            lines.append(f"{self.ctx.opts.runtime_name}.defineConst({js_string(name)}, {self.emit_expr(val_node)});")
        return "\n".join(lines)

    def stmt_type_stmt(self, node: ASTNode) -> str:
        fields = []
        for f in node.children:
            if f.kind == "TYPE_FIELD":
                fields.append({"name": f.value, "type": f.type or f.symbol, "role": f.role})
        return f"{self.ctx.opts.runtime_name}.defineType({js_string(node.value)}, {js_obj(fields)});"

    def stmt_class_stmt(self, node: ASTNode) -> str:
        meta = {"name": node.value, "children": [ch.payload(False) for ch in node.children]}
        return f"{self.ctx.opts.runtime_name}.defineClass({js_string(node.value)}, {js_obj(meta)});"

    def stmt_interface_stmt(self, node: ASTNode) -> str:
        return f"{self.ctx.opts.runtime_name}.execRuntime('INTERFACE', [{js_obj(node.payload(True))}]);"

    def stmt_sub_stmt(self, node: ASTNode) -> str:
        name = sanitize_identifier(node.value or "sub")
        params = [sanitize_identifier(ch.value) for ch in node.children if ch.kind == "PARAM_DECL"]
        body_nodes = [ch for ch in node.children if ch.kind not in {"PARAM_DECL", "RETURN_TYPE"}]
        body = self.emit_block(body_nodes)
        self.ctx.functions[name] = name
        return f"async function {name}({', '.join(params)}) {{\n{indent(body)}\n}}\n{self.ctx.opts.runtime_name}.set({js_string(node.value)}, {name});"

    def stmt_function_stmt(self, node: ASTNode) -> str:
        return self.stmt_sub_stmt(node)

    def stmt_declare_sub_stmt(self, node: ASTNode) -> str:
        return f"{self.ctx.opts.runtime_name}.execRuntime('DECLARE_SUB', [{js_obj(node.payload(True))}]);"

    def stmt_declare_function_stmt(self, node: ASTNode) -> str:
        return f"{self.ctx.opts.runtime_name}.execRuntime('DECLARE_FUNCTION', [{js_obj(node.payload(True))}]);"

    def stmt_namespace_stmt(self, node: ASTNode) -> str:
        body = self.emit_block(node.children)
        return f"{self.ctx.opts.runtime_name}.defineNamespace({js_string(node.value)});\n{{\n{indent(body)}\n}}"

    def stmt_module_stmt(self, node: ASTNode) -> str:
        body = self.emit_block(node.children)
        return f"{self.ctx.opts.runtime_name}.defineModule({js_string(node.value)});\n{{\n{indent(body)}\n}}"

    def stmt_main_stmt(self, node: ASTNode) -> str:
        return self.emit_block(node.children)

    def stmt_include_stmt(self, node: ASTNode) -> str:
        return f"await {self.ctx.opts.runtime_name}.include({js_string(node.value)});"

    def stmt_import_stmt(self, node: ASTNode) -> str:
        args = [js_string(node.value)] + [self.emit_expr(ch) if ch.kind in EXPR_KINDS else js_obj(ch.payload(True)) for ch in node.children]
        return f"await {self.ctx.opts.runtime_name}.import(...[{', '.join(args)}]);"

    def stmt_using_stmt(self, node: ASTNode) -> str:
        return f"{self.ctx.opts.runtime_name}.using({js_string(node.value)});"

    def stmt_alias_stmt(self, node: ASTNode) -> str:
        target = node.op or node.symbol or (node.children[0].value if node.children else "")
        return f"{self.ctx.opts.runtime_name}.alias({js_string(node.value)}, {js_string(target)});"

    def stmt_deftype_stmt(self, node: ASTNode) -> str:
        return f"{self.ctx.opts.runtime_name}.execRuntime('DEFTYPE', [{js_obj(node.payload(True))}]);"

    stmt_defint_stmt = stmt_deftype_stmt
    stmt_deflng_stmt = stmt_deftype_stmt
    stmt_defsng_stmt = stmt_deftype_stmt
    stmt_defdbl_stmt = stmt_deftype_stmt
    stmt_defext_stmt = stmt_deftype_stmt
    stmt_defstr_stmt = stmt_deftype_stmt
    stmt_defbyt_stmt = stmt_deftype_stmt

    def stmt_setstringsize_stmt(self, node: ASTNode) -> str:
        val = self.emit_expr(node.left or (node.children[0] if node.children else None))
        return f"{self.ctx.opts.runtime_name}.stringSize = {val};"

    # ---------------- flow ----------------
    def stmt_if_stmt(self, node: ASTNode) -> str:
        cond = node.child_by_role("CONDITION", "COND") or node.left or (node.children[0] if node.children else None)
        then_nodes = node.children_by_role("THEN", "BODY")
        elseifs = [ch for ch in node.children if ch.kind == "ELSEIF_PART"]
        else_part = next((ch for ch in node.children if ch.kind == "ELSE_PART"), None)
        if not then_nodes:
            then_nodes = [ch for ch in node.children if ch not in elseifs and ch is not else_part and ch is not cond]
        out = [f"if ({self.emit_expr(cond)}) {{", indent(self.emit_block(then_nodes)), "}"]
        for e in elseifs:
            ec = e.child_by_role("CONDITION", "COND") or e.left or (e.children[0] if e.children else None)
            eb = [ch for ch in e.children if ch is not ec]
            out[-1] += f" else if ({self.emit_expr(ec)}) {{"
            out.append(indent(self.emit_block(eb)))
            out.append("}")
        if else_part:
            out[-1] += " else {"
            out.append(indent(self.emit_block(else_part.children)))
            out.append("}")
        return "\n".join(out)

    def stmt_select_stmt(self, node: ASTNode) -> str:
        expr = node.left or node.child_by_role("EXPR", "VALUE") or (node.children[0] if node.children else None)
        cases = [ch for ch in node.children if ch.kind in {"CASE_BLOCK", "CASE_ELSE"}]
        out = [f"switch ({self.emit_expr(expr)}) {{"]
        for c in cases:
            if c.kind == "CASE_ELSE":
                out.append("  default:")
            else:
                val = c.left or (c.children[0] if c.children and c.children[0].kind in EXPR_KINDS else None)
                out.append(f"  case {self.emit_expr(val)}:")
            body = [x for x in c.children if x.kind not in EXPR_KINDS or x is not (c.children[0] if c.children else None)]
            out.append(indent(self.emit_block(body), 2))
            out.append("    break;")
        out.append("}")
        return "\n".join(out)

    def stmt_for_stmt(self, node: ASTNode) -> str:
        var = sanitize_identifier(node.value or "i")
        init = node.child_by_role("INIT", "FROM", "START") or node.left or (node.children[0] if node.children else None)
        end = node.child_by_role("END", "TO", "LIMIT") or node.right or (node.children[1] if len(node.children) > 1 else None)
        step = node.child_by_role("STEP") or (node.children[2] if len(node.children) > 2 and node.children[2].kind in EXPR_KINDS else None)
        body = [ch for ch in node.children if ch not in {init, end, step}]
        step_js = self.emit_expr(step) if step else "1"
        start_js = self.emit_expr(init)
        end_js = self.emit_expr(end)
        return (
            f"for ({self.ctx.opts.runtime_name}.set({js_string(var)}, {start_js}); "
            f"({step_js}) >= 0 ? {self.ctx.opts.runtime_name}.get({js_string(var)}) <= ({end_js}) : {self.ctx.opts.runtime_name}.get({js_string(var)}) >= ({end_js}); "
            f"{self.ctx.opts.runtime_name}.set({js_string(var)}, {self.ctx.opts.runtime_name}.get({js_string(var)}) + ({step_js}))) {{\n"
            f"{indent(self.emit_block(body))}\n}}"
        )

    def stmt_for_each_stmt(self, node: ASTNode) -> str:
        var = sanitize_identifier(node.value or "item")
        src = node.left or node.child_by_role("IN", "SOURCE", "COLLECTION") or (node.children[0] if node.children else None)
        body = [ch for ch in node.children if ch is not src]
        return f"for (const __ux_each of ({self.emit_expr(src)} || [])) {{\n  {self.ctx.opts.runtime_name}.set({js_string(var)}, __ux_each);\n{indent(self.emit_block(body))}\n}}"

    def stmt_do_stmt(self, node: ASTNode) -> str:
        cond = node.child_by_role("CONDITION", "COND") or node.left
        body = [ch for ch in node.children if ch is not cond]
        if cond:
            return f"while ({self.emit_expr(cond)}) {{\n{indent(self.emit_block(body))}\n}}"
        return f"while (true) {{\n{indent(self.emit_block(body))}\n}}"

    def stmt_do_each_stmt(self, node: ASTNode) -> str:
        return self.stmt_for_each_stmt(node)

    def stmt_exit_stmt(self, node: ASTNode) -> str:
        target = str(node.value or "").upper()
        if target in {"FOR", "DO", "WHILE", "SELECT", ""}:
            return "break;"
        if target in {"SUB", "FUNCTION"}:
            return "return;"
        return f"await {self.ctx.opts.runtime_name}.execRuntime('EXIT', [{js_string(target)}]);"

    def stmt_return_stmt(self, node: ASTNode) -> str:
        expr = node.left or (node.children[0] if node.children else None)
        return f"return {self.emit_expr(expr)};" if expr else "return;"

    def stmt_end_stmt(self, node: ASTNode) -> str:
        return "return;"

    def stmt_label_stmt(self, node: ASTNode) -> str:
        return f"{self.ctx.opts.runtime_name}.labels[{js_string(node.value)}] = true;"

    def stmt_goto_stmt(self, node: ASTNode) -> str:
        return f"await {self.ctx.opts.runtime_name}.execRuntime('GOTO', [{js_string(node.value)}]);"

    def stmt_gosub_stmt(self, node: ASTNode) -> str:
        return f"await {self.ctx.opts.runtime_name}.execRuntime('GOSUB', [{js_string(node.value)}]);"

    def stmt_try_stmt(self, node: ASTNode) -> str:
        try_body = next((ch for ch in node.children if ch.kind == "TRY_BODY"), None)
        catches = [ch for ch in node.children if ch.kind == "CATCH_PART"]
        fin = next((ch for ch in node.children if ch.kind == "FINALLY_PART"), None)
        out = ["try {", indent(self.emit_block(try_body.children if try_body else [ch for ch in node.children if ch.kind not in {"CATCH_PART", "FINALLY_PART"} ])), "}"]
        if catches:
            c = catches[0]
            out[-1] += " catch (__ux_err) {"
            out.append(indent(self.emit_block(c.children)))
            out.append("}")
        else:
            out[-1] += " catch (__ux_err) { throw __ux_err; }"
        if fin:
            out[-1] += " finally {"
            out.append(indent(self.emit_block(fin.children)))
            out.append("}")
        return "\n".join(out)

    def stmt_throw_stmt(self, node: ASTNode) -> str:
        expr = node.left or (node.children[0] if node.children else None)
        return f"throw new Error(String({self.emit_expr(expr)}));"

    def stmt_assert_stmt(self, node: ASTNode) -> str:
        expr = node.left or (node.children[0] if node.children else None)
        msg = node.right or (node.children[1] if len(node.children) > 1 else None)
        return f"if (!({self.emit_expr(expr)})) throw new Error('ASSERT failed' + ({self.emit_expr(msg)} ? ': ' + {self.emit_expr(msg)} : ''));"

    def stmt_delete_stmt(self, node: ASTNode) -> str:
        return f"await {self.ctx.opts.runtime_name}.execRuntime('DELETE', [{js_obj(node.payload(True))}]);"

    # ---------------- input / file / console / memory ----------------
    def stmt_input_stmt(self, node: ASTNode) -> str:
        target = node.value or (node.left.value if node.left and node.left.kind == "IDENT" else "INPUT")
        prompt = node.child_by_role("PROMPT") or node.right or next((ch for ch in node.children if ch.kind == "PROMPT_EXPR"), None)
        return f"{self.ctx.opts.runtime_name}.set({js_string(target)}, {self.ctx.opts.runtime_name}.input({self.emit_expr(prompt) if prompt else js_string('')}));"

    stmt_inputf_stmt = stmt_input_stmt
    stmt_input_file_stmt = stmt_input_stmt

    def stmt_open_stmt(self, node: ASTNode) -> str: return f"await {self.ctx.opts.runtime_name}.open({js_obj(node.payload(True))});"
    def stmt_close_stmt(self, node: ASTNode) -> str: return f"await {self.ctx.opts.runtime_name}.close({js_obj(node.payload(True))});"
    def stmt_get_stmt(self, node: ASTNode) -> str: return f"await {self.ctx.opts.runtime_name}.getFile({js_obj(node.payload(True))});"
    def stmt_put_stmt(self, node: ASTNode) -> str: return f"await {self.ctx.opts.runtime_name}.putFile({js_obj(node.payload(True))});"
    def stmt_seek_stmt(self, node: ASTNode) -> str: return f"await {self.ctx.opts.runtime_name}.seek({js_obj(node.payload(True))});"

    def stmt_locate_stmt(self, node: ASTNode) -> str:
        args = [self.emit_expr(ch) for ch in node.children]
        return f"{self.ctx.opts.runtime_name}.locate({', '.join(args)});"

    def stmt_color_stmt(self, node: ASTNode) -> str:
        args = [self.emit_expr(ch) for ch in node.children]
        return f"{self.ctx.opts.runtime_name}.color({', '.join(args)});"

    def stmt_cls_stmt(self, node: ASTNode) -> str:
        return f"{self.ctx.opts.runtime_name}.cls();"

    def stmt_inc_stmt(self, node: ASTNode) -> str:
        name = node.value or (node.left.value if node.left else "_")
        return f"{self.ctx.opts.runtime_name}.set({js_string(name)}, ({self.ctx.opts.runtime_name}.get({js_string(name)}) || 0) + 1);"

    def stmt_dec_stmt(self, node: ASTNode) -> str:
        name = node.value or (node.left.value if node.left else "_")
        return f"{self.ctx.opts.runtime_name}.set({js_string(name)}, ({self.ctx.opts.runtime_name}.get({js_string(name)}) || 0) - 1);"

    def stmt_incdec_stmt(self, node: ASTNode) -> str:
        target = node.left or (node.children[0] if node.children else None)
        if target and target.kind == "IDENT":
            name = target.value
            delta = 1 if node.op == "++" else -1
            return f"{self.ctx.opts.runtime_name}.set({js_string(name)}, ({self.ctx.opts.runtime_name}.get({js_string(name)}) || 0) + ({delta}));"
        return self.fallback_stmt(node)

    def stmt_randomize_stmt(self, node: ASTNode) -> str:
        seed = node.left or (node.children[0] if node.children else None)
        return f"{self.ctx.opts.runtime_name}.randomize({self.emit_expr(seed) if seed else ''});"

    def memory_width(self, kind: str) -> int:
        if kind.endswith("B_STMT"): return 1
        if kind.endswith("W_STMT"): return 2
        if kind.endswith("D_STMT"): return 4
        return 1

    def stmt_poke_stmt(self, node: ASTNode) -> str:
        args = [self.emit_expr(ch) for ch in node.children]
        if node.left: args.insert(0, self.emit_expr(node.left))
        if node.right: args.append(self.emit_expr(node.right))
        while len(args) < 2: args.append("0")
        return f"{self.ctx.opts.runtime_name}.poke({args[0]}, {args[1]}, {self.memory_width(node.kind)});"

    stmt_pokeb_stmt = stmt_poke_stmt
    stmt_pokew_stmt = stmt_poke_stmt
    stmt_poked_stmt = stmt_poke_stmt
    stmt_pokes_stmt = stmt_poke_stmt

    def stmt_memcopyb_stmt(self, node: ASTNode) -> str: return self.mem_call(node, "memcopy")
    def stmt_memcopyw_stmt(self, node: ASTNode) -> str: return self.mem_call(node, "memcopy")
    def stmt_memcopyd_stmt(self, node: ASTNode) -> str: return self.mem_call(node, "memcopy")
    def stmt_memfillb_stmt(self, node: ASTNode) -> str: return self.mem_call(node, "memfill")
    def stmt_memfillw_stmt(self, node: ASTNode) -> str: return self.mem_call(node, "memfill")
    def stmt_memfilld_stmt(self, node: ASTNode) -> str: return self.mem_call(node, "memfill")

    def mem_call(self, node: ASTNode, fn: str) -> str:
        args = [self.emit_expr(ch) for ch in node.children]
        while len(args) < 3: args.append("0")
        return f"{self.ctx.opts.runtime_name}.{fn}({', '.join(args)});"

    def stmt_setnewoffset_stmt(self, node: ASTNode) -> str:
        val = self.emit_expr(node.left or (node.children[0] if node.children else None))
        return f"{self.ctx.opts.runtime_name}.offset = {val};"

    # ---------------- FFI / inline / call ----------------
    def stmt_call_stmt(self, node: ASTNode) -> str:
        name = str(node.value or node.symbol or "")
        args = ", ".join(self.emit_expr(ch) for ch in node.children)
        if name.upper() in {"DLL", "CALLDLL"} or "DLL" in name.upper():
            return f"await {self.ctx.opts.runtime_name}.callDll({args});"
        if name.upper() in {"API", "CALLAPI"} or "API" in name.upper():
            return f"await {self.ctx.opts.runtime_name}.callApi({args});"
        return f"await {self.ctx.opts.runtime_name}.execRuntime('CALL_STMT', [{js_string(name)}, {args}]);"

    def stmt_inline_stmt(self, node: ASTNode) -> str:
        return f"await {self.ctx.opts.runtime_name}.inline({js_obj(node.payload(True))});"

    # ---------------- event / slot / pipe / thread ----------------
    def stmt_event_stmt(self, node: ASTNode) -> str: return f"await {self.ctx.opts.runtime_name}.event({js_string(node.value)}, {js_obj(node.payload(True))});"
    def stmt_slot_stmt(self, node: ASTNode) -> str: return f"await {self.ctx.opts.runtime_name}.slot({js_string(node.value)}, {js_obj(node.payload(True))});"
    def stmt_pipe_stmt(self, node: ASTNode) -> str: return f"await {self.ctx.opts.runtime_name}.pipe({js_string(node.value)}, {js_obj(node.payload(True))});"
    def stmt_thread_stmt(self, node: ASTNode) -> str: return f"await {self.ctx.opts.runtime_name}.thread({js_string(node.value)}, null);"
    def stmt_paralel_stmt(self, node: ASTNode) -> str: return f"await {self.ctx.opts.runtime_name}.parallel({js_obj(node.payload(True))});"
    stmt_parallel_stmt = stmt_paralel_stmt
    def stmt_on_stmt(self, node: ASTNode) -> str: return f"await {self.ctx.opts.runtime_name}.execRuntime('ON', [{js_obj(node.payload(True))}]);"
    def stmt_off_stmt(self, node: ASTNode) -> str: return f"await {self.ctx.opts.runtime_name}.execRuntime('OFF', [{js_obj(node.payload(True))}]);"
    def stmt_trigger_stmt(self, node: ASTNode) -> str: return f"await {self.ctx.opts.runtime_name}.trigger({js_string(node.value)}, {js_obj(node.payload(True))});"

    # child/meta nodes as statements
    def stmt_else_part(self, node: ASTNode) -> str: return self.emit_block(node.children)
    def stmt_elseif_part(self, node: ASTNode) -> str: return self.emit_block(node.children)
    def stmt_case_block(self, node: ASTNode) -> str: return self.emit_block(node.children)
    def stmt_case_else(self, node: ASTNode) -> str: return self.emit_block(node.children)
    def stmt_try_body(self, node: ASTNode) -> str: return self.emit_block(node.children)
    def stmt_catch_part(self, node: ASTNode) -> str: return self.emit_block(node.children)
    def stmt_finally_part(self, node: ASTNode) -> str: return self.emit_block(node.children)
    def stmt_type_field(self, node: ASTNode) -> str: return f"await {self.ctx.opts.runtime_name}.execNode({js_obj(node.payload(True))});"
    def stmt_class_field(self, node: ASTNode) -> str: return f"await {self.ctx.opts.runtime_name}.execNode({js_obj(node.payload(True))});"
    def stmt_param_decl(self, node: ASTNode) -> str: return ""

    # declarations aliases
    stmt_dim_decl = stmt_dim_stmt
    stmt_redim_decl = stmt_redim_stmt
    stmt_const_decl = stmt_const_stmt
    stmt_class_property_decl = fallback_stmt
    stmt_class_property_get_stmt = fallback_stmt
    stmt_class_property_set_stmt = fallback_stmt
    stmt_class_method_decl = fallback_stmt
    stmt_class_constructor_decl = fallback_stmt
    stmt_class_destructor_decl = fallback_stmt
    stmt_class_operator_decl = fallback_stmt
    stmt_class_base_ref = fallback_stmt
    stmt_class_implements_ref = fallback_stmt
    stmt_interface_method_decl = fallback_stmt


def transpile_ast(root: ASTNode, opts: Optional[TranspileOptions] = None) -> str:
    opts = opts or TranspileOptions()
    ctx = EmitContext(opts=opts)
    return JSBuilder(ctx).emit_program(root)


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="uXBasic AST JSON -> JavaScript transpiler")
    ap.add_argument("ast_json", type=Path, help="Input AST JSON produced by --ast-json-out")
    ap.add_argument("-o", "--out", type=Path, default=None, help="Output JS file. Defaults to stdout")
    ap.add_argument("--module", choices=["iife", "esm", "cjs", "bare"], default="iife")
    ap.add_argument("--no-runtime", action="store_true", help="Do not embed UXBasicRuntime")
    ap.add_argument("--strict", action="store_true", help="Fail if any AST kind has no direct emitter")
    ap.add_argument("--main-name", default="main")
    ap.add_argument("--runtime-name", default="__ux")
    ap.add_argument("--no-comments", action="store_true")
    ns = ap.parse_args(argv)

    root = load_ast_json(ns.ast_json)
    opts = TranspileOptions(
        module=ns.module,
        runtime=not ns.no_runtime,
        strict=ns.strict,
        comments=not ns.no_comments,
        source_name=str(ns.ast_json),
        runtime_name=ns.runtime_name,
        main_name=ns.main_name,
    )
    js = transpile_ast(root, opts)
    if ns.out:
        ns.out.parent.mkdir(parents=True, exist_ok=True)
        ns.out.write_text(js, encoding="utf-8")
    else:
        sys.stdout.write(js)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
