# S-854 JS BALL yeniden doğrulama — 2026-12-30

Mevcut `bin/uxb.exe` ve resmi `run_kv_kapanis_tests.ps1` koşucusuyla JS
alt-kapsamı yeniden çalıştırıldı:

- `s854_js_ball_contract`: JS **PASS**
- `s854_js_ball_divzero`: JS **PASS**
- Toplam: **2/2 PASS**, **0 FAIL**, çıkış kodu 0

Aynı taze derlemede `s422_wasm_bigf_kirpma` ve
`s855_wasm_str_metin_tostring` regresyonları MIR/x64/JS/WASM motorlarında
**8/8 PASS**, **0 FAIL** verdi.

Test kaynakları ve Claude testleri değiştirilmedi. Bu kanıt yalnız JS BALL
alt-kapsamını doğrular; S-854'ün x64 FDIV ve WASM F64 kalanlarını kapatmaz.
