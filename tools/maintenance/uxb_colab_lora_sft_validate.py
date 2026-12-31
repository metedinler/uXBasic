from __future__ import annotations

import argparse
import json
import zipfile
from collections import Counter
from pathlib import Path


EXPECTED_SCENARIOS = {
    "dil_kurali_aciklama",
    "gecerlilik_sinifi",
    "uretim_sablonu",
    "negatif_tani",
    "hata_duzeltme",
    "preprocessor_meta",
    "tip_veri_yapisi",
    "operator_ifade",
    "kutuphane_kullanimi",
    "kapsam_oop",
    "io_gorev_kontrol",
    "capraz_motor",
    "refactor",
    "test_tasarimi",
    "buyuk_program_context",
    "kanıt_sınırı",
}


def read_jsonl(z: zipfile.ZipFile, name: str) -> list[dict]:
    return [json.loads(line) for line in z.read(name).decode("utf-8").splitlines() if line.strip()]


def main() -> None:
    parser = argparse.ArgumentParser(description="Colab uXBasic LoRA SFT paketi kalite denetimi")
    parser.add_argument("package", type=Path)
    args = parser.parse_args()

    with zipfile.ZipFile(args.package) as archive:
        train = read_jsonl(archive, "train.jsonl")
        valid = read_jsonl(archive, "valid.jsonl")
        rows = train + valid
        scenario_counts = Counter(row.get("scenario") for row in rows)
        origin_counts = Counter(row.get("source_origin") for row in rows)
        train_groups = {row.get("group_id") for row in train}
        valid_groups = {row.get("group_id") for row in valid}
        raw_entries = [entry for entry in archive.infolist() if entry.filename.startswith("references/imported_sources/")]
        role_errors = []
        token_errors = []
        duplicate_keys = set()
        duplicate_key_count = 0
        import_user_code = 0
        import_assistant_code = 0
        tick = "```"
        for row in rows:
            key = (row.get("kaynak"), row.get("group_id"))
            if key in duplicate_keys:
                duplicate_key_count += 1
            duplicate_keys.add(key)
            roles = [message.get("role") for message in row.get("messages", [])]
            if roles != ["system", "user", "assistant"]:
                role_errors.append(row.get("kaynak"))
            if isinstance(row.get("token_count"), int) and row["token_count"] > 1536:
                token_errors.append((row.get("kaynak"), row["token_count"]))
            if row.get("source_origin") == "user_import":
                user = next(message.get("content", "") for message in row["messages"] if message["role"] == "user")
                assistant = next(message.get("content", "") for message in row["messages"] if message["role"] == "assistant")
                import_user_code += tick in user
                import_assistant_code += tick in assistant
        manifest = json.loads(archive.read("references/colab_repair_manifest.json"))
        summary = json.loads(archive.read("OZET.json"))
        testzip = archive.testzip()

    result = {
        "package": str(args.package),
        "zip_test": "PASS" if testzip is None else f"FAIL:{testzip}",
        "train_rows": len(train),
        "valid_rows": len(valid),
        "total_rows": len(rows),
        "source_origin_counts": dict(sorted(origin_counts.items())),
        "scenario_counts": dict(sorted(scenario_counts.items())),
        "scenario_count": len(scenario_counts),
        "missing_scenarios": sorted(EXPECTED_SCENARIOS - set(scenario_counts)),
        "unexpected_scenarios": sorted(set(scenario_counts) - EXPECTED_SCENARIOS),
        "train_valid_group_overlap": len(train_groups & valid_groups),
        "role_errors": len(role_errors),
        "duplicate_key_count": duplicate_key_count,
        "token_error_count": len(token_errors),
        "stored_token_max": max((row.get("token_count") or 0 for row in rows), default=0),
        "raw_import_entries": len(raw_entries),
        "raw_import_uncompressed_bytes": sum(entry.file_size for entry in raw_entries),
        "user_import_rows": origin_counts.get("user_import", 0),
        "user_import_user_code_fence_rows": import_user_code,
        "user_import_assistant_code_fence_rows": import_assistant_code,
        "manifest_preflight": manifest.get("tokenizer_preflight", {}),
        "summary_train": summary.get("train"),
        "summary_valid": summary.get("valid"),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    failures = [
        result["zip_test"] != "PASS",
        result["missing_scenarios"],
        result["unexpected_scenarios"],
        result["train_valid_group_overlap"] != 0,
        result["role_errors"] != 0,
        result["duplicate_key_count"] != 0,
        result["token_error_count"] != 0,
        result["user_import_user_code_fence_rows"] != 0,
        result["manifest_preflight"].get("too_long", 0) != 0,
    ]
    raise SystemExit(1 if any(failures) else 0)


if __name__ == "__main__":
    main()
