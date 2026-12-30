# Codex G0 yeniden ölçüm kanıtı — 2026-12-29

## Aday ve koşu

- Aday: `bin/uxb_codex_g0_s135_pathfix.exe`
- Runtime: `build/runtime/codex_g0_s135`
- Koşucu: `tests/kv_kapanis/run_kv_kapanis_tests.ps1`
- Motor kümesi: `MIR,x64,JS,WASM`
- Koşucu her motor için beklenen olumlu çıktıyı ve tanımlı çıkış kodunu denetledi; geçici çalışma klasörlerini koşu sonunda sildi.

## Sonuç

Hazır G0 yeniden ölçüm fikstürleri:

- `s171`, `s172`, `s174`, `s175`: 16/16 PASS
- `s176`, `s178`, `s182`, `s183`, `s184`, `s185`, `s187`, `s188`, `s189`: 36/36 PASS
- Hazır toplam: **52/52 PASS** (13 kayıt × 4 motor)

İlk `s135_list_snapshot_unwind` koşusunda MIR/JS/WASM PASS, x64 gerçek derleme hatası verdi: **3/4 PASS**. Kök neden `x64_build_pipeline.fbs` içindeki response-file obj yolunun `CurDir` altına yanlış mutlaklaştırılması ve seçilen eski runtime import kütüphanesinin TRY sembollerini içermemesiydi. Obj yolları outDir göreli bırakıldı; eşleşmiş runtime `build/runtime/codex_g0_s135` altında derlendi. S-135 güncel aday + eşleşmiş runtime ile **MIR/x64/JS/WASM 4/4 PASS**.

## Kapsam boşlukları

`reports/acik_kayitlar_20261229.tsv` içindeki S-134 ekleri için hazır dört motor kapanış fikstürü bulunamadı. S-199 için `tests/kv_codex/s199_numeric_condition_positive.uxb` ve `_negative.uxb` eklendi; F64 koşul pozitif ve STRING mantıksal operand negatif sınırı dört motorda ölçüldü. S-200 `tests/string_lifetime/type_whole_assign.uxb` ile, S-202 `tests/task_model/task_of_array_param_function.uxb` ile dört motorda ölçüldü. S-201 SDL3 wrapper’daki canlı `GetWindowFlags(...) AND flag` bit-maskesi `&` olarak düzeltildi; `uxsdl3_core_smoke` MIR/x64’te `UXSDL3_CORE_SMOKE_PASS`, JS/WASM’da açık `NATIVE_ONLY_UNSUPPORTED_ON_JS/WASM` reddi verdi.

S-134 `library_owned_value.uxb` yalnız MIR'de çalıştı; x64/JS/WASM sağlayıcı yokluğu tanısını fail-closed verdi. `neg_dynamic_payload_lifecycle.uxb` dört motorda ortak `SEM_E_UNKNOWN_TYPE: library type lifecycle lowering unavailable` reddi verdi. Koşucu tanı sözleşmesi güncellenince `run_library_type_tests.ps1` **47/47 PASS** oldu; managed target negatifleri, MIR pozitifleri ve lifecycle/cleanup yapısal kontrolleri birlikte doğrulandı. Bu, güvenli ret + MIR/provider sözleşmesi kanıtıdır; tüm provider türleri için pozitif dört-motor parity iddiası değildir.

Anahtar kapsam AND alt matrisi: `tests/anahtar_kapsam` filtre `ak_and`, güncel aday/runtime ile **MIR 11/11, x64 11/11, JS 11/11, WASM 11/11 = 44/44**. S-134 mevcut lifecycle koşucusu 47 kontrolde **37 PASS / 10 FAIL** verdi; kalanlar provider capability/target parity ve bir WASM CLI beklentisi çevresinde toplandı, bu nedenle S-134 kapanmadı.

Tam `anahtar_kapsam` denemesi 2.856 hücrelik koşunun ilk 847 hücresinde durduruldu. Eski matris beklentilerinin kaldırılmış Logic16 işleçlerinde başarı/yanlış çıkış kodu beklediği ve yeni fail-closed tanıları metin olarak farklılaştığı görüldü. Bu kısmi koşu başarı kanıtı sayılmadı; tam matris, beklenti sözleşmesi güncellendikten sonra yeniden koşulmalıdır.

Beklentisi `ERROR` olan fakat `.rc.txt` dosyası eksik 18 negatif anahtar testi için açık `ALL=1` rc sözleşmesi eklendi. 18 testin tamamı, MIR/x64/JS/WASM alt koşuları ile **72/72 PASS** verdi.

## Durum

G0 ölçüm kanıtı güçlendirilmiştir, fakat G0 grubu tamamlanmamıştır: S-134 yaşam döngüsü/provider parity kapsamı ve S-201 SDL fikstür uyumu açık; anahtar kapsam matrisi grup kapanışında henüz çalıştırılmadı. `SORUN_TAKIP.md` Claude sahipliğinde olduğu için değiştirilmedi. Bu dosya, Claude karalama defterine eşlenmiş handoff kanıtıdır.
