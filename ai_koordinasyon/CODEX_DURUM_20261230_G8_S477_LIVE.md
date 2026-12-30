# G8 / S-477 — canlı CLI yeniden doğrulama

2026-12-30 tarihinde mevcut `bin/uxb.exe` ile `tests/cli_flags/run_s477_wasm_out_tests.ps1 -Uxb .\bin\uxb.exe` çalıştırıldı.

- Negatif: `--emit-wasm` + `--wasm-out` eksikliği açık `CLI_WASM_OUT_REQUIRED` reddi — PASS.
- Pozitif: `.wasm` ve `run_wasm.js` üretildi — PASS.
- Sonuç: 2/2 PASS, koşucu rc=0.
- Rapor: `reports/s477_wasm_out_20261230_164640_224/s477_result.json`

`SORUN_TAKIP.md` ve Claude test kaynakları değiştirilmedi. Bu kanıt S-477'nin
CLI kapısının güncel adayda sessiz başarı vermediğini gösterir; WASM'ın diğer
özellikleri bu kaydın kapsamı değildir.
