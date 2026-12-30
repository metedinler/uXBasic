# 12. Tur: S-101 / JS dizi sınır meta-verisi

**Temel:** `uxb(20261027-214554).zip` + 1–11. tur kümülatif yaması. **Kapsam:** JavaScript çalışma zamanı ile derleyiciye gömülen eş kopyası. **Durum:** JS alt kusuru için yeniden üretildi, yama uygulandı, Node.js regresyonları geçti. S-101 ana kaydı açık.

## Kaynakta doğrulanan kök neden

`runtime/js/common/ux_runtime_core.js` dosyasının 11. tur sürümünde `arrayNew()` uzunluğu `Array(Number(length) || 0)` ve alt sınırı `Number(lower) || 0` üzerinden hazırlıyordu. Bu ifade NaN ve geçersiz alt sınırları sessizce sıfıra dönüştürüyordu. `arrayResize()` yalnız uzunluğu denetliyor, alt sınırın tamsayı olmasını aramıyordu. `arrayLBound/arrayUBound` da meta-veriyi `|| 0` ile maskeleyebiliyordu. Üst sınır güvenli tamsayıyı aştığında JS yuvarlama hatası oluşabiliyordu.

## Düzeltme

* `checkedArrayShape(length, lower, allowEmpty)`: 0 elemanlı DIM'e izin verir; REDIM için mevcut `n>=1` politikasını korur. Uzunluk sınırı 268435455 ile `arrayResize` sözleşmesinde birleştirilir.
* Geçerli alt/üst sınırlar için JS güvenli tam sayı kontrolü **toplamdan önce** yapılır (`MAX_SAFE_INTEGER - (n - 1)` vb.). İlk denemede yalnız `isSafeInteger(lo+n-1)` kullanan kontrol JS yuvarlamasıyla hatayı kaçırmıştı; regresyon testi bunu yakaladı.
* `arrayBounds()` metaveriyi ortak ve fail-closed biçimde denetler; `arrayIndex`, `LBOUND`, `UBOUND` bunu kullanır.
* REDIM başarısız sınır doğrulamasında diziyi değiştirmez; başarılı durumda yönlendirilmiş dizi parametreleri için kimlik korunur.
* `src/codegen/js/runtime/js_runtime_embedded_generated.fbs` dış çalışma zamanının eksiksiz, bayt düzeyinde eş kopyasını üretir.

## Kanıt

| Test | Önce | Sonra |
|---|---:|---:|
| Yeni S-101 şekil ve sınır testleri | 5/18 | 18/18 |
| Aynı testler, `.fbs` içinden çıkarılan gerçek gömülü JS | - | 18/18 |
| 11. tur JS indeks testleri | - | 14/14 |
| 10. tur JS boş dizi testleri | - | 8/8 |
| Artımlı ve kümülatif patch uygulama/geri alma, dosya eşitliği | - | Geçti |

Bu sayılar **Node.js çalıştırma testi** sonuçlarıdır; uXBasic derleyiciyle oluşturulmuş JS programı kabulü değildir.

## Kapama yapılmayan kayıtlar ve sıradaki işler

* **S-097:** Eski AST-x64 dizi parametre ABI ve sınır testleri Win64 derleyiciyle henüz yürütülmedi. Bu JS alt onarımı S-097 kapanışı değildir.
* **S-101:** `DIM a()` AST/MIR/MIR-x64/WASM kabul testleri ve gerçek JS kod üretimi hâlâ bekliyor. Bu turda yalnız JS çalışma zamanı alt-kusuru onarıldı.
* **S-103:** TYPE[] eleman belleği ve JS alan erişimi uçtan uca test edilmedi.
* **S-105:** Interface dispatch Win64 EXE ve AST/MIR regresyonları bekliyor.
* **S-111:** Gerçek derleyici performans ölçümü bekliyor.

## Derleme engeli ve takip

Bu Linux ortamında `fbc`, `nasm` veya `uxb.exe` bulunmadı; kaynak arşivinde de derleyici yürütülebilir dosyaları yok. FreeBASIC binary edinme denemesi ağ çözümlemesi/erişim nedeniyle başarısız oldu. Bu nedenle derleme testine `PASS` yazılmadı. Daha önce hazırlanmış Windows PowerShell kabul betiği pakette yeniden sunuluyor, kendisi bu turda çalıştırılmadı.

## Dil politikaları

`DECLARE` tercih edilir ancak yokluğu tek başına derleme reddine neden olmayacaktır. `OF SHADOW` bu turun kapsamına alınmamıştır.
