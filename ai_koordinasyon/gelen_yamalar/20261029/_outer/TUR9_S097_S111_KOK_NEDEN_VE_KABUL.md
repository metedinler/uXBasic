# 9. Tur | Artan S sırası, kök neden ve kalan kabul işleri

**Kaynak temeli:** 27.10.2026 snapshot, Tur 1–8 birikimli uygulanmış, Tur 9 bu temel üzerine uygulanmıştır.

## S-097 (legacy AST-x64 dizi parametre sınırı)

7–8. tur descriptor değişiklikleri korundu. `X64EmitClassArrayIndexCheck` kodu parametre descriptor adresi, boş veri, ters aralık ve işaretli alt/üst sınır kontrollerini üretiyor. **Bunların kaynakta bulunması Win64 ABI doğrulaması değildir.** Yordama geçiş, özyineleme, alias ve `PARAM_DECL` için gerçek Win64 EXE regresyonu hâlâ eksik. Yeni doğrudan değişiklik yok, bilinmeyen bellek yolu açılmadı.

## S-101 (LBOUND/UBOUND ve ayrılmamış dinamik DIM)

`ParseDimDeclarator` parantez açılınca ilk `ParseDimBound` çağrısını koşulsuz yapıyor; dolayısıyla `DIM a() AS I32` ret verir. Bu yalnız parser düzeltmesi değildir: AST `DIM_BOUNDS`, MIR DIM lowering, diğer runtime array kayıtlarının **ayrılmamış** durumunu ortaklaştırmak gerekir. Beklenen: `LBOUND(a)=0`, `UBOUND(a)=-1`; `REDIM a(5)` sonrasında `UBOUND(a)=5`. Kaynak şimdilik bilinçli olarak değiştirilmedi, `tests/tur9/s101_unallocated_dynamic_pending.uxb` **gelecek kabul testi** olarak eklendi. `LBOUND/UBOUND` boyut sayısı denetiminin yinelenen AST taraması Tur 9'da iyileştirildi.

## S-103 (TYPE[] dizi ABI ve sahiplik)

8. tur stride düzenlemeleri korunuyor; `X64ResolveFieldInfo` içinde `TYPE[]` için henüz ayrı bir tür çözümleme engeli var, yalnız `CLASS[]` tipi açılıyor. Bu engeli Win64 descriptor/offset/parite testi olmadan kaldırmadım. `TYPE` değerinin gömülü düzeni ile `CLASS` referans hücresinin 8 bayt düzeni farklıdır. Bağımsız MIR import, JS `ARRAY_FIELD_STORE` ve callee içindeki `REDIM` politikası açık. Kabul matrisi: 4/12 bayt TYPE[], alan yazmanın çağırana yansıması, forwarded parametre, alt sınır, TYPE alignment/pack ve mevcut `CLASS[]` testleri.

## S-105 (legacy interface dispatch)

`code_generator.fbs` içinde `X64FindInterfaceMethodSlot`, `X64InterfaceMethodABI` ve `X64EmitClassVTable` mevcut; interface metotlarına slot tanımlanıp uygulayıcı sınıfa bağlama yolları bulunuyor. Ancak bunlar derleyici EXE kabulünün kanıtı değil. `tests/tur9/s105_interface_single.uxb` (14), `s105_interface_multiple.uxb` (3,10) gerçek AST/MIR/native/legacy/JS/WASM karşılaştırmasına hazırlandı. Mevcut kılavuz V2, çoklu interface için JS ve WASM farklarını işaretliyor; dolayısıyla S-105'in yalnız legacy'e ait eski tanısını tek başına güncel ve kapanmış saymak yanlış.

## S-111 (ölçülebilir semantik analiz maliyeti)

**Kodda doğrulanmış kök neden:** `SemValidateArrayBoundsCalls` her iki argümanlı `LBOUND/UBOUND` çağrısında boyut sayısını belirlemek için `ps.ast.count` düğüm tarıyordu. Zaten var olan `UXBAstNameIndex` grup 0, istenen adın bildirilerini düğüm sırasıyla saklıyor. **Bu turda kod değiştirildi:** aynı isim için indeksin döndürdüğü adaylarda `DIM_DECL` ve `REDIM_DECL` sınırları sayılıyor; `PARAM_DECL` eskisi gibi atlanıyor; indeks taşar/kapalı olursa eski tam taramaya dönülüyor. Böylece önceki kapsam mantığı ve hata dizgesi korunuyor.

**Yapısal veri:** Sentetik 8002 düğümün yalnız 2'si `TARGET` bildirisi: eski adım/call 8002, yeni indeks kullanıldığında ilgili kayıt ziyareti 2 (indeks inşa maliyeti ayrıca vardır). Bu sayım gerçek derleyici süre ölçümü değildir. 14000 rastgele eşdeğerlik karşılaştırması geçti.

**Açık:** Diğer `SemValidateArrayArguments` altındaki yordam aramaları hâlâ AST tarıyor. Daha kapsamlı iyileştirme yanlış namespace/scope seçimine yol açmamalı; ayrı kanıtla ilerlenmeli.

## Kapanış durumu

Yeni resmen kapatılan S: **0**. `git apply`, dosya eşitliği, geri alma ve sentetik referans kanıtları **PASS**. GCC/Linux x86-64 descriptor yardımcı testi **18/18 PASS**; Compiler/gerçek uXBasic motor kabulü **NOT RUN**. Koordinasyon ana defterindeki resmî S durumlarına dokunulmadı; yalnız ayrı tur-9 inceleme belgesi oluşturuldu.
