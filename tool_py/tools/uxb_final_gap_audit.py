#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UXBc final gap audit.

Reads Step1-Step6 outputs and current source tree to find remaining debts before final merge.
Does not modify source files.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import List, Dict, Any


def find_root(start: Path) -> Path:
    p = start.resolve()
    for c in [p] + list(p.parents):
        if (c / "uxb" / "src").is_dir():
            return c
    raise SystemExit("UXBc root not found")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def read_json(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(read(path))
    except Exception:
        return {}


def add(items: List[Dict[str, Any]], name: str, status: str, severity: str, detail: str, fix: str) -> None:
    items.append({"name": name, "status": status, "severity": severity, "detail": detail, "fix": fix})


def main() -> int:
    root = find_root(Path("."))
    out = root / "uxb" / "dist" / "step7"
    out.mkdir(parents=True, exist_ok=True)

    items: List[Dict[str, Any]] = []

    required_files = [
        ("workspace_clean_guard", "uxb/compiler/scripts/run_workspace_clean_guard.bat"),
        ("step1_surface_matrix", "uxb/tools/uxb_language_surface_full_matrix.py"),
        ("step2_mir_contract", "uxb/src/semantic/mir_opcode_contract.fbs"),
        ("step3_project_runner", "uxb/tools/uxb_differential_project_runner.py"),
        ("step4_type_class_ffi_contract", "uxb/src/semantic/type_class_ffi_backend_contract.fbs"),
        ("step5_final_close_script", "uxb/compiler/scripts/run_step5_final_close.bat"),
        ("step6_release_gate", "uxb/tools/uxb_release_gate.py"),
        ("ide_command_contract", "uxb/ide/uxb_ide_command_contract.json"),
    ]

    for name, rel in required_files:
        ok = (root / rel).exists()
        add(items, name, "PASS" if ok else "MISSING", "high" if not ok else "info",
            rel, "İlgili adım patch dosyasını uygula veya final merge öncesi eksik modülü ekle.")

    # Step5 hard fail scan
    hard_fail_hits = []
    for rel in ["uxb/src/semantic/mir_lower_expr.fbs", "uxb/src/semantic/mir_lower_stmt.fbs", "uxb/src/semantic/mir_lower_stmt_core_split.fbs"]:
        p = root / rel
        txt = read(p)
        if "F80 arithmetic not supported" in txt or "F128 arithmetic not supported" in txt:
            hard_fail_hits.append(rel)
    add(items, "step5_extfp_hard_fail_scan", "PASS" if not hard_fail_hits else "BLOCKED",
        "high" if hard_fail_hits else "info",
        "; ".join(hard_fail_hits) if hard_fail_hits else "No F80/F128 hard-fail text found.",
        "UXBc_step5_final_close_patch uygulanmalı; F80/F128 hard-fail runtime-call lowering'e çevrilmeli.")

    # Step6 gate
    release_gate = read_json(root / "uxb/dist/step6/release_gate.json")
    release_status = release_gate.get("status", "MISSING")
    add(items, "step6_release_gate_status", "PASS" if release_status == "PASS" else "BLOCKED",
        "high" if release_status != "PASS" else "info",
        str(release_status),
        "run_step6_release_gate.bat çalıştır; blocker listesini kapat veya expected manifestte dürüst sınıflandır.")

    # Source pollution
    polluted = []
    for p in (root / "uxb" / "src").rglob("*"):
        if p.is_file() and p.suffix.lower() in {".exe", ".obj", ".o", ".asm", ".nasm", ".log", ".tmp", ".pdb"}:
            polluted.append(str(p.relative_to(root)).replace("\\", "/"))
        if p.is_dir() and p.name.lower() in {"dist", "build", "tmp", "__pycache__"}:
            polluted.append(str(p.relative_to(root)).replace("\\", "/"))
    add(items, "source_tree_pollution", "PASS" if not polluted else "BLOCKED",
        "high" if polluted else "info",
        "; ".join(polluted[:30]) if polluted else "No source pollution found.",
        "run_workspace_clean_guard.bat --apply çalıştır; dosyaları silme, _retired altına zip+txt ile al.")

    # VSCode extension
    pkg = root / "uxb" / "vscode-extension" / "package.json"
    ext_js = root / "uxb" / "vscode-extension" / "extension.js"
    ext_js_src = root / "uxb" / "vscode-extension" / "src" / "extension.js"
    ext_ts = root / "uxb" / "vscode-extension" / "src" / "extension.ts"
    add(items, "vscode_package_json", "PASS" if pkg.exists() else "MISSING", "medium" if not pkg.exists() else "info",
        "uxb/vscode-extension/package.json", "VSCode extension package dosyasını oluştur veya doğru yere taşı.")
    add(items, "vscode_extension_entry", "PASS" if (ext_js.exists() or ext_js_src.exists() or ext_ts.exists()) else "MISSING", "medium" if not (ext_js.exists() or ext_js_src.exists() or ext_ts.exists()) else "info",
        "extension.js or src/extension.ts", "Copilot helper modüllerini mevcut activate() içine bağlamalı.")

    # Reports
    for name, rel in [
        ("surface_matrix_report", "uxb/dist/surface/language_surface_full_matrix.json"),
        ("step5_audit_report", "uxb/dist/step5/step5_fp_completion_audit.json"),
        ("step6_expected_runner", "uxb/dist/step6/expected_runner.json"),
        ("step6_layer_gate", "uxb/dist/step6/layer_gate.json"),
    ]:
        ok = (root / rel).exists()
        add(items, name, "PASS" if ok else "MISSING", "medium" if not ok else "info", rel,
            "İlgili adım runner'ını çalıştır.")

    blockers = [x for x in items if x["status"] not in {"PASS"}]
    report = {
        "schema_version": "uxb-step7-final-gap-audit-1",
        "status": "PASS" if not blockers else "BLOCKED",
        "items": items,
        "blockers": blockers,
        "blocker_count": len(blockers),
    }
    (out / "final_gap_audit.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    md = ["# UXBc Step7 Final Gap Audit", ""]
    md.append(f"- status: `{report['status']}`")
    md.append(f"- blocker_count: `{len(blockers)}`")
    md.append("")
    md.append("| item | status | severity | detail | fix |")
    md.append("|---|---|---|---|---|")
    for x in items:
        md.append(f"| {x['name']} | {x['status']} | {x['severity']} | `{x['detail']}` | {x['fix']} |")
    (out / "final_gap_audit.md").write_text("\n".join(md), encoding="utf-8")

    cop = ["# Copilot Step7 Missing Work", ""]
    if blockers:
        cop.append("Önce aşağıdaki blokajları kapat:")
        for x in blockers:
            cop.append(f"- `{x['name']}`: {x['detail']} -> {x['fix']}")
    else:
        cop.append("Final gap audit PASS. VSCode komut sözleşmesini bağla ve release candidate üret.")
    cop.append("")
    cop.append("Sonra `uxb/docs/COPILOT_STEP7_VSCODE_BUILD_RUN_TEST_DASHBOARD.md` dosyasını uygula.")
    (out / "copilot_step7_missing_work.md").write_text("\n".join(cop), encoding="utf-8")

    print("FINAL_GAP_AUDIT=" + str(out / "final_gap_audit.md"))
    print("STATUS=" + report["status"])
    print("BLOCKER_COUNT=" + str(len(blockers)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
