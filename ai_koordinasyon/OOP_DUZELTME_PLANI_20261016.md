> Güncel giriş: [CANLI_TAKIP.md](CANLI_TAKIP.md). Bu dosyanın tarihli dalga kapanışları yalnız o dalganın kabul kapsamıdır; kurucu hata temizliği, nesil tutamacı ve diğer açık alt işler güncel takipte ayrıdır.

﻿# OOP düzeltme planı (2026-10-16)

**Yazan:** Claude · **İsteyen:** Mete (2026-10-16: «ekteki yeni belgelere göre incelemelerini, analizlerini yap. Hedeflenen sistem tasarım ve kullanma kılavuzuna işle. Ardından bu belgeyi oluştururken bulduğun sorunları bir plan yaparak çözmeye başla.») · **Durum:** yürürlükte; bölüm 4 her tur güncellenir.

## 1. Girdiler ve yöntem

* İki yeni belge: `docs/tasarim/UXB OPP SISTEMI TASARIM VE TARTISMALARI.md` (Mete'nin OOP tasarım konuşması: çoklu kalıtım, `THIS`/`ME`/`SUPER[Taban]`, `MIXIN`, motorlara indirgeme, eksik ve deneysel özellikler) ve `docs/tasarim/uXBasic_OOP_Tam_Sistem_Denetimi_2026-10-16.md` (kaynak denetimi, K-01 … K-12, P0 … P3 iş sırası).
* **Her iddia gerçek derleyicide denendi** (`bin\uxb_kilavuz_20261014_0253.exe`, kaynakta o günden beri değişiklik yoktu; altı yol: AST, MIR, MIR-x64, eski AST-x64, JS, WAT/WASM). 170 küçük program (140 keşif + 30 düzeltme turu vakası): `tools/kitap/kilavuz_v2/yoklama/iddia_oop_20261016/` (açıklamasıyla), ham sonuçlar (düzeltme öncesi ve sonrası) `docs/kitaplar/_ortak/oop_partisi_20261016/`.
* Bulunan her kusur ayrı S-kaydı oldu (S-570 … S-599; ayrıca eski kayıtlara güncelleme notu). Düzeltme yapılan her kayıt, kabul testi `tests/oop_parity` içine eklenerek kapatıldı.
* Kural (Mete): testi gevşetmek çözüm değildir; altı yol aynı davranır; eski AST-x64 dondurulmaz; her kayıt kökünden çözülür.

## 2. Denetim bulgularının doğrulanması

| Bulgu | Denetimin iddiası | Gerçek yürütme sonucu (`0253`) | Kayıt |
|---|---|---|---|
| K-01 MIR `DELETE_OBJECT` yalnız kayıt | `active` sıfırlanmıyor | ✔ doğru, ama asıl durum daha derin: **lowering `MIR_DELETE_OBJECT`'i hiç üretmiyor** (`DELETE` = statik yıkıcı zinciri + `değişken = 0`) ve **boş başvuru (`0`) yığın yuvası 0'a, yani programın ilk nesnesine düşüyor**: boş değişkenden okuma başka nesnenin alanını verir, yazma onu bozar (yeni bulgu, sessiz bozulma) | S-570 (düzeltildi), S-431, S-574 |
| K-02 JS silinmiş nesne erişilebilir | `fieldLoad/fieldStore` canlılık denetlemiyor | ✔ doğru (`DELETE` sonrası okuma `undefined`); ayrıca `DELETE` hiç `ux.objectDelete` çağırmadığından `__uxbDeleted` hiç ayarlanmıyor | S-573 (düzeltildi), S-574 |
| K-03 `THIS`/`ME` ayrımı yok | MIR ikisini de sanal seçiyor | ✔ doğru ve daha kötüsü: **AST ikisini de doğrudan**, MIR/x64/JS/eski AST-x64 ikisini de sanal çağırır (`1010` ↔ `2020`; üç seviyede `100` ↔ `300`); tasarım `1020` | S-484 |
| K-04 sınıf metodunda aşırı yükleme yok | aynı ad üye reddi | ✔ doğru: `CLASS: duplicate member name: F`, altı yolda aynı açık ret | S-382, S-560 |
| K-05 WASM nesne modeli ayrı rejim | eksik özellikler açıkça reddediliyor | ◐ yarı doğru: metin ve ondalık **açıkça reddedilir**; ama nesne alanları **sessizce `0`** idi (`G-WASM-1`). Kök neden bulundu: üç yerde yanlış operand tabanı. **Düzeltildi** | S-575 (düzeltildi), S-250 |
| K-06 `MemoryRef` eksik izliyor | — | ✔ ölçüldü: 4096 canlı bölgeden sonra koruma **sessizce kapanır** (4200 dizide bayat işaretçi `11` okur, çıkış 0) | S-582 |
| K-07 parametreli taban kurucusu | `SUPER(...)` yok, otomatik çalışmıyor | ✔ doğru: beş ayrı davranış; `SUPER(5)` WASM ve eski AST-x64'te **sessizce yok sayılır** | S-485, S-487 |
| K-08 `UXClazz` profilleri yalnız üstveri | `CLAZZ ACTOR` → düz `CLASS` | ✔ (araç incelemesi; kaynakta da `ACTOR` yalnız metadata) | G-ARAC-3, S-591 |
| K-09 `MIXIN`/`DECORATOR` tek taban | en çok bir `MIXIN` | ✔ doğru: tek `MIXIN` çalışır; iki karışım ve `EXTENDS` ile birlikte açık ret | S-594 |
| K-10 JS kurucu argümanları / hata temizliği | tüm kurucular aynı argüman parçalarını alıyor | ✔ doğru ve ayrıca **metot argümanları JS'te tümden düşüyordu** (yeni bulgu) | S-571 (düzeltildi), S-485 |
| K-11 imza zenginleştirilmeli | — | statik; yöntem imzası kimliği ve sınıf aşırı yüklemesi planı P0.4'te | S-382 |
| K-12 yığıt ölçeklemesi | `ReDim Preserve` her ayırmada | ✔ ölçüldü: MIR'de 64 000 nesne 60 sn (aşırı doğrusal), AST doğrusal | S-583 |
| Denetim notu «`tests/oop_parity` yok» | paketlerde yok | bizde var: **126/126** geçiyor (`0253`); ama boş başvuru testleri hiç nesne yaratmadığından S-570'i yakalamıyordu | — |

**Tasarım konuşmasındaki örneklerin durumu (altı yol):** `Nokta`, `BankaHesabi` (F64), `Sekil/Kare/IYazdirilabilir` (F64), `Vektor2D` (`MAGIC ADD` ve `TOSTRING`) örneklerinin birebir hâli derlenmez ya da yanlış çalışır; nedenleri ayrı kayıtlar: `NOTHING` yok (S-564), `DIM x AS Sınıf = ifade` yalnız `NEW` kabul eder (S-584), Türkçe harfli tanımlayıcı (S-579), `PROPERTY` blok biçimi (G-HEDEF-3), x64 F64 alan aritmetiği (S-580), eski AST-x64 F64 kurucu (S-581). Ayrıntı: kitap 11.13.

## 3. İş paketleri ve sıra

Sıra denetimin P0 … P3 yapısına uyar; her paketin kabul ölçütü «altı yolda aynı çıktı + olumsuz tanı testi».

| Paket | İş | Kayıtlar | Durum |
|---|---|---|---|
| **F1** | Hızlı, yerel, yüksek etkili düzeltmeler (bu tur, dört dalga) | S-570 … S-573, S-575, S-577, S-580 … S-584, S-586, S-596 … S-599 | **YAPILDI** (bölüm 4) |
| **P0.1** | Nesne yaşam döngüsü: `MIR_OBJECT_DESTROY`, canlılık bayrağı, gerçek türe göre yıkıcı, boş/ölü hedefe `DELETE` etkisiz, `DELETE` → `NOTHING` | S-574, S-431, S-472, S-473, S-486, S-564 | **KISMEN YAPILDI** (dalga 7–8, 2026-10-17; ölü işareti başlıkta, bellek geri verilmez; kalan: nesne dizisi S-617, bellek geri kazanımı) |
| **P0.2** | Taban kurucu: `SUPER(...)`, parametreli tabanda zorunluluk, kısmi kurulumda ters temizlik | S-485, S-487, S-483, S-619 | **KISMEN YAPILDI** (2026-10-17, `oop1053`): kurucunun ilk deyimi `SUPER(args)`; yazılmazsa tabanın parametresiz kurucusunu derleyici ekler; taban parametre istiyorsa `UXB_BASE_CTOR_REQUIRED`; `NEW` yalnız kendi sınıfının kurucusunu çağırır (altı motorun örtük zincirleri kaldırıldı); `NEW` argüman sayısı kurucuyla eşit (S-619). Kalan: kurucu ortasında hata olursa kısmi kurulumun ters temizliği (yapılmadı) |
| **P0.3** | `THIS` doğrudan / `ME` sanal / niteliksiz sanal; kurucu ve yıkıcı kuralı | S-484, S-576, S-596 | **YAPILDI** (F1 dördüncü dalga, 2026-10-17); anlam Mete'nin kendi tasarım belgesindedir |
| **P0.4** | Yöntem imza kimliği, sınıf aşırı yüklemesi, kurucu aşırı yüklemesi | S-382 (**parametre/yerel kapsamı YAPILDI**, S-611), S-560 | gerçek aşırı yükleme tasarım |
| **P0.5** | `MemoryRef` dolunca açık ret, nesil; yığıt büyüme | S-582, S-583 | **YAPILDI** (F1 üçüncü dalga); nesil denetimli tutamaç P0.1 ile |
| **P0.6** | Native hatalar: x64 F64 iki alan, eski AST-x64 F64 kurucu | S-580, S-581, S-234 | **YAPILDI** (F1 ikinci dalga) |
| **P0.7** | Arayüzler: `IMPLEMENTS` denetimi, eski AST-x64 arayüz parametresi | S-577, S-578 | **KISMEN:** `IMPLEMENTS` denetimi ve eski AST-x64 parametresi (S-578, Codex 2026-10-18) **YAPILDI**; MIR kalıtımı S-336 da 18 Ekim oop6 ile YAPILDI; yapısal/imza kapsamı açık|
| **P0.8** | WASM `ME`/`SUPER`, nesne modeli (doğrusal bellek ABI'si ya da açık host sınırı) | S-586, K-05 | `ME`/`SUPER` **YAPILDI**; doğrusal bellek ABI kararı açık |
| **P1** | Sıkı `DECLARE` (S-544: **YAPILDI**, 2026-10-17), `NULL`/`NOTHING` (S-564: **YAPILDI**), `FILE_HANDLE`/`FREEFILE` (S-548, S-549: **YAPILDI**, 2026-10-17), Türkçe tanımlayıcı (S-579: **YAPILDI**, Codex 2026-10-17), veri sabitleri (S-551), `DATA/READ/RESTORE` (S-550) (`DIM x = ifade`, S-584: **YAPILDI**) | S-544, S-564, S-548 … S-551, S-579 | S-544, S-564, S-548, S-549, S-579 kapandı; kalan tasarımlar hazır |
| **P2** | `IS`/`AS`, desen eşleme, `USING` kaynak kapsamı, jenerik sınıf | S-587, S-588, S-589, G-HEDEF-4 | tasarım |
| **P3** | Çoklu kalıtım (B) ve çakışma anahtar sözcükleri: M0 … M3 | S-555, S-595, S-594 | tasarım belgesi: `UXB_S555_COKLU_KALITIM_B_VE_CAKISMA_DENETIMI_20261016_TR.md` |
| **P4** | Deneysel: yapısal arayüz, `ACTOR CLASS`, `DATA_PARALLEL`, `OWNED/BORROWED` | S-590 … S-593 | **UYGULANACAK HEDEF** (Mete 2026-10-18); ayrıntı ve kabul: `OOP_HEDEF_IMALAT_VE_KABUL_20261018.md` |
| **K** | Kılavuzun yeni ikiliyle yeniden ölçümü (197 örnek × altı yol + iddia vakaları) | — | F1 ve P0.1'den sonra |

## 4. Bu turda yapılanlar (F1)

Kendi ikililerim: `tools\claude\uxb_build.ps1 -Name oop1016` … `oop1035` → `bin\uxb_oop1016.exe` … `bin\uxb_oop1035.exe` (her derleme 1,4-2,4 dk; **güncel ikili `bin\uxb_oop1061.exe`**; son tur sonunda yeniden belirtilir). Ana derleyici `bin\uxb.exe` ve ölçüm ikilisi `bin\uxb_kilavuz_20261014_0253.exe` değişmedi.

| Kayıt | Dosya | Değişiklik |
|---|---|---|
| S-570 | `src/interpreter/mir/mir_interp_array_object.fbs`, `src/interpreter/common/interp_value.fbs` | Boş başvuru `OBJECT` kimliği `-1`; `FIELD_LOAD/STORE` canlılık sınaması |
| S-571 | `src/codegen/js/js_stmt_emit.fbs` | Metot/sanal/statik çağrı argümanları `[...]` içinde |
| S-572 | `src/parser/parser/parser_stmt_registry.fbs`, `src/semantic/semantic_pass.fbs` | `ABSTRACT/FINAL/SEALED CLASS` dağıtımı; soyut türlü `DIM` reddi kaldırıldı |
| S-573 | `runtime/js/common/ux_runtime_core.js` (+ üretilen `js_runtime_embedded_generated.fbs`) | `fieldLoad` boş hedefte hata; ortak iletiler |
| S-575 | `src/codegen/wasm/wasm_emitter.fbs` | `OBJECT_NEW`, `FIELD_STORE`, sanal çağrı için doğru operand tabanı |
| S-580 | `src/semantic/mir.fbs` | `MIRInferExprFloatKind`e `FIELD_EXPR`: alanın bildirilen türü kayan noktaysa `FADD/FMUL…` seçilir |
| S-581 | `src/codegen/x64/helpers/x64_codegen_runtime_emit_helpers.fbs` | eski AST-x64 `NEW`: F32/F64 kurucu argümanları xmm yazmacına |
| S-584 | `src/semantic/semantic_pass.fbs`, `src/runtime/memory_exec.fbs` | `DIM x AS Sinif = ifade`: yalnız-`NEW` kuralı kaldırıldı; AST çalışma sınıfı nesne başlığından |
| S-586 | `src/codegen/wasm/wasm_instr_emit.fbs` | WASM'da `ME` ve `SUPER` alıcıyı (`THIS`) gösterir |
| S-577 | `src/semantic/semantic_step3_gate.fbs` | `IMPLEMENTS` yazmamış sınıf arayüz parametresine verilemez (`Step3ValidateInterfaceArguments`) |
| S-582 | `src/common/memory_ref.fbs` | `MemoryRef` tablosu 4096 → 65536 büyür; dolarsa bilinmeyen NATIVE adres reddedilir |
| S-583 | `src/interpreter/common/interp_heap.fbs` | yığıt yuva tablosu ikiye katlanır (her ayırmada tam kopya yok) |
| S-484 | `src/semantic/semantic_implicit_this.fbs`, `src/semantic/mir_lower_expr.fbs`, `src/codegen/x64/code_generator.fbs`, `src/runtime/exec/exec_call_dispatch_helpers.fbs` | niteliksiz metot çağrısı `ME.m()` olur; MIR üretimi `THIS` alıcısında sanal yuvaya bakmaz; eski AST-x64 `THIS`'te sanal yuva aramaz (`methodVirtualSlot = -2`); AST alıcı çözümleyici gerçek sınıfı nesne başlığından okur, `THIS` doğrudan bağlanır |
| S-576 | `src/semantic/semantic_pass.fbs` | kurucu ve yıkıcıda yalnız **sanal** hedefe giden `ME`/niteliksiz çağrı reddedilir (`SemFindCtorDtorVirtualMeCall`); `THIS.m()` ve sanal olmayan çağrı serbest |
| S-485 (kısmen) | `src/interpreter/mir/mir_interp.fbs` | `UXBMIRInterpExecObjectNewWithCtor`: türetilmiş sınıfın kendi kurucusu yoksa taban kurucularını yine çalıştırır |
| S-596 | `src/runtime/exec/exec_call_dispatch_helpers.fbs` | AST: sanal dağıtım nesne başlığındaki gerçek sınıfa, sanal olmayan bağlama bildirilen sınıfa göre (SUB parametresi, takma ad, `ME`) |
| S-597 | `src/runtime/exec/exec_call_dispatch_helpers.fbs`, `src/runtime/exec/exec_task_handle.fbs`, `src/semantic/mir_tail.fbs`, `src/codegen/x64/code_generator.fbs` | boş gövdeli rutin: `And` → `AndAlso` (AST çökmesi); MIR ve eski AST-x64 boş rutini üretir |
| S-598 | `runtime/js/common/ux_runtime_core.js` (+ üretilen kopya), `src/codegen/js/js_stmt_emit.fbs` | JS: `fieldLoad(nesne, ad, varsayılan)`; hiç yazılmamış alan türün sıfırını okur |
| S-599 | `src/semantic/mir_tail.fbs`, `src/codegen/x64/code_generator.fbs` | `FUNCTION`/`METHOD` sonuç değişkeni girişte türün sıfırıyla başlar (MIR); eski AST-x64 işlev adını taşıyan çerçeve yuvası, gövde sonuna düşünce `rax`/`xmm0` yüklemesi |
| S-600 | `src/runtime/exec/exec_call_dispatch_helpers.fbs` | AST: `ExecIsRoutineMetadataNode` listesine `CLASS_METHOD_SLOT` (RETURN'süz sanal/OVERRIDE metot gövdesi sonunda «unsupported statement kind») |
| S-601 | `src/parser/parser/parser_stmt_basic.fbs`, `src/semantic/semantic_implicit_this.fbs` | `CALL ME.m()` / `CALL THIS.m()` ifade deyimi; niteliksiz `CALL m()` sınıf metoduysa `ME.m()` |
| S-602 | `src/codegen/js/js_stmt_emit.fbs` | JS: metot çağrısında hedef yordamın bildirimine bakılır (`UXBJsFindMethodFunction`); `BYREF` parametre `{get value()/set value(v)}` kutusuyla geçer |
| S-603, S-608, S-609 | `src/codegen/x64/code_generator.fbs` | eski AST-x64: statik metot gizli alıcısız (`X64ClassMethodIsStatic`), sınıf adı alıcı (`X64CallReceiverIsClassName`), `x.StatikMetot()` alıcı geçirmez, `Sınıf.Metot()` sonuç türü çözülür (metin yazdırma) |
| S-604 | `src/interpreter/mir/mir_interp.fbs` | MIR yorumlayıcı: çağrılan yordamın ilk parametresi `THIS` değilse (statik) argümanlar işlenen 4'ten okunur |
| S-605, S-607 | `src/semantic/semantic_implicit_this.fbs` | statik metot gövdeleri de gezilir: örnek alan/metot adı derleme hatası; niteliksiz statik çağrı `Sınıf.metot(...)` (CALL biçimi dahil) |
| S-606 | `src/semantic/semantic_pass.fbs`, `semantic_pass_tail.fbs` | `SemValidateClassNameCalls`: sınıf adıyla çağrı STATIC metot olmalı (altı yolda aynı ret) |
| S-608 (MIR) | `src/semantic/mir_lower_expr.fbs` | nesne değişkeniyle statik çağrıda alıcı çağrıya eklenmez |
| S-610 | `src/codegen/x64/mir_x64_field_synthetic.fbs` | native x64: statik çağrı genel `CALL` yayıcısına devredilir (BYREF/dizi parametre) |
| S-611 (S-382) | `src/symbols/symbol_table.fbs`, `src/semantic/semantic_step3_gate.fbs`, `src/type_binding/type_infer_expr.fbs` | her sınıf/arayüz üyesi yordamı kendi sembol kapsamını alır, sınıf kapsamına yuvalanır (`UXBStep3ScopeParentSet`) |
| S-612 | `src/runtime/exec/exec_call_dispatch_helpers.fbs`, `src/semantic/mir_tail.fbs` | parametre adı işlev adıyla aynıysa sonuç değişkeni sıfırlanmaz (AST ve MIR üretimi) |
| S-564 | `src/semantic/semantic_null_literal.fbs` (yeni), `type_binding/{type_kinds,type_rules,type_registry,type_coercion}.fbs`, `semantic/{semantic_step3_gate,mir_lower_expr}.fbs`, `interpreter/common/interp_value.fbs` | `NULL`/`NOTHING` yazılışı `TYPE_NULL` tipli `0` olur; sınıf, arayüz, `PTR` ile uyumlu; sayı/metin/mantık için `UXB_NULL_TYPE`; nesne karşılaştırması `=` / `<>` |
| S-613 | `src/interpreter/mir/mir_interp_dispatch.fbs`, `interpreter/common/interp_value.fbs` | MIR: sınıf/arayüz tipli parametre değeri boş VARIANT'a çevrilmez (`declKeepPlain`); nesne tutamacı sayı/işaretçi ile karşılaştırılır |
| S-614 | `src/codegen/wasm/runtime/wasm_runtime_bridge.fbs` | WASM boş nesne iletisi «UXB_OBJECT_TARGET_MISSING: … on a null object reference» |
| S-574 (+S-431, S-472, S-473, S-486) | `src/semantic/{mir_lower_stmt_core_split,mir_model}.fbs`, `interpreter/{common/interp_heap,mir/mir_interp}.fbs`, `runtime/{memory_exec,exec/exec_stmt_memory_core,exec/exec_call_dispatch_helpers}.fbs`, `codegen/x64/{mir_x64_codegen,code_generator,mir_x64_field_synthetic,mir_x64_opcode_surface_emitters,stmt_emitters/x64_codegen_stmt_field_addr}.fbs`, `runtime/js/common/ux_runtime_core.js`, `codegen/wasm/runtime/wasm_runtime_bridge.fbs` | `DELETE` → `MIR_DELETE_OBJECT` + `x = 0`; yıkıcı zinciri nesnenin GERÇEK sınıfından (başlık / yuva sınıfı); ölü işareti: MIR yuva `active`, JS `__uxbDeleted`, WASM nesne tablosu, AST / native x64 / eski AST-x64 başlık sözcüğü; ölü nesneye erişim «null object reference»; AST program sonu yıkımı kaldırıldı; eski AST-x64 `__uxb_runtime_destroy` + `__uxb_runtime_class_dtors` tablosu |
| S-615 | `src/semantic/semantic_delete_lvalue.fbs` (yeni), `semantic_pass_tail.fbs`, `semantic_pass.fbs`, `runtime/exec/exec_stmt_memory_core.fbs` | `DELETE alan` → `IF 1 THEN DIM _UXB_DEL_n …` bloğu (kopyala, sil, alanı `NOTHING` yap); arayüz tipli hedef kabul |
| S-616 | `interpreter/common/interp_heap.fbs`, `interpreter/mir/mir_interp.fbs`, `runtime/exec/exec_stmt_memory_core.fbs`, `codegen/x64/{mir_x64_codegen,code_generator}.fbs`, JS ve WASM çalışma zamanı | «yıkılıyor» işareti: yıkıcıda aynı nesneye `DELETE` etkisiz (native / eski AST-x64: başlıkta atomik `1`) |
| S-618 | `src/codegen/x64/{code_generator,helpers/x64_codegen_runtime_emit_helpers,var_mapping}.fbs` | eski AST-x64: işlev sonuç yuvası adı özyinelemeli çağrıda dizi indeksi sayılmaz (`gX64ResultSlotName`); değişken tablosu 4096 |
| S-485 / S-487 / S-483 | `src/semantic/semantic_base_ctor.fbs` (yeni), `semantic_pass_tail.fbs`, `semantic/mir_lower_expr.fbs`, `runtime/exec/{exec_class_layout_helpers,exec_call_dispatch_helpers}.fbs`, `interpreter/mir/mir_interp.fbs`, `codegen/x64/{mir_x64_codegen,code_generator,helpers/x64_codegen_runtime_emit_helpers}.fbs`, `runtime/js/common/ux_runtime_core.js` (+ üretilen kopya), `codegen/wasm/runtime/wasm_runtime_bridge.fbs` | `SUPER(args)` → `SUPER.CONSTRUCTOR(args)` ilk deyim; yazılmazsa tabanın parametresiz kurucusu derleyici tarafından eklenir, taban parametre istiyorsa `UXB_BASE_CTOR_REQUIRED`; kurucusuz ara sınıfa boş kurucu; altı motorun örtük kurucu zincirleri kaldırıldı (`NEW` yalnız kendi sınıfının kurucusunu çağırır) |
| S-619 | `src/semantic/semantic_pass.fbs` (`SemValidateNewExprNodes`) | `NEW` argüman sayısı kurucunun parametre sayısına eşit olmalı; altı yolda aynı derleme hatası |
| S-544 | `src/semantic/semantic_declare.fbs` (yeni), `semantic_pass_tail.fbs` | sıkı `DECLARE`: rutin ad + parametre sayısıyla tanınır; tanımdan önceki kullanım (`UXB_DECLARE_REQUIRED_BEFORE_USE`) ve tanımsız `DECLARE` (`UXB_DECLARE_MISSING_DEFINITION`) derleme hatası; `LIB`/`ALIAS`/`CDECL`/`STDCALL` ve derleyicinin kendi `_UXB_*` yardımcıları muaf; `NAMESPACE`/`MODULE` üyeleri dahil; bütün ihlaller tek turda listelenir |
| S-548 / S-549 | `src/semantic/semantic_file_handle.fbs` (yeni), `semantic_pass_tail.fbs`, `parser/ast.fbs`, `parser/parser/{parser_stmt_io,parser_shared}.fbs` | `FILE_HANDLE` = `I32` takma adı (yazım `lexemeSnippet`te); `OPEN`/`CLOSE` operandında `#` bayrağı (`AST_FLAG_FILE_HASH`); `FREEFILE` ve tutamaçlı `OPEN`/`CLOSE` için kanal defteri (genel dizi + üç yardımcı rutin) ve deyim yeniden yazımı; motorlara dokunulmaz |
| S-621 | `src/interpreter/mir/mir_interp.fbs` | MIR: dosya kanalı eşlemesi program kapsamında (rutinde açılan kanal rutin dönünce kaybolmaz) |
| S-622 | `src/runtime/exec/exec_stmt_io_file.fbs` | AST: `OPEN` dosya adı herhangi bir metin ifadesi |
| S-623 (kısmen) | `src/runtime/hook_trace.fbs` | `FreeFile` = 0 ise izleme yazımı atlanır (255 kanal doluyken FreeBASIC çökmesi) |
| test | yeni paket `tests/dosya_tutamaci` (20 program; `run_all_model_tests.ps1`'de `dosya_tutamaci`; her program kendi geçici dizininde koşar) | altı ölçüt, 86 kontrol |
| test | `tests/oop_parity` + SUPER ve `NEW` argüman sayısı: `super_ctor_args`, `super_ctor_three_levels`, `super_ctor_implicit_parameterless`, `super_ctor_ctorless_middle`, `super_ctor_explicit_empty`, `super_ctor_with_super_method`, `neg_super_ctor_required`, `neg_super_ctor_required_noctor`, `neg_super_ctor_arg_count`, `neg_super_ctor_base_without_ctor`, `neg_super_ctor_not_first`, `neg_super_ctor_no_base`, `neg_super_ctor_in_method`, `neg_new_args_too_few`, `neg_new_args_too_many`, `neg_new_args_no_ctor` | altı yolda kalıcı |
| test | yeni paket `tests/declare_siki` (31 program: 14 olumlu, 17 olumsuz; `run_all_model_tests.ps1`'de `declare_siki`) | altı yolda 180 kontrol |
| test | `tests/oop_parity` 92 → **128 program**: `delete_*`, `neg_delete_*`, `null_*`, `neg_nothing_*`, `function_result_recursion`; `tests/wasm_model/neg_gosub_refused` → `gosub_return` | altı yolda kalıcı |
| test | `tests/oop_parity` (+31 program: ilk üç dalgada 16, dördüncüde 15; JS/WASM'ı isteğe bağlı motor yapan koşucu) | `null_*`, `delete_then_read_after_alloc`, `class_flag_*`, `method_args*`, `field_ctor_args`, `f64_field_arith`, `f64_ctor_param`, `dim_init_expr`, `neg_dim_init_type_mismatch`, `neg_interface_arg_no_implements`, `interface_arg_ok`, `interface_arg_derived`; dördüncü dalga: `this_direct_me_virtual`, `this_me_three_levels`, `bare_virtual_template`, `param_receiver_virtual`, `ctor_helper_this_me_bare`, `ctor_this_virtual_direct`, `neg_ctor_bare_virtual`, `neg_dtor_bare_virtual`, `ctor_chain_derived_without_ctor`, `empty_routine_bodies`, `field_default_zero`, `function_result_zero`, `float_function_result`, `private_bare_call`, `protected_bare_call`; beşinci ve altıncı dalga: `virtual_sub_without_return`, `virtual_sub_with_destructor`, `call_statement_forms`, `method_byref_param`, `static_method_calls`, `dtor_bare_call`, `dtor_me_and_this`, `magic_add_bare_call`, `magic_tostring_bare_call`, `static_bare_calls`, `static_call_statement`, `static_name_resolution`, `static_between_classes`, `static_via_object_variable`, `static_method_string_result`, `static_method_byref`, `neg_static_uses_instance_field`, `neg_static_calls_instance_method`, `neg_instance_method_via_class_name`, `neg_class_name_unknown_method`, `member_scope_param_types`, `member_scope_local_types`, `member_scope_method_name_clash`, `member_scope_members_visible`, `member_scope_ctor_method_types`, `member_scope_interface_types`, `member_scope_property_method`, `param_named_like_routine`; `this_me_calls`, `super_call`, `super_assigned` artık JS ve WASM'da da koşar |

**Doğrulama:** sonuçlar bölüm 6'da.

## 5. Sonraki adımlar (sıra ve yöntem)

1. ~~**P0.1 yaşam döngüsü**~~ **YAPILDI** (dalga 7–8, 2026-10-17; uygulanan yol aşağıda bölüm 7, Q6). Tasarım notu (önceki plan): (a) `MIR_OBJECT_DESTROY` adlı yeni bir MIR işlemi: işlenen nesne; boş ya da ölü ise etkisiz; değilse gerçek sınıfın yıkıcı zincirini (türetilmişten tabana) çağırır ve nesneyi ölü işaretler. Gerçek sınıfa göre çağrı için her sınıfa gizli bir sanal `__DESTROY` yuvası **üretilir** (kendi yıkıcı gövdesini çalıştırıp tabanın `__DESTROY`'unu doğrudan çağırır); `DELETE` bu yuvaya sanal çağrıdır, ardından ölü işareti ve değişken `NOTHING`. Böylece x64, JS, WASM ve her iki yorumlayıcı mevcut sanal çağrı düzeneğini kullanır; yeni çalışma zamanı işlemi yalnız «ölü işaretle» olur. (b) Ölü işareti: MIR yuva `active`, JS `__uxbDeleted`, WASM host nesne tablosu silinir, x64 nesne başlığında sürüm sözcüğü (`free` sonrası yeniden kullanım `MemoryRef` ile uyumlu). (c) Kabul: `delete_double`, `delete_alias`, `delete_base_typed`, `delete_null`, `delete_order` testleri altı yolda aynı.
2. ~~**P0.3 `THIS`/`ME`**~~ **YAPILDI** (2026-10-17): sonuç bölüm 4 ve 6.
3. ~~**P0.2** tasarım belgesindeki kurucu planı~~ **YAPILDI** (2026-10-17): sonuç bölüm 4 (S-485/S-487/S-483/S-619) ve 6; ~~sıkı `DECLARE` (S-544)~~ **YAPILDI** (2026-10-17, bölüm 4 ve 6).
4. **P0.5/P0.6** ölçüm ve kök neden araştırması.
5. **K** yeni ikiliyle kılavuzun yeniden ölçümü (referans ikili değişir, kitapta «düzeltildi» notları kalkar).

## 6. Doğrulama kaydı

Bütün sayılar `bin\uxb_oop1024.exe` ile (aksi yazılmadıkça), altı yol:

| Denetim | Sonuç |
|---|---|
| `tests/oop_parity` | **467/467** kontrol geçti (`oop1035`; 92 test programı). Önceki ölçümler: `oop1020` 221/221, `oop1024` 309/309, `oop1030` 360/360, `oop1032` 417/423 (tek başarısız test: `static_bare_calls`, üye kapsamı hatası, S-611 ile kapandı) |
| Tam model paketleri, birinci tur ikilisi `oop1016` | **1657/1662** kontrol, 42/46 paket temiz. Taban `0253`: 1605/1610; fark tam olarak eklenen 52 OOP kontrolü; düşen beş kontrol tabandakilerle birebir aynı (`stable_cells_byref_pointer` AST, `ffi_empty_string_is_real` AST, `namespace_shared_vars` AST, bayat `neg_gosub_refused` WASM ve JS) |
| Tam model paketleri, nihai ikili `oop1024` | (koşu sürerken eklenir: aşağıdaki «Güncelleme» satırı) |
| `tests/oop_parity`, yaşam döngüsü ve `NULL`/`NOTHING` dalgası (`oop1049`) | **675/675** kontrol geçti (127 program); `function_result_recursion` ile 128 program. Önceki: `oop1046` 604/610 (altı başarısız = henüz uygulanmamış nesne-alanı `DELETE` testi) |
| Tam model paketleri, `oop1049` | **2152/2159** kontrol, 42/46 paket temiz. Düşen 7: `stable_cells_byref_pointer` AST (S-540), `namespace_shared_vars` AST (S-539), `ffi_empty_string_is_real` AST (S-535) — üçü `0253` ve `bin\uxb.exe`'de aynı; bayat `neg_gosub_refused` WASM ve JS (`gosub_return`'e çevrildi); **iki gerçek gerileme: eski AST-x64 `static_locals` ve `large_local_frame` (S-618, benim S-599 değişikliğim)** — `oop1050` ile düzeltildi, `compiler_consolidation` yeniden koşusunda yalnız S-540 düşüyor |
| Külliyat anlamsal denetimi (`oop1049`) | 625 dosya (473 sınıflı/arayüzlü + 152 örnek) `0253` ile karşılaştırıldı: **eskiden kabul edilip yeni reddedilen yalnız bilerek yazılmış altı olumsuz test** |
| Yoklama vakaları (170) | 140 vaka eski ve yeni ikiliyle karşılaştırıldı: 210 vaka×motor farkı, **hepsi beklenen iyileşme, gerileme yok**; yeni ikilide hâlâ ayrışan 57 vakanın çoğu WASM'ın bilinen ondalık/metin reddidir, gerçek ayrışmalar P0.1 / P0.2 / eski AST-x64 işleridir (`oop1_5_kalan_ayrisma_oop1024.txt`) |
| Külliyat anlamsal denetimi (`sem`) | 565 dosya (413 sınıflı/arayüzlü + 152 örnek) eski (`0253`) ve yeni ikiliyle karşılaştırıldı: **eskiden kabul edilip yeni reddedilen mevcut program yok** (3 reddedilen dosya benim yeni olumsuz testlerim) |
| Külliyat anlamsal denetimi, üye kapsamı ve statik aile (`oop1033`) | 585 dosya (433 sınıflı/arayüzlü + 152 örnek) eski (`0253`) ve yeni ikiliyle karşılaştırıldı: **eskiden kabul edilip yeni reddedilen mevcut program yok** (yeni reddedilen 6 dosya benim olumsuz testlerim) |
| Nesne ayırma hızı (S-583, boşta makine) | MIR 64 000 nesne 50,6 sn → 33,8 sn; nesne başına süre sabit (≈ 0,53 ms); AST aynı |
| Kitap | `uret.py --sert` çıkış 0 (26 bölüm, 16 748 satır, 197/197 örnek), `tablo_denetle.py` 0 sorunlu satır |
| `tests/oop_parity`, `SUPER(...)` ve `NEW` argüman sayısı (`oop1053`) | **759/759** kontrol geçti; tam model paketinde (`oop1055`) `oop_parity` **777/777** |
| Tam model paketleri, `oop1055` (P0.2) | **2258/2261** kontrol, 43/46 paket temiz (152 dk). Düşen 3 = taban `0253` ve `bin\uxb.exe` ile aynı AST kusurları: `stable_cells_byref_pointer` (S-540), `ffi_empty_string_is_real` (S-535), `namespace_shared_vars` (S-539); **gerileme yok** |
| Külliyat anlamsal denetimi (`sem`), `SUPER(...)` dalgası | 641 dosya eski/yeni ikiliyle karşılaştırıldı: yeni reddedilenler yalnız bilerek yazılmış olumsuz testler (`neg_super_ctor_*`, `neg_new_args_*`) |
| `tests/declare_siki` (sıkı DECLARE, `oop1061`) | **180/180** kontrol geçti (31 program, altı yol) |
| Külliyat taraması (sıkı DECLARE, `oop1061`) | rutin içeren 927 uXBasic kaynağı `sem` ile tarandı; `UXB_DECLARE_*` ile reddedilen 25 dosyanın dağılımı: 15 kuralın kendi olumsuz testi, `tests/basicCodeTests/13_*` ve `15_*` ailesinden 9 eski test dosyası (hepsi `oop1055`'te zaten başka nedenle reddediliyordu: `unknown symbol: v` / `root`), dondurulmuş `tools/uxotcc_final_release/src/uxotcc.uxb` (zaten `unknown symbol: INPUT` yüzünden derlenmiyordu; S-620). **Gerçek ileri kullanım içeren dört dosyaya `DECLARE` eklendi** (kılavuz örneği `uretilen_komut_tablosu`, `libsx/uxclazz/uxclazz_support.bas`, `tests/task_model/iso_global_recursion.uxb`, `tests/fixtures/memory_exec/basic_mem.bas` + iki üretilmiş kopyası) |
| Kitap örnekleri (`oop1061`, `tools/kitap/ornek_dogrula.py`) | 282 örnek dosyası; çıktı beklentili 250'sinin hepsi AST, MIR ve x64'te geçti (`gsl_hesap_defteri` yük altında AST süre sınırında düştü, tek başına geçti) |
| `tests/dosya_tutamaci` (`FREEFILE`, `FILE_HANDLE`, `oop1065`) | **86/86** kontrol geçti (20 program; AST, MIR, x64, eski AST-x64; JS/WASM tip adı ve açık ret) |
| Altı yolda tek örnek | `uretilen_komut_tablosu` (değiştirilen kitap örneği): AST, MIR, x64, eski AST-x64, JS aynı çıktı; WASM metin kapısını açık iletiyle reddeder (değişmedi) |

**Çalışma ortamı dersleri:** (1) `uxb` her koşuda **çalışma dizinine** `build/<tarih>/` klasörü yazar; çok dosyalı toplu koşuda çalışma dizini olarak dosyanın klasörünü seçmek 1000 klasör / 546 MB artık bıraktı (karantinaya taşındı, silinmedi). (2) FreeBASIC'te `And` kısa devre yapmaz; `x <> -1 And dizi(x)…` kalıbı `AndAlso` olmalıdır. (3) İki `oop_parity` koşucusu aynı anda çalıştırılmaz. (4) Yoklama programlarında sınıf ve değişken adı farklı olmalıdır (`DIM a AS A` reddedilir).

## 7. Karar gerektirenler (varsayılanlar uygulanır)

| No | Soru | Uygulanan varsayılan |
|---|---|---|
| Q1 | `THIS` doğrudan, `ME` sanal (belgelerde 15.09'dan beri) | **Uygulandı** (P0.3, 2026-10-17): anlam Mete'nin kendi tasarım belgesinde yazılı (`UXB OPP SISTEMI TASARIM VE TARTISMALARI.md` satır 110-113 ve 422-427). Mevcut programlarda `THIS.sanalMetot()` artık doğrudan çağırır; külliyat denetiminde yeni reddedilen program çıkmadı |
| Q2 | Tanımsız `DECLARE` derleme hatası | **Uygulandı** (2026-10-17, S-544): `UXB_DECLARE_MISSING_DEFINITION`; `LIB`/`ALIAS`/`CDECL`/`STDCALL` ile işaretli dış C içe aktarmaları muaf. Etki ölçümü: depodaki rutin içeren 927 kaynakta dört dosyaya `DECLARE` eklemek gerekti (bkz. bölüm 6) |
| Q3 | `DELETE x` sonrası `x = NOTHING` | **Uygulandı** (2026-10-17, P0.1): `DELETE` değişkeni `NOTHING` yapar; öbür adlar ölü nesneyi görür (onayınıza sunulur) |
| Q4 | Yapısal arayüz | Hayır (nominal kalsın) |
| Q5 | Türkçe harfli tanımlayıcı | Önerim evet (karar Mete'nin) |
| Q6 | Yaşam döngüsünde gizli sanal `__DESTROY` | **Başka yolla uygulandı:** yeni sanal yuva gerekmedi; her motor nesnenin başlığındaki gerçek sınıftan yıkıcı zincirini zaten türetebiliyordu (MIR yuva sınıfı, native x64 `[vtable-8]` yıkıcı thunk'ı, eski AST-x64 sınıf yıkıcı tablosu, JS/WASM sınıf kaydı, AST çalışma zamanı sınıf araması) |

## 7. 2026-10-17 Codex devralma kanıtı ve kalan sıra

Claude'un son Türkçe ad çalışması tamamlandı; S-579 ve yeni S-626 kapandı. Aynı incelemede WASM sessiz tanımsız çağrı S-545 kapandı. Ayrı ikili `bin/uxb_codex_20261017_tr1.exe`; 140/140 Türkçe kontrolü (111 gerçek çıktı + 29 ret), 180/180 sıkı DECLARE, 57/57 WASM modeli. Claude'un oop1065 tam model raporu diskte tamamlanmış: 2524/2527, 48 paket; yeni adayla tam 49 paket yeniden koşulmuş değildir.

Sıradaki OOP işleri: nesne dizisi S-617; eski AST-x64 arayüz parametresi S-578 ve NAMESPACE/USING S-585; türemiş arayüz MIR S-336; yöntem/kurucu aşırı yükleme P0.4; kurucuda hata sonrası ters temizlik. Ardından plan K ile güncel kılavuz yeniden ölçümü ve çoklu kalıtım B için M0 kabul kapısı. DATA/veri sabitleri için ayrı tasarımın S-326 ve S-568 ön koşulları korunur. Ayrıntılı devir haritası: `CODEX_DEVIR_VE_UYGULAMA_20261017.md`.

## 2026-10-18 Codex devamı
S-578, S-585 ve ortak arayüz sonuç tipi S-627 kaynakta düzeltildi. Ayrı ikili `bin/uxb_codex_20261018_oop1.exe`; 9 program × 6 motor = 54 hedef kontrol, 45 gerçek çıktı + 9 açık hata kontrolü. S-336 ve WASM F64 bu sayıyla kapanmaz. Geniş paket kanıtı `reports/knowledge_20261018/regression/` altında ayrıca izlenir. P0.2'nin kurucu hata temizliği tamamlanmadığından paket bütünüyle kapanmış sayılmaz; P0.1'in nesne dizisi ve bellek geri kazanımı da açıktır.
