#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EN: Expected-vs-current output comparator (no rebuild)
TR: Beklenen ve anlik cikti karsilastirici (yeniden derleme yapmaz).
EN: Compares expected and current outputs using existing run reports only.

Inputs:
- uxb/_work/projects/default/runs/*/reports/differential_report.json
- Optional: --expected-csv <path> with columns: source,expected_output

Outputs:
- uxb/reports/control/current/beklenen_cikti_karsilastirma.csv
- uxb/reports/control/current/beklenen_cikti_karsilastirma_ozet.json
"""
from pathlib import Path
import argparse
import csv
import json


def load_expected(path: Path) -> dict:
    if not path or not path.exists():
        return {}
    out = {}
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            src = (row.get("source") or "").strip()
            exp = (row.get("expected_output") or "").replace("\r\n", "\n").strip()
            if src:
                out[src] = exp
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs-dir", default="uxb/_work/projects/default/runs")
    ap.add_argument("--expected-csv", default="")
    args = ap.parse_args()

    root = Path.cwd()
    runs_dir = root / args.runs_dir
    expected = load_expected(Path(args.expected_csv)) if args.expected_csv else {}
    outdir = root / "uxb" / "reports" / "control" / "current"
    outdir.mkdir(parents=True, exist_ok=True)

    rows = []
    for run in sorted([p for p in runs_dir.iterdir() if p.is_dir()]):
        rep = run / "reports" / "differential_report.json"
        if not rep.exists():
            continue
        try:
            data = json.loads(rep.read_text(encoding="utf-8", errors="ignore"))
        except Exception:
            continue

        source = data.get("source", "") or ""
        cmpv = data.get("comparison", {}) or {}
        ast_out = str(cmpv.get("ast_output", "")).replace("\r\n", "\n").strip()
        mir_out = str(cmpv.get("mir_output", "")).replace("\r\n", "\n").strip()
        exp_out = expected.get(source, "")

        status = "NO_EXPECTED"
        if exp_out:
            if ast_out == exp_out and mir_out == exp_out:
                status = "MATCH_BOTH"
            elif ast_out == exp_out:
                status = "MATCH_AST_ONLY"
            elif mir_out == exp_out:
                status = "MATCH_MIR_ONLY"
            else:
                status = "MISMATCH"

        rows.append({
            "run_id": run.name,
            "source": source,
            "status": status,
            "expected_output": exp_out,
            "ast_output": ast_out,
            "mir_output": mir_out,
        })

    csv_path = outdir / "beklenen_cikti_karsilastirma.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["run_id", "source", "status", "expected_output", "ast_output", "mir_output"],
        )
        w.writeheader()
        w.writerows(rows)

    summary = {
        "rows": len(rows),
        "counts": {},
    }
    for r in rows:
        summary["counts"][r["status"]] = summary["counts"].get(r["status"], 0) + 1

    sum_path = outdir / "beklenen_cikti_karsilastirma_ozet.json"
    sum_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Outputs: {csv_path} | {sum_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

