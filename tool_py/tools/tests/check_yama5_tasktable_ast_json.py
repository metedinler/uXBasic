#!/usr/bin/env python3
import json, sys
from pathlib import Path

if len(sys.argv) != 2:
    print("Kullanim: check_yama5_tasktable_ast_json.py <ast.json>")
    sys.exit(2)

p = Path(sys.argv[1])
if not p.exists():
    print(f"ERROR: AST JSON bulunamadi: {p}")
    sys.exit(1)

data = json.loads(p.read_text(encoding="utf-8", errors="ignore"))
seen_kinds = set()
slot_entries = []

def walk(x):
    if isinstance(x, dict):
        k = str(x.get("kind", ""))
        if k:
            seen_kinds.add(k.upper())
        if k.upper() == "SLOT_BIND_ENTRY":
            slot_entries.append(x)
        for v in x.values():
            walk(v)
    elif isinstance(x, list):
        for v in x:
            walk(v)

walk(data)
need = {"SLOT_TABLE_STMT", "SLOT_BIND_ENTRY", "EVENT_STMT"}
missing = sorted(need - seen_kinds)
if missing:
    print("ERROR: Eksik AST node turleri:", ", ".join(missing))
    sys.exit(1)
if not slot_entries:
    print("ERROR: SLOT_BIND_ENTRY bulunamadi")
    sys.exit(1)
print("OK: Yama-5 AST denetimi gecti.")
print("OK: node turleri:", ", ".join(sorted(seen_kinds & need)))
print("OK: slot entry sayisi:", len(slot_entries))
