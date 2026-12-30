#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit generated MIR full JSON against Prompt-3 MIR x64 support list."""

from __future__ import annotations
import json, sys
from pathlib import Path

SUPPORTED = {
    "DIM","CONST","DEF_TYPE","SETSTRINGSIZE",
    "LOAD_CONST","LOAD_VAR","STORE_VAR",
    "ADD","SUB","MUL","DIV","MOD","NEG",
    "EQ","NE","LT","LE","GT","GE",
    "AND","OR","XOR","NOT","SHL","SHR","ROL","ROR",
    "LABEL","JMP","JZ","JNZ","CALL","RET",
}
DIAG = {"LOAD_INDEXED","STORE_INDEXED","REDIM","NEW","FADD","FSUB","FMUL","FDIV","FNEG"}

def walk(obj):
    if isinstance(obj, dict):
        if "opcode" in obj:
            yield str(obj["opcode"]).upper()
        for v in obj.values():
            yield from walk(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from walk(v)

def main() -> int:
    if len(sys.argv) < 2:
        print("usage: uxb_mir_x64_prompt3_audit.py <mir_full.json>")
        return 2
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    ops = sorted(set(walk(data)))
    unsupported = [op for op in ops if op not in SUPPORTED and op not in DIAG]
    diagnostic = [op for op in ops if op in DIAG]
    print("OPS=", ",".join(ops))
    if diagnostic:
        print("DIAGNOSTIC_ONLY=", ",".join(diagnostic))
    if unsupported:
        print("UNSUPPORTED=", ",".join(unsupported))
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
