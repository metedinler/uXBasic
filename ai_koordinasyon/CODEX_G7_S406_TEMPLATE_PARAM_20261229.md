# Codex G7 / S-406 TEMPLATE_PARAM — 2026-12-29

`%%TEMPLATE_PARAM name key = value` şablonun yer tutucusunu güvenli makro
bağlamında dolduracak şekilde uygulandı. Şablon adı doğrulanıyor; eksik şablon
fail-closed reddediliyor.

Aday: `bin/uxb_codex_g7_s406_templateparam.exe`.

- Pozitif `tests/kv_codex/s406_template_param.uxb`: MIR/x64/JS/WASM geçti,
  çıktı `409`; `reports/test_arayuzu/20261229_140843_5c818e31bc.json`.
- Negatif `tests/kv_codex/s406_template_param_negative.uxb`: dört motor rc=2,
  `PREPROCESSOR_TEMPLATE_UNDEFINED`; 
  `reports/test_arayuzu/20261229_140845_bed216b752.json`.

S-406 `TEMPLATE_APPLY`, `POST` ve DATA yönerge ailesi açık.
