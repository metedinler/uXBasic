#!/usr/bin/env python3
from pathlib import Path
import json, re, sys

root = Path("src")
checks = {
    "adim41_cli_registry": (root/"cli/cli_registry_adim41.fbs").exists(),
    "adim41_output_contract": (root/"cli/cli_output_contract_adim41.fbs").exists(),
    "wrong_threat": any("THREAT" in p.read_text(errors="ignore").upper() for p in root.rglob("*.fbs")),
    "wrong_parallel": any(re.search(r"\bPARALLEL\b", p.read_text(errors="ignore").upper()) for p in root.rglob("*.fbs")),
    "wrong_sihirlimetot": any("SIHIRLIMETOT" in p.read_text(errors="ignore").upper() for p in root.rglob("*.fbs")),
}
print(json.dumps(checks, indent=2, ensure_ascii=False))
