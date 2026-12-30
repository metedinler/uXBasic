# Codex G8 S-410/S-500 — provider tanı birliği

Tarih: 2026-12-29

`UXBOutputContractHumanFailureMessage` eklendi. Library-type provider
hatalarında terminal/TXT yolu artık yapılandırılmış JSON ve VS Code kaydıyla
aynı normalize edilmiş insan mesajını kullanıyor: kod, `library_type` katmanı,
`target_validation` veya `provider_call` aşaması ve TR/EN mesaj sözleşmesi.

## Kanıt

- Aday: `bin/uxb_codex_g8_s410_s500.exe` (bilinen self-copy warning).
- Negatif: `tests/library_type_contract/library_shared_value.uxb`, JS hedefi;
  `UXB_LIBTYPE_PROVIDER_UNAVAILABLE`, `RC=1`.
- Terminal metni: `Library type provider is unavailable for the execution
  target: JS: TEXT_REF`.
- `reports/s410_s500_text/all.json`: aynı `message_en`, `message_tr`, `code`,
  `layer=library_type`, `phase=target_validation`.
- `--diag-format json` de aynı yapıyı verdi (`reports/s410_s500_probe/all.json`).
- Pozitif dört motor: `reports/test_arayuzu/20261229_154551_66baa375b3.json`,
  MIR/x64/JS/WASM 4/4, çıktı `470`.
