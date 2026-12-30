#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, re
from pathlib import Path

def read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="ignore") if p.exists() else ""

def find_root(start: Path) -> Path:
    p = start.resolve()
    while True:
        if (p / "src").exists() and (p / "compiler").exists():
            return p
        if p.parent == p:
            return start.resolve()
        p = p.parent

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    args = ap.parse_args()
    repo = find_root(Path(args.repo))

    lex = read(repo / "src/parser/lexer/lexer_preprocess.fbs")
    runner = read(repo / "tools/control/uxb_adim36_full_surface_runner.py")
    report = {
        "schema": "uxb-adim44-remaining-status-1",
        "repo": str(repo),
        "foreach_engine_marker": "UXBMetaParseForeachHeader44" in lex or "FOREACH expanded" in lex,
        "raw_block_capture_marker": "PreprocessResultAddBlock" in lex and "JS_BEGIN" in lex,
        "negative_fail_close_helper": "adim44_eval_expected_exit" in runner,
        "bigi_gmp_files": (repo / "runtime_ext/bigfp/uxb_bigi_gmp.c").exists() and (repo / "runtime_ext/bigfp/uxb_bigi_gmp.h").exists(),
        "biginit_bridge_file": (repo / "runtime_ext/bigfp/uxb_biginit_bridge_adim44.c").exists(),
        "manual_still_required": []
    }
    if not report["foreach_engine_marker"]:
        report["manual_still_required"].append("FOREACH engine")
    if not report["raw_block_capture_marker"]:
        report["manual_still_required"].append("Raw JS/WAT/HTML/CSS block capture")
    if report["negative_fail_close_helper"]:
        report["manual_still_required"].append("Runner helper inserted; must verify it is called in result path")
    if report["bigi_gmp_files"]:
        report["manual_still_required"].append("GMP BIGI files present; build script/link not verified")
    if report["biginit_bridge_file"]:
        report["manual_still_required"].append("__uxb_rt_biginit bridge present; BIGF/BIGD/BALL branches must be connected")

    out = repo / "reports/control/current/adim44_remaining_status.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
