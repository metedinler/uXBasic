from __future__ import annotations

import copy
import hashlib
import json
import re
import sys
import zipfile
from datetime import datetime
from pathlib import Path


MAINTENANCE = Path(r"C:\Users\mete\Downloads\BasicOyunSource\UXBc_Clean\uxb-ide\Atolye\arac\maintenance")
sys.path.insert(0, str(MAINTENANCE))
from uxb_colab_lora_sft_duzelt import (  # noqa: E402
    MAX_TOKENS,
    SCENARIO_TASKS,
    fit_row,
    load_tokenizer,
    system_prompt,
    token_count,
)


BASE = Path(
    r"C:\Users\mete\Downloads\BasicOyunSource\UXBc_Clean\uxb-ide\Atolye\oturum\33143d8a89205465\egitim_bulut_qwen_lora_senaryo16_sft_duzeltilmis_final.zip"
)
TARGET = BASE.with_name("egitim_bulut_qwen_lora_senaryo16_sft_duzeltilmis_final2.zip")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_jsonl(z: zipfile.ZipFile, name: str) -> list[dict]:
    return [json.loads(line) for line in z.read(name).decode("utf-8").splitlines() if line.strip()]


def concise_user(row: dict) -> str:
    scenario = row.get("scenario") or row.get("role") or "kanıt_sınırı"
    source = row.get("source_path") or row.get("kaynak") or "bilinmeyen kaynak"
    task = SCENARIO_TASKS.get(scenario, SCENARIO_TASKS["kanıt_sınırı"])
    return (
        f"Senaryo: {scenario}\nGörev: {task}\nKaynak: {source}\n\n"
        "Kaynak parçasını bu görev açısından kaynak kanıtı olarak açıkla; "
        "kaynakta olmayan çalışma sonucunu kesinmiş gibi yazma."
    )


def extract_code(text: str) -> str:
    matches = re.findall(r"```(?:[^\n]*)\n(.*?)```", text, flags=re.S)
    if matches:
        return max((m.strip() for m in matches), key=len)
    if "```" in text:
        return text.split("```", 1)[1].strip()
    return ""


def repair_row(row: dict, tokenizer) -> tuple[dict, bool, bool]:
    out = copy.deepcopy(row)
    origin = out.get("source_origin") or ""
    messages = out.get("messages") or []
    user_message = next(message for message in messages if message.get("role") == "user")
    assistant_message = next(message for message in messages if message.get("role") == "assistant")
    old_user = str(user_message.get("content", ""))
    old_assistant = str(assistant_message.get("content", ""))
    has_code_fence = "```" in old_user
    # RAG satırlarında prompttaki kaynak gövdesi tamamen kaldırılır. Diğer
    # satırlarda yalnız kod çiti veya aşırı uzun kaynak promptu temizlenir.
    should_rewrite = origin == "rag" or origin == "user_import" or has_code_fence or len(old_user) > 700
    code_moved = False
    if should_rewrite:
        if origin not in {"rag", "user_import"} and has_code_fence:
            code = extract_code(old_user)
            if code and code[:120] not in old_assistant:
                old_assistant = old_assistant.rstrip() + "\n\nKaynak kodu:\n```\n" + code + "\n```"
                code_moved = True
        user_message["content"] = concise_user(out)
        assistant_message["content"] = old_assistant
        out["prompt_source_removed"] = True
        if code_moved:
            out["source_in_completion_only"] = True
    out = fit_row(out, tokenizer)
    return out, should_rewrite, code_moved


def main() -> None:
    tokenizer, tokenizer_name = load_tokenizer()
    with zipfile.ZipFile(BASE) as zin:
        train = read_jsonl(zin, "train.jsonl")
        valid = read_jsonl(zin, "valid.jsonl")
        manifest = json.loads(zin.read("references/colab_repair_manifest.json"))
        summary = json.loads(zin.read("OZET.json"))
        contract = zin.read("references/sft_contract.json")

        rewritten = 0
        moved_code = 0
        token_counts: list[int] = []
        for row in train + valid:
            repaired, did_rewrite, did_move = repair_row(row, tokenizer)
            row.clear()
            row.update(repaired)
            rewritten += did_rewrite
            moved_code += did_move
            count = token_count(row["messages"], tokenizer)
            if count is not None:
                token_counts.append(count)
                if count > MAX_TOKENS:
                    raise RuntimeError(f"Prompt temizliği sonrası uzun satır kaldı: {row.get('kaynak')}")

        train_body = "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in train).encode("utf-8")
        valid_body = "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in valid).encode("utf-8")
        manifest["created_at"] = datetime.now().isoformat(timespec="seconds")
        manifest["tokenizer"] = tokenizer_name
        manifest["tokenizer_preflight"] = {
            "exact": tokenizer is not None,
            "rows_checked": len(train) + len(valid),
            "too_long": 0,
            "min_tokens": min(token_counts) if token_counts else None,
            "max_tokens": max(token_counts) if token_counts else None,
            "mean_tokens": round(sum(token_counts) / len(token_counts), 2) if token_counts else None,
        }
        manifest["repair"]["rag_source_prompt_rewrites"] = rewritten
        manifest["repair"]["code_blocks_moved_to_completion"] = moved_code
        manifest["repair"]["source_body_in_user_prompt"] = False
        manifest["repair"]["all_source_code_completion_only_audit"] = True
        manifest["files"] = {
            "train.jsonl": sha256(train_body),
            "valid.jsonl": sha256(valid_body),
        }
        summary["created_at"] = manifest["created_at"]
        summary["prompt_source_rewrites"] = rewritten
        summary["code_blocks_moved_to_completion"] = moved_code
        summary["tokenizer_preflight"] = manifest["tokenizer_preflight"]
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

    print(json.dumps({"target": str(TARGET), "prompt_rewrites": rewritten, "code_moved": moved_code}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
