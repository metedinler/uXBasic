# Codex G7 / S-406 TEMPLATE_FILE — 2026-12-29

`%%TEMPLATE_FILE name "file"` mevcut güvenli dosya tabanlı template okuyucusuna
bağlandı. Dosya yolu kaynak dizinine göre çözülüyor; mutlak/sürücü/`..` yol
reddi korunuyor. Okunan şablon `%%USE` ile kaynak programa genişletilebiliyor.

Aday: `bin/uxb_codex_g7_s406_templatefile.exe`.

- Pozitif `tests/kv_codex/s406_template_file.uxb`: MIR/x64/JS/WASM geçti,
  çıktı `408`; `reports/test_arayuzu/20261229_135932_059cbc8701.json`.
- Negatif `tests/kv_codex/s406_template_file_negative.uxb`: dört motor rc=2,
  `PREPROCESSOR_TEMPLATE_PATH_UNSAFE`;
  `reports/test_arayuzu/20261229_135938_f7dba15adc.json`.

S-406 `TEMPLATE_PARAM/TEMPLATE_APPLY`, `POST` ve DATA yönerge ailesi açık.
