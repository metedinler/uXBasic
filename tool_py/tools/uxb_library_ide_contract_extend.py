#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extend UXBc IDE command contract with library commands.
"""

from __future__ import annotations

import json
from pathlib import Path


LIB_COMMANDS = [
    {"id": "uxbasic.auditLibraries", "title": "uXBasiC: Audit Library Bundle", "script": "uxb\\compiler\\scripts\\audit_uxb_library_bundle.bat library_bundle_zips", "category": "libraries"},
    {"id": "uxbasic.importLibraries", "title": "uXBasiC: Import Library Bundle", "script": "uxb\\compiler\\scripts\\import_uxb_library_bundle.bat library_bundle_zips", "category": "libraries"},
    {"id": "uxbasic.buildLibraryRuntimes", "title": "uXBasiC: Build Imported Library Runtimes", "script": "uxb\\compiler\\scripts\\build_imported_library_runtimes.bat", "category": "libraries"},
    {"id": "uxbasic.runLibrarySmokes", "title": "uXBasiC: Run Imported Library Smokes", "script": "uxb\\compiler\\scripts\\run_imported_library_smokes.bat", "category": "libraries"},
]


def find_root(start: Path) -> Path:
    p = start.resolve()
    for c in [p] + list(p.parents):
        if (c / "uxb" / "src").is_dir():
            return c
    raise SystemExit("UXBc root not found")


def main():
    root = find_root(Path("."))
    path = root / "uxb" / "ide" / "uxb_ide_command_contract.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
    else:
        data = {"schema_version": "uxb-ide-command-contract-1", "commands": []}
    cmds = data.setdefault("commands", [])
    ids = {c.get("id") for c in cmds}
    for c in LIB_COMMANDS:
        if c["id"] not in ids:
            cmds.append(c)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print("IDE_CONTRACT_UPDATED=" + str(path))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
