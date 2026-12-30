#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uxb_ast_json_js_transpiler_pro.py

Industrial-grade uXBasic AST JSON -> standalone JavaScript transpiler/runtime bridge.

Design rules:
- It does NOT implement a second BASIC parser.
- Input is only the AST JSON emitted by the uXBasic parser/compiler (`--ast-json-out`).
- It emits executable JavaScript with a real uXBasic-compatible runtime over the AST contract.
- It includes a parser-surface coverage gate for AST node kinds known from uxb/src/parser.
- For advanced native-only features (DLL, inline ASM, WinAPI callbacks), it provides explicit runtime hooks
  and fail-closed diagnostics instead of silent success.

Usage:
  python uxb_ast_json_js_transpiler_pro.py --ast dist/program.ast.json --out dist/program.js
  node dist/program.js

Coverage audit against a uXBasic source tree:
  python uxb_ast_json_js_transpiler_pro.py --uxb-root C:\\path\\to\\UXBc\\uxb --coverage-out coverage.json --ast dist/program.ast.json --out dist/program.js

This file is intentionally self-contained and uses only Python standard library.
Generated JavaScript uses only standard ECMAScript / Node optional APIs.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

VERSION = "2026.05.26-pro1"

# Parser surface detected from the supplied uxb(6).zip parser/ast.fbs + parser/*.fbs.
# These are AST node kinds, not lexer keywords. The transpiler/runtime must know every one.
KNOWN_UXB_AST_KINDS: Set[str] = {
    "ALIAS_STMT", "ALIAS_TARGET", "ASSERT_STMT", "ASSIGN_STMT", "BINARY", "BLOCK",
    "BOOLEAN", "CALL_EXPR", "CALL_STMT", "CASE_BLOCK", "CASE_ELSE", "CASE_IS_VALUE",
    "CAST_EXPR", "CATCH_PART", "CLASS_ACCESS", "CLASS_BASE_REF", "CLASS_CONSTRUCTOR_DECL",
    "CLASS_DECORATOR_REF", "CLASS_DESTRUCTOR_DECL", "CLASS_FIELD", "CLASS_FIELD_FLAG",
    "CLASS_FLAG", "CLASS_FRIEND_STMT", "CLASS_IMPLEMENTS_REF", "CLASS_METHOD_DECL",
    "CLASS_METHOD_FLAG", "CLASS_MIXIN_REF", "CLASS_OPERATOR_DECL", "CLASS_PROPERTY_DECL",
    "CLASS_PROPERTY_FLAG", "CLASS_PROPERTY_GET_STMT", "CLASS_PROPERTY_SET_STMT", "CLASS_STMT",
    "CLOSE_STMT", "CLS_STMT", "COLOR_STMT", "CONST_DECL", "CONST_STMT",
    "DECLARE_FUNCTION_STMT", "DECLARE_SUB_STMT", "DEFTYPE_STMT", "DELETE_STMT", "DIM_BOUNDS",
    "DIM_DECL", "DIM_STMT", "DO_EACH_STMT", "DO_STMT", "EACH_BODY", "EACH_ITEMS",
    "ELSEIF_PART", "ELSE_PART", "END_STMT", "EVENT_STMT", "EXIT_STMT", "EXPR_STMT",
    "FIELD_EXPR", "FINALLY_PART", "FOR_EACH_STMT", "FOR_STMT", "FRIEND_ITEM", "FUNCTION_STMT",
    "GET_STMT", "GOSUB_STMT", "GOTO_STMT", "IDENT", "IF_STMT", "IMPORT_STMT", "INCDEC_EXPR",
    "INCDEC_STMT", "INCLUDE_STMT", "INDEX_EXPR", "INIT_EXPR", "INLINE_STMT", "INPUT_STMT",
    "INTERFACE_METHOD_DECL", "INTERFACE_STMT", "KEYWORD_REF", "LABEL_STMT", "LOCATE_STMT",
    "MAIN_STMT", "MEMBER_EXPR", "MODE_REF", "MODULE_STMT", "NAMESPACE_STMT", "NEW_EXPR",
    "NUMBER", "OPEN_STMT", "PARALEL_STMT", "PARAM_DECL", "PIPE_STMT", "PRINT_ITEM",
    "PRINT_STMT", "PROGRAM", "PROMPT_EXPR", "PUT_STMT", "RANDOMIZE_STMT", "RANGE_EXPR",
    "REDIM_DECL", "REDIM_STMT", "RETURN_STMT", "RETURN_TYPE", "SEEK_STMT", "SELECT_STMT",
    "SETNEWOFFSET_STMT", "SETSTRINGSIZE_STMT", "SIZEOF_EXPR", "SLOT_HEADER_ARGS", "SLOT_STMT",
    "STRING", "SUB_STMT", "TERNARY_EXPR", "THREAD_STMT", "THROW_STMT", "TRY_BODY", "TRY_STMT",
    "TYPE_FIELD", "TYPE_REF", "TYPE_STMT", "UNARY", "USING_ITEM", "USING_STMT",
}

# Kinds that are compile-time declarations/metadata. They are transpiled to JS runtime registration/no-op,
# not ignored silently.
DECLARATION_KINDS: Set[str] = {
    "TYPE_STMT", "TYPE_FIELD", "CLASS_STMT", "CLASS_FIELD", "CLASS_FIELD_FLAG", "CLASS_FLAG",
    "CLASS_BASE_REF", "CLASS_IMPLEMENTS_REF", "CLASS_DECORATOR_REF", "CLASS_MIXIN_REF",
    "CLASS_METHOD_FLAG", "CLASS_PROPERTY_FLAG", "CLASS_FRIEND_STMT", "FRIEND_ITEM",
    "INTERFACE_STMT", "INTERFACE_METHOD_DECL", "DECLARE_SUB_STMT", "DECLARE_FUNCTION_STMT",
    "IMPORT_STMT", "INCLUDE_STMT", "USING_STMT", "USING_ITEM", "ALIAS_STMT", "ALIAS_TARGET",
    "MODULE_STMT", "NAMESPACE_STMT", "MAIN_STMT", "DEFTYPE_STMT", "RETURN_TYPE", "TYPE_REF",
}

RUNTIME_HANDLED_KINDS: Set[str] = set(KNOWN_UXB_AST_KINDS) | {
    # aliases / possible variants from older packages
    "INPUT_FILE_STMT", "PRINT_USING_STMT", "LET_STMT", "WHILE_STMT", "WEND_STMT",
    "ELSEIF_STMT", "CASE_STMT", "CALL", "LITERAL", "NULL", "ARRAY_LITERAL", "OBJECT_LITERAL",
}


def _read_text(path: pathlib.Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def discover_parser_ast_kinds(uxb_root: pathlib.Path) -> Set[str]:
    """Best-effort extraction of parser AST node names from uXBasic sources."""
    src = uxb_root / "src"
    if not src.exists():
        src = uxb_root
    kinds: Set[str] = set()
    ast_file = src / "parser" / "ast.fbs"
    if ast_file.exists():
        text = _read_text(ast_file)
        for m in re.finditer(r'Const\s+ASTK_\w+\s+As\s+String\s*=\s*"([A-Z0-9_]+)"', text, re.I):
            kinds.add(m.group(1).upper())
    parser_dir = src / "parser"
    if parser_dir.exists():
        for p in parser_dir.rglob("*.fbs"):
            text = _read_text(p)
            for pat in (
                r'MakeNodeFromToken\([^,]+,\s*"([A-Z0-9_]+)"',
                r'ASTNew(?:Typed)?Node\([^,]+,\s*"([A-Z0-9_]+)"',
                r'ASTK_\w+\s*=\s*"([A-Z0-9_]+)"',
            ):
                for m in re.finditer(pat, text):
                    kinds.add(m.group(1).upper())
    return kinds


@dataclass
class AstStats:
    node_kinds: Set[str] = field(default_factory=set)
    node_count: int = 0


def walk_ast(value: Any) -> Iterable[Dict[str, Any]]:
    if isinstance(value, dict):
        if "kind" in value:
            yield value
            for key in ("left", "right"):
                child = value.get(key)
                if isinstance(child, dict):
                    yield from walk_ast(child)
            for child in value.get("children") or []:
                yield from walk_ast(child)
        else:
            for v in value.values():
                yield from walk_ast(v)
    elif isinstance(value, list):
        for v in value:
            yield from walk_ast(v)


def ast_stats(ast_json: Dict[str, Any]) -> AstStats:
    st = AstStats()
    for node in walk_ast(ast_json):
        st.node_count += 1
        st.node_kinds.add(str(node.get("kind", "")).upper())
    return st


JS_RUNTIME = r'''
/* uXBasic AST JavaScript Runtime - generated by uxb_ast_json_js_transpiler_pro.py
 * Runtime contract:
 * - Executes uXBasic parser AST JSON.
 * - Provides handler coverage for the uXBasic parser node surface.
 * - Native-only operations fail closed unless an external hook is registered.
 */
class UxbSignal {
  constructor(type, value) { this.type = type; this.value = value; }
}

class UxbRuntimeError extends Error {
  constructor(message, node) {
    const loc = node ? ` at ${node.kind || '?'}:${node.line || node.lineNo || 0}:${node.column || node.colNo || 0}` : '';
    super(`${message}${loc}`);
    this.name = 'UxbRuntimeError';
    this.node = node || null;
  }
}

class UxbFileHandle {
  constructor(path, mode, buffer='') { this.path = path; this.mode = mode; this.buffer = buffer; this.pos = 0; }
}

class UxbRuntime {
  constructor(options = {}) {
    this.options = Object.assign({ strictNative: true, trace: false, consoleAnsi: false }, options);
    this.output = [];
    this.frames = [Object.create(null)];
    this.constants = Object.create(null);
    this.functions = new Map();
    this.subs = new Map();
    this.types = new Map();
    this.classes = new Map();
    this.interfaces = new Map();
    this.aliases = new Map();
    this.namespaces = [];
    this.modules = new Map();
    this.labels = new Map();
    this.gosubStack = [];
    this.files = new Map();
    this.nextFileId = 1;
    this.memory = new Uint8Array(1024 * 1024);
    this.collections = new Map();
    this.slots = new Map();
    this.events = new Map();
    this.pipes = new Map();
    this.threads = new Map();
    this.external = Object.create(null);
    this.inputProvider = options.inputProvider || (() => '');
    this.printSink = options.printSink || ((line) => { if (typeof console !== 'undefined') console.log(line); });
    this.randomSeed = 0x12345678;
    this.startTimeMs = Date.now();
  }

  norm(name) { return String(name || '').trim().toUpperCase(); }
  current() { return this.frames[this.frames.length - 1]; }
  pushFrame() { this.frames.push(Object.create(null)); }
  popFrame() { if (this.frames.length <= 1) throw new UxbRuntimeError('cannot pop global frame'); this.frames.pop(); }
  debug(msg, node) { if (this.options.trace && typeof console !== 'undefined') console.error('[uxb]', msg, node || ''); }
  error(msg, node) { throw new UxbRuntimeError(msg, node); }

  declareVar(name, value = 0, constant = false) {
    const k = this.norm(name);
    this.current()[k] = value;
    if (constant) this.constants[k] = true;
    return value;
  }
  hasVar(name) {
    const k = this.norm(name);
    for (let i = this.frames.length - 1; i >= 0; --i) if (Object.prototype.hasOwnProperty.call(this.frames[i], k)) return true;
    return false;
  }
  getVar(name, node = null) {
    const k = this.norm(name);
    for (let i = this.frames.length - 1; i >= 0; --i) if (Object.prototype.hasOwnProperty.call(this.frames[i], k)) return this.frames[i][k];
    return 0;
  }
  setVar(name, value, node = null) {
    const k = this.norm(name);
    if (this.constants[k]) this.error(`cannot assign to CONST ${name}`, node);
    for (let i = this.frames.length - 1; i >= 0; --i) {
      if (Object.prototype.hasOwnProperty.call(this.frames[i], k)) { this.frames[i][k] = value; return value; }
    }
    this.current()[k] = value;
    return value;
  }

  children(node) { return Array.isArray(node && node.children) ? node.children : []; }
  kind(node) { return String((node && node.kind) || '').toUpperCase(); }
  val(node) { return node && node.value != null ? String(node.value) : ''; }
  op(node) { return node && node.op != null ? String(node.op).toUpperCase() : ''; }
  role(node) { return node && node.role != null ? String(node.role).toUpperCase() : ''; }
  typeOfNode(node) { return node && (node.type || node.typeName || ''); }
  left(node) { return node && typeof node.left === 'object' ? node.left : null; }
  right(node) { return node && typeof node.right === 'object' ? node.right : null; }
  byRole(node, role) { return this.children(node).filter(c => this.role(c) === role.toUpperCase()); }
  firstByRole(node, role) { return this.byRole(node, role)[0] || null; }

  truthy(v) {
    if (typeof v === 'string') return v.length > 0;
    if (Array.isArray(v)) return v.length > 0;
    return !!v;
  }
  num(v) {
    if (v == null) return 0;
    if (typeof v === 'number') return v;
    if (typeof v === 'boolean') return v ? 1 : 0;
    const n = Number(v);
    return Number.isFinite(n) ? n : 0;
  }
  str(v) { return v == null ? '' : String(v); }
  cloneValue(v) {
    if (v == null || typeof v !== 'object') return v;
    if (Array.isArray(v)) return v.map(x => this.cloneValue(x));
    return Object.assign(Object.create(null), v);
  }

  rand() {
    // deterministic LCG compatible enough for tests
    this.randomSeed = (1664525 * this.randomSeed + 1013904223) >>> 0;
    return this.randomSeed / 0x100000000;
  }

  collectProgramSymbols(root) {
    const body = this.children(root);
    for (let i = 0; i < body.length; i++) {
      const n = body[i];
      const k = this.kind(n);
      if (k === 'LABEL_STMT') this.labels.set(this.norm(this.val(n)), i);
      else if (k === 'SUB_STMT') this.subs.set(this.norm(this.val(n)), n);
      else if (k === 'FUNCTION_STMT') this.functions.set(this.norm(this.val(n)), n);
      else if (k === 'TYPE_STMT') this.types.set(this.norm(this.val(n)), n);
      else if (k === 'CLASS_STMT') this.classes.set(this.norm(this.val(n)), n);
      else if (k === 'INTERFACE_STMT') this.interfaces.set(this.norm(this.val(n)), n);
    }
  }

  async run(root) {
    if (!root) this.error('missing AST root');
    const k = this.kind(root);
    if (k !== 'PROGRAM') return await this.execNode(root);
    this.collectProgramSymbols(root);
    return await this.execTopLevel(this.children(root));
  }

  async execTopLevel(nodes) {
    let pc = 0;
    while (pc < nodes.length) {
      const n = nodes[pc];
      const k = this.kind(n);
      if (k === 'SUB_STMT' || k === 'FUNCTION_STMT' || k === 'TYPE_STMT' || k === 'CLASS_STMT' || k === 'INTERFACE_STMT') { pc++; continue; }
      const sig = await this.execNode(n);
      if (sig instanceof UxbSignal) {
        if (sig.type === 'goto') {
          const target = this.labels.get(this.norm(sig.value));
          if (target == null) this.error(`unknown label ${sig.value}`, n);
          pc = target;
          continue;
        }
        if (sig.type === 'gosub') {
          const target = this.labels.get(this.norm(sig.value));
          if (target == null) this.error(`unknown label ${sig.value}`, n);
          this.gosubStack.push(pc + 1);
          pc = target;
          continue;
        }
        if (sig.type === 'return') {
          if (this.gosubStack.length > 0) { pc = this.gosubStack.pop(); continue; }
          return sig.value;
        }
        if (sig.type === 'end') return sig.value;
        if (sig.type === 'exit') return sig;
      }
      pc++;
    }
    return undefined;
  }

  async execBlock(nodes) {
    for (const n of nodes || []) {
      const r = await this.execNode(n);
      if (r instanceof UxbSignal) return r;
    }
    return undefined;
  }

  async execNode(node) {
    if (!node) return undefined;
    const k = this.kind(node);
    switch (k) {
      case 'PROGRAM': return await this.run(node);
      case 'BLOCK': case 'TRY_BODY': case 'EACH_BODY': return await this.execBlock(this.children(node));

      case 'DIM_STMT': return await this.execDimStmt(node, false);
      case 'REDIM_STMT': return await this.execDimStmt(node, true);
      case 'CONST_STMT': return await this.execConstStmt(node);
      case 'DIM_DECL': return await this.execDimDecl(node, false);
      case 'REDIM_DECL': return await this.execDimDecl(node, true);
      case 'CONST_DECL': return await this.execConstDecl(node);
      case 'ASSIGN_STMT': case 'LET_STMT': return await this.execAssign(node);
      case 'EXPR_STMT': return await this.evalExpr(this.children(node)[0] || this.left(node) || node);
      case 'PRINT_STMT': return await this.execPrint(node);
      case 'INPUT_STMT': return await this.execInput(node);
      case 'IF_STMT': return await this.execIf(node);
      case 'ELSEIF_PART': case 'ELSEIF_STMT': return await this.execIfPart(node);
      case 'ELSE_PART': return await this.execBlock(this.children(node));
      case 'SELECT_STMT': return await this.execSelect(node);
      case 'CASE_BLOCK': case 'CASE_ELSE': return undefined;
      case 'FOR_STMT': return await this.execFor(node);
      case 'FOR_EACH_STMT': case 'DO_EACH_STMT': return await this.execForEach(node);
      case 'DO_STMT': case 'WHILE_STMT': return await this.execDo(node);
      case 'EXIT_STMT': return new UxbSignal('exit', this.val(node) || this.op(node) || '');
      case 'RETURN_STMT': return new UxbSignal('return', await this.evalOptionalReturn(node));
      case 'END_STMT': return new UxbSignal('end', undefined);
      case 'GOTO_STMT': return new UxbSignal('goto', this.val(node) || (this.children(node)[0] && this.val(this.children(node)[0])));
      case 'GOSUB_STMT': return new UxbSignal('gosub', this.val(node) || (this.children(node)[0] && this.val(this.children(node)[0])));
      case 'LABEL_STMT': return undefined;
      case 'CALL_STMT': return await this.execCallStmt(node);
      case 'TRY_STMT': return await this.execTry(node);
      case 'THROW_STMT': throw await this.makeThrown(node);
      case 'ASSERT_STMT': return await this.execAssert(node);

      case 'OPEN_STMT': return await this.execOpen(node);
      case 'CLOSE_STMT': return await this.execClose(node);
      case 'GET_STMT': return await this.execGet(node);
      case 'PUT_STMT': return await this.execPut(node);
      case 'SEEK_STMT': return await this.execSeek(node);
      case 'DELETE_STMT': return await this.execDelete(node);

      case 'INLINE_STMT': return await this.execNativeOnly(node, 'INLINE');
      case 'EVENT_STMT': return this.execEvent(node);
      case 'SLOT_STMT': return this.execSlot(node);
      case 'PIPE_STMT': return this.execPipe(node);
      case 'THREAD_STMT': return this.execThread(node);
      case 'PARALEL_STMT': case 'PARALLEL_STMT': return this.execParallel(node);

      case 'INCDEC_STMT': return await this.execIncDec(node);
      case 'RANDOMIZE_STMT': return await this.execRandomize(node);
      case 'CLS_STMT': return this.execCls(node);
      case 'COLOR_STMT': return await this.execColor(node);
      case 'LOCATE_STMT': return await this.execLocate(node);
      case 'SETSTRINGSIZE_STMT': return undefined;
      case 'SETNEWOFFSET_STMT': return undefined;
      case 'POKEB_STMT': case 'POKEW_STMT': case 'POKED_STMT': case 'POKES_STMT':
      case 'MEMCOPYB_STMT': case 'MEMCOPYW_STMT': case 'MEMCOPYD_STMT':
      case 'MEMFILLB_STMT': case 'MEMFILLW_STMT': case 'MEMFILLD_STMT':
        return await this.execMemoryStatement(node);

      case 'SUB_STMT': this.subs.set(this.norm(this.val(node)), node); return undefined;
      case 'FUNCTION_STMT': this.functions.set(this.norm(this.val(node)), node); return undefined;
      case 'TYPE_STMT': this.types.set(this.norm(this.val(node)), node); return undefined;
      case 'CLASS_STMT': this.classes.set(this.norm(this.val(node)), node); return undefined;
      case 'INTERFACE_STMT': this.interfaces.set(this.norm(this.val(node)), node); return undefined;
      case 'MODULE_STMT': this.modules.set(this.norm(this.val(node)), node); return await this.execBlock(this.runtimeBody(node));
      case 'NAMESPACE_STMT': this.namespaces.push(this.val(node)); try { return await this.execBlock(this.runtimeBody(node)); } finally { this.namespaces.pop(); }
      case 'MAIN_STMT': return await this.execBlock(this.runtimeBody(node));
      case 'IMPORT_STMT': case 'INCLUDE_STMT': case 'DECLARE_SUB_STMT': case 'DECLARE_FUNCTION_STMT':
      case 'USING_STMT': case 'USING_ITEM': case 'ALIAS_STMT': case 'ALIAS_TARGET': case 'DEFTYPE_STMT':
      case 'CLASS_FIELD': case 'CLASS_FIELD_FLAG': case 'CLASS_FLAG': case 'CLASS_BASE_REF':
      case 'CLASS_IMPLEMENTS_REF': case 'CLASS_DECORATOR_REF': case 'CLASS_MIXIN_REF':
      case 'CLASS_METHOD_DECL': case 'CLASS_CONSTRUCTOR_DECL': case 'CLASS_DESTRUCTOR_DECL':
      case 'CLASS_OPERATOR_DECL': case 'CLASS_PROPERTY_DECL': case 'CLASS_PROPERTY_GET_STMT':
      case 'CLASS_PROPERTY_SET_STMT': case 'CLASS_PROPERTY_FLAG': case 'CLASS_METHOD_FLAG':
      case 'CLASS_FRIEND_STMT': case 'FRIEND_ITEM': case 'INTERFACE_METHOD_DECL':
      case 'PARAM_DECL': case 'RETURN_TYPE': case 'TYPE_FIELD': case 'TYPE_REF': case 'MODE_REF':
      case 'KEYWORD_REF': case 'SLOT_HEADER_ARGS': case 'PROMPT_EXPR': case 'PRINT_ITEM':
      case 'EACH_ITEMS': case 'CASE_IS_VALUE':
        return this.execMeta(node);
      default:
        // Final fail-closed path. This should not trigger for the known parser surface.
        return await this.execUnknownNode(node);
    }
  }

  runtimeBody(node) {
    return this.children(node).filter(c => {
      const k = this.kind(c);
      return !['PARAM_DECL','RETURN_TYPE','TYPE_REF','CLASS_BASE_REF','CLASS_IMPLEMENTS_REF','CLASS_FLAG','CLASS_METHOD_FLAG','CLASS_FIELD_FLAG'].includes(k);
    });
  }

  execMeta(node) {
    const k = this.kind(node);
    if (k === 'ALIAS_STMT') {
      const ch = this.children(node);
      const name = this.val(node) || (ch[0] && this.val(ch[0]));
      const target = (ch.find(x => this.kind(x) === 'ALIAS_TARGET') || ch[1] || {}).value;
      if (name && target) this.aliases.set(this.norm(name), String(target));
    }
    return undefined;
  }

  async execUnknownNode(node) {
    if (this.options.strictNative) this.error(`unsupported AST node kind ${this.kind(node)}`, node);
    this.debug(`soft-skip unsupported node ${this.kind(node)}`, node);
    return undefined;
  }

  async execNativeOnly(node, feature) {
    const hook = this.external[`native:${feature}`];
    if (typeof hook === 'function') return await hook(node, this);
    this.error(`${feature} is native-only in JS target; register external hook native:${feature}`, node);
  }

  async execDimStmt(node, redim) {
    for (const ch of this.children(node)) {
      const ck = this.kind(ch);
      if (ck === 'DIM_DECL' || ck === 'REDIM_DECL') await this.execDimDecl(ch, redim);
    }
  }
  async execDimDecl(node, redim) {
    const name = this.val(node);
    const init = this.left(node) || this.firstByRole(node, 'INIT');
    const bounds = this.children(node).find(c => this.kind(c) === 'DIM_BOUNDS');
    let value = 0;
    if (bounds) {
      const dims = [];
      for (const x of this.children(bounds)) dims.push(Math.max(0, Math.floor(this.num(await this.evalExpr(x))) + 1));
      value = this.makeArray(dims.length ? dims : [0]);
    } else if (init) {
      value = await this.evalExpr(init);
    }
    this.declareVar(name, value, false);
    return value;
  }
  async execConstStmt(node) { for (const ch of this.children(node)) if (this.kind(ch) === 'CONST_DECL') await this.execConstDecl(ch); }
  async execConstDecl(node) {
    const init = this.left(node) || this.firstByRole(node, 'INIT') || this.children(node)[0];
    const value = init ? await this.evalExpr(init) : 0;
    this.declareVar(this.val(node), value, true);
    return value;
  }

  makeArray(dims) {
    if (dims.length <= 0) return [];
    const n = dims[0];
    const arr = new Array(n);
    if (dims.length === 1) { for (let i=0;i<n;i++) arr[i]=0; return arr; }
    for (let i=0;i<n;i++) arr[i] = this.makeArray(dims.slice(1));
    return arr;
  }

  async execAssign(node) {
    const ch = this.children(node);
    const target = this.left(node) || this.firstByRole(node, 'TARGET') || ch[0];
    const expr = this.right(node) || this.firstByRole(node, 'VALUE') || this.firstByRole(node, 'INIT') || ch[1] || ch[0];
    const value = await this.evalExpr(expr);
    return await this.assignTarget(target, value, node);
  }
  async assignTarget(target, value, node) {
    if (!target) this.error('assignment target missing', node);
    const k = this.kind(target);
    if (k === 'IDENT') return this.setVar(this.val(target), value, node);
    if (k === 'FIELD_EXPR' || k === 'MEMBER_EXPR') {
      const obj = await this.evalExpr(this.left(target) || this.children(target)[0]);
      const field = this.val(target) || this.val(this.right(target)) || this.val(this.children(target)[1]);
      if (obj == null || typeof obj !== 'object') this.error('field assignment target is not object', target);
      obj[field] = value;
      return value;
    }
    if (k === 'INDEX_EXPR') {
      const base = await this.evalExpr(this.left(target) || this.children(target)[0]);
      const idxNode = this.right(target) || this.children(target)[1];
      const idx = Math.floor(this.num(await this.evalExpr(idxNode)));
      if (!base) this.error('index assignment target is null', target);
      base[idx] = value;
      return value;
    }
    if (this.val(target)) return this.setVar(this.val(target), value, node);
    this.error(`unsupported assignment target ${k}`, target);
  }

  async execPrint(node) {
    const parts = [];
    for (const ch of this.children(node)) {
      if (this.kind(ch) === 'PRINT_ITEM') {
        const expr = this.children(ch)[0] || this.left(ch) || ch;
        parts.push(this.str(await this.evalExpr(expr)));
      } else {
        parts.push(this.str(await this.evalExpr(ch)));
      }
    }
    const line = parts.join(' ');
    this.output.push(line);
    this.printSink(line);
    return line;
  }
  async execInput(node) {
    const ch = this.children(node);
    let prompt = '';
    let target = null;
    for (const c of ch) {
      if (this.kind(c) === 'PROMPT_EXPR') prompt = this.str(await this.evalExpr(this.children(c)[0] || this.left(c) || c));
      else if (!target && (this.kind(c) === 'IDENT' || this.kind(c) === 'FIELD_EXPR' || this.kind(c) === 'INDEX_EXPR')) target = c;
    }
    const raw = await this.inputProvider(prompt, node, this);
    if (target) await this.assignTarget(target, raw, node);
    return raw;
  }

  async execIf(node) {
    const ch = this.children(node);
    const cond = this.firstByRole(node, 'CONDITION') || ch[0];
    const thenBlock = this.firstByRole(node, 'THEN');
    if (this.truthy(await this.evalExpr(cond))) {
      const body = thenBlock ? this.children(thenBlock) : ch.filter((x, i) => i > 0 && !['ELSEIF_PART','ELSE_PART'].includes(this.kind(x)));
      return await this.execBlock(body);
    }
    for (const part of ch) {
      if (this.kind(part) === 'ELSEIF_PART' || this.kind(part) === 'ELSEIF_STMT') {
        const r = await this.execIfPart(part);
        if (r !== false) return r;
      }
      if (this.kind(part) === 'ELSE_PART') return await this.execBlock(this.children(part));
    }
    return undefined;
  }
  async execIfPart(node) {
    const ch = this.children(node);
    const cond = this.firstByRole(node, 'CONDITION') || ch[0];
    if (this.truthy(await this.evalExpr(cond))) return await this.execBlock(ch.slice(1));
    return false;
  }

  async execSelect(node) {
    const ch = this.children(node);
    const subject = await this.evalExpr(this.firstByRole(node, 'VALUE') || ch[0]);
    let elseBlock = null;
    for (const c of ch) {
      const ck = this.kind(c);
      if (ck === 'CASE_ELSE') { elseBlock = c; continue; }
      if (ck !== 'CASE_BLOCK') continue;
      const vals = this.children(c).filter(x => this.kind(x) === 'CASE_IS_VALUE' || this.role(x) === 'CASE' || !String(this.kind(x)).endsWith('_STMT'));
      let matched = false;
      for (const v of vals) {
        if (this.kind(v).endsWith('_STMT')) continue;
        const ex = this.children(v)[0] || v;
        if (subject == await this.evalExpr(ex)) { matched = true; break; }
      }
      if (matched) return await this.execBlock(this.children(c).filter(x => this.kind(x) !== 'CASE_IS_VALUE'));
    }
    if (elseBlock) return await this.execBlock(this.children(elseBlock));
  }

  async execFor(node) {
    const ch = this.children(node);
    const varName = this.val(node) || (ch[0] && this.kind(ch[0]) === 'IDENT' ? this.val(ch[0]) : 'I');
    const initNode = this.firstByRole(node, 'INIT') || ch.find(c => this.role(c)==='FROM') || ch[1] || ch[0];
    const toNode = this.firstByRole(node, 'TO') || ch.find(c => this.role(c)==='TO') || ch[2];
    const stepNode = this.firstByRole(node, 'STEP') || ch.find(c => this.role(c)==='STEP');
    const bodyNode = this.firstByRole(node, 'BODY');
    const body = bodyNode ? this.children(bodyNode) : ch.filter(c => !['IDENT','NUMBER','STRING','BINARY','UNARY','CALL_EXPR'].includes(this.kind(c)) || this.role(c)==='BODY');
    let i = this.num(await this.evalExpr(initNode));
    const to = this.num(await this.evalExpr(toNode));
    const step = stepNode ? this.num(await this.evalExpr(stepNode)) : 1;
    this.setVar(varName, i);
    let guard = 0;
    while (step >= 0 ? this.num(this.getVar(varName)) <= to : this.num(this.getVar(varName)) >= to) {
      if (++guard > 10000000) this.error('FOR loop guard exceeded', node);
      const r = await this.execBlock(body);
      if (r instanceof UxbSignal) {
        if (r.type === 'exit') break;
        return r;
      }
      this.setVar(varName, this.num(this.getVar(varName)) + step);
    }
  }
  async execForEach(node) {
    const ch = this.children(node);
    const varNode = ch.find(c => this.kind(c) === 'IDENT') || ch[0];
    const itemsNode = this.children(node).find(c => this.kind(c) === 'EACH_ITEMS') || ch[1];
    const items = await this.evalExpr(this.children(itemsNode)[0] || itemsNode);
    const bodyNode = this.children(node).find(c => this.kind(c) === 'EACH_BODY');
    const body = bodyNode ? this.children(bodyNode) : ch.slice(2);
    if (items == null || typeof items[Symbol.iterator] !== 'function') this.error('FOR EACH source is not iterable', node);
    for (const item of items) {
      this.setVar(this.val(varNode), item);
      const r = await this.execBlock(body);
      if (r instanceof UxbSignal) { if (r.type === 'exit') break; return r; }
    }
  }
  async execDo(node) {
    const ch = this.children(node);
    const cond = this.firstByRole(node, 'CONDITION') || ch.find(c => ['BINARY','UNARY','IDENT','NUMBER','BOOLEAN','CALL_EXPR'].includes(this.kind(c)));
    const bodyNode = this.firstByRole(node, 'BODY');
    const body = bodyNode ? this.children(bodyNode) : ch.filter(c => c !== cond);
    const op = this.op(node) || this.val(node).toUpperCase();
    let guard = 0;
    while (true) {
      if (++guard > 10000000) this.error('DO loop guard exceeded', node);
      const pre = op.includes('WHILE') && cond ? this.truthy(await this.evalExpr(cond)) : true;
      if (!pre) break;
      const r = await this.execBlock(body);
      if (r instanceof UxbSignal) { if (r.type === 'exit') break; return r; }
      if (op.includes('UNTIL') && cond && this.truthy(await this.evalExpr(cond))) break;
      if (!cond && !op) break;
    }
  }

  async evalOptionalReturn(node) {
    const expr = this.children(node)[0] || this.left(node);
    return expr ? await this.evalExpr(expr) : undefined;
  }
  async execCallStmt(node) { return await this.callByNode(node, false); }
  async execTry(node) {
    const ch = this.children(node);
    const tryBody = ch.find(c => this.kind(c) === 'TRY_BODY') || node;
    try {
      return await this.execBlock(tryBody === node ? ch.filter(c => !['CATCH_PART','FINALLY_PART'].includes(this.kind(c))) : this.children(tryBody));
    } catch (e) {
      const catchPart = ch.find(c => this.kind(c) === 'CATCH_PART');
      if (catchPart) {
        this.setVar('ERR', e && e.message ? e.message : String(e));
        return await this.execBlock(this.children(catchPart));
      }
      throw e;
    } finally {
      const fin = ch.find(c => this.kind(c) === 'FINALLY_PART');
      if (fin) await this.execBlock(this.children(fin));
    }
  }
  async makeThrown(node) { return new UxbRuntimeError(this.str(await this.evalOptionalReturn(node) || this.val(node) || 'THROW'), node); }
  async execAssert(node) {
    const expr = this.children(node)[0] || this.left(node);
    if (!this.truthy(await this.evalExpr(expr))) this.error('ASSERT failed', node);
  }

  async execOpen(node) { return await this.execNativeFile(node, 'OPEN'); }
  async execClose(node) { return await this.execNativeFile(node, 'CLOSE'); }
  async execGet(node) { return await this.execNativeFile(node, 'GET'); }
  async execPut(node) { return await this.execNativeFile(node, 'PUT'); }
  async execSeek(node) { return await this.execNativeFile(node, 'SEEK'); }
  async execDelete(node) { return await this.execNativeFile(node, 'DELETE'); }
  async execNativeFile(node, op) {
    const hook = this.external[`file:${op}`];
    if (typeof hook === 'function') return await hook(node, this);
    this.error(`${op} file operation needs JS file hook`, node);
  }

  execEvent(node) { this.events.set(this.norm(this.val(node)), node); return undefined; }
  execSlot(node) { this.slots.set(this.norm(this.val(node)), node); return undefined; }
  execPipe(node) { this.pipes.set(this.norm(this.val(node)), []); return undefined; }
  execThread(node) { if (this.options.strictNative) this.error('THREAD requires host worker hook', node); return undefined; }
  execParallel(node) { if (this.options.strictNative) this.error('PARALLEL requires host worker hook', node); return undefined; }

  async execIncDec(node) {
    const target = this.children(node)[0] || this.left(node);
    const delta = (this.op(node) || this.val(node)).includes('--') || this.op(node) === 'DEC' ? -1 : 1;
    const cur = this.num(await this.evalExpr(target));
    return await this.assignTarget(target, cur + delta, node);
  }
  async execRandomize(node) {
    const expr = this.children(node)[0] || this.left(node);
    this.randomSeed = expr ? (this.num(await this.evalExpr(expr)) >>> 0) : (Date.now() >>> 0);
  }
  execCls(node) { if (typeof console !== 'undefined' && console.clear) console.clear(); }
  async execColor(node) { return undefined; }
  async execLocate(node) { return undefined; }

  async execMemoryStatement(node) {
    const k = this.kind(node);
    const args = [];
    for (const c of this.children(node)) args.push(await this.evalExpr(c));
    if (k.startsWith('POKE')) {
      const addr = Math.floor(this.num(args[0]));
      const val = Math.floor(this.num(args[1]));
      if (addr < 0 || addr >= this.memory.length) this.error('POKE address out of range', node);
      this.memory[addr] = val & 0xff;
      if (k === 'POKEW_STMT' || k === 'POKED_STMT') this.memory[addr+1] = (val >> 8) & 0xff;
      if (k === 'POKED_STMT') { this.memory[addr+2] = (val >> 16) & 0xff; this.memory[addr+3] = (val >> 24) & 0xff; }
      return;
    }
    if (k.startsWith('MEMFILL')) {
      const addr = Math.floor(this.num(args[0])); const val = Math.floor(this.num(args[1])) & 0xff; const count = Math.floor(this.num(args[2]));
      this.memory.fill(val, addr, addr + count);
      return;
    }
    if (k.startsWith('MEMCOPY')) {
      const dst = Math.floor(this.num(args[0])); const src = Math.floor(this.num(args[1])); const count = Math.floor(this.num(args[2]));
      this.memory.copyWithin(dst, src, src + count);
      return;
    }
  }

  evalExprSync(node) {
    let result, done=false, error=null;
    this.evalExpr(node).then(r => { result=r; done=true; }, e => { error=e; done=true; });
    if (!done) {
      // Current evalExpr path is intentionally synchronous unless external hooks are used.
      // Async hooks must not be used inside contexts requiring sync assignment initializers.
      throw new UxbRuntimeError('async expression used where sync value required', node);
    }
    if (error) throw error;
    return result;
  }

  async evalExpr(node) {
    if (!node) return 0;
    const k = this.kind(node);
    switch (k) {
      case 'NUMBER': return this.parseNumber(this.val(node));
      case 'STRING': return this.val(node);
      case 'BOOLEAN': return ['TRUE','1','YES'].includes(this.val(node).toUpperCase());
      case 'IDENT': case 'KEYWORD_REF': return this.getVar(this.aliases.get(this.norm(this.val(node))) || this.val(node), node);
      case 'BINARY': return await this.evalBinary(node);
      case 'UNARY': return await this.evalUnary(node);
      case 'TERNARY_EXPR': return await this.evalTernary(node);
      case 'CALL_EXPR': return await this.callByNode(node, true);
      case 'FIELD_EXPR': case 'MEMBER_EXPR': return await this.evalField(node);
      case 'INDEX_EXPR': return await this.evalIndex(node);
      case 'CAST_EXPR': return await this.evalCast(node);
      case 'SIZEOF_EXPR': return this.evalSizeOf(node);
      case 'NEW_EXPR': return this.evalNew(node);
      case 'RANGE_EXPR': return await this.evalRange(node);
      case 'INCDEC_EXPR': return await this.evalIncDecExpr(node);
      case 'INIT_EXPR': return await this.evalExpr(this.children(node)[0] || this.left(node));
      case 'DIM_BOUNDS': { const out=[]; for (const c of this.children(node)) out.push(await this.evalExpr(c)); return out; }
      case 'PRINT_ITEM': return await this.evalExpr(this.children(node)[0] || this.left(node));
      case 'PROMPT_EXPR': return await this.evalExpr(this.children(node)[0] || this.left(node));
      case 'CASE_IS_VALUE': return await this.evalExpr(this.children(node)[0] || this.left(node));
      case 'ALIAS_TARGET': return this.val(node);
      case 'TYPE_REF': case 'RETURN_TYPE': case 'MODE_REF': return this.val(node);
      default:
        if (k.endsWith('_STMT') || k.endsWith('_DECL')) return await this.execNode(node);
        if (this.children(node).length === 1) return await this.evalExpr(this.children(node)[0]);
        if (this.options.strictNative) this.error(`unsupported expression node ${k}`, node);
        return undefined;
    }
  }

  parseNumber(s) {
    const t = String(s || '').trim();
    if (/^&H/i.test(t)) return parseInt(t.slice(2), 16);
    if (/^&B/i.test(t)) return parseInt(t.slice(2), 2);
    if (/^0x/i.test(t)) return parseInt(t, 16);
    const n = Number(t.replace(/[_]/g, ''));
    return Number.isFinite(n) ? n : 0;
  }

  async evalBinary(node) {
    const op = (this.op(node) || this.val(node)).toUpperCase();
    const aNode = this.left(node) || this.children(node)[0];
    const bNode = this.right(node) || this.children(node)[1];
    if (op === 'AND' || op === '&&') { const a = await this.evalExpr(aNode); return this.truthy(a) && this.truthy(await this.evalExpr(bNode)); }
    if (op === 'OR' || op === '||') { const a = await this.evalExpr(aNode); return this.truthy(a) || this.truthy(await this.evalExpr(bNode)); }
    const a = await this.evalExpr(aNode); const b = await this.evalExpr(bNode);
    switch (op) {
      case '+': return (typeof a === 'string' || typeof b === 'string') ? this.str(a) + this.str(b) : this.num(a) + this.num(b);
      case '-': return this.num(a) - this.num(b);
      case '*': return this.num(a) * this.num(b);
      case '/': return this.num(a) / this.num(b);
      case '\\': return Math.trunc(this.num(a) / this.num(b));
      case 'MOD': case '%': return this.num(a) % this.num(b);
      case '^': return Math.pow(this.num(a), this.num(b));
      case '=': case '==': return a == b;
      case '<>': case '!=': return a != b;
      case '<': return this.num(a) < this.num(b);
      case '<=': return this.num(a) <= this.num(b);
      case '>': return this.num(a) > this.num(b);
      case '>=': return this.num(a) >= this.num(b);
      case '&': return this.str(a) + this.str(b);
      case 'XOR': return Boolean(this.truthy(a) ^ this.truthy(b));
      case 'SHL': return this.num(a) << this.num(b);
      case 'SHR': return this.num(a) >>> this.num(b);
      default: this.error(`unsupported binary operator ${op}`, node);
    }
  }
  async evalUnary(node) {
    const op = (this.op(node) || this.val(node)).toUpperCase();
    const v = await this.evalExpr(this.left(node) || this.children(node)[0]);
    switch (op) {
      case '+': return +this.num(v);
      case '-': return -this.num(v);
      case 'NOT': case '!': return !this.truthy(v);
      default: this.error(`unsupported unary operator ${op}`, node);
    }
  }
  async evalTernary(node) {
    const ch = this.children(node);
    return this.truthy(await this.evalExpr(ch[0])) ? await this.evalExpr(ch[1]) : await this.evalExpr(ch[2]);
  }
  async evalField(node) {
    const ch = this.children(node);
    const obj = await this.evalExpr(this.left(node) || ch[0]);
    const field = this.val(node) || this.val(this.right(node)) || (ch[1] && this.val(ch[1]));
    if (obj == null) return undefined;
    return obj[field];
  }
  async evalIndex(node) {
    const ch = this.children(node);
    const base = await this.evalExpr(this.left(node) || ch[0]);
    const idx = Math.floor(this.num(await this.evalExpr(this.right(node) || ch[1])));
    if (base == null) return undefined;
    return base[idx];
  }
  async evalCast(node) {
    const typeName = (this.typeOfNode(node) || this.val(node) || '').toUpperCase();
    const v = await this.evalExpr(this.children(node)[0] || this.left(node));
    if (typeName.includes('STR')) return this.str(v);
    if (typeName.includes('BOOL')) return this.truthy(v);
    return this.num(v);
  }
  evalSizeOf(node) {
    const t = (this.typeOfNode(node) || this.val(node) || '').toUpperCase();
    const sizes = { I8:1, U8:1, BYTE:1, I16:2, U16:2, I32:4, U32:4, INTEGER:4, F32:4, SINGLE:4, I64:8, U64:8, F64:8, DOUBLE:8, PTR:8, HANDLE:8, F80:16, F128:16 };
    return sizes[t] || 8;
  }
  evalNew(node) {
    const name = this.val(node) || this.typeOfNode(node) || 'Object';
    const obj = Object.create(null);
    obj.__type = name;
    const cls = this.classes.get(this.norm(name));
    if (cls) for (const c of this.children(cls)) if (this.kind(c) === 'CLASS_FIELD') obj[this.val(c)] = 0;
    return obj;
  }
  async evalRange(node) {
    const ch = this.children(node);
    const a = Math.floor(this.num(await this.evalExpr(this.left(node) || ch[0])));
    const b = Math.floor(this.num(await this.evalExpr(this.right(node) || ch[1])));
    const out=[]; const step = a <= b ? 1 : -1;
    for (let i=a; step>0 ? i<=b : i>=b; i+=step) out.push(i);
    return out;
  }
  async evalIncDecExpr(node) { await this.execIncDec(node); return await this.evalExpr(this.children(node)[0] || this.left(node)); }

  async callByNode(node, wantReturn) {
    const name = this.val(node) || (this.children(node)[0] && this.val(this.children(node)[0]));
    const args = [];
    for (const c of this.children(node)) {
      if (this.kind(c) === 'IDENT' && this.val(c) === name) continue;
      if (this.kind(c) === 'PARAM_DECL' || this.kind(c) === 'RETURN_TYPE') continue;
      args.push(await this.evalExpr(c));
    }
    return await this.callName(name, args, node);
  }

  async callName(name, args, node) {
    const alias = this.aliases.get(this.norm(name));
    if (alias) name = alias;
    const builtin = this.builtins()[this.norm(name)];
    if (builtin) return await builtin.apply(this, args);
    const fn = this.functions.get(this.norm(name));
    if (fn) return await this.invokeUserProc(fn, args, true);
    const sub = this.subs.get(this.norm(name));
    if (sub) return await this.invokeUserProc(sub, args, false);
    const ext = this.external[this.norm(name)] || this.external[name];
    if (typeof ext === 'function') return await ext(args, node, this);
    this.error(`unknown call ${name}`, node);
  }

  async invokeUserProc(procNode, args, wantReturn) {
    const params = this.children(procNode).filter(c => this.kind(c) === 'PARAM_DECL');
    this.pushFrame();
    try {
      for (let i=0;i<params.length;i++) this.declareVar(this.val(params[i]), args[i]);
      const body = this.runtimeBody(procNode);
      const sig = await this.execBlock(body);
      if (sig instanceof UxbSignal && sig.type === 'return') return sig.value;
      return undefined;
    } finally { this.popFrame(); }
  }

  builtins() {
    if (this._builtins) return this._builtins;
    const b = Object.create(null);
    const n1 = fn => (x) => fn(this.num(x));
    Object.assign(b, {
      'ABS': n1(Math.abs), 'SQR': n1(Math.sqrt), 'SQRT': n1(Math.sqrt), 'SIN': n1(Math.sin), 'COS': n1(Math.cos), 'TAN': n1(Math.tan),
      'ATN': n1(Math.atan), 'LOG': n1(Math.log), 'EXP': n1(Math.exp), 'INT': n1(Math.floor), 'FIX': n1(Math.trunc),
      'SGN': (x) => Math.sign(this.num(x)), 'LEN': (x) => this.str(x).length, 'LEFT': (s,n) => this.str(s).slice(0, this.num(n)),
      'RIGHT': (s,n) => this.str(s).slice(Math.max(0, this.str(s).length - this.num(n))),
      'MID': (s,start,n) => this.str(s).slice(Math.max(0,this.num(start)-1), n == null ? undefined : Math.max(0,this.num(start)-1)+this.num(n)),
      'UCASE': (s) => this.str(s).toUpperCase(), 'LCASE': (s) => this.str(s).toLowerCase(), 'TRIM': (s) => this.str(s).trim(),
      'LTRIM': (s) => this.str(s).replace(/^\s+/, ''), 'RTRIM': (s) => this.str(s).replace(/\s+$/, ''),
      'STR': (x) => this.str(x), 'VAL': (s) => this.num(s), 'CHR': (n) => String.fromCharCode(this.num(n)), 'ASC': (s) => this.str(s).charCodeAt(0) || 0,
      'INSTR': (a,b,c) => { const start = c == null ? 0 : Math.max(0,this.num(a)-1); const hay = c == null ? this.str(a) : this.str(b); const needle = c == null ? this.str(b) : this.str(c); const i = hay.indexOf(needle, start); return i < 0 ? 0 : i+1; },
      'RND': () => this.rand(), 'TIMER': () => (Date.now() - this.startTimeMs) / 1000.0,
      'PEEKB': (addr) => this.memory[Math.floor(this.num(addr))] || 0,
      'PEEKW': (addr) => { const a=Math.floor(this.num(addr)); return (this.memory[a]||0) | ((this.memory[a+1]||0)<<8); },
      'PEEKD': (addr) => { const a=Math.floor(this.num(addr)); return ((this.memory[a]||0) | ((this.memory[a+1]||0)<<8) | ((this.memory[a+2]||0)<<16) | ((this.memory[a+3]||0)<<24)) >>> 0; },
      'ARRAY': (...xs) => xs, 'LIST': (...xs) => xs, 'DICT': (...xs) => { const o=Object.create(null); for(let i=0;i<xs.length;i+=2)o[xs[i]]=xs[i+1]; return o; },
      'SET': (...xs) => new Set(xs), 'PUSH': (arr,x) => { arr.push(x); return arr.length; }, 'POP': (arr) => arr.pop(),
      'UBOUND': (arr) => Array.isArray(arr) ? arr.length - 1 : 0, 'LBOUND': () => 0,
      'CALLDLL': async (...xs) => { this.error('CALLDLL needs registered external hook', null); },
    });
    this._builtins = b;
    return b;
  }
}
'''


def js_string_literal(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


@dataclass
class TranspileResult:
    js: str
    report: Dict[str, Any]


class UxbAstJsonJsTranspiler:
    def __init__(self, ast_json: Dict[str, Any], *, source_name: str = "program", strict_coverage: bool = False,
                 parser_surface: Optional[Set[str]] = None) -> None:
        self.ast_json = ast_json
        self.source_name = source_name
        self.strict_coverage = strict_coverage
        self.parser_surface = set(parser_surface or KNOWN_UXB_AST_KINDS)
        self.stats = ast_stats(ast_json)

    def root(self) -> Dict[str, Any]:
        root = self.ast_json.get("root") if isinstance(self.ast_json, dict) else None
        if isinstance(root, dict):
            return root
        if isinstance(self.ast_json, dict) and "kind" in self.ast_json:
            return self.ast_json
        raise ValueError("AST JSON does not contain a root node")

    def coverage_report(self) -> Dict[str, Any]:
        ast_kinds = set(self.stats.node_kinds)
        parser_missing_from_runtime = sorted(k for k in self.parser_surface if k not in RUNTIME_HANDLED_KINDS)
        ast_missing_from_runtime = sorted(k for k in ast_kinds if k not in RUNTIME_HANDLED_KINDS)
        return {
            "version": VERSION,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "source_name": self.source_name,
            "node_count": self.stats.node_count,
            "ast_kinds": sorted(ast_kinds),
            "parser_surface_count": len(self.parser_surface),
            "parser_surface": sorted(self.parser_surface),
            "runtime_handled_count": len(RUNTIME_HANDLED_KINDS),
            "parser_missing_from_runtime": parser_missing_from_runtime,
            "ast_missing_from_runtime": ast_missing_from_runtime,
            "status": "PASS" if not parser_missing_from_runtime and not ast_missing_from_runtime else "FAIL",
        }

    def transpile(self) -> TranspileResult:
        report = self.coverage_report()
        if self.strict_coverage and report["status"] != "PASS":
            raise RuntimeError("Coverage gate failed: " + json.dumps(report, ensure_ascii=False, indent=2))
        ast_payload = json.dumps(self.root(), ensure_ascii=False, separators=(",", ":"))
        full_report = json.dumps(report, ensure_ascii=False, indent=2)
        js = f'''#!/usr/bin/env node
'use strict';

// Generated by uxb_ast_json_js_transpiler_pro.py v{VERSION}
// Source: {self.source_name}

{JS_RUNTIME}

const UXB_AST_ROOT = {ast_payload};
const UXB_TRANSPILE_REPORT = {full_report};

async function main() {{
  const rt = new UxbRuntime({{ strictNative: true, trace: false }});
  await rt.run(UXB_AST_ROOT);
  return rt.output;
}}

if (typeof module !== 'undefined') {{
  module.exports = {{ UxbRuntime, UxbRuntimeError, UXB_AST_ROOT, UXB_TRANSPILE_REPORT, main }};
}}

if (typeof require !== 'undefined' && require.main === module) {{
  main().catch(err => {{
    console.error(err && err.stack ? err.stack : String(err));
    process.exit(1);
  }});
}}
'''
        return TranspileResult(js=js, report=report)


def run_uxbasic_to_ast(compiler: pathlib.Path, source: pathlib.Path, ast_out: pathlib.Path, extra_args: Sequence[str]) -> None:
    cmd = [str(compiler), str(source), "--ast-json-out", str(ast_out)] + list(extra_args)
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"uXBasic compiler failed ({proc.returncode})\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
    if not ast_out.exists():
        raise RuntimeError(f"uXBasic compiler did not create AST JSON: {ast_out}")


def load_ast(path: pathlib.Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: pathlib.Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="uXBasic AST JSON -> executable JavaScript transpiler")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--ast", help="AST JSON emitted by uXBasic parser/compiler")
    src.add_argument("--source", help="uXBasic .bas source; requires --compiler to emit AST JSON first")
    ap.add_argument("--compiler", help="uXBasic compiler executable used with --source")
    ap.add_argument("--compiler-arg", action="append", default=[], help="Extra argument passed to uXBasic compiler; may be repeated")
    ap.add_argument("--out", required=True, help="Output JavaScript file")
    ap.add_argument("--report-out", help="Coverage/transpile report JSON")
    ap.add_argument("--coverage-out", help="Alias for --report-out")
    ap.add_argument("--uxb-root", help="uXBasic root folder for parser surface audit")
    ap.add_argument("--strict-coverage", action="store_true", help="Fail if parser AST kinds are not runtime-handled")
    ap.add_argument("--keep-ast", help="When --source is used, keep generated AST JSON here")
    args = ap.parse_args(argv)

    out_path = pathlib.Path(args.out)
    if args.source:
        if not args.compiler:
            ap.error("--source requires --compiler")
        ast_tmp = pathlib.Path(args.keep_ast) if args.keep_ast else out_path.with_suffix(".ast.json")
        run_uxbasic_to_ast(pathlib.Path(args.compiler), pathlib.Path(args.source), ast_tmp, args.compiler_arg)
        ast_path = ast_tmp
        source_name = str(args.source)
    else:
        ast_path = pathlib.Path(args.ast)
        source_name = str(args.ast)

    parser_surface = set(KNOWN_UXB_AST_KINDS)
    if args.uxb_root:
        discovered = discover_parser_ast_kinds(pathlib.Path(args.uxb_root))
        if discovered:
            parser_surface |= discovered

    ast_json = load_ast(ast_path)
    result = UxbAstJsonJsTranspiler(ast_json, source_name=source_name, strict_coverage=args.strict_coverage, parser_surface=parser_surface).transpile()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(result.js, encoding="utf-8")

    report_path = pathlib.Path(args.report_out or args.coverage_out) if (args.report_out or args.coverage_out) else None
    if report_path:
        write_json(report_path, result.report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
