#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EN: inventorymake.py wrapper
TR: Envanter uretici (Turkce ad). Koku tarar ve inventory ciktilarini uretir.
EN: Inventory generator (Turkish alias). Scans root and writes inventory outputs.

Outputs:
- inventory/inventory_files.csv
- inventory/inventory_extensions.csv
- inventory/inventory_big_files.csv
- inventory/inventory_summary.json
- inventory/inventory_tree.txt
"""
from pathlib import Path
import runpy


def main() -> None:
    script = Path(__file__).with_name("inventorymake.py")
    runpy.run_path(str(script), run_name="__main__")


if __name__ == "__main__":
    main()

