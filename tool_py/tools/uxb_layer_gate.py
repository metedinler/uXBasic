#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UXBc layer gate.

Summarizes broken layers from expected_runner and project-run reports.
"""

from __future__ import annotations

import csv, json
from pathlib import Path
from collections import Counter, defaultdict


def find_root(start: Path) -> Path:
    p = start.resolve()
    for c in [p] + list(p.parents):
        if (c / "uxb" / "src").is_dir():
            return c
    raise SystemExit("UXBc root not found")


def main() -> int:
    root = find_root(Path("."))
    out = root / "uxb/dist/step6"
    out.mkdir(parents=True, exist_ok=True)

    expected_csv = out / "expected_runner.csv"
    rows = []
    if expected_csv.exists():
        with expected_csv.open("r", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))

    layer_counts = Counter()
    layer_tests = defaultdict(list)
    for r in rows:
        if (r.get("accepted", "") or "").upper() == "YES":
            layer = "PASS"
        else:
            layer = r.get("broken_layer", "") or "UNKNOWN"
        layer_counts[layer] += 1
        layer_tests[layer].append(r.get("test_path", ""))

    report = {
        "schema_version": "uxb-layer-gate-1",
        "layer_counts": dict(layer_counts),
        "layer_tests": {k: v[:100] for k, v in layer_tests.items()},
        "status": "PASS" if all(k in {"PASS", ""} for k in layer_counts.keys()) else "HAS_BLOCKERS",
    }
    (out / "layer_gate.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    md = ["# UXBc Layer Gate", "", f"- status: `{report['status']}`", ""]
    md.append("| layer | count |")
    md.append("|---|---:|")
    for k, v in sorted(layer_counts.items()):
        md.append(f"| {k} | {v} |")
    md.append("")
    md.append("## Layer details")
    for k, tests in sorted(layer_tests.items()):
        md.append(f"\n### {k}")
        for t in tests[:30]:
            md.append(f"- `{t}`")
    (out / "layer_gate.md").write_text("\n".join(md), encoding="utf-8")

    print("LAYER_GATE=" + str(out / "layer_gate.md"))
    print("STATUS=" + report["status"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
