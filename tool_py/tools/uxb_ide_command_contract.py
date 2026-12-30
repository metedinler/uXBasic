#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UXBc IDE command contract generator/auditor.

Produces Markdown/JSON report from uxb/ide/uxb_ide_command_contract.json.
Does not modify VSCode extension.
"""

from __future__ import annotations

import json
from pathlib import Path


def find_root(start: Path) -> Path:
    p = start.resolve()
    for c in [p] + list(p.parents):
        if (c / "uxb" / "src").is_dir():
            return c
    raise SystemExit("UXBc root not found")


def main() -> int:
    root = find_root(Path("."))
    contract_path = root / "uxb" / "ide" / "uxb_ide_command_contract.json"
    out = root / "uxb" / "dist" / "step7"
    out.mkdir(parents=True, exist_ok=True)

    if not contract_path.exists():
        raise SystemExit("IDE command contract missing: " + str(contract_path))

    contract = json.loads(contract_path.read_text(encoding="utf-8", errors="ignore"))

    checks = []
    for c in contract.get("commands", []):
        script = c.get("script", "")
        script_tokens = str(script).split()
        script_path = script_tokens[0].replace("${file}", "").strip() if script_tokens else ""
        exists = True
        if script_path:
            exists = (root / script_path).exists()
        checks.append({
            "id": c.get("id"),
            "title": c.get("title"),
            "category": c.get("category"),
            "script": script,
            "script_exists": exists,
        })

    report = {
        "schema_version": "uxb-ide-command-contract-report-1",
        "contract": contract,
        "checks": checks,
        "missing_scripts": [c for c in checks if not c["script_exists"]],
    }
    (out / "ide_command_contract.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    md = ["# UXBc IDE Command Contract", ""]
    md.append(f"- command_count: `{len(contract.get('commands', []))}`")
    md.append(f"- future_debugger: `{contract.get('debugger_status')}`")
    md.append("")
    md.append("| id | title | category | script | script exists |")
    md.append("|---|---|---|---|---:|")
    for c in checks:
        md.append(f"| `{c['id']}` | {c['title']} | {c['category']} | `{c['script']}` | {c['script_exists']} |")
    md.append("")
    md.append("## Missing scripts")
    if report["missing_scripts"]:
        for c in report["missing_scripts"]:
            md.append(f"- `{c['id']}` -> `{c['script']}`")
    else:
        md.append("- none")
    (out / "ide_command_contract.md").write_text("\n".join(md), encoding="utf-8")

    print("IDE_COMMAND_CONTRACT=" + str(out / "ide_command_contract.md"))
    print("MISSING_SCRIPT_COUNT=" + str(len(report["missing_scripts"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
