#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EN: inventorymake.py (legacy English name)
TR: Envanter uretici. Dosya agacini ve uzanti/boyut ozetlerini cikarir.
EN: Inventory generator. Produces tree and extension/size summaries.

Outputs:
- inventory/inventory_files.csv
- inventory/inventory_extensions.csv
- inventory/inventory_big_files.csv
- inventory/inventory_summary.json
- inventory/inventory_tree.txt
"""
from pathlib import Path
import csv
import json
from collections import defaultdict


ROOT = Path.cwd()
OUTDIR = ROOT / "inventory"
OUTDIR.mkdir(exist_ok=True)

FILES_CSV = OUTDIR / "inventory_files.csv"
EXT_CSV = OUTDIR / "inventory_extensions.csv"
BIG_CSV = OUTDIR / "inventory_big_files.csv"
SUMMARY_JSON = OUTDIR / "inventory_summary.json"
TREE_TXT = OUTDIR / "inventory_tree.txt"

TOP_BIG_FILE_COUNT = 300

print("Envanter araması buradan başlıyor:", ROOT)


def write_tree(root: Path, out_path: Path) -> int:
    folder_count = 0
    print("Building directory tree and writing to:", out_path)
    with out_path.open("w", encoding="utf-8") as f:
        def walk(p: Path, indent: int = 0) -> None:
            nonlocal folder_count
            prefix = "    " * indent
            f.write(f"{prefix}[{p.name}]\n")

            try:
                items = sorted(p.iterdir(), key=lambda x: (x.is_file(), x.name.lower()))
            except Exception:
                return

            for item in items:
                if item.is_dir():
                    folder_count += 1
                    walk(item, indent + 1)
                else:
                    try:
                        size = item.stat().st_size
                    except Exception:
                        size = -1
                    f.write(f"{prefix}    {item.name} ({size} bytes)\n")

        walk(root)

    return folder_count


def build_inventory(root: Path) -> dict:
    ext_stats = defaultdict(lambda: {"count": 0, "bytes": 0})
    rows = []
    big_files = []
    file_count = 0
    bytes_total = 0

    for p in root.rglob("*"):
        if not p.is_file():
            continue

        try:
            size = p.stat().st_size
        except Exception:
            size = -1

        rel = p.relative_to(root).as_posix()
        ext = p.suffix.lower() if p.suffix else "(no_ext)"

        file_count += 1
        if size > 0:
            bytes_total += size
            ext_stats[ext]["bytes"] += size
        ext_stats[ext]["count"] += 1

        rows.append([rel, size, ext])
        big_files.append((size, rel))

    return {
        "rows": rows,
        "big_files": sorted(big_files, key=lambda x: x[0], reverse=True)[:TOP_BIG_FILE_COUNT],
        "ext_stats": ext_stats,
        "file_count": file_count,
        "bytes_total": bytes_total,
    }


def write_outputs(inv: dict, folder_count: int) -> None:
    with FILES_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["relative_path", "size_bytes", "extension"])
        w.writerows(inv["rows"])

    with EXT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["extension", "count", "total_bytes"])
        for ext, v in sorted(inv["ext_stats"].items(), key=lambda kv: kv[1]["bytes"], reverse=True):
            w.writerow([ext, v["count"], v["bytes"]])

    with BIG_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["size_bytes", "relative_path"])
        for size, rel in inv["big_files"]:
            w.writerow([size, rel])

    summary = {
        "root": str(ROOT),
        "output_dir": str(OUTDIR),
        "file_count": inv["file_count"],
        "folder_count": folder_count,
        "total_bytes": inv["bytes_total"],
    }
    SUMMARY_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    folder_count = write_tree(ROOT, TREE_TXT)
    inv = build_inventory(ROOT)
    write_outputs(inv, folder_count)
    print("Output:", OUTDIR)
    print(f"Files={inv['file_count']} Folders={folder_count} Bytes={inv['bytes_total']}")


if __name__ == "__main__":
    main()
