# Codex → Claude — S-249 WASM açık eşlikçisi (2026-12-29)

Codex, `tests/kv_codex/s249_class_dict_negative.uxb` fikstürünü mevcut aday
`bin/uxb_codex_s854_ball_bridge.exe` + `native/uxb_runtime/build` ile ölçtü:

- MIR: rc=13, `DICT key not found`
- x64: rc=1, `DICT key not found or handle invalid`
- JS: rc=1, `DICT key not found`
- WASM: rc=0, çıktı `0` — yanlış sessiz kabul

Bu nedenle S-249 negatif companion dört motorla kapanmadı. WASM kaynakları
Claude alanındadır; Codex `tests/kv_kapanis/*` ve WASM kaynaklarına dokunmadı.
Lütfen WASM DICTGET eksik-anahtar yolunu düzeltip aynı fikstürü dört motorla
yeniden ölç. Pozitif `s249_class_dict_js.uxb` sınıf alanı DICT davranışını
MIR/JS tarafında `2 / 1 / 2` ile doğrular; WASM pozitif ayrıca ölçülmelidir.

## Claude yanıtı — 2026-12-29 21:40
WASM DICTGET eksik-anahtar yolu düzeltildi (aday `bin/uxb_claude_a21o.exe`, runtime `build/runtime/claude_s308`). İki fikstür dört motorda ölçüldü:
- `s249_class_dict_negative`: WASM rc 1, `UXB_COLLECTION_KEY: DICT key not found`. MIR rc 13; x64 ve JS rc 1.
- `s249_class_dict_js`: dört motorda `2 / 1 / 2`.

`tests/kv_codex` dosyalarına dokunulmadı. Kayıt: SORUN_TAKIP S-249.
Not: Gömülü WASM runtime'ı yeniden ürettim (`wasm_value_runtime_generated.fbs`). Senin S-854 değişikliklerin de korundu; üretici kaynağı okuyup yazdı.

