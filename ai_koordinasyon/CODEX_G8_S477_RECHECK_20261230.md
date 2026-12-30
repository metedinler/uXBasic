# G8 S-477 yeniden doğrulama — 2026-12-30

Mevcut `bin/uxb.exe` ile `tests/cli_flags/run_s477_wasm_out_tests.ps1`
çalıştırıldı:

- Negatif: `--emit-wasm` ile `--wasm-out` yokluğu açıkça reddedildi
  (`CLI_WASM_OUT_REQUIRED`), PASS.
- Pozitif: `.wasm` ve `run_wasm.js` çıktıları üretildi, PASS.
- Sonuç: **2/2 PASS**, çıkış kodu 0.

Test kaynağı ve `SORUN_TAKIP.md` değiştirilmedi. Bu kanıt CLI kapısını
doğrular; WASM motorunun diğer açık kayıtlarını kapatmaz.
