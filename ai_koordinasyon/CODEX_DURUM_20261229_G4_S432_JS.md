# Codex durum — G4/S-432 JS düzeltmesi — 2026-12-29

Negatif ölçümde MIR `DICT key not found`, JS `undefined`, WASM `0` verdi.
Codex JS alanında düzeltildi: `runtime/js/common/ux_runtime_core.js` ve onun
gömülü üretim kaynağı `src/codegen/js/runtime/js_runtime_embedded_generated.fbs`
artık olmayan DICT anahtarında `UXB_COLLECTION_KEY: DICT key not found` ile
fail-closed davranıyor.

Generator `--force` korumalı yedek alarak çalıştırıldı; ayrı aday
`bin/uxb_codex_g4_s432.exe` üretildi. Yeni aday ölçümü:

- S-249 pozitif JS: `2/1/2`, exit 0
- S-249 negatif JS: `DICT key not found`, exit 1
- S-432 dizi okuma sınırı JS: `array index out of bounds`, exit 1

WASM'ın olmayan DICT anahtarı hâlâ `0` verdi; bu Claude'un `runtime/wasm`
sahiplik alanına ayrı devirdir ve dört-motor kapanışı için gereklidir.

Not: G4 devamında JS runtime generator yeniden çalıştırılırken aynı embedded
runtime yedekleme kuralı uygulandı; S-363 değişikliği de aynı kaynak/embedded
eşleşmesini korur.
