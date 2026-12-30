# uXBasic — 11. Tur / 28 Ekim 2026

## Amaç
İlk on turun yamalarını 27 Ekim kaynağına uyguladıktan sonra, S-097/S-101 dizi sınırlarının **gerçek çalışma zamanında** doğrulanması. Önceki tur yamaları pakette birikimli tutulur; bu rapor yalnız 11. tur değişikliğine odaklanır.

## Somut kök neden
`runtime/js/common/ux_runtime_core.js`, `arrayLoad/arrayStore` indeksini `Number(index) | 0` ile 32-bit işaretli sayıya dönüştürüyordu. `4294967296` ve `-4294967296` böylece `0` indeksine dönüşüyordu; kesirli değerler veya NaN da `0` olabiliyordu. Ayrıca `arrayLoad(null,...)` sessizce sıfır döndürüyordu.

## Kod değişikliği
* `runtime/js/common/ux_runtime_core.js`: `arrayIndex()` ortak denetimi ve her iki erişimde kullanımı.
* `src/codegen/js/runtime/js_runtime_embedded_generated.fbs`: Dış çalışma zamanının gömülü kopyasının aynı değişiklikle yeniden üretilmesi. İki temsilin bayt düzeyinde eşitliği denetlendi.

Geçerli negatif alt sınırlar ve güvenli aralıktaki geniş pozitif indeksler desteklenir. Desteklenemeyen/taşan indeks fail-closed hata üretir. `arrayNew` ve `arrayResize` genel sayısal sınır politikası bu turda değiştirilmedi.

## Kanıtlar
* **Önce:** Eski runtime'da `arrayLoad([7], 4294967296)` sonucu `7`, aynı indeksle yazma ilk elemanı değiştiriyordu. Yeni beklenmeyen durum regresyon testi eski sürümde başarısız.
* **Sonra:** Gerçek Node.js çalışma zamanı testleri 14/14 geçti.
* **Gömülü JavaScript:** Aynı 14/14 test, `.fbs` dosyasından yeniden oluşturulmuş JS üzerinde geçti; byte parity doğrulandı.
* **Önceki S-101 uyumluluk:** 8/8 gerçek JS runtime testi geçti.
* **WASM köprüsü:** Önceki turun 6/6 çıkarılmış host işlemi testi geçti; gerçek WASM yürütmesi değildir.
* **Birleşik kaynak:** 1–11 birleşik yama temiz 27 Ekim arşivinin 17 dosyasına uygulanmış, sonuç 17/17 dosyada çalışma kopyasıyla birebir eşleşmiştir.

## Sınırlar
* FreeBASIC ve NASM bu Linux ortamında kurulu değil; gönderilen 27 Ekim arşivinde `bin/uxb.exe` ve FreeBASIC araç zinciri yok.
* Windows `uxb.exe` derlemesi ve AST/MIR/native/JS/WASM uçtan uca uXBasic testleri burada gerçekleştirilmedi.
* S-097, S-101, S-103, S-105 ve S-111 için **kapanış iddiası yoktur**. S-097 ile ilişkili JS indeks taşması alt-kusuru onarılmıştır.
* Windows PowerShell kabul betiği hazırlandı, fakat bu ortamda PowerShell ve FreeBASIC olmadığı için çalıştırılamadı.

## Uygulama
1. Elinizde yalnızca temiz 27 Ekim kaynakları varsa `kod_onerileri/TUR1_TUR11_BIRLESIK_20261028.patch` kullanın.
2. İlk on turun yamaları zaten yüklüyse `kod_onerileri/TUR11_JS_ARRAY_INDEX_64BIT_GUARD.patch` kullanın.
3. `degistirilmis_kaynaklar/` klasörü tam bir proje değil; değişen 17 kaynağın **uygulanmış kopyaları**dır. Patch ve bu kopyalar birlikte uygulanmamalıdır.
4. Bağımsız JS kabulü: `node tests/tur11/tur11_js_bounds.test.cjs runtime/js/common/ux_runtime_core.js` (test dosyası pakette).
5. FreeBASIC araç zinciri mevcut Windows makinesinde, kaynak kökünde:
   `powershell -ExecutionPolicy Bypass -File <paketin_yolu>\tools\TUR11_WINDOWS_KABUL.ps1 -Root <uxbasic_kaynak_koku> -Fbc <fbc64.exe_tam_yolu>`
6. Bu betik derlemeyi ve 7 pozitif testin AST/MIR çalıştırmasını dener; `build/tur11_acceptance/results.json` ve günlük dosyalarını oluşturur. **Bu betik henüz sahada test edilmedi.**

## Dil kararı
`DECLARE` tercih edilir ama zorunlu değildir. `OF SHADOW` önceki tasarım kararının dışında tutulmuştur.
