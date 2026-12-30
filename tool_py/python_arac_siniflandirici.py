#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EN: Python tool classifier
TR: Python arac siniflandirici. Araclari gorev amacina gore siniflandirir.
EN: Classifies Python tools by role/purpose.

Outputs:
- uxb/reports/control/current/python_arac_siniflari.csv
- uxb/reports/control/current/python_arac_siniflari.json
"""
from pathlib import Path
import csv
import json


def classify(rel: str) -> tuple[str, str]:
    r = rel.lower()
    if "/tools/audit/" in r:
        return "denetim", "audit"
    if "/tools/control/" in r:
        return "kontrol_kapi", "control_gate"
    if "runner" in r:
        return "test_yurutucu", "runner"
    if "doctor" in r:
        return "ortam_saglik", "doctor"
    if "patch" in r:
        return "yama_yardimci", "patch_helper"
    if "inventory" in r or "envanter" in r:
        return "envanter", "inventory"
    return "genel", "general"


def main() -> int:
    root = Path.cwd()
    uxb = root / "uxb"
    outdir = uxb / "reports" / "control" / "current"
    outdir.mkdir(parents=True, exist_ok=True)

    paths = list((uxb / "tools").rglob("*.py"))
    # root/tools araci da dahil
    paths.extend(list((root / "tools").glob("*.py")))
    rows = []

    for p in sorted(set(paths)):
        rel = p.relative_to(root).as_posix()
        tr, en = classify(rel)
        rows.append({
            "dosya": rel,
            "gorev_tr": tr,
            "gorev_en": en,
            "onerilen_turkce_ad": p.stem.lower().replace("uxb_", "").replace("uxbc_", ""),
        })

    csv_path = outdir / "python_arac_siniflari.csv"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["dosya", "gorev_tr", "gorev_en", "onerilen_turkce_ad"])
        w.writeheader()
        w.writerows(rows)

    json_path = outdir / "python_arac_siniflari.json"
    json_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Outputs: {csv_path} | {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

