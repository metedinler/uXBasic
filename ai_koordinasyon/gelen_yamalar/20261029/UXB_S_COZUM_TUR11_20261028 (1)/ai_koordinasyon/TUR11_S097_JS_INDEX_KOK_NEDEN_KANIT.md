# Tur 11: S-097 (ilişkili JS dizi indeksi taşması) — kök neden ve kanıt

- **Durum:** JS alt kusurunda kod yaması ve gerçek Node testleri başarılı; S-097 ana kaydı *AÇIK*.
- **Kök neden:** `runtime/js/common/ux_runtime_core.js` dosyasında `arrayLoad()` ve `arrayStore()` tarafından kullanılan `(Number(index) | 0) - lower` ifadesi, sınır denetiminden **önce** 32-bit dönüştürme yapıyordu.
- **Yanlış davranış:** `2^32` indeksi `0` oldu; `arrayLoad()` yanlış elemanı okudu, `arrayStore()` yanlış elemanı yazdı. Kesirli ve NaN indeksler de `0` olabilir. `arrayLoad(null,0)` sıfır döndürerek eksik dizi referansını gizledi.
- **Çözüm:** `arrayIndex()` hem veri referansını hem indeksi ve alt sınırı denetler, tamsayıların `Number.isSafeInteger` olmasını ve hesaplanan ofsetin güvenli sınırlar içinde bulunmasını zorunlu kılar. BITWISE dönüştürme kaldırılmıştır.
- **Gömülü runtime:** `src/codegen/js/runtime/js_runtime_embedded_generated.fbs` aynı metni üretir. Bağımsız Python denetimi 41.358 baytlık metni birebir eşit buldu.
- **Doğrudan gözlem:** `tests/tur11/BASELINE_FAIL.log` eski sürümde yeni regresyonun başarısızlığını; `TUR11_PATCHED_PASS.log` 14/14 kabulü gösterir. Gömülü sürüm aynı 14/14'ü geçer. 10. turun gerçek runtime testi 8/8 geçti.
- **Kapsam dışı:** FreeBASIC compiler / `uxb.exe`, Win64 native, WASM binary yürütme. Bunların tamamı için bağımsız kabul gereklidir.
- **Sonraki kayıtların sıradaki işi:** S-097 legacy ABI tam motor testi; S-101 `DIM a()` AST/MIR; S-103 TYPE[] native ve JS alan testleri; S-105 interface dispatch EXE; S-111 gerçek performans kıyaslaması.
- **Koordinasyon notu:** Bu kusur S-097'nin legacy alt başlığıyla eşdeğer sayılmamalıdır. Mevcut sorun defterinde ayrı alt olgu olarak gösterilmeli, S-097'nin kendisi motor paritesi sağlanmadan kapatılmamalıdır.
