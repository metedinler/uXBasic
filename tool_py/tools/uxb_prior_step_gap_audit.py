#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UXBc prior step gap audit.

Checks whether Step 1-5 modules are present and wired enough for Step 6.
Does not modify sources.
"""

from __future__ import annotations

import json, re
from pathlib import Path
from typing import Dict, Any, List


def find_root(start: Path) -> Path:
    p = start.resolve()
    for c in [p] + list(p.parents):
        if (c / "uxb" / "src").is_dir():
            return c
    raise SystemExit("UXBc root not found")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def exists(root: Path, rel: str) -> bool:
    return (root / rel).exists()


def status(ok: bool) -> str:
    return "PASS" if ok else "MISSING"


def main() -> int:
    root = find_root(Path("."))
    out = root / "uxb" / "dist" / "step6"
    out.mkdir(parents=True, exist_ok=True)

    main_bas = read(root / "uxb/src/main.bas")
    mir_codegen = read(root / "uxb/src/codegen/x64/mir_x64_codegen.fbs")
    mir_cap = read(root / "uxb/src/codegen/x64/mir_x64_capability.fbs")
    entry = read(root / "uxb/src/main_program_entry.fbs") + "\n" + read(root / "uxb/src/main_program_entry_part2.fbs")

    checks: List[Dict[str, Any]] = []

    def add(name: str, ok: bool, detail: str, category: str):
        checks.append({
            "name": name,
            "category": category,
            "status": status(ok),
            "detail": detail,
        })

    # Step1
    add("step1_surface_matrix_tool", exists(root, "uxb/tools/uxb_language_surface_full_matrix.py"), "surface matrix tool", "step1")
    add("step1_surface_matrix_runner", exists(root, "uxb/compiler/scripts/run_language_surface_full_matrix.bat"), "surface matrix runner", "step1")

    # Step2
    add("step2_mir_opcode_contract", exists(root, "uxb/src/semantic/mir_opcode_contract.fbs"), "MIR opcode contract", "step2")
    add("step2_mir_lowering_contract", exists(root, "uxb/src/semantic/mir_lowering_contract.fbs"), "MIR lowering contract", "step2")

    # Step3
    add("step3_project_output_policy", exists(root, "uxb/src/runtime/project_output_policy.fbs"), "project output policy", "step3")
    add("step3_runtime_call_contract", exists(root, "uxb/src/codegen/x64/mir_x64_runtime_call_contract.fbs"), "runtime call contract", "step3")
    add("step3_runtime_emit_helpers", exists(root, "uxb/src/codegen/x64/mir_x64_runtime_emit_helpers.fbs"), "runtime emit helpers", "step3")
    add("step3_project_runner", exists(root, "uxb/tools/uxb_differential_project_runner.py"), "differential project runner", "step3")
    add("step3_runtime_helpers_included", "mir_x64_runtime_emit_helpers.fbs" in main_bas, "runtime helper include in main.bas", "step3")
    add("step3_print_runtime_bound", "MIRX64EmitRuntimePrintI64" in mir_codegen, "PRINT routed through runtime helper", "step3")
    add("step3_input_runtime_bound", "MIRX64EmitRuntimeInputI64" in mir_codegen, "INPUT routed through runtime helper", "step3")
    add("step3_file_runtime_complete", all(x in mir_codegen for x in ["__uxb_rt_file_open", "__uxb_rt_file_close"]) or all(x in mir_codegen for x in ["MIRX64EmitRuntimeFileOpen", "MIRX64EmitRuntimeFileClose"]), "file runtime lowering", "step3")
    add("step3_string_runtime_complete", all(x in mir_codegen for x in ["MIRX64EmitRuntimeStringLen", "MIRX64EmitRuntimeStringMid"]) or all(x in mir_codegen for x in ["__uxb_rt_strlen", "__uxb_rt_mid"]), "string runtime lowering", "step3")

    # Step4
    add("step4_message_bus", exists(root, "uxb/src/runtime/compiler_message_bus.fbs"), "message bus", "step4")
    add("step4_layer_event_contract", exists(root, "uxb/src/runtime/layer_event_contract.fbs"), "layer event contract", "step4")
    add("step4_tcffi_contract", exists(root, "uxb/src/semantic/type_class_ffi_backend_contract.fbs"), "TYPE/CLASS/FFI contract", "step4")
    add("step4_cli_language", any(k in entry for k in ["--message-lang", "--language", "--dil"]), "CLI language option", "step4")

    # Step5
    add("step5_extfp_lowering_contract", exists(root, "uxb/src/semantic/extfp_lowering_contract.fbs"), "ExtFP lowering contract", "step5")
    add("step5_mir_extfp_emit_helpers", exists(root, "uxb/src/codegen/x64/mir_x64_extfp_emit_helpers.fbs"), "MIR x64 ExtFP emit helpers", "step5")
    add("step5_fp_audit", exists(root, "uxb/tools/uxb_step5_fp_completion_audit.py"), "Step5 FP audit", "step5")
    add("step5_codegen_regression_guard", exists(root, "uxb/tools/uxb_codegen_regression_guard.py"), "codegen regression guard", "step5")
    add("step5_f80_runtime_source", exists(root, "uxb/runtime_ext/fp80/uxb_fp80_fb.bas"), "F80 runtime source", "step5")
    add("step5_f128_runtime_source", exists(root, "uxb/runtime_ext/fp128/uxb_fp128_quad.c"), "F128 runtime source", "step5")
    add("step5_bigfp_runtime_source", exists(root, "uxb/runtime_ext/bigfp/uxb_bigfp_mpfr.c"), "BIGF/BIGD/BALL runtime source", "step5")

    missing = [c for c in checks if c["status"] != "PASS"]
    report = {
        "schema_version": "uxb-prior-step-gap-audit-1",
        "checks": checks,
        "summary": {
            "pass": sum(1 for c in checks if c["status"] == "PASS"),
            "missing": len(missing),
        },
        "interpretation": {
            "step3_file_string": "If file/string runtime is missing, tests must be EXPECTED_DIAGNOSTIC or PASS_INTERPRETERS_ONLY, not fake PASS.",
            "step5": "If Step5 audit modules are missing, FP completion is not verified."
        }
    }

    (out / "prior_step_gap_audit.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    lines = ["# UXBc Prior Step Gap Audit", ""]
    lines.append(f"- PASS: `{report['summary']['pass']}`")
    lines.append(f"- MISSING: `{report['summary']['missing']}`")
    lines.append("")
    lines.append("| category | check | status | detail |")
    lines.append("|---|---|---|---|")
    for c in checks:
        lines.append(f"| {c['category']} | {c['name']} | {c['status']} | {c['detail']} |")
    lines.append("")
    lines.append("## Copilot'a devredilecek açıklar")
    for c in missing:
        lines.append(f"- `{c['category']}/{c['name']}`: {c['detail']}")
    (out / "prior_step_gap_audit.md").write_text("\n".join(lines), encoding="utf-8")

    print("PRIOR_STEP_GAP_AUDIT=" + str(out / "prior_step_gap_audit.md"))
    print("MISSING_COUNT=" + str(len(missing)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
