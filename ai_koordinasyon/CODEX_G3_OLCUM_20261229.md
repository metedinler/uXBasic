# Codex G3 WASM eşitliği ölçümü — 2026-12-29

Komut:

`$env:UXB_NATIVE_RUNTIME_DIR=build/runtime/codex_g0_s135; pwsh -File tests/kv_kapanis/run_kv_kapanis_tests.ps1 -Uxb bin/uxb_codex_g1_s377_final.exe -Programlar <G3 fikstürleri> -Motorlar MIR,x64,JS,WASM -Paralel 1`

Sonuç: **82/82 PASS**.

Ölçülen fikstürler: S-150, S-216, S-252, S-253, S-254, S-345 (iki hücre), S-346 (WASM sabitleri ve web CODEPTR ret kapısı), S-418, S-419, S-420, S-421, S-422, S-423, S-424, S-427, S-428, S-429, S-855 ve S-857.

S-422 çıktısı dört motorda eşit: `3.5`, `0.75`, `5`, `1.25`, `0.875`. S-346 web/native kapsamı expected motor listesine göre koşuldu ve negatif kapı PASS verdi.

Bu ölçüm G3’ün mevcut fikstür alt kümesini doğrular. S-347’nin yardımcı import temizliği ve S-854’ün BIGF/BIGD/BALL tam duyarlık hedefi bu kapanışa dahil değildir; ayrıca bağımsız tasarım/uygulama çalışması gerekir.

## S-347 follow-up — 2026-12-29

`tests/kv_codex/s347_import_prune.uxb` (`PRINT 7`) eklendi. Üretilen WAT yalnız kullanılan `ux.host_call4` ve `ux.string_op` importlarını taşıyor; kullanılmayan `host_call16`, `print_i32` ve `print_f64` importları yok. Dört motor ölçümü **4/4 PASS**: `reports/test_arayuzu/20261229_205036_c2f67ad600.json`. G3 grubu S-854 BALL FDIV nedeniyle hâlâ açık.
