#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit generated NASM for F80/F128 external FP runtime lowering.

This is a post-codegen guard. It does not change compiler behavior.
It fails if an extfp test output does not contain required runtime calls or
if old x87 F80 print/downcast patterns are still present.
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

FORBIDDEN_ALWAYS = [
    ("x87_fld", re.compile(r"\bfld\b", re.I)),
    ("x87_fstp", re.compile(r"\bfstp\b", re.I)),
]
FORBIDDEN_NATIVE_FLOAT_ARITH = [
    ("addsd", re.compile(r"\baddsd\b", re.I)),
    ("subsd", re.compile(r"\bsubsd\b", re.I)),
    ("mulsd", re.compile(r"\bmulsd\b", re.I)),
    ("divsd", re.compile(r"\bdivsd\b", re.I)),
    ("addss", re.compile(r"\baddss\b", re.I)),
    ("subss", re.compile(r"\bsubss\b", re.I)),
    ("mulss", re.compile(r"\bmulss\b", re.I)),
    ("divss", re.compile(r"\bdivss\b", re.I)),
]

def audit(path: Path, family: str) -> dict:
    text = path.read_text(encoding="utf-8", errors="ignore")
    fam = family.lower()
    required = [
        f"uxb_{fam}_from_str",
        f"uxb_{fam}_to_str",
        f"uxb_{fam}_add",
    ]
    result = {
        "path": str(path).replace("\\", "/"),
        "family": fam,
        "ok": True,
        "missing_required_calls": [],
        "forbidden_hits": [],
    }
    low = text.lower()
    for r in required:
        if r not in low:
            result["missing_required_calls"].append(r)
            result["ok"] = False
    for name, rx in FORBIDDEN_ALWAYS + FORBIDDEN_NATIVE_FLOAT_ARITH:
        if rx.search(text):
            result["forbidden_hits"].append(name)
            result["ok"] = False
    return result

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--asm", required=True)
    ap.add_argument("--family", required=True, choices=["f80", "f128"])
    ap.add_argument("--json-out", default="")
    args = ap.parse_args()
    res = audit(Path(args.asm), args.family)
    if args.json_out:
        Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json_out).write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
