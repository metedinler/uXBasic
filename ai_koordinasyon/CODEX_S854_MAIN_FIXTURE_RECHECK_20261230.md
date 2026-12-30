# S-854 ana fixture yeniden ölçümü — 2026-12-30

`tests/kv_codex/s854_big_precision.uxb` resmi KV koşucusunda mevcut
`bin/uxb.exe` ile MIR/x64/JS/WASM olarak yeniden çalıştırıldı. Fixture'ın
beklenen dosyası boş olduğundan koşucu dört hücreyi de PASS saymadı; beklenti
dosyası bu ölçüm için değiştirilmedi.

Ham ayrım:

- MIR: rc=0, BIGF/BIGD/BALL çıktısı üretildi.
- x64: rc=1; `BALL operation failed: FDIV`.
- JS: rc=0; BALL çıktısı `mid +/- 0` biçiminde.
- WASM: rc=0; BALL değeri F64 taşıyıcı çıktısı olarak daralıyor.

Bu kayıt JS BALL alt-kapsamındaki 2/2 pozitif/negatif kanıtı geri almaz. Ana
S-854 kapanışı x64 FDIV ve WASM taşıyıcı kapsamı nedeniyle açık kalır; test
beklentisi gevşetilmemiştir.
