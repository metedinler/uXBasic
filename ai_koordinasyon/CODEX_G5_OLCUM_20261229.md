# Codex G5 ölçümü — 2026-12-29

## S-301 / S-806

Güncel `bin/uxb_codex_g1_s377_final.exe` ile mevcut hata nesnesi fikstürleri dört motorda geçti:

- `s805_catch_kisa`: MIR/x64/JS/WASM 4/4; Code, Message, Kind, Source ve Value alanları aynı çıktı.
- `s806_err_source_satir`: MIR/x64/JS/WASM 4/4; `[THROW 'x']` ve `[a(k) = 1]` aynı çıktı.
- `s806_err_value_metin`: MIR/x64/JS/WASM 4/4; `0`, `x`, `404` aynı çıktı.
- Raporlar: `20261229_185222_877e3f04cd.json`, `20261229_185238_1aa37b2848.json`, `20261229_185252_d2778ea602.json`.

## S-308

`s308_join_gorev_hatasi_try.uxb`, güncel Codex adayı ve `build/runtime/claude_s308` eşleşmesiyle MIR/x64/JS/WASM **4/4 PASS** verdi:

`join yakalandi` / `gorev hatasi (BOZUK): gorev bozuldu` / `son`

Rapor: `reports/test_arayuzu/20261229_185459_29951e4153.json`.

Not: Eski `codex_g0_s135` runtime ile yapılan koşuda x64 eski fatal davranışı görüldü. Bu kaynak başarısızlığı değil, runtime ABI sürüm eşleşmesi sorunudur; `claude_s308` ile x64 doğru TRY trap yoluna geçti.

G5 tam kapanışı için S-301/S-308 dışındaki plan kayıtlarının bağımsız ölçümü ve `kv_kapanis`/`anahtar_kapsam` grup kapıları hâlâ gereklidir.
