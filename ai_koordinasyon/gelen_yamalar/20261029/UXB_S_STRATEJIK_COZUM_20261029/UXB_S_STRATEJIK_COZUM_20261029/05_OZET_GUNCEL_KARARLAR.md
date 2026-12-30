# Güncel kaynakla uzlaştırılmış kritik durumlar

- **S-288:** `YAPILDI-DOGRULANDI` (28 Ekim). Yerleşik işlevler küresel yordam adı olarak korumalı, namespace altındaki kullanımı ayrı. Eski S-288 tasarım tartışmasını güncel açık hata olarak yeniden yazma.
- **S-105:** `YAPILDI-DOGRULANDI` (28 Ekim). Legacy interface dispatch yeniden tasarlanmayacak.
- **S-223:** `YAPILDI-DOGRULANDI` (28 Ekim). Arite tabanlı overload mevcut; S-225 tür uyumuna odaklan.
- **S-706:** `YAPILDI`. DECLARE isteğe bağlı; tanımsız çağrı S-329 ayrı açık.
- **S-101:** `KISMEN-YAPILDI-DOGRULANDI`; LBOUND/UBOUND doğru kapsamı var, `DIM a()` güncel 28 Ekim kaynağında açık olarak kaydedilmiş. Önceki 10. turdaki öneriyi zorla tekrar uygulama; uygulayıcı yalnız yeni kaynağa göre karşılaştırıp eksikse artımlı fark üretmeli.
- **S-097/S-103:** 28 Ekim gerçek Win64/6-yol kabulleri var; static descriptor, TYPE stride/field alias, forward/recursive kapsamlar için yeni yama yazma. Rank/general scope, managed TYPE ve bağımsız MIR import açık.
- **S-030:** Native worker ve STRING alt kazanımları gerçek; genel ownership, CLASS pin/DELETE, cancel cleanup, JS/WASM worker açık.
- **S-031/S-034:** S-030 ardından ana sıra. `UXBMIRMandatoryGate` zaten var; S-034 yalnız özel `Step4Verify*` kümesinin güvenli tekleştirilmesi.
- **S-225/S-271/S-329/S-395/S-705:** Çağrı-semantiği hattının gerçekten açık kalan önemli işleri.
- **S-118:** İki ayrı başlık, recursion ve yüzey matrisi. Kapanış etiketlerini tek konuya indirgeme.
- **S-491/S-501/S-620:** İlgili kararlar defterde kararsız veya önerili; kaynak kodu onaylanmamış yeni semantikle değiştirme.
- **S-707/S-708:** Belgeler/örnekler açık; kılavuz V2'nin her örneğini mevcut kabul sayma. Kaynak değişikliği olmadan belge görevine atanabilir.

**Uyarı:** `tekdosyaklsoru(5)` 21 Ekim modül kopyaları ile 28 Ekim `uxb` arasında satır ve çağrı hedefi farkları olabilir. Harita yön bulma aracıdır, kanonik kaynak değil.
