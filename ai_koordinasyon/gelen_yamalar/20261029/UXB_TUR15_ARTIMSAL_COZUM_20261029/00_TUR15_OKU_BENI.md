# uXBasic 15. tur — Uygulayıcıya teslim

**Kaynak baz:** `uxb(28.10).zip`, 28 Ekim 2026. **Önceki çözüm temeli:** 14. tur stratejik çözüm emirleri. `tekdosyaklsoru(5)` eski analiz haritasıdır, kaynak baz değildir.

Bu paket **yalnız yeni çözüm tasarımı ve artımlı bir kaynak yaması** içerir. Önceki 1–14. tur yamalarını, tüm kaynak ağacını veya büyük derleme/test paketlerini tekrarlamaz.

## Değişiklikler
1. `01_S031_ITERATOR_SOZLESMESI.md`: çalışan beş özel lowering yolunu yeniden yazmadan genel iterator ABI'ye bağlama emri; mutasyon, kaynak ömrü ve kapanış davranışı.
2. `02_S034_MIR_VERIFIER.md`: mevcut zorunlu kapı ile kullanılmayan Step-4 doğrulayıcı arasındaki maddi tutarsızlıklar; bir tane dar, gerçek kod değişikliği.
3. `03_S036_S056_S094_BELLEK.md`: çakışan hafıza sözleşmeleri için bağımlılıkları ve uygulanacak müdahale sınırları.
4. `04_S037_S043_KOORDINASYON.md`: OOP/EACH ve S-039–S-043 durum uzlaştırma/sistem görevleri.
5. `05_S057_S118_SONRAKI_KUYRUK.md`: sayısal sıradaki yeni aç/kısmi sorunların teknik öncelik haritası.
6. `06_UYGULAYICI_GOREV_EMIRLERI.md`: uygulanabilir görev adımları ve başarı ölçütleri.
7. `yamalar/S034_MIR_BRANCH_I32_GUARD.patch`: **yalnız iki FreeBASIC dosyasındaki** 32-bit dal hedefi ayrıştırma kapısı.

## Yönerge
- İlgili S numaralarını kapatılmış varsayma; uygulayıcı ölçüp güncel kayda geçirsin.
- Ana planda S sırası bozulmaz. Ortak kök nedenler bağımlılık olarak aynı iş emrine bağlanır; ayrı S kayıtları silinmez.
- Ön bildirim (`DECLARE FUNCTION/SUB` ve ileri hedef `EVENT/PIPE/THREAD/PARALEL`) **tercih edilir, zorunlu değildir**. Var olan bildirimlerin imza doğrulaması korunur.
- `OF SHADOW` ayrıca tasarım kararıdır; bu paket uygulamaz. S-288 zaten 28 Ekim kaydında kapalıdır.
- Önceki paketleri eklemeyin, geri alınmış kaynaklar üzerine körlemesine patch basmayın.

**Yama durumu:** kaynağa karşı üretilen metinsel diff; FreeBASIC derlemesi burada yapılmadı. Asıl uygulayıcı mevcut ağaca karşı birleştirip onaylamalı.
