# G3 / S-347 WASM host import kapanışı — 2026-12-30

## Uygulama

`src/codegen/wasm/wasm_emitter.fbs` içine dar bir runtime-helper geçişi eklendi.
Yalnız dışa aktarılmamış ve dış referansı kalmamış `__uxb_str_*` WAT fonksiyonları
iteratif ayıklanıyor; kullanıcı fonksiyonları ve dışa aktarılan
`__uxb_str_alloc` korunuyor. Ardından mevcut host-import ayıklama geçişi
çalışıyor.

Kök neden ölçümü: `PRINT 1` modülü önce ölü `__uxb_str_op` gövdesi nedeniyle
`string_op` taşıyordu. Yeni modül yalnız gerekli `host_call4` ithalatını taşıyor.

## Kabul kanıtı

Aday: `bin/uxb_codex_s347_prune2.exe`  
Derleme: FreeBASIC x64, `FBC_BUILD_END arch=x64 exit=0`, wrapper `EXIT=0`.
`compiler/scripts/build_uxb_main_64.ps1` içindeki runtime import/DLL self-copy
guard'ı da düzeltildi; çıktı klasörü `bin` olduğunda derleme artık kendi
dosyasını kendisine kopyalamaya çalışmıyor.

Yeni koşucu: `tests/wasm_yonlendirme/run_s347_wasm_import_prune_tests.ps1`

Sonuç: **10/10 PASS** (prune2 adayıyla tekrarlandı)

- WAT üretimi ve `wat2wasm`: PASS
- gerekli `host_call4`: PASS
- ölü `host_call16`, `string_op`, `print_i32`, `print_f64`: ayıklandı
- WASM Node olumlu yürütme: PASS (`1`)
- `uxwasmrt` desteklenen `host_call4` modülünü açıp `ADD(10,20)=30` verdi
- olumsuz `print_string` modülü `Unsupported WASM import` ile açıkça reddedildi

Ek dört motor kapanışı: `tests/kv_kapanis/s347_wasm_import_prune` →
MIR/x64/JS/WASM **4/4 PASS**. S-422 ve S-857 regresyonları da ayrı ayrı
MIR/x64/JS/WASM **4/4 PASS**.

Claude testleri değiştirilmedi; yeni kaynak ve koşucu `tests/` altına eklendi.
