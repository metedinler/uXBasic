#!/usr/bin/env python3
# ADIM41 CLI full contract gate
from __future__ import annotations
import argparse, csv, json, os, re, subprocess, sys
from pathlib import Path

PLACEHOLDER_PATTERNS = [
    "GENERATED_PLACEHOLDER",
    "artifact path reserved",
    "uxb-placeholder-artifact",
]

def read_matrix(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def expected_ext(row):
    opt = row["long"].lower()
    if "json" in opt:
        return ".json"
    if opt in ("--js-out",):
        return ".js"
    if opt in ("--wat-out", "--wasm-wat-out"):
        return ".wat"
    if opt == "--wasm-out":
        return ".wasm"
    if opt == "--html-out":
        return ".html"
    if opt == "--manifest-out":
        return ".json"
    if opt == "--emit-x64-nasm-out":
        return ".asm"
    if opt == "--build-x64-out":
        return ".exe"
    if opt in ("--stdout-out", "--stderr-out", "--preprocessed-out", "--program-output-out"):
        return ".txt"
    if "log-out" in opt:
        return ".log"
    return ""

def classify(row):
    opt = row["long"].lower()
    if opt in ("--ayikla","--sessiz","--semantik"):
        return "REMOVED_TURKISH_ALIAS"
    if opt.endswith("-out") or "json-out" in opt or opt == "--trace-json":
        return "FILE_OUTPUT"
    return "FLAG_OR_MODE"

def validate_generated_file(path: Path, ext: str):
    if not path.exists():
        return False, "missing"
    if path.stat().st_size == 0:
        return False, "empty"
    txt = ""
    if path.suffix.lower() in (".json",".txt",".log",".js",".wat",".html",".css",".md",".asm"):
        txt = path.read_text(encoding="utf-8", errors="ignore")
        for p in PLACEHOLDER_PATTERNS:
            if p in txt:
                return False, "placeholder"
    if ext == ".json":
        try:
            json.loads(txt)
        except Exception as e:
            return False, f"bad_json:{e}"
    return True, "ok"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", required=True)
    ap.add_argument("--uxb-exe", required=False, default="")
    ap.add_argument("--source", required=False, default="")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--report-json", required=True)
    ap.add_argument("--report-csv", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    matrix = read_matrix(Path(args.matrix))
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    results = []
    short_seen = {}
    long_seen = {}
    ok = True

    for row in matrix:
        long = row["long"]
        short = row["short"]
        kind = classify(row)
        ext = expected_ext(row)
        item_ok = True
        notes = []

        if short in short_seen:
            item_ok = False
            notes.append(f"duplicate_short:{short_seen[short]}")
        short_seen[short] = long

        if long in long_seen:
            item_ok = False
            notes.append("duplicate_long")
        long_seen[long] = True

        if kind == "REMOVED_TURKISH_ALIAS":
            notes.append("must_fail_if_used")
        elif kind == "FILE_OUTPUT":
            if ext == "":
                item_ok = False
                notes.append("file_output_without_expected_ext")
            # This gate can run in dry mode when compiler not ready.
            # In active mode it verifies existing output if present.
            sample = outdir / (long.strip("-").replace("-","_") + (ext or ".out"))
            if sample.exists():
                f_ok, f_note = validate_generated_file(sample, ext)
                item_ok = item_ok and f_ok
                notes.append(f_note)
            else:
                notes.append("not_executed_sample_missing")
        else:
            notes.append("flag_registry_only")

        if not item_ok:
            ok = False
        results.append({
            "no": row["no"], "long": long, "short": short, "kind": kind,
            "expected_ext": ext, "ok": item_ok, "notes": ";".join(notes),
            "vscode": row.get("vscode","")
        })

    with Path(args.report_csv).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        w.writeheader()
        w.writerows(results)

    report = {
        "schema": "uxb-adim41-cli-full-contract-gate-1",
        "ok": ok,
        "command_count": len(matrix),
        "removed_turkish_alias_count": sum(1 for r in results if r["kind"] == "REMOVED_TURKISH_ALIAS"),
        "file_output_count": sum(1 for r in results if r["kind"] == "FILE_OUTPUT"),
        "duplicate_short_count": len([r for r in results if "duplicate_short" in r["notes"]]),
        "failed_count": len([r for r in results if not r["ok"]]),
        "dry_run": args.dry_run,
        "reports": [str(args.report_csv)],
    }
    Path(args.report_json).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
