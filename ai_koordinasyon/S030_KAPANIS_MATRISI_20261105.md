# S-030 — birleşik kapanış ve BSS bağımlılık matrisi

**17 Kasım P11/P12 alt kabulü:** Genel S030 açık. Ortak son aday `codex_p12_20261116` SHA `1c265061...` ile 48 EACH tabanı43doğru/5eski destek açığı; typed yeni30hücre28doğru/2geniş integer web açığı. Ömür alt kabulü9/9: iki native'de normal/EXIT/RETURN/FINALLY/cancel sonrası0owner/0byte, ayrıca MIR-x64 capture/body THROW0/0. Legacy S160-L retleri pozitif destek sayılmadı. Tam model regresyonu başlatıldı; eski4705/4705 yeni adayın sonucu değildir. Kaynak/derleme tek diğer Codex'te, bu sohbet test/kanıt sahibidir. Güncel başvuru [P11/P12 uygulama ve kanıt](../doc/tasarim/UXB_P11_P12_UYGULAMA_VE_CANLI_KANIT_20261116.md); A3 imported/kaçan değer, CLASS/FFI/webworker ve diğer genel kapılar kapanmadı.

**9 Kasım belge uzlaştırması:** Genel S-030 açık. Aşağıdaki 5–6 Kasım etkin görev/aday satırları tarihsel durumdur; en yeni dönüşüm kaynak kaydı Claude s739b/runtime codex15 ve 8 Kasım model logudur. Yeni tek başvuru [dönüşüm, döngü, META ve terminal birleşimi](../docs/tasarim/UXB_BIRLESIK_DIL_GELISIM_KARAR_VE_UYGULAMA_BELGESI_20261109.md) §13–15. DON-03, sonraki S738 kabulüyle kapalı; DON-04..11 ve S030 kalan kapıları açık. Bu tur compiler kaynağı değiştirilmedi veya yeni çalışma testi yapılmadı; tarihli testler yeni koşu sayılmaz.

**6 Kasım güncellemesi:** birleşik aday58/runtime15. S734 pending-value snapshot ömür alt kapısı owner-slot ve frame/task mark-discard ile eklendi:1300tekrar2/2 + özelABI7/7; seçiliCATCH15/15 ve iptal/sahiplik6/6. CSNG ve MIR Boolean→float dar kökleri6/6+6/6 kapandı, dönüşüm regresyonlarıyla68/68. Yeni58 toplam91/91motorhücresi(85normal+6beklenenhata). Önceki56 tam94kabul kendi kimliğiyle korunur. Geniş57 CATCH64/65, MIR gorev_esz90/120sn timeout açık. A3 imported/kaçan değer, B/C/D/E kapıları hâlâ açık; S031'e geçilmedi. Yeni dönüşüm aile denetimi DON-03..11 açıklardır; genelS030 kapatılmadı. Kanıt [son rapor](../reports/type_conversion_20261106/SON_KANIT.md), [kaynaklı aile sözleşmesi](../docs/control/TIP_DONUSUM_AILELERI_20261106.md).

5 Kasım 2026. V2→TUR16→BSS17→S-030/A3 sırası korunur. **Son doğrulanan aday56/runtime14. S-735.1–5 iptal FINALLY alt kapıları kapandı; genel S-030 açık.** Kanıt reports/s030_handoff_20261105/SONUC.md ve manifest.json:94/94 kontrol (89 çalışma+5 eski ret), dört kalan sahiplik farkı0/0. 56 kaynak snapshotı742 dosyayla donduruldu; sonraki canlı JS VAL(S736) değişikliği56 kabulüne dahil değildir. Önceki52 dizi kanıtı kendi kimliğiyle korunur; bu panonun önceki hâli reports/s030_handoff_20261105/S030_KAPANIS_MATRISI_ONCE52.md içinde.

**Etkin sonraki iş:** Claude S-734 iç içe görev istisna bağlamını yeniden üretiyor. Codex S-735 dosya/kanıt kaydını tamamladı. Ortak kaynak sınırları CODEX_CLAUDE_S030_CANLI_20261105.md içinde. Yeni bağımsız S-031'e geçilmedi.

## İç içe planların sırası

1. Ana kayıt S-030 açıkken sonraki bağımsız S-031'e geçilmez. Büyük numaralı alt kökler ancak S-030'un gerçek bağımlılığı olarak birlikte işlenir.
2. TUR16 tamamlandı sayılmaz. Raw radix sınıflandırma ve MIR unsigned→Double yardımcıları ilgili sayı ailesine devredildi; mevcut UInt aynaları nedeniyle her U64 dönüşümü hatalı denmez. TUR16 A–E uzlaştırması ve eski kanıtlar korunur.
3. BSS17 koruma/uzlaştırma → S-030 kaynak ömrü; ardından iterator/MIR/buffer, sayı/tip/dizi/OOP, PP/META, Option/Result/MATCH/değer-WHILE, generic/lambda/stream, görev kapsamları, PIPE/kontrat/query/reactive/effects bağımlılıkları yürür. DeepSeek TUR17–19 tasarımı bu sıranın devamıdır; eski hedefleri silmez.
4. Eski alt kuyruk gerçek SLEEP → DATA/READ/RESTORE label → PALETTE/PAL korunur. DECLARE politikası, C01 BREAK/ELSE, C02 açık limit ve C03 WHILE sonuç kararları değiştirilmez.

## Kök ve kabul kapıları

| Grup | Durum | Gerekli kanıt / açık sınır |
|---|---|---|
| A0 STRING store tahsis atomikliği | Dar doğrulama var, runtime8 | İki gerçek allocator hata yolu; eski owner korunması, fatal tanı ve kilit bırakılması. Bütün runtime OOM değildir |
| A1 DIM ortak STRING tüketimi / S-722 | Dar doğrulama var, compiler34 | Skaler/dizi/TYPE/TYPE-array, gerçek iki worker, NUL/tek indeks. Bütün faulting ifadeler değildir |
| A2 Legacy rutin scalar STRING ömrü / S-723 | Dar kapı doğrulandı, compiler37 | Prologda bir kez başlangıç, normal/RETURN/THROW/cancel ortak epilog, borrowed owner korunması, STRING/F64 result, SECSTACK, tekrarlı DIM |
| A3 İfade geçicisi ve aggregate cleanup | Kısmi; S726/S728/S729/S730 dar kapıları doğrulandı | Native ifade/cancel temizliği, STRING/nested TYPE drop ve sayısal dizi backing blokları geçti. S735.1–5 native cancel FINALLY doğrulandı. FINALLY yeni THROW/S734, kaçan değerler ve imported MIR kesin yaşam analizi açık |
| B CLASS sahibi / pin / generation | Açık | Slot kilidi ve nesne ömrü ayrı; alias/DELETE/slot reuse, tek destructor kazananı, iki worker. Tombstone tek başına yeterli değil |
| C ctor/dtor/STATIC_INIT/kilit hataları | Kısmi, genel açık | Rollback, destructor yeni hatası, nested cleanup ve iptal. Başarılı STATIC yarışı bütün hata yollarını kapatmaz |
| D Dış dünya / FFI | Açık | Retained pointer, async callback, pin/lease, allocator ve library lifecycle. DLL çağrısının çalışması yaşam kabulü değildir |
| E JS/WASM gerçek görev sağlayıcıları | Açık | Gerçek worker, Model D ortak depo, JOIN/hata/iptal; sıradan çağrı veya ret destek kabulü değildir |
| F JSON kontrol byte'ları / S-724 | Dar kapı doğrulandı, compiler37 | Ortak lossless escape, 0x00–1F ve Türkçe roundtrip, başarılı/hatalı AST/MIR/BOTH artifacts |
| G Rapor yaşamı / S-725 | Post-CLI dar kapı doğrulandı, compiler37 | Eski PASS yenilenmeli; yeni girişim kimliği, gerçek FAIL veya açık incomplete. Her erken fatal terminal JSON ve native dış süreç bağları ayrı açık |

## Motor ve üretim hedefi standardı

AST ve MIR yorumlayıcıları sıralı referanslardır; native MIR-x64 ve AST-x64 gerçek OS worker sağlayıcılarıdır. JS GC ve WASM instance-arena politikası, native STRING owner registry ölçümüyle eşitlenmez. Aynı programın değeri/byte çıktısı, yan etki sırası ve açık hata anlamı ortak oracle'a göre ölçülür; RAM mekanizmasının aynı olması gerekmez. Native Windows kanıtı Linux/macOS üretim kanıtı diye genişletilmez.

Her kayıt motor, üretim hedefi, kullanılan compiler/runtime/host hash'i, faz, kaynak, beklenen/gerçek çıktı, exit ve varsa JSON tanısını taşır. Parser kabulü çalışma desteği değildir. Beklenen ret ve yakalanmayan hata, olumlu çalışma sayısından ayrılır. Legacy S-160-L/S-167-L/S-159-L kapıları açık özellik farkıdır; kapıyı teste yazarak parite sağlandı denmez. Native fatal stderr+exit ile compiler sidecar JSON'u aynı kanal değildir; bağlantı yapılmadıkça yapılmış sayılmaz.

`RUNNING` veya `completion_recorded=false`, başarılı tamamlanma değildir. Bir dosyanın bulunması taze rapor olduğunu kanıtlamaz. Yazma başarısızlığı stderr ve nonzero exit ile görünür olmalıdır. JSON kontrol byte'ı `?` ile kaybedilemez; standart JSON escape'i ile geri okunabilmelidir.

## Alt ajan uyarılarının karşılığı

- Yerel STRING cleanup eksikliği: mevcut runtime store/release/temp ABI'siyle epilog imalatına alındı.
- SECSTACK önce pointer silerse leak olur: release→wipe sırası zorunlu.
- STRING/F64 sonuçları ve incoming arg registerları korunmalı: NUL, recursive BYVAL, implicit sonuç, gölgeleme ve SECSTACK testleri eklendi.
- Tekrarlı DIM memset owner kaybettirir: ayrıca gerçek 100 tur kabulü; dizi temizliği ayrı.
- CATCH'te bütün yereller bırakılmaz; THROW payload kopyalanmadan geçici bırakılmaz. Bu yüzden henüz genel expression-scope unwind kapanışı yok.
- UInt alan aynaları ve lexer kanonikleştirmesi korunur; eski numeric helper eksikleri tüm dil bozukmuş gibi sunulmaz.
- JSON PASS derleme başarısı olabilir; çalışma başarısı diye sunulmaz. Eski PASS'in başarısız girişimden sonra kalması ayrı gerçek köktür.

## Kapanış kuralı

S-030 yalnız A–G'nin bütün zorunlu olumlu/hata/iptal/ömür hedefleri kanıtlandığında kapanır. Bir hücre ancak kod yolu, gerçek test ve kanıt dosyası birlikte mevcutsa kapanır. Karşılaştırmalı başarısız eski çıktılar korunur. Tek bir paket PASS, tüm komutlar/tüm platformlar için genel sertifika değildir. Sonuç bölümü ve makine-okur manifest bu imalatın sonunda güncellenir.


## Son kabul — 5 Kasım

S723.1–4 scalar frame/call-text/result/tekrarDIM kapıları kapandı; S724 byte kaçışı kapandı; S725 post-CLI stale PASS ve interpreter terminal FAIL dar kapısı kapandı. Final37 sahiplik14/14 (13çalışma+1eski ret), altı motor STRING42/42 (41çalışma+1eski ret), NUL36/36; JSONbyte69/69 ve lifecycle69/69 kontrol. Ara35 native OOP282/282 ve expression30/30 final37 kabulü diye sayılmaz. Genel S030, A3–E ve Gnin kalan terminal/harici runtime kapsamları açıktır. Kod/manifest/ham sonuçlar [SONUC](../reports/bss17_s030_cleanup/SONUC.md) ve manifest.json içindedir.


## Şu an nerede? — STRING odağı / compiler38

BSS17 → S030 → A3 içindeyiz; S031'e veya başka dil özelliğine geçilmedi. S726.1 başarısız ifadenin özel STRING kopyaları native hata kenarında bırakılır. S726.2 helper içi iptal native caller zincirine yayılıp her frame'in owner temizliğinden geçer. Son38:24/24(21olumlu+3eski ret), mevcut ifade30/30(29olumlu+1ret). Büyük CATCH geçicisi byte farkı8192→0; nestedcancel eski MIRtimeout/legacyAFTER-CANCEL→iki native0/0veCANCELLED. Nested RETURN-FINALLY NUL sonucu AST/MIR/MIR-x64/JS/WASM'da doğru; legacy mevcutS160Lret.

Bu tracingGC değil mevcut sahiplik/bırakma düzenidir. Başka statement'ta canlı sonuç ve metadata0 tahminle serbest bırakılmaz; function-exit güvenlik temizliği sürer. Array/TYPEdrop, cancelFINALLY kullanıcı akışı, CLASS/FFI ve webworker açık. Detay: [S726raporu](../reports/bss17_s030_expression/SONUC.md), makinekanıtı manifest.json.


## Son durum — compiler49 / runtime12, S728/S729

S-030/A3 içinde kalındı. Mevcut layout/store/release/temp ile owned STRING dizisi ve nested TYPE alanları bırakılıyor; borrowed parametre/hidden ABI slotları korunuyor. Tekrarlı DIM önce drop eder. REDIM PRESERVE owner hücre adresini yeni blokta aynı mantıksal indis/alan konumuna taşır; daraltma/non-preserve/boş DIM eski sahipliği bırakır. Dizi bloğunu ayıran runtime modülü bırakır. Yeni tracingGC veya dil yüzeyi yok. Son compiler49/runtime12: sahiplik38/38 (34olumlu+4eski S160Lret), depo40/40, altı motor ömür42/42 (41olumlu+1S159Lret), dizi parametre67/67 (olumlu+beklenen hata), runtime span20/20. Önceki JSON46=69/69 ve OOP44=282/282 tarihsel kimliklerdir;49da tekrarlanmış sayılmaz. Başlangıç owned local native3/18 ve6/36, tekrarlı DIM198/1188 ve297/1782, REDIM4/28, boş DIM198/1386 kayıt/bayt farkları son49da0/0. Bu registry payload+NUL metriğidir; toplam RAM/hız ölçümü değildir. S728.1–3 ve S729.1–3 dar kapıları doğrulandı; genelS030 açık. Kaçan/dizi dönüşü/kopya ömrü, cancel kullanıcıFINALLY, importedMIR kesin yaşam, CLASS/UNION/FFI/webworker ve S727 açık. Günlük launcher33/runtime7 korunur;49/runtime12 ayrı aday ve birlikte seçilmelidir. Kaynak snapshotı son49 ile aynı; hashler ve gerçek komut/çıktı/exit kanıtları reports/bss17_s030_aggregate/manifest.json. Ayrıntı reports/bss17_s030_aggregate/SONUC.md; canlı pano S030_KAPANIS_MATRISI_20261105.md. S031e geçilmedi; V2→TUR16→BSS17 ve eski alt sıra korunur.

[Son imalat raporu](../reports/bss17_s030_aggregate/SONUC.md) · [Makine kanıtı](../reports/bss17_s030_aggregate/manifest.json). Eski compiler38 bölümü tarihsel kabul kaydıdır; son durum bu bölümdür.


## 2026-11-05 — Son51: S-030/A3 kabulü ve S-227 açık ret koruması

Son izole aday compiler51/runtime12. Owned STRING dizi/TYPE ve tekrar DIM/REDIM temizliği son adayda38/38 kontrol geçti:34 gerçek çalışma,4 mevcut legacy ret. S-728.1–3 ve S-729.1–3 dar kapıları doğrulandı. Eski V2 S-227, kaçan kayıt sonucu incelemesinde aynı sessiz sıfırlarla yeniden üretildi; yeni issue açılmadı. Gerçek kayıt dönüşü desteği açık kalırken ortak semantic ret uygulandı. Ayrı kapı12/12:altı gerçek skaler sonuç programı ve altı açık ret. Ana model koşucusuna record_return_gate eklendi ve12/12 geçti; aynı kontrollerdir. Strict JSON semantic hatası source5:26/known=true verir; LIBTYPE, CLASS reference ve dışABI örnekleri üç olumlu semantic kabul aldı. Bu üçü runtime yürütmesi sayılmaz.

Önceki49 depo40/40, ömür42/42 ve dizi parametresi67/67 ayrı tarihsel kanıtlardır. Compiler50 ömür ilk41/42de MIR60s timeout, tek hücre180s tekrar1/1 doğru; ham hata ve çıktı korundu, performans nedeni kesin sınıflandırılmadı. Aynı50 sahiplik38/38 geçti. Son51 kaynak snapshotı değişmedi. Günlük launcher33/runtime7 korunur; aday51 ile runtime12 birlikte açıkça seçilir. Genel S-030, gerçek kayıt/kaçan dizi dönüşü, cancel kullanıcı FINALLY, CLASS/UNION/FFI/webworker ve S727 açıktır. S031e geçilmedi. Kanıt reports/bss17_s030_aggregate/SONUC.md, S227_EK.md ve manifest.json; canlı pano S030_KAPANIS_MATRISI_20261105.md.


## 2026-11-05 — S-030/A3 sayısal dizi blokları doğrulandı (compiler52)

S-030un bellek ömrü planında kalındı; bağımsız özellik imalatına geçilmedi. STRING tamponu sayacı metinsiz dizi bloğunu ölçmüyordu. Aynı test probeuyla eski51de normal çağrı201blok/105728bayt, THROW100blok/102400bayt, iptal MIR2blok/2176bayt ve legacy1blok/2048bayt kaldığı ölçüldü. İki native codegen epilogu düzeltildi: STRING hücresi varsa önce bırakılır; owned sayısal dizi bloğu hücre sayısı0 olsa da runtimeın mevcut release yolunda bırakılır. Borrowed parametreler ve dönüş kayıtları korunur. Üretim runtime12 kaynak/ABI/DLL değişmedi; tracingGC eklenmedi.

Son52/runtime12: yeni paket16/16 (15olumlu+1eski legacyret), özyineleme2/2, önceki STRING38/38 (34olumlu+4ret), dizi parametresi67/67 karışık kontrol, native CLASS-array regresyon24/24 (16olumlu+8beklenen hata). Üretim runtimeıyla aynı değer örneği altı motorda6/6; ayrı6özellik sayılmaz. Ölçülen kalan dizi blok/bayt farkı0/0. Bu RSS veya tüm allocatorlar için RAM ölçümü değildir. Kaynak snapshotı ve runtime12 kimliği korundu; günlük launcher33/runtime7 değiştirilmedi. Ortak kök S-730 alt kaydında normal/borrowed/özyineleme/hata/çalışan iptal kapıları kapandı. Genel S-030 açık; iptal sırasında kullanıcı FINALLY akışı, kalan kaçan değer/ömür ve CLASS/FFI/webworker kapıları yerinde durur. Bu tur S227ye veya S031e yeni kod yazılmadı.

Kanıt: reports/bss17_s030_frame_arrays/SONUC.md ve manifest.json. Güncel pano: S030_KAPANIS_MATRISI_20261105.md; kasada CANLI-ILERLEME.md.

[Son imalat raporu](../reports/bss17_s030_frame_arrays/SONUC.md).


## 17 Kasım — CL01 gate açıkken ikinci aday STRING alt kabulü

`ec001da9ee4fc1adfd28c4852a6c83e4a0e0efb09d97b87e44431c5a91cfbfd1` ile RETURN+FINALLY, plain exits ve gerçek scoped cancel iki native'de6/6; capture failure, string exits ve local unwind MIR-x64'te3/3 geçti. Toplam9/9, her ölçülen owned STRING count/bytes farkı0/0. İlk1F2287 adayında bu gruptaki üç hücre yanlış OBJECT çıkarımıyla semantic ret veriyordu; builtin STRING imzası düzeltildi, test kaynağı/oracle değiştirilmedi. Bu yeni sonuç ortak atama gate'ini atlamadan alınmıştır.

Ham kayıtlar `build/cl01_second_owner_ec001d_20261117/results.json` ve `build/cl01_second_owner_throw_ec001d_20261117/results.json`; production DLL yerine yalnız test-only ownership probe kullanıldı, EXE yanındaki DLL SHA eşleşmesi zorunluydu. Genel heap/CLASS/dtor fault/FFI lease veya bütün S030 kapanmadı. S135 kapsam30/30, retJSON78/78; ordinary STRING constructor concat WASM açık ve üçüncü aday bekleniyor. Ana kanıt raporu `doc/tasarim/UXB_P11_P12_UYGULAMA_VE_CANLI_KANIT_20261116.md` §13.


## 17 Kasım 2026 — P13-a targeted cleanup alt kapısı kapandı; genel S-030 açık
P13-a `stmtSeq=0` native MIR hata-kenarı erken STRING temizliği attempt2 ile doğrulandı: pozitif ve zero-metadata varyantında CATCH owner/payload farkı0/0; canlı NUL ve FINALLY RETURN doğru; frame çıkışı0/0. Attempt1'deki 8192 bayt payload farkı düzeltmeyle sıfırlandı. Ham/final kanıt ve test-only kapsamı `doc/tasarim/UXB_EACH_20261116_KANIT/P13A_TARGETED_SONUC_20261117.md`; ham SHA `ea586938c6f574f56f555e0a1fef382de97375acbdf0835c4cdc56c8d1714041`, final identity SHA `d5f1e4fde7365ed65838a2eee5e73112a05ab248e82d8e7be5ccc7fd741f7287`.
Kapanış yalnız normal MIRBuild CFG'li native MIR emitter ve korunan diğer metadata içindir; production CLI/full72, arbitrary/imported MIR, eksik successor metadata, tüm motorlar veya genel S-030 değildir. P13/A02'nin A3/B/C/D/E/S227 kapıları açık kaldığından A03 eski terminal kuyruğuna geçilmez. Sıradaki iş: canlı S-030 issue/matrisinde en dar açık kapıyı seçip aynı test ve tek-build sahibi düzeniyle ilerlemek.


### 17 Kasım 2026 — S-227 kaynak tabanlı sonraki kapı
P13-a dar kabulü kapalı; ana S-030/P13 açık. Sonraki aday A3/S-227'dir. Canlı semantic kapı kullanıcı TYPE sonucunu açıkça reddediyor; bu ret sessiz sıfırları önler. Mevcut MIR managed return hazırlığı descriptor'lı library type provider'larına bağlı, AST `ExecValue` inline TYPE value taşımaz. S-227'yi açmak için owner-aware aggregate copy/drop, partial-copy rollback, caller/callee result carrier ve bütün hedeflerde aynı gözlenebilir değer gerekir. Bunlar kurulmadan semantic guard kaldırılmayacak. Ana planın S-227 kaynak gerçekliği bölümünde katman sırası ve kabul sınırları yer alır. S-030 kapsamı kapatılmış değildir.



### S-734(a) kaynak/kanıt uzlaştırması — 17 Kasım 2026
Thread-local exception slots iç içe scheduler kullanımı sırasında `run_task` içindeki ExcSnapshot suspend/resume ile kapsanıyor. Worker kuyruğu ve waiter-help iki çağrı yolu da bu ortak wrapper'dan geçiyor; nested task dış bağlamı kaybetmiyor. `gorev_ic_ice.uxb` için s732f 707 hatası, s732g sonrası AST/MIR/x64 507 kaydı ve s732m task/exceptions testleri mevcut. Bu yüzden ekstra current_task_key tablosu veya yeni runtime ABI önerisi reddedildi/gereksiz; bu karar genel S030 kapıları için kanıt oluşturmaz. Eski S734(a) open paragraph tarihsel; current status this update.


### 2026-11-18 — S-227 ABI kararı
Caller-allocated hidden result slot onaylandı; dış C/FFI ABI etkilenmez. Önceden bekleyen target ABI seçimi çözüldü. S-227 hâlâ açık: kod/parity kabulü yok. Semantic guard korunuyor; sıradaki kod adımı ortak MIR metadata ve backend bridge envanterine göre sözleşmeyi uygulamak. Tek doğrulama sahibi derleme/test yapacak.

### P13-b — üretim düzeltmesi doğrulamaya devredildi (18 Kasım 2026)
Tek sınıflı destructor-THROW baseline kanıtı: `build/p13b_dtor_889360_20261118/results.json` SHA256 `8f5de966e2b473247b7b89a341a533a2b5356fbea8eb3f68b60ee504a0be7477`; fixture SHA256 `cbcdb2cd0dc62dc25ed03636534c53eb36023ff3886c9784ba81f376b0708cd6`. AST geçti; MIR/MIR-x64/WASM post-DELETE satırını yanlış çalıştırdı; JS runtime error 7 ile durdu; legacy AST-x64 S-160-L açık reddi.
Codex yaması: `MIRExcIsUserCall` DELETE_OBJECT'i kapsar; emitted target clear exception branch kontrolünden önce yürür; AST/interpreter hatada object+target finalization yapar; JS deletion flags `finally` ile temizlenir. Sınıf zincirinin sırası/değeri değişmedi. Test sahibi current-source snapshot hash'leyip bir CLI adayı derleyecek; P13-b pozitif, hedef NOTHING, alias erişim tanısı ve P13-a cancel/return/goto regresyonlarını aynı adayda ölçmesi istendi. Bu bir test sonucu değildir. S-030 açık.
