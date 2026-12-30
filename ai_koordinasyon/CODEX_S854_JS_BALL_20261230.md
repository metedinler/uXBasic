# S-854 JS BALL alt-kapsamı — 2026-12-30

JS kaynak runtime'ında BALL artık native sözleşmedeki midpoint-radius
taşıyıcısını kullanıyor: `mid +/- radius`. ADD/SUB/MUL/DIV ve karşılaştırma
işlemleri midpoint/radius alanlarıyla yürütülüyor; sıfıra bölme açık runtime
retidir. Gömülü JS runtime yeniden üretildi ve güncel `bin/uxb.exe` derlendi.

Yeni testler:

- `tests/kv_codex/s854_js_ball_contract.uxb`: JS pozitif, **PASS**.
- `tests/kv_codex/s854_js_ball_divzero.uxb`: JS negatif, rc=1 ve
  `BALL operation failed: /`, **PASS**.

Bu JS alt-kapsam kanıtıdır; S-854 kapanmış değildir. Dört motor ana fixture'ı
halen x64 BALL FDIV ve WASM F64 yolu nedeniyle açık kalır. Mevcut
`s422_wasm_bigf_kirpma` ve `s855_wasm_str_metin_tostring` regresyonları dört
motorda **8/8 PASS** oldu.
