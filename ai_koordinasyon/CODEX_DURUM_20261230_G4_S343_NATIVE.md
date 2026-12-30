# G4 / S-343 — native pozitif yol

`tests/kv_codex/s343_varptr_js_rejection.uxb` için güncel aday ölçümü:

- MIR: rc=0, gerçek pointer değeri üretildi.
- x64: derleme rc=0, çalışma rc=0, gerçek pointer değeri üretildi.
- JS: native-only ret rc=23.
- WASM: native olmayan hedef ret rc=23; tanı kodu JS ile henüz ortak değil.

Bu sonuç, `VARPTR`'ın native ürün motorlarında çalıştığını ve web
hedeflerinde sessiz başarı vermediğini gösterir. WASM tanı kodu uyumsuzluğu
Claude'un WASM sahiplik alanına iletildi.
