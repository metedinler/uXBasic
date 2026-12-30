from pathlib import Path
import csv
import json
from collections import defaultdict

ROOT = Path.cwd()
OUTDIR = ROOT / "inventory"
OUTDIR.mkdir(exist_ok=True)

files_csv = OUTDIR / "inventory_files.csv"
ext_csv = OUTDIR / "inventory_extensions.csv"
big_csv = OUTDIR / "inventory_big_files.csv"
summary_json = OUTDIR / "inventory_summary.json"
tree_txt = OUTDIR / "inventory_tree.txt"

file_count = 0
folder_count = 0
bytes_total = 0

ext_stats = defaultdict(lambda: {
    "count": 0,
    "bytes": 0
})

big_files = []

# -------------------------------------------------
# TREE
# -------------------------------------------------

with tree_txt.open("w", encoding="utf-8") as f:

    def walk(p: Path, indent=0):
        global folder_count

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
                size = item.stat().st_size
                f.write(f"{prefix}    {item.name} ({size} bytes)\n")

    walk(ROOT)

# -------------------------------------------------
# FILE CSV
# -------------------------------------------------

with files_csv.open("w", newline="", encoding="utf-8") as csvfile:

    writer = csv.writer(csvfile)

    writer.writerow([
        "relative_path", "size", "extension"])
print("Output:", OUTDIR)