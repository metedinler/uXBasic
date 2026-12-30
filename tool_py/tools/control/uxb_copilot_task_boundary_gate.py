#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, subprocess
from pathlib import Path
from datetime import datetime

def git_changed(root: Path) -> list[str]:
    try:
        cp = subprocess.run(["git", "status", "--short"], cwd=root, capture_output=True, text=True, check=False)
    except Exception:
        return []
    rows = []
    for line in cp.stdout.splitlines():
        if not line.strip():
            continue
        rows.append(line[3:].strip().replace("\\", "/"))
    return rows

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out-dir", default="reports/control/current")
    ap.add_argument("--task-doc", default="")
    ap.add_argument("--step", default="")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    out_dir = (root / args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    changed = git_changed(root)
    violations = []
    if not args.task_doc:
        violations.append("TASK_DOC_MISSING")
    if not args.step:
        violations.append("STEP_MISSING")

    # This gate does not know every allowed path; it enforces task metadata and produces a review list.
    summary = {
        "contract": "ADIM21_COPILOT_IS_PARCALAMA_SIRASI",
        "ok": len(violations) == 0,
        "status": "PASS" if len(violations) == 0 else "FAIL",
        "task_doc": args.task_doc,
        "step": args.step,
        "changed_file_count": len(changed),
        "changed_files": changed,
        "violations": violations,
        "required_response_items": [
            "Değişen dosyalar",
            "Eklenen dosyalar",
            "Üretilen raporlar",
            "Pozitif test sonuçları",
            "Negatif test sonuçları",
            "Gate sonucu",
            "Kalan blocker listesi"
        ],
        "generated_at": datetime.utcnow().isoformat() + "Z"
    }
    (out_dir / "adim21_copilot_boundary_gate.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    md = ["# ADIM21 Copilot Task Boundary Gate", "", f"Status: **{summary['status']}**", f"Step: `{args.step}`", f"Task doc: `{args.task_doc}`", "", "## Changed files"]
    for f in changed:
        md.append(f"- `{f}`")
    if violations:
        md.append("")
        md.append("## Violations")
        for v in violations:
            md.append(f"- `{v}`")
    (out_dir / "adim21_copilot_boundary_gate.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (out_dir / "adim21_task_template.md").write_text((root / "docs/copilot/COPILOT_TEK_GOREV_SABLONU.md").read_text(encoding="utf-8") if (root / "docs/copilot/COPILOT_TEK_GOREV_SABLONU.md").exists() else "", encoding="utf-8")

    return 0 if summary["ok"] or not args.strict else 1

if __name__ == "__main__":
    raise SystemExit(main())
