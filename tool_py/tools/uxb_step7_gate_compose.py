#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Compose Step7 gate markdown from generated reports.
"""

from __future__ import annotations

from pathlib import Path


def find_root(start: Path) -> Path:
    p = start.resolve()
    for c in [p] + list(p.parents):
        if (c / "uxb" / "src").is_dir():
            return c
    raise SystemExit("UXBc root not found")


def main() -> int:
    root = find_root(Path("."))
    out = root / "uxb" / "dist" / "step7"
    out.mkdir(parents=True, exist_ok=True)

    parts = []
    for name in ["final_gap_audit.md", "ide_command_contract.md", "vscode_contract_audit.md", "final_merge_dry_run.md"]:
        p = out / name
        parts.append(f"## {name}\n")
        if p.exists():
            parts.append(p.read_text(encoding="utf-8", errors="ignore"))
        else:
            parts.append("MISSING\n")
        parts.append("\n\n")

    gate = out / "step7_gate.md"
    gate.write_text("# UXBc Step7 Final Gate\n\n" + "".join(parts), encoding="utf-8")
    print("STEP7_GATE=" + str(gate))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
