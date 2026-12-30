#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Adım 18 expected/actual comparator."""
from __future__ import annotations
import argparse, csv, json
from pathlib import Path
from typing import Dict, List, Any

COLUMNS = ["test_id", "surface", "layer", "polarity", "expected_exit", "actual_exit", "expected_result", "actual_result", "match", "notes"]


def find_uxb_root(start: Path) -> Path:
    p = start.resolve()
    for c in [p] + list(p.parents):
        if (c / "src").is_dir() and (c / "tools").is_dir(): return c
        if (c / "uxb" / "src").is_dir(): return c / "uxb"
    raise SystemExit("uXBasic root not found")


def read_csv(path: Path) -> List[Dict[str, str]]:
    if not path.exists(): return []
    with path.open("r", encoding="utf-8-sig", errors="ignore", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: List[Dict[str, Any]], columns: List[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        w.writeheader()
        for r in rows: w.writerow({k: r.get(k, "") for k in columns})


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--results", default="reports/control/current/adim13_test_results.csv")
    ap.add_argument("--out", default="reports/control/current/adim13_expected_actual.csv")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()
    root = find_uxb_root(Path(args.root))
    rows = read_csv(root / args.results)
    out_rows: List[Dict[str, Any]] = []
    mismatch = 0
    for r in rows:
        actual_result = (r.get("result") or "").upper()
        expected_result = "PASS"
        match = "YES" if actual_result == expected_result else "NO"
        if match == "NO": mismatch += 1
        out_rows.append({
            "test_id": r.get("test_id", ""),
            "surface": r.get("surface", ""),
            "layer": r.get("layer", ""),
            "polarity": r.get("polarity", ""),
            "expected_exit": r.get("expected_exit", ""),
            "actual_exit": r.get("actual_exit", ""),
            "expected_result": expected_result,
            "actual_result": actual_result,
            "match": match,
            "notes": r.get("notes", ""),
        })
    out_path = root / args.out
    write_csv(out_path, out_rows, COLUMNS)
    summary = {"schema":"uxb-adim13-expected-actual-1", "status":"PASS" if mismatch == 0 else "FAIL", "row_count":len(out_rows), "mismatch_count":mismatch}
    (out_path.with_suffix(".json")).write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("ADIM13_EXPECTED_ACTUAL=" + str(out_path))
    print("ADIM13_MISMATCH_COUNT=" + str(mismatch))
    return 0 if mismatch == 0 else 1

if __name__ == "__main__":
    raise SystemExit(main())
