from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import datetime
from pathlib import Path


BASE = Path(
    r"C:\Users\mete\Downloads\BasicOyunSource\UXBc_Clean\uxb-ide\Atolye\oturum\33143d8a89205465\egitim_bulut_qwen_lora_senaryo16_sft_duzeltilmis.zip"
)
TARGET = BASE.with_name("egitim_bulut_qwen_lora_senaryo16_sft_duzeltilmis_final.zip")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_jsonl(z: zipfile.ZipFile, name: str) -> list[dict]:
    return [json.loads(line) for line in z.read(name).decode("utf-8").splitlines() if line.strip()]


def main() -> None:
    with zipfile.ZipFile(BASE) as zin:
        train = read_jsonl(zin, "train.jsonl")
        valid = read_jsonl(zin, "valid.jsonl")
        manifest = json.loads(zin.read("references/colab_repair_manifest.json"))
        summary = json.loads(zin.read("OZET.json"))
        contract = zin.read("references/sft_contract.json")

        seen: set[tuple[str, str]] = set()
        fixed = 0
        for row in train + valid:
            original = (str(row.get("kaynak")), str(row.get("group_id")))
            if original in seen:
                fixed += 1
                row["kaynak"] = f"{row.get('kaynak')}:keyfix:{fixed}"
                row["metadata_key_repair"] = "aynı dosya adına sahip farklı arşiv girdisi"
            seen.add((str(row.get("kaynak")), str(row.get("group_id"))))

        train_body = "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in train).encode("utf-8")
        valid_body = "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in valid).encode("utf-8")
        manifest["repair"]["duplicate_metadata_key_repairs"] = fixed
        manifest["repair"]["final_key_policy"] = "kaynak kimliği, aynı arşiv yolundaki farklı içeriklerde çakışmayacak şekilde benzersizdir"
        manifest["created_at"] = datetime.now().isoformat(timespec="seconds")
        manifest["files"] = {
            "train.jsonl": sha256(train_body),
            "valid.jsonl": sha256(valid_body),
        }
        summary["created_at"] = manifest["created_at"]
        summary["final_key_repairs"] = fixed
        summary["files"] = {
            "train.jsonl": sha256(train_body),
            "valid.jsonl": sha256(valid_body),
            "references/colab_repair_manifest.json": sha256(
                json.dumps(manifest, ensure_ascii=False, sort_keys=True).encode("utf-8")
            ),
        }

        with zipfile.ZipFile(TARGET, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zout:
            skip = {
                "train.jsonl",
                "valid.jsonl",
                "OZET.json",
                "references/colab_repair_manifest.json",
                "references/sft_contract.json",
            }
            for name in zin.namelist():
                if name not in skip:
                    zout.writestr(name, zin.read(name))
            zout.writestr("train.jsonl", train_body)
            zout.writestr("valid.jsonl", valid_body)
            zout.writestr(
                "references/colab_repair_manifest.json",
                json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8"),
            )
            zout.writestr("references/sft_contract.json", contract)
            zout.writestr("OZET.json", json.dumps(summary, ensure_ascii=False, indent=2).encode("utf-8"))

    print(json.dumps({"target": str(TARGET), "duplicate_metadata_key_repairs": fixed}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
