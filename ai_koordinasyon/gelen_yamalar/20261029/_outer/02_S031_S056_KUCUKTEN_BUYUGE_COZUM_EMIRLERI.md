# S-031–S-056: Güncel dosyalara bağlı sayısal sırada çözüm emirleri

Bu belge S-030 ana kuyruk sırasını bozmadan uygulayıcıların sonraki işlerini hazırlar. Her satırdaki **uygula** emri güncel kaynağa karşı artımlı değişiklik içindir; eski gözlem yeniden üretilmeden kapatılmış işi değiştirme.

## S-031 — Genel iterator ABI (AÇIK-DENETİM)
- **Kök:** `src/common/iterator_contract.fbs` enum/kind tanımlarıyla sınırlı; `src/semantic/iterator_lowering.fbs` array/collection EACH yollarını özel MIR döngülerine indiriyor. Ortak `MIR_ITER_CREATE/NEXT/CLOSE` sözleşmesi yürütücülerin tamamına bağlanmamış.
- **Uygula:** Önce `IteratorState` için `source handle`, `cursor`, `expected mutation epoch`, `element type`, `owner lifetime`, `close state` semantiğini tek belgeye kilitle. `CREATE` başlangıcı, `NEXT` (value,hasValue), `CLOSE` (idempotent) sözleşmesini MIR registry + JSON + interpreters + native + JS/WASM tüketicilere bağla. Yeni MIR opcodes ancak mevcut kayıtların bunu karşılamadığı kanıtlanırsa oluşturulsun. LIST/DICT/SET, dinamik/statik dizi ve STRING için birbirinden farklı veri okuyucuları aynı iterator interface'ini uygulasın. `MAGIC ITER`, generic `CHAIN/ZIP` sonra bağlanır.
- **Koruma:** `FOR EACH` içinde mutasyonun anlık görüntü/snapshot anlamı mevcut S-038 kabulüyle uyumlu; döngü sonlandırma/THROW sırasında CLOSE zorunlu. S-030 ömür sözleşmesi kapanmadan tasarım uygulanmış sayılmaz.

## S-034 — Step-4 doğrulayıcıları boşa derleniyor (KISMİ)
- **Gözlem:** `src/semantic/mir_verification_gate.fbs` içinde `UXBMIRMandatoryGate()` hâlihazırda builder/storage + `UXBMIRVerifyModule()` çalıştırıyor. `src/mir/verify/mir_verify_{blocks,types,operands,calls,memory,control_flow,target_support}.fbs` özel yordamları ise kullanılmıyor. `src/mir/verify/mir_verify_blocks.fbs` boş bloğu **hata** kabul ederken `src/semantic/mir_verifier.fbs` boş blok için **uyarı** yazıyor. Körlemesine hepsini gate'e eklemek çalışan programları kırabilir.
- **Uygula:** Her özel kontrolü `UXBMIRVerifyModule` mevcut denetimiyle karşılaştır; eşdeğer olanı sil/merkezi fonksiyona delege et, ilave kuralı tek kanonik gate'de uygun aşamada çalıştır. Blank block/terminator politikası ve error/warning derecesi önce belirlenmeli. `mir_registry.fbs` zaten opcode/verify rule kaynağı, ikinci opcode tablosu açma. `--mir-verify` ile her normal compile aynı kuralları kullansın; backend `backend_web_pipeline.fbs` ve `main_program_entry.fbs` iki ayrı fail/pass kararı üretmesin.
- **Kabul:** Boş blok, eksik CALL hedefi, tip uyuşmazlığı, atlama hedefi, sonlandırıcı, fail-closed opcode, JSON import edilmiş MIR; tanı kodu ve fail/pass aynı.

## S-036 — SIZEOF/MEMCOPYD dizi byte semantiği (KISMİ)
- **Kök:** Dizi elemanı fiziksel bellek boyutu/stride ile bildirilen türün `SIZEOF` sonucu ayrı hesaplardan geliyor; parametre `T[]`, managed TYPE ve çok boyutlu dinamik dizi durumlarında değerler uyuşmayabilir.
- **Uygula:** Tek `TypeLayoutStrideOfGlobal`/ArrayView sınır ve stride modelinden byte_span hesapla; taşma denetimli `totalBytes = elementCount * stride`. `MEMCOPYD dst,src,count` sözleşmesindeki `count` birimini (bayt mı hücre mi) kayıttan tekleştir, sürüm semantiği değişirse açık tanı üret. Var olan MemoryRef korumaları devreden çıkarılmasın. AST/MIR/iki native/JS/WASM için aynı geçerli/taşma vektörlerini tanımla.

## S-037/S-038 — OOP ve EACH kalan kapsam (KISMİ)
- **S-037:** `THIS/ME/SUPER`, methodVirtualSlot, `MAGIC_*`, erişim varsayılanı ve CLASS yaşam ömrü kendi test matrisiyle incelensin. 28 Ekim S-105 interface dispatch tamamlanmış; onu yeniden yazma. S-134 managed owner/generation ile bağlı kalanları ayrı raporla.
- **S-038:** LIST/DICT/SET/ARRAY için native ve legacy farklı yetenek kapıları varken “her motor eşit” demek yanlış. S-107 STRING ve çok kaynaklı EACH yolları bağlanmadan S-038 tam kapatılmasın. Iterator planı S-031 ile ortak ama semantik gözlem ayrı.

## S-039/S-040/S-041/S-042/S-043 — Koordinasyon ve kanıt altyapısı
- **S-039:** `SORUN_TAKIP.md` eski ilk etiketi yerine en yeni tarihli alt kapanışa göre durum kaydı üretecek; tarihsel ham FAIL saklanacak.
- **S-040:** coverage/inventory aracında `--src` ile belirtilen kaynak kökünün gerçekten taranan dosyalarla birebir örtüştüğünü garantile. Kök dışında çıktı “covered” sayılmasın.
- **S-041:** interop/FFI doğrulayıcılar aynı `ABI10`, BYREF ve hedef-mimari tablosunu okusun; eski mixed fallback'ın derlenmesi yeni hedefi sessizce geçersizleştirmesin.
- **S-042:** 28 Ekim `runtime/js/common/ux_runtime_core.js` ile `src/codegen/js/runtime/js_runtime_embedded_generated.fbs` eşitliğini sürüm/hash üzerinden otomatik üret; eski açık bulguyu güncel kaynakla yeniden doğrula.
- **S-043:** her S kaydına `ilk_bulgu`, `son_durum`, `kapanış_kanıtı`, `ilgili_s`, `sahip`, `kaynak_commit`, `ret/risk` alanları ekle. S-118 çift kimliği ayrı alias ile uzlaştır, asıl kayıtları silme.

## S-049 — Bellek ve VIRTUAL devamı (ACIK-YAPILIYOR)
- **Uygula:** Alt işlerden hangileri 28 Ekimde kapanmış tek tek ayrılmalı; 64-bit width, struct-array ve VIRTUAL için eski patche değil canlı kaynakta aranmış çağrı yollarına bakılmalı. S-036 ve S-097 önceki onarımlarına mükerrer yama üretme.

## S-052 — Kütüphane API yüzey eksikliği (KISMİ)
- **Uygula:** SDL3/raylib/GSL için API catalog: `manifest entry`, `import symbol`, `ABI`, `return`, `provider`, `target`, `test`, `implemented`, `missing`. DLL yüklenmesi veya smoke testi bütün API tamamlandı anlamına gelmez. Önce high-use semboller ve güvenli eksik-API tanısı; sonrasında 3D/shader ve karmaşık pointer arayüzü.

## S-056 — MemoryRef ömür sözleşmesi (KISMİ)
- **Uygula:** `src/common/memory_ref.fbs` kayıtlı span kesişimi, overflow, lifetime ve owner-generation kontrolünü kullan; native için uintptr bit aritmetiği ve signed/unsigned offset uyumunu tek modele bağla. `PEEK/POKE/MEMCOPY/MEMFILL` ham pointer ve seçmeli sanal alanı ayrı modda çalışabilmeli. Kayıtsız pointer'ın engellenmesi politika tercihi, varsayılan ham adres erişimini sessizce sanal adrese çevirmek değil.
