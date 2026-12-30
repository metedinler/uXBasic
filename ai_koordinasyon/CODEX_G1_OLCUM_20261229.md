# Codex G1 tip kapısı ölçümü — 2026-12-29

- Aday: `bin/uxb_codex_g0_s135_pathfix.exe`
- Runtime: `build/runtime/codex_g0_s135`
- Koşucu: `tests/kv_kapanis/run_kv_kapanis_tests.ps1`
- Motorlar: MIR, x64, JS, WASM

Hazır G1 fikstürleri:

- S-213: `s213_sayi_arti_metin_hata` — 4/4
- S-214: `s214_bigi_faktoriyel` — 4/4
- S-218: üç fikstür — 12/12
- S-415: `s415_f128_ondalik` — 4/4
- S-416: `s416_bigf_bigd_baslatma` — 4/4
- S-425: `s425_tekli_arti_degil` — 4/4
- S-426: `s426_karsilastirma_aritmetik_hata` — 4/4
- S-459: `s459_ondalik_arti_metin_hata` — 4/4

Toplam: **40/40 PASS**. G1 listesinde S-225, S-226, S-377 ve S-460 için
bu koşuda hazır `kv_kapanis` fikstürü bulunmadı; bu kayıtlar kapanmış
sayılmadı.

## S-377 yeniden ölçüm ve canlı kusur

`tests/kv_codex/s377_typed_pointer_stride.uxb` dört motorlu test arayüzü ölçümü:

- MIR: `rc=0`, çıktı `1` (hedef `4`)
- x64: `rc=0`, çıktı `4`
- JS: `rc=23`, `NATIVE_ONLY_UNSUPPORTED_ON_JS` / `VARPTR`
- WASM: `rc=23`, `UXB_WASM_CALL_TARGET_UNBOUND` / `VARPTR`

S-377 açık kaldı. MIR aritmetiğinde typed-pointer stride fallback'i ve canonical MIR köprüsünde `PTR TO T` metadata koruması yamalandı; son ek yama `operandTypes` içine de typed-pointer bildirimini taşıyor. Yeni FreeBASIC adayıyla tekrar ölçüm bekliyor.

### Aday stride5 yeniden ölçümü

Test arayüzü raporu `reports/test_arayuzu/20261229_173202_0917c868d5.json`:

- MIR `rc=0`, çıktı `1`
- x64 `rc=0`, çıktı `4`
- JS `rc=23`, native-only `VARPTR`
- WASM `rc=23`, unbound `VARPTR`

Store fast-path da typed-pointer bildirimi öncelenecek şekilde düzeltildi; buna rağmen bu adayda MIR sonucu değişmedi. S-377 açık; sonraki adım canonical store kaydının hangi opcode/alanla runtime'a ulaştığını doğrudan raporlamak.

### S-377 kapanış ölçümü — stride8 (düzeltilmiş fixture)

Kök neden doğrulandı: canonical bridge hedef bildirimi ve MIR store/arithmetic geçici hücreleri `PTR TO I32` bilgisini kaybediyordu. Bridge, store hedef tipini ve arithmetic sonucunu koruyacak; MIR hücresi de gelen typed-pointer bildirimini kullanacak şekilde düzeltildi. Son olarak MIR typed-pointer subtraction'daki yanlış `/ stride` kaldırıldı; pointer addition element stride'ını koruyor, pointer distance byte farkı olarak x64 ile eşitleniyor.

Kanıtlar:

- Olumlu `s377_typed_pointer_stride.uxb`: `PTR TO I32 + 1` sonrası `PEEKD(q)` MIR/x64 `42`; JS/WASM native `VARPTR` sınırı nedeniyle bu positive hücreleri koşmaz.
- Olumsuz `s377_typed_pointer_negative.uxb`: MIR/x64/JS/WASM **4/4 PASS**, ortak `typed pointer arithmetic requires an integer element offset` reddi.
- `run_kv_kapanis_tests.ps1`: S-377 pozitif ve negatif, **6/6 PASS** (MIR/x64 olumlu; dört motor olumsuz).
- Test raporları: `reports/test_arayuzu/20261229_175317_c97eff8def.json`, `reports/test_arayuzu/20261229_175336_1866851f78.json`.

Eski `tests/r2_ptr_ref/run_tests.ps1` içindeki S-113 pointer-distance beklentisi `1` olarak korunuyor ve final adayda geçiyor. S-377’nin olumlu fikstürü pointer distance yerine doğrudan dereference ile element stride'ını kanıtlıyor; böylece iki sözleşme çatışmıyor.

Final aday `bin/uxb_codex_g1_s377_final.exe`: MIR olumlu `42`, x64 olumlu `42`; negatif test arayüzü MIR/x64/JS/WASM `4/4` `rc=1` ve ortak semantic tanı verdi. Native x64 doğrudan build/run da `42` verdi.
