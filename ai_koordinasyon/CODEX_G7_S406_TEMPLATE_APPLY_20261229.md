# Codex G7 / S-406 TEMPLATE_APPLY — 2026-12-29

`%%TEMPLATE_APPLY name TO "file"` şablonu doldurup `GEN` artifact bloğu
olarak üretir. Hedef yol mevcut preprocessor güvenlik normalizasyonundan
geçer; mutlak, sürücü ve `..` yolları fail-closed reddedilir.

Aday: `bin/uxb_codex_g7_s406_templateapply.exe`.

- Pozitif `tests/kv_codex/s406_template_apply.uxb`: MIR/x64/JS/WASM geçti,
  program çıktısı `410`; `reports/test_arayuzu/20261229_141139_a4fad08321.json`.
- Negatif `tests/kv_codex/s406_template_apply_negative.uxb`: dört motor rc=2,
  `PREPROCESSOR_TEMPLATE_PATH_UNSAFE`; 
  `reports/test_arayuzu/20261229_141142_fa11a7a6fc.json`.
- Gerçek `web` üretiminde `reports/s406_template_apply_web/generated/dist/
  s406_template_apply.html` oluştu ve `TEMPLATE-APPLIED` içerdi; `WEB_RC=0`.

S-406 `POST` ve DATA yönerge ailesi açık kalıyor.
