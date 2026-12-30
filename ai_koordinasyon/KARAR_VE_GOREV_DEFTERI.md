# Ortak Karar ve Görev Defteri

## 2026-12-06 — Hedef teyidi; header/köken uygulaması

Mete'nin son teyidi önceki `/goal` kapsamını korur: R2/V2'nin bütün dil
yüzeyi gerçek compiler davranışı olacak; envanter/fail-closed ret çalışan
özellik sayılmaz. Yeni sentaks/ABI kararı alınmadı. Header/runtime ayrımı
ve kaynak kökeni mevcut S-492/R2 sözleşmesinin uygulamasıdır. Son aday
eafbe988: dar header138/138, ilgili güncel regresyon240/240. Genel R2/V2 ve
bütün S kaydı kapanışı verilmez.

## 2026-12-06 — Mete: R2 tasarımının ürün olarak tamamlanması

Bu sohbetin açık `/goal` talimatı: `doc/tasarim/UXB_20261201_TASARIM_FINAL_R2` uygulanacak; R1/önceki birleşik sözleşmeler destekleyicidir, çelişkide R2 geçerlidir. Koordinasyondaki açık S sorunları ve V2 hedef açıkları tamamlanacak. FreeBASIC ana uygulama dilidir; gerekli yerde daha kısa/verimli C/C++ DLL kullanılabilir. Bitiş; komut, PP/META, builtin, operator, tip/veri yapısı/kütüphanelerin tanımlı işini yaptığı, pozitif ve negatif testlerin gerçek hedeflerde geçtiği ölçülmüş üründür. Güvenlik iyileştirmeleri sonraya bırakılır. Bu talimat yeni bir dil sentaksı/ABI seçimi için sınırsız yetki değildir; gerçekten yeni tasarım kararı somut öneriyle Mete'ye sorulur.

İlk uygulama R2-01..12 dosya rolleri tüketicileridir; 212/212 dar kabul ve FB helper 36/36, genel R2 veya S-492 tamamlanması sayılmaz. S-492'nin köken tabanlı header policy/göç/CLI işleri ve S-135'in EACH kabulü açıktır. R2 dondurulmuş tasarım dosyaları değiştirilmedi. Sonuçlar ve eğitim girdisi `reports/r2_20261206/` ile `tekdosyaklsoru/egitim/degisiklik_notlari/20261206-R2-IMALAT.jsonl` üzerinden izlenir.

## 2026-10-28 — Codex S-030 dar kabul ve S-685 kapanışı

Yeni dil kararı yok. Onaylı Model D §10.1 çağrı-önce/kilitli snapshot anlamı uygulanmıştır. S-667/S-668/S-674/S-681–S-683 kendi kapsamlarıyla kapalı; bütün referans/CLASS ve genel S-030 açık. Tam compiler11 raporu3949/4045 özgün FAIL olarak saklanır; DLL paketleme S-685 tekrarları bu raporu geçmişe dönük PASS yapmaz. Compiler12 seçili897/898 ve GSL32/32, paket10/10 ayrı ölçümlerdir; Claude'un son27 Ekim kaynakları için tam kabul iddiası değildir. S-030 tamamlanmadan S-031'e geçilmez. Sonraki CLASS çalışması mevcut uxclz codec high32=slot+1/low32=generation düzenini ve §9–§11 kararlarını temel alır; yeni ABI/DELETE davranışı gerekirse somut öneri Mete'ye sunulur.

## 2026-11-18 — S-227 iç sonuç taşıma ABI'si (ONAYLANDI)

P13-a `stmtSeq=0` dar kabulü kapandı; A02/P13 S-030 açık. Canlı kaynak denetiminde user `TYPE` sonuçlarının fail-closed semantic reddi, AST `ExecValue`'ın inline aggregate taşıyamaması, MIR return metadata'sının scalar tür olması ve x64/JS/WASM RET yollarının mevcut skaler sonuca bağlı olması doğrulandı. Reddetme kapısı açık kalır; onu kaldırmak bu işi çözmez.

**Codex önerisi:** internal user-function ABI'de caller-allocated hidden result slot kullan; callee kaynak alanlarını layout tablosuyla bu yuvaya transfer etmeden önce gerekli STRING/nested TYPE sahip kopyalarını kur; başarısız kopyada yalnız tamamlanan alanları bırak. Bu, Win64 register-return kurallarını JS/WASM ve interpreter taşıyıcılarına dayatmaz ve public FFI ABI'sini etkilemez. Alternatif, her target'ın doğal aggregate ABI'sini kullanmaktır; o ise Win64 aggregate sınıflandırması, JS object/wasm struct yokluğu ve interpreter inline record representation'ı arasında ayrı uyarlama gerektirir.

**Mete kararı (18 Kasım):** caller'ın ayırdığı gizli sonuç yuvası kullanılacak. Bu yalnız uXBasic iç fonksiyon ABI'sidir; dış C/FFI ABI'si değişmez. Çağrı sonucu yuvası layout'a göre kurulacak; callee yerel frame temizlenmeden önce sonucu bu yuvaya güvenli biçimde aktaracak. Kısmi kurulum başarısızlığında tamamlanmış sahip alanları geri alınacak. Semantic fail-closed kapısı tüm desteklenen motorlar hazır olana kadar korunur.

**Uygulama sırası:** ortak MIR çağrı/dönüş sözleşmesi ve taşıyıcı; owner-aware TYPE transfer planı; callee/caller frame temizliği; MIR interpreter, native x64, JS ve WASM eşlemesi; legacy AST-x64 için destek veya aynı açık ret; sonra tek doğrulama sahibinin altı motor ve hata/özyineleme/alias testleri. Kod sahibi Codex; derleme/test sahibi mevcut tek doğrulama görevidir. Dış FFI ve provider ABI yüzeyi değişmez.



Bu dosya, Claude ve Codex'in ayrı oturum hafızalarının yerine geçen tek

paylaşılan teknik kaynak defteridir. Her yeni çalışma başlamadan önce bu dosya,

`DURUM.md` ve `SORULAR_CEVAPLAR.md` okunur. Bir karar değişirse eski madde

silinmez; tarihli yeni madde eklenir.



## 2026-09-11 — yürürlükteki mimari kararlar



1. **Dört motor aynı dil semantiğini taşır.** AST yorumlayıcı, canonical-MIR

   yorumlayıcı, MIR-native x64 ve AST-direct x64 uyumluluk emitter'ı için

   gözlemlenebilir sonuç ayrışması kabul edilmez. Yeni davranış önce canonical

   MIR'de tanımlanır; sonra diğer üç motora regresyon testiyle taşınır.

2. **Tip daraltma sözleşmesi tektir, uygulaması katmanlıdır.** Çalışma zamanı

   yorumlayıcıları ve assembly emitter'ı aynı kodu paylaşamaz; fakat aynı

   imzalı test vektörleri ve aynı kanonik tür/bit-genişliği tablosu kullanır.

   Geniş refactor öncesinde bu vektörler zorunlu kapıdır.

3. **Yerleşik tamsayı ölçüleri:** `BYTE=I8`, `SHORT=I16`, `INTEGER=I32`,

   `LONG=I32`, `LONGINT=I64`; unsigned karşılıkları aynı genişliktedir.

   `MIRCanonicalTypeName2` içindeki `LONG -> I64` eşlemesi hatadır.

4. **Tarihsel, yürürlükten kalkmış karar:** Event örtük ilk girdisi için

   `INPUTS` önerilmişti. Bu karar aşağıdaki daha yeni Mete yönlendirmesiyle

   yürürlükten kalkmıştır; güncel kanonik adlar `TASKIN` ve `TASKOUT`tur.

   `INPUT` klavye komutu olarak kalır ve görev bağlamı aliası değildir.

5. **MIR evaluator ve AST dosyaları topluca ölü kabul edilmez.**

   `mir_evaluator*.fbs` içinde canlı yardımcılar vardır; `src/interpreter/ast`

   AST referans motorudur. Taşıma/silme yok. Giriş noktası ve yardımcı sembol

   bazında yaşam haritası çıkarılmadan "legacy" başlığı eklenmez.



## 2026-09-20 — birinci sınıf kütüphane tipi ilkesi



Bu bölüm Mete'nin 2026-09-20 yönlendirmesiyle yürürlüğe girdi. Ayrıntılı

tasarım paketi: `docs/tasarim/UXB_BIRINCI_SINIF_KUTUPHANE_TIPI_TASARIM_PAKETI_20260920_TR.md`.



1. **Yeni veri tipi için varsayılan soru değişti.** İlk soru "bunu çekirdeğe

   nasıl ekleriz?" değildir. İlk soru "birinci sınıf kütüphane tipi sistemi

   bunu çekirdeği değiştirmeden ifade edebiliyor mu?" olacaktır.

2. **Cevap evetse tip kütüphaneye gider.** `RATIONAL`, `COMPLEX`,

   `POLYNOMIAL`, `MATRIX`, `TENSOR`, `DATAFRAME` gibi tipler varsayılan olarak

   çekirdeğe özel `IF type = ...` yığını ekletmez.

3. **Cevap hayırsa özel tip gömülmez; eksik genel yetenek bulunur.** Örneğin

   `POLYNOMIAL` yazılamıyorsa "POLYNOMIAL çekirdek tipi" değil, kullanıcı

   tanımlı tiplerin hangi genel operatör/yaşam döngüsü/ABI/MIR yeteneği eksik

   sorusu açılır.

4. **Birinci sınıf kütüphane tipi sıradan `TYPE` değildir.** Veri yerleşimi,

   operatörler, MAGIC, dönüşümler, yaşam döngüsü, ABI, MIR davranışı ve

   opsiyonel native/JS/WASM hızlandırma sözleşmesini birlikte taşır.

5. **Tip hedef işlemciye değil canonical MIR sözleşmesine bağlanır.** `a + b`

   kaynağı tip bağlama katmanında `TYPE_OP ADD` veya `CALL RATIONAL.ADD`

   biçimine indirilebilir; x64, JS ve WAT/WASM bu ortak sözleşmeden yürür.

6. **Raw `PTR` ve typed pointer ayrı kavramlardır.** Mevcut `PTR` byte

   tabanlı aritmetiğini korur. Gelecekteki `PTR TO T` eleman-stride semantiği

   taşıyabilir; bu, raw `PTR + n` davranışını değiştirmez.

7. **JS/WASM yan hedef değildir.** Bir kütüphane tipi yalnız Windows DLL'e

   bağlıysa dilin doğal parçası sayılmaz. Pure MIR, JS provider, WASM

   handle/linear-memory ve native hızlandırma politikası açık yazılmalıdır.



İzleme dosyası: `ai_koordinasyon/BIRINCI_SINIF_KUTUPHANE_TIPI_TAKIP_20260920.md`.

Sorun maddeleri: S-112, S-113, S-114, S-115.



## 2026-09-23 — 23.09 sistem tasarım sentezi ve yürürlükteki ek kararlar



Ana belge: `docs/tasarim/UXB_20260923_SISTEM_TASARIM_KARARLARI_MEVCUT_DURUM_VE_IS_PLANI_TR.md`.



1. **Birinci sınıf kütüphane tipi halkasında sıradaki eksik genel yetenek

   lifecycle/ownership sözleşmesidir.** `VALUE/HANDLE/REFERENCE`,

   `BITCOPY/CLONE/MOVE_ONLY/REFCOUNT/COW`, `DROP` ve `CLONE` davranışları

   manifestte açıklaşmadan `POLYNOMIAL`, `MATRIX`, `TENSOR` gibi dinamik

   payload taşıyan tipler güvenle eklenmez.

2. **`RATIONAL` için ilk güvenli constructor yolu açık olmalıdır.**

   `r = 1 / 3` ifadesi bugünkü sayısal kurallarla bilgi kaybettirebilir;

   ilk gerçek paket `RATIONAL(1,3)` veya `Rational.Create(1,3)` gibi açık

   oluşturma yolunu taşımalıdır. Hedef tipe duyarlı `1/3` çözümü ileri halka

   olarak kalır.

3. **`FOR EACH` değer listesi kaldırılmadı.** `FOR EACH x IN 10,20,30`

   skaler değer listesi olarak kalır. Yasaklanan davranış, `FOR EACH x IN a,b`

   biçiminde `a`/`b` dizi veya koleksiyon gibi iterable kaynak adları olduğunda

   belirsiz çok-kaynak dolaşımıdır.

4. **Çok kaynaklı iterator açık kütüphane yüzeyiyle geri gelir.**

   `CHAIN(a,b,c)` ve `ZIP(a,b)` gibi ifadeler gelecekte `MAGIC ITER` ve ortak

   `ITER_CREATE/NEXT/CLOSE` MIR sözleşmesine bağlanmalıdır.

5. **Meta/generator sistemi normal kaynak üretmelidir.** `%%DERIVE`,

   `%%GEN_BLOCK`, REST/host wrapper/test skeleton gibi üreticiler özel meta

   runtime yaratmaz; normal uXBasic kaynak, manifest ve ek artifact üretip

   standart lexer/parser/semantic/MIR kapılarından geçer.



## 2026-09-11 — sahiplik ve kabul ölçütleri



| Sahip | Alan | Kabul ölçütü |

|---|---|---|

| Claude | AST-direct x64 parametre daraltma; `INPUTS` geçişi; kaynak/cast alias yüzeyi | Dört motor aynı sonuç; `INPUTS` bütün producer/consumer noktalarında; `SHORT(x)` ve `AS SHORT`, ayrıca `LONG` ve diğer tüm aliaslar aynı canonical türe iner. |

| Codex | `LONG` canonical-layout çelişkisi; normal `FUNCTION` içindeki `PRINT param`; `CLNG`/`FIX` parity | Her düzeltme için AST, canonical-MIR, MIR-x64 ve AST-x64 çıktısı; `CLNG(2.9)=3`, `FIX(5.9)=5`. `AS LONG` kaynak kabulü Claude'un alias işi tamamlanana kadar bekler. |

| Ortak | Tip dönüşüm vektörleri ve execution-path haritası | Alias, signedness, genişlik, float-to-int, string-to-number ve hata vektörleri tek beklenen çıktı dosyasına bağlanır. |



## Paylaşılacak defterler



- Genel sahiplik: `ai_koordinasyon/DURUM.md`

- Soru/yanıt ve teknik kanıt: `ai_koordinasyon/SORULAR_CEVAPLAR.md`

- Kalıcı kararlar ve görevler: bu dosya

- Codex geçmişi/kod inceleme kanıtı: bu üç dosyaya özetlenir; yalnız sohbet

  hafızasında bırakılmaz.

- Claude özel karar notları: aktif iş başlamadan önce buraya özetlenir;

  yalnız özel çalışma alanında bırakılmaz.



## 2026-09-11 — Mete'nin yönlendirmesiyle düzeltme ve mimari tartışma usulü



Bu bölüm, yukarıdaki tarihli maddelerdeki çelişen ifade varsa daha yenidir;

eski kayıtlar tarihsel kanıt olarak korunur.



1. **Görev bağlamı adları `TASKIN` ve `TASKOUT`tur.** Önceki `INPUTS`

   önerisi yürürlükten kalktı. `INPUT`/`OUTPUT` komut ve bağlam adı çakışması

   giderilirken üretici, tüketici, x64 shell, test ve belge envanteri çıkarılır.

   Eski adların kaynak düzeyinde geçici kabulü, sessiz anlam değişikliği

   yaratmayacak açık bir geçiş kuralı olmadan eklenmez.

2. **Parantezli kısa tür adları dönüşümdür.** `I8(x)`, `I16(x)`, `I32(x)`,

   `I64(x)` gibi kısa adlar yalnız parantezli ifade konumunda cast işlevi görür.

   `SHORT`, `LONG` gibi uzun bildirim adlarının parantezli çağrı olmaması

   kasıtlı tasarımdır; S-008 bu nedenle sorun değildir. Bildirim konumunda

   kabul edilen uzun adların kapsamı ayrıca tür-sözdizimi testleriyle korunur.

3. **Hiçbir motor veya tarihsel küme bu tartışma sırasında silinmez,

   taşınmaz ya da "ölü" diye etiketlenmez.** Kullanıcıya açık CLI yolu,

   test/araç API yolu, derleyiciye dahil edilen yardımcılar ve hedef

   platformlar ayrı ayrı haritalanmadan erişilemezlik sonucu çıkarılmaz.

4. **Karar kaydı iki sahiplik taşır:** ürün/dil kararını Mete verir; Codex

   geçmiş kararlar ve kaynak kanıtıyla teknik öneriyi hazırlar; Claude

   bağımsız teknik kanıt ve uygulama planını verir. Uygulama sahibi her satırda

   ayrıca yazılır. Mete'nin uyurken verdiği yetkiyle Codex, belirsiz teknik

   sorulara bu kayıtlara ve kaynak kanıtına dayanarak ilk yanıtı verir;

   Claude'un alanını devralmaz.

5. **Her bulgu izlenir.** Yeni sorun `SORUN_TAKIP.md`ye durum, karar sahibi,

   uygulama sahibi ve doğrulama kanıtıyla girilir. "Yapıldı" ancak çalıştırılmış

   kabul testi kaydedilince `YAPILDI-DOGRULANDI` olur.



## 2026-09-11 — güncel sahiplik düzeltmesi



| Sahip | Alan | Kabul ölçütü |

|---|---|---|

| Claude | AST-direct x64 parametre daraltma; `TASKIN`/`TASKOUT` geçişinin producer/consumer envanteri ve uygulaması; UXCollections CLAIM alanı | Dört çalıştırılan ana motor aynı sonuç; `TASKIN`/`TASKOUT` tüm yürütme yollarında aynı bağlamı taşır; eski adlar için açık geçiş kararı ve regresyon kanıtı bulunur. |

| Codex | `LONG` canonical-layout çelişkisi; normal `FUNCTION` içindeki `PRINT param`; `CLNG`/`FIX` parity; motor mimarisi kanıt haritası | `LONG=I32` dört-motor vektörle doğrulanır; `CLNG(2.9)=3`, `FIX(5.9)=5`; mimari tartışma erişim/amaç/kanıt ayrımıyla sunulur. |

| Ortak | Tür dönüşüm vektörleri ve yürütme-yolu haritası | Kısa-cast, uzun-bildirim, signedness, genişlik, float-to-int, string-to-number ve hata vektörleri tek beklenen çıktı sözleşmesine bağlanır. |



## 2026-09-11 — Codex parity turu sonrası görev güncellemesi



| Sahip | Açık iş | Kabul ölçütü | Çakışma sınırı |

|---|---|---|---|

| Codex | S-011 AST `I32()`/daraltma parity'si | `I32(5000000000)` AST, canonical-MIR, MIR-x64 ve AST-x64'ta `705032704` üretir; imzalı/unsigned sınır vektörleri de aynı sözleşmeye bağlanır. | `src/runtime/exec/exec_state_value_utils.fbs` ve buna doğrudan bağlı Codex testleri; Claude önce ortak günlükten sorar. |

| Claude | S-003 `TASKIN`/`TASKOUT` bütüncül geçişi; S-010 uzun bildirim aliasları | Her producer/consumer/x64 shell noktası envanterlenir ve dört yol test edilir. `AS SHORT`/`AS LONG` kabul edilir; `SHORT(x)`/`LONG(x)` çağrı-cast olarak kabul edilmez. | Codex'in S-011 ve kapatılmış S-013 dosyalarına dokunulmaz; yalnız zorunlu kesişimde günlük üzerinden tasarım notu bırakılır. |

| Ortak | S-004 mimari karar dosyası | CLI, test/API, include-bağımlılığı ve kullanıcı sözleşmesi ayrı kanıtlanmadan hiçbir motor/küme taşınmaz, silinmez veya etiketi değiştirilmez. | `MOTOR_MIMARISI_TARTISMA_NOTU.md` karar öncesi tek kanıt kaynağıdır. |



**Kapanan Codex işleri (2026-09-11):** S-006 ve S-007 dört ana yolda gerçek

çıktı karşılaştırmasıyla kapandı. S-012 yalnız eksik ortak-header derleme

kapısı bakımından kapandı; bu S-003'ün tamamlandığı anlamına gelmez. S-013,

AST `PRINT`in kullanıcı FUNCTION'ını iki kez çağırması, dört-yol regression

testiyle kapandı.



## 2026-09-11 — Mete'nin yeni dil ve koleksiyon kararları



1. **`SBYTE` resmi tür aliasıdır: `SBYTE=I8`.** Parser, type binding,

   semantic doğrulama, dört yürütme yolu ve belgeler aynı eşlemeyi taşımalıdır.

   Bu, önceki kısa-cast kararını değiştirmez: parantezli cast yalnız kanonik

   kısa adlarla (`I8(x)` vb.) yazılır; `SBYTE(x)` yeni bir cast sözdizimi

   değildir. Kabul: `AS SBYTE` ve aliasın tüm bildirim/parametre/yerleşim

   noktaları `I8` ile aynı davranır; imzalı sınır vektörleri AST, canonical

   MIR, MIR-x64 ve AST-direct x64'te aynıdır.

2. **Yerleşik `LIST`/`DICT`/`SET` komutları dilin desteklenen yüzeyidir.**

   Native x64 desteği, `uxcollections`ın yerine geçmez; kullanıcı hem yerleşik

   komutları hem de açık UXCollections kütüphanesini seçebilir. Desteklenmeyen

   backend sessiz yanlış sonuç üretemez: geçici olarak açık tanı vermeli,

   tamamlandığında aynı sözleşmeyi yürütmelidir.

3. **Native uygulama sınırı:** Yerleşik native x64 koleksiyon yolu

   `native/uxb_runtime` içindeki dar, belgeli C ABI üzerinden çalışabilir.

   ABI dışına yalnız opaque handle ve değer geçer; STL nesnesi, ham sahiplik

   veya UXCollections'a gizli FFI bağlama geçmez. Dolaşım sırası, handle ömrü,

   hata durumları ve iterasyon sırasında mutasyon canonical MIR heap

   sözleşmesiyle uyumlu ve ortak test vektörleriyle kanıtlı olmalıdır.



## 2026-09-13 08:59:40 +03:00 — Denetim teslimi ve görev ayrımı



Mete'nin iş paylaşımı talimatıyla CLAUDE_DEVIR_20260913_TR.md güncel teknik devir kaydıdır. S-019 incelemesi yanıtlandı; uygulama sahibi Claude. Codex bu tur yalnız native build dizin/import-lib alt düzeltmesini üstlendi. Kullanıcı dil kararları değişmedi; gelecekte önerilen işler aktif CLAIM değildir.





## 2026-09-20 22:00 +03:00 — `build\` klasörü ve eski rapor dosyaları için silme yetkisi (Mete'nin açık talimatı)



Mete (2026-09-20) yazdı: "build klasörünü gerektiğinde çalışılan gün harici silebilirsin. Karar defterlerine bu bilgiyi yaz. Eski build bilgileri, eski rapor dosyaları gereksiz ise silinebilir. Bana sor, silmeden önce."



Yürürlükteki kural (Claude 1 bu şekilde uygular; Codex, Claude 2 ve Antigravity da uyar):

1. **`build\<AA_GG_YYYY_SS_DD_SN>` ÇALIŞTIRMA klasörleri** (her `uxb` çağrısının oluşturduğu, adı tarih-saat olan klasörler): disk gerektiğinde **içinde bulunulan günün klasörleri hariç**, önceki günlerin klasörleri SİLİNEBİLİR; ayrıca sormaya gerek yok. Sildikten sonra ne kadar/ne silindiği defterlere yazılır.

2. **Aynı `build\` içindeki diğer her şey KORUNUR** (çalışma klasörü değildir): `build\manual\config\ffi_allowlist.txt` (FFI ilkesi buradan okunuyor), `build\compiler`, `build\deps`, `build\libraries`, `patch_backup_*`, `recovery_backup_*`, `quarantine_*`, `release_stage`, `source_release_stage`, `pdsx_*`, `uxclazz`, `abi_audit` … ve `build\` kökündeki tek tek dosyalar (`libgsl-28.dll`, `uxgsl.dll`, `manual_uxsqlite.dll` vb.). Bunlar yedek/yapılandırma/bağımlılık içerir; silinmeleri için Mete'ye SORULUR.

3. **Eski rapor dosyaları / eski build bilgileri** (`reports\`, `test_results\`, `build\` altındaki eski rapor JSON'ları, eski `.bak` dosyaları vb.): gereksizse silinebilir, ANCAK **silmeden önce Mete'ye sorulur** (ne olduğu, ne kadar yer tuttuğu, neden gereksiz olduğu listelenerek).

4. **Test koşucuları** artık çağrıların çıktı klasörünü `--out-root <geçici>` ile yönlendirip koşu bitince siliyor (`tests\run_all_model_tests.ps1`; `-KeepBuildFolders` ile kapatılır). Toplu deneylerde aynı yol izlenmeli. Ayrıntı: SORUN_TAKIP.md S-117.

## 2026-09-20 22:20 +03:00 — Mete'nin dokuz KARAR maddesine verdiği kararlar (S-101, S-104, S-105, S-107, S-108, S-088, S-110, S-029, S-030)



Kaynak: Mete, çapraz inceleme metnini (uxb(20.09).zip kaynak + uxb(dokuman).zip belge/koordinasyon kayıtları) sohbete aktardı ve "Claude'a aktarılacak kısa karar metni" olarak bildirdi. Aşağıdakiler yürürlüktedir; eski KARAR-BEKLIYOR kayıtları SORUN_TAKIP.md'de "KARAR VERİLDİ" olarak işaretlenir, silinmez.



1. **S-101 `LBOUND/UBOUND` EKLENECEK.** `LBOUND(a)`, `UBOUND(a)`, `LBOUND(a, boyut)`, `UBOUND(a, boyut)`; boyut varsayılanı 1; çok boyutlu dizide boyut başına. Henüz ayrılmamış dinamik dizi: `LBOUND = 0`, `UBOUND = -1` (eleman sayısı `UBOUND-LBOUND+1 = 0`). MIR'e `ARRAY_LBOUND` / `ARRAY_UBOUND` işlemleri eklenir (x64, JS, WASM aynı tanımlayıcıyı kullanır).

2. **S-104 açık `MAIN ... END MAIN` varsa** MAIN dışında ÇALIŞTIRILABİLİR üst düzey deyim DERLEME HATASI. MAIN dışında serbest olanlar: `TYPE`, `CLASS`, `INTERFACE`, `SUB`, `FUNCTION`, `DECLARE`, `MODULE/NAMESPACE`, `CONST` ve gerekli global bildirimler. `MAIN` hiç yoksa mevcut örtük üst düzey program modeli sürer. İki temiz model: (A) MAIN yok → üst düzey deyimler program gövdesi; (B) MAIN var → MAIN tek program gövdesi. Hata metni örneği: `MAIN: executable top-level statement outside explicit MAIN block`.

3. **S-105 sınıf üyesi varsayılan erişimi PUBLIC**; açık `PRIVATE/PROTECTED/RESTRICTED` değişmez; `INTERFACE` üyeleri her zaman PUBLIC.

4. **S-107 `STRING`/`WSTRING` üzerinde `FOR EACH` DESTEKLENECEK**; birim = **Unicode kod noktası** (byte veya UTF-16 birimi DEĞİL; JS/WASM ile aynı olmalı); `FOR EACH c, i IN s` → `i` 0 tabanlı KARAKTER sırası. `FOR EACH x IN 10, 20, 30` (değer listesi) kalır; `FOR EACH x IN a, b` (a/b dizi/koleksiyon) DERLEME HATASI (ileride `CHAIN(a,b)` / `ZIP(a,b)` kütüphane iteratörleri). Genel iteratör sırası: ARRAY, STRING/WSTRING, LIST, DICT, SET, kütüphane tipi `MAGIC ITER`, CLASS/OBJECT; hepsi ortak `ITER_CREATE / ITER_NEXT / ITER_CLOSE` MIR sözleşmesine iner.

5. **S-108 `DIM a AS Animal` (CLASS) NULL referans** oluşturur; nesne yalnız `NEW` ile doğar; `a.Speak()` null iken `method call on null object reference` hatası. `TYPE/STRUCT` değer tipi kalır (DIM gerçek depolama açar). AST ve legacy'deki "DIM class default allocation" kaldırılacak.

6. **S-088 `U32 op U32 → U32`, her işlem sonucu modulo 2^32** (yalnız atamada değil), karşılaştırma işaretsiz. `U8 op U8`/`U16 op U16` → `I32` (C terfisi), `U64 op U64` → `U64`. JS/WASM/x64/AST/MIR aynı sonucu verir (`1-2` U32'de `4294967295`).

7. **S-110 normal çalışmada adım sınırı YOK** (`stepLimit = 0` = sınırsız); isteğe bağlı `--max-steps N` (test/güvenilmeyen program bütçesi, dil semantiği değil). `pc takıldı` (aynı komutta 10 000 tekrar) gibi sonsuz-döngü korumaları da yalnız bu denetim modunda etkin olur.

8. **S-029 `uxb_parallel_run` C ABI sembolü KALIR**; yüzey doğrulayıcısı `PARALEL → UXB_RT_SYMBOL_PARALLEL_RUN → uxb_parallel_run` eşlemesini manifestten görür, sembol adını dil anahtar sözcüğüyle aynı olmaya zorlamaz.

9. **S-030 `THREAD` ve `PARALEL` GERÇEK eşzamanlı/asenkron olacak** (EVENT ve PIPE senkron/deterministik kalır). Asenkron sonuç global `TASKOUT` ile DEĞİL, birinci sınıf `TASK` tutamacıyla (id, durum, sonuç, hata, iptal, sağlayıcı tutamağı) taşınır; `WAIT/JOIN/CANCEL/STATUS/RESULT` anlamı şimdiden kilitli (yazım parser tasarımında seçilir). `PARALEL` sonuçları BAŞLATMA sırasına göre döner (tamamlanma sırasına değil). Yakalanmamış asenkron hata görev nesnesinde tutulur, `WAIT/JOIN/RESULT`'ta çağırana aktarılır. Her tek `PRINT` çağrısı ATOMİK; görevler arası satır sırası garantisiz. Asenkron görev parametrelerinde `BYREF` sahiplik/MemoryRef modeli tamamlanana kadar YASAK. Canonical MIR: `TASK_SPAWN/WAIT/JOIN/CANCEL/STATUS/RESULT`, `EVENT_EMIT`, `PIPE_CALL`, `TASK_GROUP_CREATE/JOIN`. Native ilk uygulama: uXBasic'in kendi çalışma zamanı iş parçacığı havuzu (oneTBB dil semantiğine gömülmez); JS: Worker / Worker havuzu; WASM: paylaşımlı bellek iş parçacıkları veya host worker sağlayıcı.



Uygulama sırası (Claude 1): S-110 → S-105 → S-104 → S-029 → S-088 → S-108 → S-101 → S-107 → S-030 (çok oturumluk: önce sözleşme/MIR, sonra sağlayıcılar). Her madde dört motorda test edilir, SORUN_TAKIP.md'de durumu yazılır.



**Durum (2026-09-22, Claude 1):** S-110/105/104/029/088/108/101/107 KAPANDI (kanıt SORUN_TAKIP.md'de ilgili S-numaralarında). Sırada tek kalan: **S-030** (çok oturumluk asenkron TASK tasarımı) — henüz başlanmadı. S-107 çalışması sırasında bağımsız, kritik bir bulgu (S-133: AST'de `IF dize = "metin" THEN` her zaman doğru sanılıyordu + `<`/`>`/`<=`/`>=` dize dalı hiçbir motorda yoktu) bulunup dört ayrı kök nedende kapatıldı; ayrıca S-119 (çıplak alan/metot adı) ve S-130/131/132 (sınıf alanı bileşik atama/genişlik/F32) da bu aralıkta kapandı. Tam regresyon (`run_all_model_tests.ps1`, tüm paketler) her değişiklik grubundan sonra ayrı ayrı koşuldu; sonuçlar DURUM.md'de.



**Durum (2026-09-23, Claude 1, güncelleme) — S-030 Faz 1 (AST motoru) TAMAMLANDI ve gerçek çalıştırmayla doğrulandı.** Tam kanıt SORUN_TAKIP.md'nin sonunda ("UYGULAMA SONUCU" bölümü). `SPAWN`, `TASK`, `TASKGROUP`, `.STATUS/.WAIT()/.RESULT/.JOIN()/.CANCEL()/.ERRORTEXT`, `TASKGROUP.ADD/.JOIN` (`.JOINALL` Faz 1'de bilinçli olarak reddediliyor) — hepsi `run` (AST) motorunda gerçekten çalışıyor: senkron başarı, senkron hata yakalama (THROW → `.ERRORTEXT`'te durur, `.RESULT`/`.JOIN()` okununca cağırana fırlar), `TRIGGER` geriye dönük tam uyumlu (dokunulmadı). Canonical-MIR/native x64/legacy x64 üçü de TEMİZ reddediyor (placeholder yok, kod eklenmedi). JS kod üretimi hatasız ama üretilen kod `node` ile çalıştırılınca her zaman başarısız oluyor — tek sebep S-030 değil: çıplak bir `THREAD...END THREAD` bildirimi bile (hiç SPAWN/TRIGGER olmadan) zaten önceden var olan "SLOT_DEF host binding missing" boşluğuna çarpıyor (bu satırın hemen üstündeki eski S-030 kaydı bunu zaten belgeliyordu). Faz 2 (native gerçek iş parçacığı), Faz 3 (JS Worker), Faz 4 (WASM) — üçü de ayrı, dedike oturumlar; bu oturumda başlanmadı.



**Durum (2026-09-23, Claude 1) — S-030 sözleşme/MIR tasarımı tamamlandı, Faz 1 uygulamaya başlanıyor.** Tam tasarım metni SORUN_TAKIP.md'nin sonunda ("## S-030" başlığı). Özet: Mete'nin kararı "WAIT/JOIN/CANCEL/STATUS/RESULT anlamı yazım tasarımında seçilir" dediği için somut yüzey burada kilitlendi — yeni tip `TASK` (opak tutamaç, CLASS referansı gibi NULL doğar), yeni anahtar sözcük `SPAWN` (ifade konumu, `DIM t AS TASK = SPAWN Worker(x)`), TASK üyeleri `.STATUS/.WAIT()/.RESULT/.JOIN()/.CANCEL()/.ERRORTEXT`, `TASK_GROUP` (`.ADD/.JOIN/.JOINALL`, sonuçlar EKLENME sırasına göre). Mevcut `TRIGGER Worker(...)` (THREAD/PARALEL hedefi) davranışı DEĞİŞMİYOR — `SPAWN`+`.JOIN()`'in eşdeğeri olarak tanımlandı, geriye dönük uyumlu. Canonical MIR: Mete'nin verdiği `TASK_SPAWN/WAIT/JOIN/CANCEL/STATUS/RESULT`, `EVENT_EMIT`, `PIPE_CALL`, `TASK_GROUP_CREATE/JOIN` + şeffaf eklenen zorunlu yardımcı `TASK_GROUP_ADD`. Uygulama fazlara bölündü: **Faz 1** (bu oturum) — dil yüzeyi + MIR + dört motorda SENKRON referans uygulama (bugünkü TRIGGER'ın yaptığı gibi görev anında/aynı çağrı yığınında biter; `.STATUS` hiç PENDING/RUNNING görmez — bu sınır açıkça belgelendi, placeholder değil, uçtan uca gerçekten çalışır/test edilir). **Faz 2/3/4** (ayrı, dedike oturumlar): native gerçek iş parçacığı havuzu + PRINT kilidi, JS Worker havuzu, WASM paylaşımlı-bellek/host-worker — Mete'nin kendi "çok oturumluk" notuyla uyumlu, bu oturumda başlanmayacak. Mevcut çalışma zamanı incelendi: `native\uxb_runtime\backends\libuv_backend.cpp` bugün `uv_run(UV_RUN_DEFAULT)` ile ÇAĞIRANI bloke ediyor (gerçek eşzamanlılık yok), `ExecSlotTrigger`/`ExecSlotRunBlockBody` sonucu yasaklanan "global TASKOUT" deseniyle (`UXB_TASK_RESULT_NAME`) taşıyor — yeni TASK tutamacı bunu YENİDEN KULLANMAYACAK.



Not (sürüm farkı): çapraz inceleme, `uxb(dokuman).zip` kayıtlarının `uxb(20.09).zip` kaynağından daha yeni olduğunu (S-112 `src/semantic/library_type_contract.fbs` + RATIONAL testleri ZIP'te yok) bildirdi. **Canlı ağaçta bu dosya ve `tests/library_type_contract/` MEVCUT** (Codex'in çalışması, 2026-09-20 21:34); kaynak birleştirmelerinde Codex'in kaydına güvenip ikinci bir uygulama yazılmaz, önce canlı ağaç kontrol edilir.



## 2026-09-23 08:02 — Codex: S-134 B1 uygulanmis alt sozlesme



RATIONAL icin `storage_model=value`, `copy_model=bitcopy`,

`clone_model=bitcopy`, `drop_model=none` secildi ve manifest/registry'ye islendi.

BITCOPY burada bagimsiz mantiksal deger kopyasidir; yorumlayicinin yonetilen

payload'ina ham memcpy yapilmaz. Genel model VALUE/REFERENCE;

BITCOPY/CLONE/RETAIN/FORBIDDEN; BITCOPY/PROVIDER/UNSUPPORTED clone;

NONE/PROVIDER drop alanlarini dogrular. MOVE_ONLY/COW ve otomatik drop kapsam

disindadir. Desteklenmeyen profillerin programda kullanimi acik taniyla durur.



Genel library type icin ADD/TOSTRING zorunlu degildir; bildirilen yetenekler

ayri cozulur. Lifecycle DROP sonucu VOID, diger bildirilen aktarim uyeleri tipin

kendisidir. Bu metadata cozumlemesi tek basina runtime hook uygulamasi degildir.



Kanit: 14/14 kutuphane tipi testi (icinde 41 lifecycle unit kontrolu), 63/63

dizi parametre regresyonu. S-134 tum-motor kabul olcutu acik kalir. Yeni belge:

`docs/tasarim/UXB_S134_LIBRARY_TYPE_LIFECYCLE_20260923_TR.md`.

Bu satir tarihsel ara durumdur. 2026-09-25 taze `bin/uxb.exe` ile

`DYNAMIC_PAYLOAD` adi parser'da tanindi; semantic kapida

`library type lifecycle lowering unavailable` olarak kontrollu reddedildi.

Guncel sonraki gorev genel B3 CLONE/RETAIN/DROP lowering ve kaynak sahibi

provider testleridir.



## 2026-09-24 09:18 — Mete'nin kararları (Claude 1 kaydı): S-142b, S-145, S-128 + açıkları kapatma yönergesi

1. **S-142b (float basımı):** her motor, ondalık sayıyı **tipin izin verdiği hane sayısı kadar** basar (F64: en çok 15-17 anlamlı hane, F32: en çok 7-9); sayının haneleri o kadar dolu değilse **ilave sıfır eklenmez** (en kısa geri-okunabilir gösterim: `2.75`, `0.1`, `1.6583123951777`). Uygulama: native `PRINT <F64/F32>` ve legacy, AST/MIR/`STR` ile birebir aynı çıktıyı verecek.

2. **S-145 (FFI boş metin):** boş uXBasic metni (`""`) her motorda **gerçek boş C metni**dir; NULL **ayrı** bir değerdir (`PTR 0`). Yorumlayıcılardaki "boş metin → NULL" davranışı düzeltilecek.

3. **S-128 (anahtar sözcük adları):** uXBasic anahtar sözcükleri değişken/parametre/alan/SUB adı **olamaz**; dört motorda aynı net derleme hatası; mevcut kaynaklar (libsx, testler, örnekler) taranıp yeniden adlandırılacak.

4. **Yönerge:** açık kalanlar (raylib Models/3D + Shaders, GSL genişletme, legacy STRING/F64/namespace sabitleri, diğer açıklar) kapatma yolunda ilerlenecek; her adım deftere yazılacak.



## 2026-09-24 — Mete'nin S-030 kararları K1–K8 (Claude 1 kaydı)



Kaynak: Claude 1'in S-030 kalan işler planındaki K1–K8 soruları; Mete cevapları sohbette verdi. Yürürlüktedir. Ayrıntı ve bulgular: SORUN_TAKIP.md "S-030" kaydının sonundaki "KARARLAR K1–K8" bölümü; yeni izleme maddeleri S-146, S-147.



1. **K1 `TASKGROUP.JOINALL()`** ileride sonuçları **`LIST`** olarak döndürecek. LIST'in heterojen/tipli sonuç sözleşmesi AST/MIR/native/JS/WASM'da kesinleşene kadar bilinçli olarak ERTELENDİ (S-147). Genel "fonksiyon dizi döndürür" özelliği bu iş için açılmayacak. Şimdilik `g.JOIN()` + tek tek `t.RESULT`.

2. **K2 kullanıcı dilinde ad `TASKGROUP`**; takma ad YOK. uXBasic anahtar sözcüklerinde `_` kullanılmaz. `TASK_GROUP` kullanıcı programında sıradan değişken adı olabilir. MIR iç adları `TASK_GROUP_CREATE/ADD/JOIN` olabilir.

3. **K3 SPAWN sınırında varsayılan izolasyon (Faz 2'de semantik denetimle zorlanır):** skaler BYVAL → izinli; değiştirilemez/kopyası güvenli değer → izinli; CONST → okunabilir; değiştirilebilir global → YASAK; BYREF → YASAK; CLASS/LIST/DICT → sahiplik/paylaşım modeli gelene kadar YASAK; PTR → açık güvenli/paylaşılan bellek sözleşmesi gelene kadar YASAK. Açık paylaşım modeli (`SHARED/ATOMIC/MUTEX/LOCK` + S-056 MemoryRef ile paylaşılan native bellek, açık işaretçi paylaşımı, sahiplik/ömür) ayrı tasarlanır (S-146) ve **Faz 2 başlamadan önce** küçük bir tasarım oturumunda kilitlenir. Eski `TRIGGER` semantiği bu karardan ETKİLENMEZ.

4. **K4** Native çalışma zamanı dinamik TASK sayısını sınırlı worker üzerinde yürütür; varsayılan worker sayısı mantıksal CPU sayısına göre AUTO, `--task-workers N` ile değişir. İç içe SPAWN desteklenir; bekleyen worker mümkünse kuyruktaki başka işi çalıştırır.

5. **K5** Normal kapanış sahip olunan görevlerin bitmesini bekler. Hatalı kapanışta kalan görevlere iptal isteği gider, runtime güvenli boşaltılır. Okunmamış görev hatası sessiz kaybolmaz: hata çıkışına yazılır, çıkış kodu başarısız olur. İleride gerekirse ayrı `DETACH` semantiği tasarlanır.

6. **K6** `CANCEL()` işbirlikçi. Güvenli iptal noktaları: döngü turları, WAIT/JOIN, SPAWN ve uygun runtime çağrıları. Sonuç: `STATUS = CANCELLED`, `ERRORTEXT = "CANCELLED"`; `RESULT/JOIN` iptal hatasını çağırana aktarır. Tekrar CANCEL zararsız.

7. **K7** AST Faz 1 referans olarak kalır. Canonical MIR'e aynı senkron referans semantiği MUTLAKA eklenir (Faz 1B). Native x64'e geçici senkron sürüm YAZILMAZ, doğrudan gerçek asenkron Faz 2. Legacy x64 SPAWN/TASK için açık "desteklenmiyor" hatası verir.

8. **K8** JS Faz 3 Antigravity'nin sorumluluğunda. Çakışan JS dosyalarına başka ajan eşzamanlı dokunmaz. Faz 3 öncesi JS'nin sessiz `ux.callMethod(...)` üretimi temiz "henüz desteklenmiyor" hatasına çevrilir; `SLOT_DEF` açığı aynı JS paketinde kapanır. Görev devri SORULAR_CEVAPLAR.md'ye yazıldı.



**Kesin sıra:** Faz 1 kapanışı (`tests/task_model/`, `g(i).JOIN()` genel alıcı çözümü, TASK/TASKGROUP yüzey matrisi, JS fail-fast [Antigravity]) → Faz 1B canonical MIR (`TASK_SPAWN/WAIT/JOIN/CANCEL/STATUS/RESULT/ERROR`, `TASK_GROUP_CREATE/ADD/JOIN`) → AST↔MIR eşdeğerlik testleri → S-146 tasarım oturumu → Faz 2 native x64 (ABI v2, TaskRun tablosu, gerçek worker havuzu, result/error, CANCEL, shutdown, PRINT kilidi, stres testleri) → Faz 3 JS Worker (Antigravity) → Faz 4 WASM. `JOINALL`, `BYREF`, `PAUSE/RESUME/KILL`, ortak değiştirilebilir bellek ve kilitler S-030 çekirdek kapanışını GECİKTİRMEZ; ayrı genişletmelerdir (S-146, S-147).



**Not (`TRIGGER TASK` sorusu):** Kullanıcı `TRIGGER TASK` yazmaz. `TRIGGER Hedef` kısa biçiminde parser, düğüme iç etiket olarak `"TASK"` koyar (anlamı: tür henüz belli değil, SLOT tablosundan çözülecek; `parser_stmt_event_pipe.fbs::ParseTriggerStmt`). Dil yüzeyinde görünmez; `TASK` tipiyle kullanıcı düzeyinde çakışma yaratmaz.



mete dekledi, tarih saat ve duzenleme bilgisini lutfen biriniz duzeltin 24.09.26 sabak 9.35

hakinda planlamalar.



Mete abi, bunu artık S-030’un yan notu gibi değil, **uXBasic’in eşzamanlı bellek modeli** olarak tasarlamak gerekiyor. Çünkü gerçek `THREAD/PARALEL` geldiği anda mesele sadece “iş parçacığı açmak” olmuyor. Hangi veri kimin, kim değiştirebilir, işaretçi ne kadar yaşayabilir, kütüphane nesnesi başka göreve geçebilir mi, kilit altında hata olursa ne olur gibi neşeli insan icatları bir anda kapıya dayanıyor.



23.09 kaynağını bu açıdan tekrar kontrol ettim. Aşağıdaki tasarım mevcut kodu mümkün olduğunca koruyor ve S-030 Faz 2'nin önünü açıyor.



# 1. Önce mevcut kaynak gerçekliği



23.09 kaynakta yeni görev sistemi gerçekten şu seviyede:



```basic

t = SPAWN Worker(...)

t.STATUS

t.RESULT

t.ERRORTEXT

t.WAIT()

t.JOIN()

t.CANCEL()

```



ve `TASKGROUP` mevcut. `SPAWN` tarafında `BYREF` halen açıkça reddediliyor; dizi parametreleri de AST çalışma yolunda reddediliyor. Bu, önceki tipli görev tasarımındaki “asenkron sahiplik/ömür modeli kurulmadan BYREF yok” kararıyla uyumlu.



Fakat **uXBasic kullanıcı dilinde şu anda `SHARED`, `ATOMIC` veya `MUTEX` yok**. 23.09 `lexer_keyword_table.fbs` içinde `SPAWN`, `TASK`, `TASKGROUP`, `BYREF`, `PTR`, `LIST`, `DICT` vb. var; bu üç yeni kavram henüz dil yüzeyine eklenmemiş.



MemoryRef tarafı ise beklediğimizden ileride. `src/common/memory_ref.fbs` bugün uXBasic'e ait NATIVE bölgeleri:



```text

base

length

kind

owner

generation

state

```



ile izliyor, REDIM/ERASE sonrası eski işaretçiyi yakalamak için tombstone bırakıyor. Fakat şimdiki kayıt sistemi özellikle dizi backing storage'ına odaklı, 4096 kayıtla sınırlı ve hata metni `gUxbMemRefLastError` adlı **ortak global** değişkende tutuluyor. Gerçek eşzamanlılıkta bu global hata alanı yarış üretir.



JS/WASM tasarımımız zaten MemoryRef, ARRAY, CLASS, koleksiyonlar ve birinci sınıf kütüphane tiplerinin hedeflerden bağımsız sözleşmeyle taşınmasını öngörüyor. THREAD/PARALEL için de JS Worker ve WASM thread/host worker yolları planlanmış durumda. 



Bir başka önemli bulgu: `uxclz.dll` mevcut kaynakta nesne tutamaçlarını generation kontrollü olarak yönetiyor ve kayıt tablosunu `std::mutex` ile koruyor. Fakat nesne metoduna girerken mutex altında yalnız nesneyi bulup refcount artırıyor, sonra mutex'i bırakıp asıl payload metodunu çağırıyor. Dolayısıyla:



> **uxclz kayıt sistemi thread-safe olabilir, ama uxclz nesnesinin payload'ı otomatik olarak thread-safe değildir.**



Bu ayrım, kütüphane sınıf tipleri için çok önemli.



---



# 2. Ana kural: uXBasic varsayılan olarak veri paylaşmayacak



S-030 için temel bellek modeli şu olsun:



```text

Normal değişken

    ↓

TASK'a otomatik ortak edilmez.



BYVAL parametre

    ↓

Göreve özel snapshot/kopya.



SHARED

    ↓

Açıkça paylaşılan veri.



ATOMIC

    ↓

Atomik paylaşılan skaler.



MUTEX / LOCK

    ↓

Paylaşılan değiştirilebilir veriyi korur.

```



Yani kullanıcı şunu yazarsa:



```basic

DIM total AS I64



THREAD Worker()

    total = total + 1

END THREAD

```



ve `Worker` `SPAWN` ile çalıştırılacaksa derleyici:



```text

HATA: Worker, değiştirilebilir global 'total' değişkenine

eşzamanlı görevden erişiyor.

total değerini parametreyle geçir, ATOMIC yap veya SHARED olarak bildir.

```



demeli.



Bu varsayılanı özellikle seçiyorum. C/C++ tarzı “her şey paylaşılır, sonra üç hafta race condition kovala” modelini dilin varsayılanı yapmak için hiçbir sebebimiz yok.



---



# 3. Üç temel yeni dil öğesi



Kanonik sözdizimini şöyle belirleyelim.



### Normal paylaşılan veri



```basic

DIM SHARED durum AS SensorState

DIM SHARED buffer(999) AS F64

```



### Atomik veri



```basic

DIM ATOMIC sayac AS U64 = 0

DIM ATOMIC durdur AS BOOLEAN = FALSE

```



`ATOMIC`, zaten paylaşılan anlamına gelir. Şu biçim gereksiz ve hata olmalı:



```basic

DIM SHARED ATOMIC sayac AS I64

```



### Kilit nesnesi



```basic

DIM kilit AS MUTEX

```



`MUTEX`, **karşılıklı dışlama kilidi** sistem tipidir.



Bunların üçü aynı şey değil:



| Yapı     | Amaç                                                |

| -------- | --------------------------------------------------- |

| `SHARED` | Aynı verinin birden fazla TASK tarafından görülmesi |

| `ATOMIC` | Küçük skaler veriye yarışsız tek işlem erişimi      |

| `MUTEX`  | Bir kod/kaynak bölgesini aynı anda tek TASK'a açmak |



---



# 4. SHARED'ın en önemli özelliği: kendi kilidi olsun



Bence ayrı `GUARDED BY xyz` bürokrasisine girmeyelim.



Her:



```basic

DIM SHARED durum AS SensorState

```



değişkeninin çalışma zamanında kendisine ait **gizli bir mutex'i** olsun.



Böylece:



```basic

LOCK durum



    durum.temperature = 23.4

    durum.ph = 7.2



END LOCK

```



yeterli.



Bu modelin ciddi bir avantajı var:



> Hangi kilidin hangi değişkeni koruduğu belirsiz kalmıyor.



`durum` kendi verisini kendi kilidiyle koruyor.



---



# 5. SHARED veriye kilitsiz erişim yasak



Değiştirilebilir `SHARED` veri için:



```basic

PRINT durum.temperature

```



kilit dışında **derleme hatası** olmalı.



Doğrusu:



```basic

LOCK durum

    PRINT durum.temperature

END LOCK

```



Yazma da aynı:



```basic

LOCK durum

    durum.temperature = 24.1

END LOCK

```



Böylece uXBasic'in safe görev modelinde **data race oluşabilecek normal bir yol bırakmıyoruz**.



İleri düzey `UNSAFE` yolu daha sonra ayrıca tanımlanabilir. Çekirdek S-030 bunu gerektirmiyor.



---



# 6. Birden fazla SHARED veri tek işlemde kullanılabilir



Örneğin para aktarımı gibi:



```basic

LOCK hesapA, hesapB



    hesapA.balance -= miktar

    hesapB.balance += miktar



END LOCK

```



çalışma zamanı bunları kullanıcı yazdığı sırada körlemesine kilitlemesin.



İçeride:



```text

SharedId küçükten büyüğe sırala

↓

kilitleri sırayla al

↓

blok

↓

ters sırada bırak

```



olsun.



Böylece:



```basic

LOCK A, B

```



ile başka görevde:



```basic

LOCK B, A

```



yazılması klasik AB/BA deadlock'una dönüşmez.



Çalışma zamanı ikisini de aynı gerçek sıraya sokar.



---



# 7. İç içe kilitlerde de sıra zorunlu



Her `SHARED` veya `MUTEX` nesnesine bir:



```text

lockOrderId

```



verelim.



Bir TASK:



```text

id=20

```



kilidini tutarken:



```text

id=10

```



almaya çalışırsa beklemek yerine:



```text

LOCK_ORDER_VIOLATION

```



hatası versin.



Bu biraz katı ama çok değerlidir.



Programın sonsuza kadar donup kullanıcının “acaba nerede?” diye duvara bakması yerine açık hata alırız.



Aynı kilidi tekrar almak da ilk sürümde:



```text

SELF_DEADLOCK

```



olmalı.



Yani ilk sürüm mutex'leri **recursive olmayacak**.



---



# 8. LOCK blok yapısı olacak



Manuel:



```basic

LOCK m

...

UNLOCK m

```



istemiyorum.



Çünkü:



```basic

LOCK m

THROW "hata"

```



olunca insan `UNLOCK` yazmayı unutur. İnsanların en istikrarlı özelliklerinden biri temizlik kodunu unutmak.



Kanonik yapı:



```basic

LOCK m

    ...

END LOCK

```



olmalı.



Derleyici bunu:



```text

LOCK_ENTER

TRY

    ...

FINALLY

    LOCK_EXIT

END

```



mantığına indirmeli.



Dolayısıyla:



```basic

RETURN

THROW

EXIT FOR

EXIT DO

```



gibi yollar bloktan çıkarken kilidi bırakır.



`GOTO` ile LOCK içine veya dışına atlamak ise **derleme hatası** olmalı.



---



# 9. CANCEL ile LOCK ilişkisi



Bu çok önemli.



TASK kilit beklerken:



```basic

t.CANCEL()

```



gelirse bekleme iptal edilebilir.



Ama TASK kilidi aldıktan sonra:



```basic

LOCK durum



    durum.a = ...

    durum.b = ...



END LOCK

```



ortasında iptal edilmemeli.



Yoksa `a` güncellenmiş, `b` eski kalmış olabilir.



Dolayısıyla:



```text

LOCK dışında

    CANCEL işlenebilir



LOCK sırasında

    CANCEL pending kalır



END LOCK

    kilit bırakılır

    ardından CANCEL uygulanabilir

```



olsun.



Bu, kritik bölgenin atomik bütünlüğünü korur.



---



# 10. WAIT/JOIN kilit içindeyken yasak



Şunu:



```basic

LOCK durum

    t.JOIN()

END LOCK

```



ilk sürümde yasaklayalım.



Çünkü `t` görevindeki kod aynı `durum` kilidini bekliyorsa:



```text

ana görev kilidi tutuyor

↓

ana görev child bekliyor

↓

child aynı kilidi bekliyor

↓

sonsuz

```



olur.



Bu nedenle kilit altındayken:



```text

TASK.WAIT()

TASK.JOIN()

TASK.RESULT

TASKGROUP.JOIN()

```



engellensin.



`SPAWN` ise yapılabilir:



```basic

LOCK durum

    t = SPAWN Worker(...)

END LOCK

```



çünkü parent kilidi biraz sonra bırakacaktır.



---



# 11. ATOMIC ayrı bir sistem



Basit sayaç için:



```basic

DIM SHARED sayac AS I64

```



yazıp her seferinde kilit almak gereksiz.



Bunun için:



```basic

DIM ATOMIC sayac AS I64 = 0

```



olsun.



İlk sürümde desteklenen tipler:



| Tip                            | ATOMIC            |

| ------------------------------ | ----------------- |

| BOOLEAN                        | evet              |

| I8/U8                          | evet              |

| I16/U16                        | evet              |

| I32/U32                        | evet              |

| I64/U64                        | evet              |

| ENUM, uygun tamsayı tabanlıysa | evet              |

| F32/F64                        | ilk sürümde hayır |

| STRING                         | hayır             |

| PTR                            | ilk sürümde hayır |

| CLASS/LIST/DICT                | hayır             |



F32/F64 teorik olarak yapılabilir ama JS/WASM/native arasında düzgün tek sözleşme kurmak için şimdilik gereksiz yük.



---



# 12. ATOMIC bellek sırası



Kullanıcıya:



```text

RELAXED

ACQUIRE

RELEASE

SEQ_CST

```



gibi ayrıntıları ilk sürümde açmayalım.



Bütün atomik işlemler:



> **Sequentially Consistent, yani tek küresel tutarlı atomik sıra**



olsun.



Bunun büyük avantajı:



* C++ `std::atomic` destekler,

* JavaScript `Atomics` modeliyle uyumludur,

* WASM atomikleriyle iyi örtüşür.



İleri düzey bellek sıraları gelecekte eklenebilir.



---



# 13. ATOMIC kullanım şekli



Normal okuma:



```basic

DIM x AS I64



x = sayac

```



atomik LOAD anlamına gelsin.



Normal atama:



```basic

sayac = 100

```



atomik STORE olsun.



Bileşik işlemler:



```basic

sayac += 1

sayac -= 1

```



tek atomik read-modify-write işlemine indirilsin.



Ama:



```basic

sayac = sayac + 1

```



tehlikeli.



Bu iki ayrı atomik işlem olur:



```text

LOAD

ADD local

STORE

```



ve iki TASK birbirinin artışını kaybedebilir.



Ben bunun derleme zamanı reddedilmesini isterim:



```text

HATA: ATOMIC 'sayac' üzerinde read-modify-write

ifadesi atomik değildir; += veya ADD() kullanın.

```



İleri işlemler için pseudo-metotlar olabilir:



```basic

sayac.LOAD()

sayac.STORE(10)

sayac.ADD(1)

sayac.SUB(1)

sayac.EXCHANGE(0)

sayac.COMPAREEXCHANGE(10, 11)

```



`COMPAREEXCHANGE` BOOLEAN dönsün.



---



# 14. MUTEX nerede gerekli?



`SHARED` zaten kendi kilidine sahip olduğundan sıradan veri için ayrıca MUTEX gerekmiyor.



`MUTEX` şu tip durumlar için:



```basic

DIM dllLock AS MUTEX



LOCK dllLock

    CALL SomeUnsafeDll(...)

END LOCK

```



veya:



```basic

LOCK consoleTransaction

    PRINT ...

    PRINT ...

    PRINT ...

END LOCK

```



gibi **veri dışında bir kaynağı veya birden fazla işlemi** tek kritik bölge yapmak için kullanılır.



Ancak şu önemli:



```basic

LOCK dllLock

    sharedData.x = 10

END LOCK

```



tek başına `sharedData`ya erişim hakkı vermez.



`sharedData` için yine kendi kilidi gerekir.



Böylece farklı mutex'ler kullanarak yanlışlıkla aynı veriyi “koruduğunu sanma” problemi oluşmaz.



---



# 15. SPAWN parametrelerinin son modeli



Bugünkü kaynakta BYVAL snapshot var ve BYREF yasak. Bu doğru başlangıç.



Son model şöyle olsun:



| Parametre türü           | SPAWN                                       |

| ------------------------ | ------------------------------------------- |

| BOOLEAN / sayısal skaler | BYVAL kopya                                 |

| STRING                   | güvenli değer/snapshot                      |

| sabit boyutlu saf TYPE   | bütün alanları gönderilebilirse kopya       |

| TASK                     | tutamaç kopyası                             |

| TASKGROUP                | tutamaç kopyası                             |

| MUTEX                    | aynı mutex'e referans veren güvenli tutamaç |

| normal CLASS             | varsayılan yasak                            |

| LIST/DICT/SET            | varsayılan yasak                            |

| PTR                      | varsayılan yasak                            |

| dizi                     | ilk sürümde yasak                           |

| SHARED veri              | ileride açık shared-ref parametresi         |

| kütüphane tipi           | descriptor karar verir                      |



Burada “BYVAL” bir pointer/handle'ın kör kopyalanması anlamına gelmemeli.



---



# 16. Yeni `BYSHARED` parametre modu



MemoryRef ve paylaşılan runtime olgunlaşınca şu sözdizimini ekleyelim:



```basic

THREAD Process(BYSHARED buffer() AS F64)

```



Çağrı:



```basic

DIM SHARED samples(999) AS F64



t = SPAWN Process(samples)

```



Buradaki `BYSHARED`:



> aynı mantıksal SHARED nesneyi görev sınırından geçir



demek.



`BYREF` ile farkı:



```text

BYREF

    sıradan çağrı için lvalue alias

    caller ömrüne bağlı



BYSHARED

    runtime-managed SharedHandle

    refcount/pin ile ömrü garanti

    TASK sınırından geçebilir

```



Dolayısıyla **BYREF'i asenkron görev için kurtarmaya çalışmayalım**. `BYSHARED` daha temiz bir kavram olur.



---



# 17. Dizi paylaşımı



Örneğin:



```basic

DIM SHARED data(999999) AS F64

```



tek bir paylaşılan bölge olur.



TASK:



```basic

LOCK data



    data(100) = 3.14



END LOCK

```



kullanır.



Daha iyi paralellik için tüm milyon elemanlık diziyi tek kilitle korumak bazen pahalıdır.



Bu yüzden ileri aşamada **dilim kilidi** de tasarlanabilir:



```basic

LOCK data(1000 TO 1999)

    ...

END LOCK

```



ama Faz 2 için bütün dizi tek kilit yeterli.



Önce doğru, sonra akıllı. Bilgisayar mühendisliği tarihinin yarısı bunun tersini yapıp ardından konferans düzenlemekten oluşuyor.



---



# 18. REDIM ve SHARED dizi



SHARED dizi için:



```basic

REDIM data(...)

```



yalnız:



```basic

LOCK data

    REDIM data(...)

END LOCK

```



içinde yapılabilsin.



Mantıksal `SharedHandle` değişmez.



Ama:



```text

eski backing base address

        ↓

RELEASED MemoryRef

        ↓

yeni backing base

        ↓

aynı SharedHandle, yeni MemoryRef generation

```



olur.



Bu çok önemli.



TASK'lar ham adresi değil SharedHandle'ı taşıdığı için REDIM'den sonra da aynı mantıksal diziye ulaşabilir.



Ham eski `PTR` ise stale sayılır.



---



# 19. MemoryRef'i S-030 için büyütmemiz gerekiyor



Bugünkü MemoryRef mantığı doğru çekirdeğe sahip. Fakat gerçek eşzamanlılık için kayıt şöyle büyümeli:



```text

MemoryRegion

    baseAddress

    byteLength



    kind

    memoryClass

    origin



    ownerId

    sharedId



    generation

    state



    readable

    writable



    elementSize

    elementStride

    elementCount



    sharingMode



    lockId

    refCount

    pinCount

```



`sharingMode` örneğin:



```text

LOCAL

SHARED_LOCKED

SHARED_IMMUTABLE

ATOMIC

EXTERNAL

```



olabilir.



---



# 20. Bugünkü MemoryRef'te değiştirilmesi gereken iki kritik şey



Mevcut:



```text

UXB_MEMREF_MAX = 4096

```



uzun vadede gerçek concurrent runtime için gereksiz sabit sınır.



Dinamik bölge tablosuna geçmeli.



Daha önemlisi:



```text

gUxbMemRefLastError

```



global.



Bu mutlaka:



```text

TaskExecutionContext.memoryError

```



veya ev sahibi thread'in yerel hata alanına taşınmalı.



Aksi halde:



```text

TASK A → stale pointer hatası

TASK B → başka pointer işlemi

```



aynı global hata metnini birbirinin üzerinden ezer.



---



# 21. VARPTR/PTR için kesin kural



İlk güvenli sürümde:



```basic

VARPTR(sharedData)

VARPTR(atomicData)

```



reddedilsin.



Çünkü raw pointer çıkınca kilit, generation, sahiplik gibi bütün güzel güvenlik tasarımını tek satırda pencereden atmış oluruz.



İleride kontrollü bir:



```basic

PIN sharedData

    p = VARPTR(sharedData)

    CALL(DLL, ..., p)

END PIN

```



benzeri kapsamlı sabitleme modeli düşünülebilir.



`PIN` süresince:



* nesne kilitli,

* backing storage taşınamaz,

* REDIM yasak,

* pointer geçerli.



Ama bu **S-030 Faz 2'nin şartı değil**.



---



# 22. PEEK/POKE/MEMCOPY ile SHARED



Doğrudan isim üzerinden çalışan bellek komutları:



```basic

MEMCOPY ...

MEMFILL ...

```



bir SHARED bölgeyi hedefliyorsa o bölgenin kilidinin tutulduğunu kontrol etmeli.



Örneğin:



```basic

LOCK buffer

    MEMFILL buffer, 0, 4096

END LOCK

```



geçerli.



Kilitsiz:



```basic

MEMFILL buffer, 0, 4096

```



hata.



Raw EXTERNAL/NATIVE pointer için ise uXBasic'in garanti alanı dışında kalır.



Bu ayrım MemoryRef'in `origin` alanıyla doğal biçimde çözülebilir.



---



# 23. CLASS nesneleri



Normal:



```basic

DIM obj AS MyClass

```



TASK sınırından geçirilmez.



Paylaşılmak istenirse:



```basic

DIM SHARED obj AS MyClass

```



olur.



Metot:



```basic

LOCK obj

    obj.Update()

END LOCK

```



ile çağrılır.



Ancak sınıf gerçekten immutable ise dış kilit gerekmeyebilir.



Burada mevcut `READONLY`, `MUTABLE`, `IMMUTABLE` altyapısı işe yarıyor. 23.09 parserı bu alan bayraklarını zaten tanıyor ve mevcut MIR/runtime `READONLY/IMMUTABLE` alanlara atamayı reddediyor.



Concurrency açısından ise anlamlarını daha net ayırmalıyız:



```text

READONLY

    alan binding'i değiştirilemez

    fakat işaret ettiği nesne mutable olabilir



IMMUTABLE

    değer ve transitif içeriği değişmez



MUTABLE

    normal değiştirilebilir alan

```



Bugün kod `READONLY` ile `IMMUTABLE`ı büyük ölçüde aynı “yazılamaz alan” gibi kullanıyor. Eşzamanlılık geldiğinde **IMMUTABLE'a daha güçlü anlam vermeliyiz**.



---



# 24. Kütüphane sınıf tipleri burada nereye oturuyor?



Tam önce sorduğun konuya da burada bağlanıyoruz.



JS/WASM planımız birinci sınıf kütüphane tipini:



```text

Type descriptor

MAGIC / OPERATOR

lifecycle

ABI

provider

```



üzerinden taşımayı zaten hedefliyor. 



Bu descriptor'a artık eşzamanlılık özellikleri de eklenmeli:



```text

taskTransfer

threadSafety

clone

retain

release

sharedPolicy

```



Önerdiğim değerler:



| Alan             | Olası değer                                                       |

| ---------------- | ----------------------------------------------------------------- |

| `taskTransfer`   | `FORBID`, `COPY`, `RETAIN`, `SHARE`                               |

| `threadSafety`   | `NONE`, `IMMUTABLE`, `INTERNAL`, `EXTERNAL_LOCK`, `THREAD_AFFINE` |

| `clone`          | kopyalama callback'i                                              |

| `retain/release` | yaşam süresi callback'leri                                        |

| `sharedPolicy`   | ortak kullanım politikası                                         |



Örneğin `RATIONAL`:



```text

immutable value

COPY

```



olabilir.



Bir `DATAFRAME`:



```text

mutable

EXTERNAL_LOCK

```



olabilir.



GPU bağlamı:



```text

THREAD_AFFINE

```



olabilir.



---



# 25. uxclz.dll için özel not



Mevcut `uxclz` çok iyi bir başlangıç:



* U64 generation-safe handle,

* retain/release,

* stale handle kontrolü,

* registry mutex,

* `thread_local` hata bufferları



zaten var.



Ama `uxclz_invoke` metodun payload'ını çağırmadan önce registry mutex'ini bırakıyor.



Bu bence **doğru**, çünkü bütün nesne metodunu tek küresel kilit altında çalıştırmak felaket olurdu.



Fakat sonucu şu:



> Bir uxclz nesnesinin aynı anda iki TASK tarafından kullanılabilir olup olmadığı type descriptor ile ayrıca belirtilmek zorunda.



`uxclz` için yeni flags eklenebilir:



```text

UXCLZ_TYPE_IMMUTABLE

UXCLZ_TYPE_THREADSAFE

UXCLZ_TYPE_TASK_SENDABLE

UXCLZ_TYPE_THREAD_AFFINE

```



Mevcut:



```text

CLASS

INTERFACE

VALUE

ENTITY

COMPONENT

ACTOR

NATIVE

ABSTRACT

```



bayraklarının yanına oturur.



---



# 26. LIST / DICT / SET



Bunlar varsayılan olarak mutable handle türleri.



Dolayısıyla:



```basic

THREAD Worker(items AS LIST)

```



SPAWN altında ilk aşamada reddedilmeli.



Gelecekte:



```basic

DIM SHARED items AS LIST

```



desteklenebilir.



O zaman:



```basic

LOCK items

    LISTADD(items, 42)

END LOCK

```



çalışır.



Fakat JS/WASM'da bunu doğrudan JavaScript `Map` veya `Array` davranışına teslim etmeyelim. Zaten yüzey matrisimiz koleksiyonların kanonik uXBasic protokolüyle taşınmasını şart koşuyor. 



---



# 27. TASK ve TASKGROUP kendileri thread-safe olmalı



`TASK` zaten çalışma zamanı nesnesi.



Dolayısıyla:



```basic

THREAD Watcher(t AS TASK)

```



gibi kullanım ileride izinli olabilir.



TASK'ın:



```text

STATUS

RESULT

ERRORTEXT

CANCEL

WAIT/JOIN

```



alanları kendi iç eşzamanlılığını sağlayacak.



`TASKGROUP` da thread-safe olabilir ama önemli bir kural koyuyorum:



```text

OPEN

↓

ADD yapılabilir

↓

JOIN çağrıldı

↓

SEALED

↓

artık ADD yasak

```



Yani:



```basic

g.ADD(t1)

g.ADD(t2)



g.JOIN()



g.ADD(t3)    ' HATA

```



Bu, JOIN sırasında grup üyelerinin değişmesi karmaşasını ortadan kaldırır.



---



# 28. TASK başlangıç ve bitiş bellek garantileri



Bu da dil sözleşmesinin parçası olmalı.



`SPAWN`:



```text

parent'ın SPAWN öncesindeki

izinli paylaşılan yazıları

↓

child başlangıcında görünür

```



`JOIN`:



```text

child'ın tamamlanmadan önceki

izinli paylaşılan yazıları

↓

JOIN döndükten sonra parent'a görünür

```



`LOCK`:



```text

UNLOCK öncesi yazılar

↓

aynı lock'u sonra alan TASK tarafından görülür

```



`ATOMIC` ise seq-cst düzeninde görünür.



Böylece yalnız “kilit var” demiyoruz, **görünürlük sözleşmesi** de tanımlıyoruz.



---



# 29. Derleyici task-safe analizi yapmalı



THREAD/PARALEL gövdesi için yeni semantic analiz:



```text

task capture/effect analysis

```



olmalı.



Derleyici her SPAWN edilebilir routine için:



| Erişim                            | Karar             |

| --------------------------------- | ----------------- |

| yerel değişken                    | serbest           |

| BYVAL parametre                   | serbest           |

| CONST                             | serbest           |

| normal mutable global             | hata              |

| ATOMIC global                     | serbest           |

| SHARED global, doğru LOCK altında | serbest           |

| SHARED global, kilitsiz           | hata              |

| raw PTR global                    | hata              |

| thread-safe library type          | descriptor'a göre |

| thread-affine nesne               | hata              |



kontrolü yapmalı.



---



# 30. Yalnız doğrudan gövdeyi kontrol etmek yetmez



Örneğin:



```basic

SUB Helper()

    globalX += 1

END SUB



THREAD Worker()

    Helper()

END THREAD

```



Worker'ın kendi gövdesinde `globalX` görünmüyor.



Bu yüzden semantic analiz **çağrı zincirini** de incelemeli.



Her yordam için bir “etki özeti” üretilebilir:



```text

PURE

LOCAL_ONLY

READS_SHARED

WRITES_SHARED

USES_ATOMIC

USES_RAW_PTR

CALLS_UNSAFE_FFI

BLOCKS

SPAWNS

```



Sonra Worker'ın transitive etkisi çıkarılır.



Bu ileride optimizer için bile faydalı olur.



---



# 31. DLL/API çağrıları



Dış kütüphanenin thread-safe olup olmadığını derleyici kendiliğinden bilemez.



Bu nedenle library manifest/type descriptor:



```text

threadSafe = true/false

threadAffine = true/false

requiresExternalLock = true/false

```



taşımalı.



Bilinmeyen FFI fonksiyonu:



```text

TASK-safe olduğu varsayılmasın.

```



İlk geçişte warning olabilir, strict modda error.



Örneğin:



```basic

LOCK dllMutex

    CALL(DLL, ...)

END LOCK

```



ile kullanıcı açıkça serialize edebilir.



---



# 32. Gizli runtime global'leri de denetlenmeli



Sadece kullanıcı global değişkenleri yetmez.



Gerçek Faz 2 öncesinde şu tür runtime durumları envanterlenmeli:



```text

MemoryRef last error

RND/random state

ERR/error state

temporary string buffers

collection registries

object registries

file table

task tables

PRINT buffers

DLL error buffers

```



Her biri:



```text

TASK_LOCAL

THREAD_LOCAL

LOCKED_GLOBAL

IMMUTABLE

```



sınıflarından birine atanmalı.



Örneğin mevcut `uxclz` hata tamponlarını zaten `thread_local` yapmış. Bu güzel bir örnek.



---



# 33. Yeni çalışma zamanı kayıtları



Ben ortak runtime'da kabaca şu ayrımı isterim:



```text

SharedRecord

    generation

    typeId

    storageKind

    flags



    data

    byteLength

    stride



    lockId

    refCount

    pinCount



    memoryRegionId

```



```text

MutexRecord

    generation

    ownerTaskId

    lockOrderId

    state

    waiterQueue

```



```text

TaskExecutionContext

    taskId



    locals

    result

    error



    cancelRequested



    heldLocks[]

    pendingCancellation



    memoryError

```



Bu sonuncusu özellikle önemli. Task'a özel hata ve kilit durumu burada tutulur.



---



# 34. Tutamaçlar U64 generation-safe olsun



TASK'ta konuştuğumuz modelin aynısını:



```text

high 32 bit = generation

low 32 bit  = slot/index

```



SHARED ve MUTEX için de kullanabiliriz.



Yani:



```text

SharedHandle

MutexHandle

TaskHandle

ObjectHandle

```



aynı genel güvenli handle felsefesine sahip olur.



Bu, uxclz'in mevcut generation-safe modeline de uyuyor.



---



# 35. MIR sözleşmesi



S-030 TASK opcode'larının yanına paylaşılan veri işlemleri gelmeli.



| MIR işlemi          | Görevi                  |

| ------------------- | ----------------------- |

| `SHARED_CREATE`     | paylaşılan hücre/bölge  |

| `SHARED_LOAD`       | kilit doğrulamalı okuma |

| `SHARED_STORE`      | kilit doğrulamalı yazma |

| `SHARED_RETAIN`     | yaşam süresi artır      |

| `SHARED_RELEASE`    | yaşam süresi azalt      |

| `LOCK_ENTER`        | kilit/kilitleri al      |

| `LOCK_EXIT`         | bırak                   |

| `MUTEX_CREATE`      | açık mutex              |

| `ATOMIC_LOAD`       | atomik oku              |

| `ATOMIC_STORE`      | atomik yaz              |

| `ATOMIC_ADD/SUB`    | atomik RMW              |

| `ATOMIC_AND/OR/XOR` | bit atomik işlemleri    |

| `ATOMIC_EXCHANGE`   | değiştir                |

| `ATOMIC_CAS`        | compare-exchange        |



Bellek sırası ilk sürümde opcode parametresi olarak bile taşınabilir ama değer daima:



```text

SEQ_CST

```



olur.



İleride dili bozmadan genişletilebilir.



---



# 36. Native x64



Native Faz 2'de:



```text

ATOMIC

→ std::atomic / platform interlocked



SHARED lock

→ std::mutex



TASK scheduler

→ mevcut runtime + worker pool



PARALEL

→ oneTBB



THREAD / event işi

→ libuv/runtime worker hattı

```



şeklinde uygulanabilir.



Burada uXBasic kaynak semantiği bu DLL'lere bağlı olmamalı.



libuv/TBB yoksa başka provider aynı MIR sözleşmesini uygulayabilir.



---



# 37. JavaScript



JS'de sıradan Worker'lar normal nesne belleğini paylaşmaz.



Bu yüzden:



```text

ATOMIC fixed integers

→ SharedArrayBuffer + Atomics



SHARED fixed scalar/array/TYPE

→ SharedArrayBuffer + descriptor



LOCK

→ Atomics tabanlı mutex

```



olabilir.



STRING/CLASS/LIST/DICT/library object için doğrudan JavaScript object paylaşımı yapılmaz.



Bunlar ya:



```text

provider

message-based service

shared runtime representation

```



kullanır ya da açık desteklenmiyor hatası verir.



Sessiz kopyalama yapıp “shared”mış gibi davranmak yasak.



---



# 38. WASM



WASM threads varsa:



```text

shared linear memory

+

WASM atomic operations

```



aynı sözleşmeyi uygular.



Yoksa:



```text

HOST_PROVIDER_REQUIRED

```



gibi açık hata.



Gerçek paralellik yokken “çalışmış gibi” tek thread'e düşürmek S-030'un son hedefinde kabul edilmemeli.



---



# 39. Ne zaman özellik “taşınabilir” kabul edilecek?



Ben şu minimum ortak kümeyi isterim:



```text

I32/I64/U32/U64/BOOLEAN ATOMIC

SHARED scalar

SHARED fixed TYPE

SHARED array

MUTEX

LOCK

TASK-safe snapshot passing

```



bunlar x64 + JS Worker + WASM worker/shared-memory modellerinde aynı gözlenebilir semantiğe sahip olduğunda temel shared-data sistemi tamamlanmış sayılır.



CLASS/LIST/DICT/library type paylaşımı ikinci katman olabilir.



---



# 40. S-030 Faz 2'yi bloke etmeden uygulanacak sıra



Burada önemli bir pratik karar var.



Bütün SHARED sisteminin bitmesini bekleyip sonra gerçek THREAD yapmak gereksiz.



İşi iki aşamaya bölelim:



### S-030 Faz 2A: Güvenli izolasyon



Önce gerçek worker pool yapılır fakat:



```text

mutable global → yasak

BYREF → yasak

array → yasak

CLASS/LIST/DICT/PTR → yasak

```



Yalnız güvenli BYVAL veriler geçer.



Bu haliyle gerçek native concurrency güvenlidir.



### S-030 Faz 2B: Paylaşılan veri ailesi



Sonra:



```text

ATOMIC

SHARED

MUTEX

LOCK

MemoryRef integration

```



eklenir.



Bu ayrım bence çok önemli. Yoksa S-030'u başka devasa bir projeye bağlayıp yine aylarca “önce altyapı” diye dolaşırız.



---



# Son mimari



Bunu artık tek resimde şöyle görüyorum:



```text

                    uXBasic TASK MODELİ



               SPAWN Worker(args)

                       │

                       ▼

                    TASK

                       │

        ┌──────────────┴──────────────┐

        │                             │

   özel/private veri             paylaşılan veri

        │                             │

   BYVAL snapshot              ┌──────┴───────┐

   local variables             │              │

   task-local state          ATOMIC         SHARED

                               │              │

                         küçük skaler       nesne/bölge

                         tek işlem          açık LOCK

                               │              │

                               └──────┬───────┘

                                      ▼

                                  MemoryRef

                                      │

                      base/length/generation/origin

                      lifetime/share/lock metadata

                                      │

               ┌──────────────────────┼────────────────────┐

               ▼                      ▼                    ▼

             x64                     JS                   WASM

        std::atomic/mutex     SAB + Atomics       shared linear memory

```



Ve kütüphane tipi bunun dışında değil, aynı modele giriyor:



```text

Library Type Descriptor

        │

        ├─ COPY?

        ├─ SHARE?

        ├─ IMMUTABLE?

        ├─ THREADSAFE?

        ├─ THREAD_AFFINE?

        ├─ retain/release

        └─ clone

```



Bence **bu tasarımı S-030'un “paylaşılan veri sözleşmesi” olarak kilitlemek doğru olur**. En kritik kararlar da şunlar: normal görevler izole, `ATOMIC` küçük skalerler için, `SHARED` kendi kilidine sahip, `LOCK ... END LOCK` yapılandırılmış, BYREF asenkron görevlerde kullanılmıyor ve daha sonra açık `BYSHARED` geliyor, MemoryRef ise bütün bunların native bellek yaşam süresi omurgasına dönüşüyor.



## 2026-09-25 — S-149 onayı ve S-030 Faz 1B uygulama kararları (Claude 1 kaydı)



Mete S-149 önerisini onayladı: **`DIM t AS TASK OF I32`** tipli görev tutamacı; düz `TASK` tipsiz kalır (sonucu OBJECT, tipli hedefe açık cast). Uygulamada kilitlenen ayrıntılar (itiraz olursa değişir):

1. `OF` yeni anahtar sözcük değildir; yalnız `TASK`'tan hemen sonra bağlamsal tanınır (S-128'e göre `of` adlı değişkenler bozulmaz). `TASK OF` DIM/REDIM, parametre ve FUNCTION/DECLARE FUNCTION dönüşünde geçerlidir; `TASK OF TASK/TASKGROUP` yasak.

2. THREAD/PARALEL isteğe bağlı `AS <tip>` sonuç tipi alır (`THREAD Worker(x AS I32) AS I32`); `TASK OF T`'ye yalnız bu tipi bildiren hedefin SPAWN'ı, aynı tipte TASK OF değişken/parametre/dizi elemanı ya da `AS TASK OF T` döndüren FUNCTION bağlanabilir. Tipsiz TASK → TASK OF reddedilir; TASK OF → TASK serbesttir. EVENT senkron ve sonuçsuz kalır.

3. Canonical MIR görev sözlüğü (K7) ayrı opcode değil, LIST_NEW/LISTADD kalıbında adlandırılmış kanonik `MIR_CALL`: `TASK_SPAWN/WAIT/JOIN/CANCEL/STATUS/RESULT/ERROR`, `TASK_GROUP_CREATE/ADD/JOIN`. Native x64 Faz 2'de bu adları C ABI'ye bağlayacak; o zamana kadar açık red. Legacy AST-x64 kalıcı açık red.

Ayrıntı ve kanıt: SORUN_TAKIP.md "S-030 FAZ 1B UYGULAMA SONUCU + S-149".



## 2026-09-25 — S-146 görevler arası paylaşılan veri: Mete kararları D1–D6 (Claude 1 kabul etti)



Kaynak ve ayrıntılı gerekçe: `docs/tasarim/UXB_S146_GOREV_PAYLASIMLI_VERI_ONERISI_20260925_TR.md` (Mete'nin cevabı + §8 Claude değerlendirmesi).



- **D1 EVET:** SPAWN hedefinin bütün geçişli çağrı grafiği görev güvenliği açısından denetlenir. Rutin başına etki özeti çıkarılır (READS/WRITES_GLOBAL_MUTABLE, USES_RAW_PTR, USES_SHARED, USES_ATOMIC, USES_UNSAFE_FFI, USES_INPUT, BLOCKS, SPAWNS). Özyineleme sabit nokta ile çözülür. Bilinmeyen FFI ya da dinamik etki fail-closed reddedilir. CONST ancak değer tipiyse güvenlidir.

- **D2 DEĞİŞTİRİLEREK EVET:** `SHARED + ATOMIC + MUTEX + LOCK` birlikte. `GUARDED BY` yok: her `DIM SHARED` verisi kendi `lockId`'sini taşır, `LOCK veri ... END LOCK` statik olarak doğrulanır. `MUTEX` veri dışı kaynaklar (DLL vb.) ve çoklu kritik bölge içindir. `ATOMIC` zaten paylaşımlıdır; kanonik biçim `DIM ATOMIC x AS I64`. `x = a` → LOAD, `a = 10` → STORE, `a += 1` → ADD. Kayıp güncelleme kalıbı hata verir. Bellek sırası SEQ_CST. Açık üyeler: `.LOAD/.STORE/.ADD/.SUB/.EXCHANGE/.CAS`.

- **D3 İKİSİ:** `CLONE` bağımsız kopya, `MOVE` sahiplik devridir. Görevlere özel ayrı yaşam döngüsü kurulmaz; S-134 `copy/clone/drop` modelleri ve sağlayıcılarıyla bağlanır. Kütüphane tipi tanımına `taskTransfer`, `threadSafety` ve `sharedPolicy` alanları eklenecek. Faz 2A'da CLASS/LIST/DICT ve kütüphane tipleri görev sınırından geçmez.

- **D4 HATA:** MUTEX yeniden girişli değildir. Aynı TASK aynı kilidi tekrar alırsa `SELF_DEADLOCK` oluşur. Kilidin sahibi TASK kimliğidir. Çoklu `LOCK a, b` platformdan bağımsız `lockOrderId` sırasıyla alınır ve ters sırayla bırakılır. LOCK transaction değildir. LOCK içinde CANCEL bölüm sonuna ertelenir. LOCK içinde WAIT/JOIN/RESULT/TASKGROUP.JOIN yasaktır.

- **D5 AÇIK RED:** JS/WASM'da paylaşılan bellek ya da atomik yeteneği yoksa ATOMIC/MUTEX/SHARED kullanan program hedef adını içeren bir hatayla reddedilir; sessizce tek iş parçacığına düşülmez. Paylaşım kullanmayan SPAWN mesajlaşmayla çalışabilir. TASK OF T için sağlayıcı yoksa hedef adını içeren red verilir. Canonical MIR senkron referans uygulaması bir doğrulama motorudur, üretim yedeği değildir.

- **D6 EVET:** R1–R6 ve geçişli etki kuralları native Faz 2'den önce AST/MIR semantik kapısına eklenir. Yalnız SPAWN yolu etkilenir; TRIGGER korunur. Bir gövde hem TRIGGER hem SPAWN hedefiyse SPAWN kuralları uygulanır.

- **Sıra:** S-146 izolasyon analizi → Faz 2A (gerçek native async, izole) → Faz 2B (SHARED/ATOMIC/MUTEX/LOCK + MemoryRef paylaşımlı bölge + kütüphane iş parçacığı güvenliği sözleşmesi) → S-134 ile MOVE/CLONE → BYSHARED/PIN. JOINALL ve gelişmiş paylaşım, çekirdek native async'in kapanmasını geciktirmez.



**Claude'un açık itirazları (Mete onayı bekleniyor, belge §8.2):** İ1 SHARED'a kilitsiz erişim ana program dahil her yerde hata olsun; İ2 ATOMIC kayıp güncelleme kuralı genel olsun, tek adımda yapılamayan bileşik atamalar hata versin; İ3 yerleşik ortak durumlar (konsol, dosya kanalları, RND, SHELL, ham bellek, STATIC alanlar, FFI) 2A'da görev gövdesinde reddedilsin (**şimdiden uygulanıyor**, sonradan gevşetilebilir); İ4 LOCK altında bloklama yasağı geçişli olsun; İ5 TASK tutamaçları 2A'da görev sınırından geçmesin.



## 2026-09-26 — S-146 NİHAİ SÖZLEŞME (Mete) — önceki D1–D6 uygulamasının yasak kuralları iptal



Mete, 2026-09-25 tarihli S-146 izolasyon kurallarını (R1–R6, İ1–İ5, "Faz 2A'da şimdilik yasak") nihai dil tasarımı olarak iptal etti. Yerine 15 maddelik nihai sözleşme: normal global/STATIC değişkenler görevlerde serbest ve deyim düzeyinde otomatik senkronize; LOCK yalnız çok-deyimli bölünmezlik; SHARED = yerel veriye görevler arası ömür; ATOMIC = performans depolama sınıfı (x=x+1 dahil CAS'a iner); tüm yaşam döngülü tipler COPY/CLONE/MOVE/RETAIN/SHARE ile sınırdan geçer; BYREF yalnız ömür garantisizse reddedilir; TASK tutamaçları görevler arası geçer + bekleme çevrimi tespiti; RND/dosya/konsol/SHELL/PTR/FFI görevlerde serbest (çalışma zamanı güvenli hale getirir, FFI üst veriyle); tek yasak: görevde END. Tam metin: `docs/tasarim/UXB_S146_GOREV_PAYLASIMLI_VERI_ONERISI_20260925_TR.md` §9. Claude kabul etti; §9.1'deki üç teknik soru Mete'de.



## 2026-09-26 — S-146 Model D (Mete kesin kararı; §9'u tamamlar)



A/B/C reddedildi, **Model D**: normal global/STATIC değişkenler görevlerde doğal kullanılır ve dil garantisi olarak otomatik senkronize edilir (depo başına kilit, tek küresel kilit yok); LOCK çok-deyimli bölüm, otomatik kilitle sahiplik paylaşır (iç içe açık LOCK = SELF_DEADLOCK); ATOMIC performans depolama sınıfı (x=x*2+5 dahil CAS); MUTEX dış kaynak için; UNSAFE seçili güvenceleri kaldıran kaçış kapısı; motorlar arası veri semantiği aynı, zamanlama sırası değil; etki analizi kod üretim bilgisi; tek yasak görevde END. Uygulama sırası 7 adım (belge §10). Claude uygulama kuralı §10.1: deyim içi kullanıcı çağrıları kilitten önce hesaplanır, kilit çağrı boyunca tutulmaz (deadlock yok). Kaynak: `docs/tasarim/UXB_S146_GOREV_PAYLASIMLI_VERI_ONERISI_20260925_TR.md` §10.



## 2026-09-26 — S-146 Model D 1. adım UYGULANDI (Claude 1) + Claude'un ayrıntı seçimleri (Mete onayına açık)

Otomatik senkron + LOCK + ATOMIC + MUTEX + UNSAFE üç motorda (AST, MIR, native x64) uygulandı; legacy AST-x64 açık red.

Ayrıntı: `docs/tasarim/UXB_S146_GOREV_PAYLASIMLI_VERI_ONERISI_20260925_TR.md` §11. Testler `tests/task_sync` (72/72),

`tests/task_model` Model D'ye taşındı (eski "global yasak" negatifleri olumlu teste döndü; 192/192).

Belgede açık bırakılmış ayrıntılar için Claude'un seçimi (değişebilir):

- `ADD(n)`/`SUB(n)` **yeni** değeri, `EXCHANGE(v)` **eski** değeri, `STORE(v)` yazılan değeri döndürür; `CAS(e, n)` TRUE = -1 / FALSE = 0 (karşılaştırma sonucu gibi).

- ATOMIC tipi: I8..U64, BOOLEAN, F32, F64 (STRING/UDT için "LOCK kullanın" tanısı). BOOLEAN'da ADD/SUB yok.

- SELF_DEADLOCK / LOCK_DEADLOCK ölümcül (program durur, TRY yakalamaz, görev hatası olarak tutulmaz) — native'de alt rutin çerçevelerini geri saramadığımız için üç motorda aynı davranış bu.

- LIST/DICT/SET globalleri görevlerde serbest (koleksiyon tablosu zaten kilitli + deyim kilidi).



metenin karari 28.09.2026

Evet. **23.09 tarihli kaynak ZIP'ini esas alarak baktığımda A/B ayrımını artık kaldırmak daha doğru.** Çünkü kaynakta A ve B gerçekte iki bağımsız önişlemci değil. B seçildiğinde önce B'ye özgü web/manifest işleyicisi deneniyor, ardından ortak komut işleyicisi yine çalışıyor. Yani bugünkü durumda **B ≈ ortak önişlemci + birkaç ek komut**.



Bu yüzden senin verdiğin örneğin cevabı da net: **`%%PP B` aktifken `%%FOREACH` zaten çalışıyor.** `FOREACH`, `FOR`, `IF`, `DEFINE`, `SET` gibi yapılar A/B denetiminin dışında ortak ana tarayıcıda işleniyor. Buna karşılık `API_ENDPOINT`, `GEN_FILE`, `HOST_IMPORT`, `BUNDLE_NAME` gibi komutların A'da yapay olarak engellenmesi giderek anlamsızlaşıyor.



## Yeni temel kural



Sistemi iki ayrı komut kümesi olarak değil, iki ayrı **aşama** olarak kurardım:



```text

%%...       = kaynak oluşmadan önce çalışan ÖNİŞLEMCİ

REM %%...   = oluşmuş program hakkında çalışan META SİSTEMİ

```



Aradaki ayrım bu kadar temiz olmalı.



Ham `%%` tarafı bugün yaptığı işleri yapmaya devam eder:



```basic

%%DEFINE

%%SET

%%IF

%%FOREACH

%%INCLUDE

%%TEMPLATE

%%GEN_BLOCK

%%HTML_BEGIN

%%JS_BEGIN

%%WAT_BEGIN

%%API_ENDPOINT

%%HOST_IMPORT

%%ASSET_IMAGE

...

```



Artık bunların hiçbiri A veya B'ye ait değildir. Hepsi **uXBasic Birleşik Önişlemci Komutlarıdır**.



`%%PP A` ve `%%PP B` ise eski programları kırmamak için bir süre kabul edilir ama işlevsel etkileri kalmaz:



```basic

%%PP A

%%PP B

```



ikisi de aynı birleşik önişlemciye gider. Derleyici isterse:



```text

PREPROCESSOR_PP_DEPRECATED_NO_EFFECT

```



uyarısı verir.



---



## `%%FOREACH` ile eski B komutları artık doğal biçimde birleşir



Örneğin bu yasal olmalı:



```basic

%%FOREACH API IN "fish,water,feed"



%%API_ENDPOINT {{API}} GET "/api/{{API}}"

%%FEATURE API_{{API}}



%%ENDFOREACH

```



Mevcut `FOREACH` kodu açısından bunun güzel bir tarafı var: genişlettiği gövdede yeniden `%%` bulursa üretilen metni kaynak akışına geri sokuyor. Yani ikinci turda üretilmiş `API_ENDPOINT` komutları zaten işlenebiliyor.



Dolayısıyla A/B duvarını kaldırmak mevcut mekanizmaya karşı değil, **mevcut mekanizmanın gerçekte yaptığı şeyi resmileştirmek** oluyor.



---



# `REM %%` için önceki tasarımımızı biraz değiştirdim



Burada önemli bir mimari sonucu kaynak kod ortaya çıkardı.



`REM %%` meta satırlarını **mevcut önişlemcinin içinde işlememek** daha doğru.



Şu sıra çok daha temiz:



```text

Kaynak

  │

  ▼

Birleşik %% Önişlemci

  │

  ▼

expandedSource

  │

  ├────► REM %% Meta Tarayıcı

  │

  ▼

Lexer

  ▼

Parser

  ▼

AST

  │

  ◄──── Meta → AST bağlama

  ▼

Semantic / tip / layout / kütüphane

  ▼

MIR

  │

  ◄──── Meta → MIR bağlama

  ▼

MIR doğrulama / optimizasyon

  ▼

x64 / JS / WAT-WASM / MIR yürütme

  │

  ▼

HTML / CSS / JS / manifest / bridge / test / reflection

```



Bu küçük görünen değişiklik aslında çok önemli.



Çünkü:



```basic

%%FOREACH T IN "I32,F64"



REM %%ATTR TEST

FUNCTION Test_{{T}}() AS BOOLEAN

    RETURN TRUE

END FUNCTION



%%ENDFOREACH

```



önce `FOREACH` tarafından iki kez üretilir.



Sonra meta tarayıcı şunu görür:



```basic

REM %%ATTR TEST

FUNCTION Test_I32() AS BOOLEAN

...



REM %%ATTR TEST

FUNCTION Test_F64() AS BOOLEAN

...

```



Böylece meta motoruna tekrar `FOREACH`, `IF`, `INCLUDE`, makro genişletme sistemi yazmamız gerekmiyor.



**Önişlemci üretir, meta sistemi üretilmiş programı inceler.**



Bu ciddi biçimde daha sade.



---



# `REM %%` için onlarca yeni komut da istemiyorum



Önceki tasarımımızdaki:



```text

REM @[...]

REM @{...}

```



ayrımının fikrini koruyabiliriz ama sözdizimini senin istediğin tek biçime indirebiliriz:



```basic

REM %%ATTR ...

REM %%MIR ...

```



Bence başlangıç için **iki ana meta ailesi yeterli**.



`ATTR`, sembolün ne olduğunu söyler:



```basic

REM %%ATTR TEST

REM %%ATTR DEPRECATED "YeniHesapla kullan"

REM %%ATTR REFLECT

REM %%ATTR SERIALIZABLE

REM %%ATTR EXPORT JS

REM %%ATTR EXPORT WASM

REM %%ATTR ROUTE GET "/api/fish/{id}"

REM %%ATTR AUTHOR "Mete"

```



Örneğin:



```basic

REM %%ATTR EXPORT JS

REM %%ATTR EXPORT WASM



FUNCTION Calculate(x AS F64) AS F64

    RETURN x * x

END FUNCTION

```



AST'de `Calculate` bulunur, semantic aşamada gerçek imzası belirlenir ve MIR tarafında kabaca:



```text

FUNCTION Calculate(F64) -> F64



META

    EXPORT.JS   = TRUE

    EXPORT.WASM = TRUE

```



haline gelir.



Programcı artık ayrıca:



```basic

%%EXPORT_BASIC Calculate AS "F64(F64)"

```



diye imzayı ikinci kez yazmak zorunda kalmaz.



Eski `%%EXPORT_BASIC` çalışmaya devam eder. Yeni sistem ise gerçek imzayı derleyiciden çıkarır. Bu daha güvenilir.



---



## `REM %%MIR` farklıdır



Bu:



```basic

REM %%MIR ...

```



"bu sembol nedir?" demez.



**MIR bunu nasıl ele alsın?** der.



Fakat burada biraz fren yapmak gerekiyor.



Örneğin daha önce:



```basic

REM %%MIR INLINE AUTO

REM %%MIR OPTIMIZE SPEED

```



gibi örnekler verdik.



23.09 kaynakta MIR optimizasyon geçişlerine baktım. Şu anda açık biçimde:



```text

constant folding

dead block elimination

```



var.



Gerçek bir fonksiyon satır içi genişletme geçişi görmedim.



Dolayısıyla bugün:



```basic

REM %%MIR INLINE

```



yazıp "çalışıyor" demek süslü bir yalan olur.



Yeni sistemin kuralı şu olmalı:



> `REM %%MIR` politikası ancak onu gerçekten kullanan MIR/arka uç kodu varsa kabul edilir.



Yoksa:



```text

META_MIR_POLICY_NOT_IMPLEMENTED

```



ile reddedilir.



Bu, uXBasic'te kağıt üzerinde özellik birikmesini önler.



---



# MIR konusunda kaynakta bulduğum kritik ayrıntı



Burada önceki tasarımımızı daha da düzeltiyorum.



23.09 kaynakta pratikte **iki MIR gösterimi** var.



Birincisi:



```text

src/semantic/mir_model.fbs



MIRModule

MIRFunction

MIRIRInstruction

```



Bu yapı doğrudan:



```text

x64

JavaScript

WAT/WASM

```



üreticileri tarafından kullanılıyor.



İkincisi ise `src/mir/...` altındaki kanonik MIR kayıtları. Semantic MIR buraya:



```text

semantic_to_canonical_mir_bridge.fbs

```



ile çevriliyor.



Dolayısıyla meta veriyi yalnız kanonik MIR'e koyarsak **x64/JS/WASM görmez**.



Bunun yerine meta verinin gerçek sahibi ortak semantic `MIRModule` olmalı.



Örneğin:



```freebasic

Type MIRMetaRecord

    targetKind As Integer

    targetIndex As Integer



    keyText As String

    valueText As String



    sourceFile As String

    sourceLine As Integer

End Type

```



ve mevcut:



```freebasic

Type MIRModule

```



sonuna yalnız:



```freebasic

metaRecords(Any) As MIRMetaRecord

metaCount As Integer

```



eklenir.



Bu yeter.



Her meta özellik için yeni opcode üretmek gerekmez.



Şöyle bir felaket istemiyoruz:



```text

MIR_TEST

MIR_AUTHOR

MIR_DEPRECATED

MIR_SERIALIZABLE

MIR_ROUTE

MIR_EXPORT

...

```



Bunlar işlem değildir, **veridir**.



---



# AST'yi de şişirmemek gerekiyor



Mevcut `ASTNode` zaten:



```text

kind

value

lineNo

colNo

family

flags

typeName

symbolName

sourceFile

sourceOffset

sourceLength

...

```



taşıyor.



Bunlar `REM %%ATTR` satırını sonraki sınıfa, tipe, metoda veya fonksiyona bağlamak için yeterli.



Bu yüzden önceki:



```text

ASTNode.metaFirst

ASTNode.metaCount

```



önerim bile zorunlu değil.



Daha az müdahaleci çözüm:



```text

MetaRegistry

   directive

   sourceLine

   targetAstNode

   targetMirIndex

```



şeklinde dış registry.



AST'nin temel sözleşmesine dokunmadan ilerliyoruz.



---



# `PreprocessResult` ile `MetaRegistry` kesinlikle ayrılmalı



Bu konuda önceki kararımız doğruymuş.



Mevcut kaynak `preprocess_meta_model.fbs` içinde açıkça:



> önişlemci modelinin parser/AST/MIR'den bağımsız olması gerektiğini



söylüyor.



Bunu bozmayalım.



Dolayısıyla:



```text

PreprocessResult

```



şunların dünyasıdır:



```text

expandedSource

blocks

assets

watImports

manifest

jsonEntries

sourceMap

target

outDir

...

```



Yeni:



```text

MetaRegistry

```



ise:



```text

ATTR

MIR policy

AST hedefi

semantic sembol

MIR hedefi

çözümlenmiş tür/imza

```



dünyasıdır.



Son aşamada ikisi yalnızca **artifact üretirken buluşur**.



---



# Eski B sistemi çöpe gitmiyor



Bu da önemli.



`PreproesssorB` içindeki:



```text

BUNDLE_NAME

API_ENDPOINT

ROUTE

HOST_IMPORT

GEN_FILE

CAPABILITY

...

```



mantığı gayet kullanışlı.



Sorun komutlar değil, "B diye ayrı bir preprocessor varmış" izlenimi.



Örneğin yeni:



```basic

REM %%ATTR EXPORT JS

```



MIR'e kadar gider.



Sonra meta artifact üreticisi bunu mevcut browser manifest biçimine dönüştürür.



Mevcut browser çalışma zamanı ve artifact üreticileri zaten `PreprocessResult` bloklarını/manifestini okuyor.



Dolayısıyla:



```text

REM %%ATTR EXPORT JS

         ↓

AST

         ↓

Semantic

         ↓

MIR gerçek imza

         ↓

MetaEmit

         ↓

mevcut browser manifest

         ↓

mevcut JS runtime

```



olur.



İkinci bir web sistemi yazmaya hiç gerek yok.



---



# EXE ↔ Browser konusunda da mevcut sistemi kullanalım



Kaynakta zaten:



```text

runtime/browser/ux_localhost_bridge.js

```



var.



Ve bu:



```text

http://127.0.0.1:8765

```



üzerinden localhost köprüsü kuruyor.



Dolayısıyla ilk meta sürümünde gidip bir de WebSocket sunucusu yazmanın anlamı yok.



Native hedef:



```text

uXBasic EXE

    ↕

mevcut localhost bridge

    ↕

JavaScript

    ↕

Browser

```



WASM hedef:



```text

uXBasic MIR

    ↓

WASM

    ↕

mevcut ux_wasm_bridge.js

    ↕

Browser

```



olur.



Gerçek zamanlı akış ihtiyacı çıktığında WebSocket ayrıca eklenir.



Bu tam "yeterli ama şişmemiş" yaklaşım.



---



# Kütüphaneler için de yeni sistem kurmuyoruz



Bu da kaynak incelemesinde önemli çıktı.



`library_type_contract.fbs` zaten kütüphane tipleri için:



```text

layout

size

alignment

fields



mirPolicy

jsPolicy

wasmPolicy

nativePolicy

```



tutuyor.



Dolayısıyla:



```basic

REM %%ATTR REFLECT

REM %%ATTR SERIALIZABLE

```



bir kütüphane tipine uygulanıyorsa meta motoru tekrar tip bilgisi icat etmeyecek.



Mevcut kütüphane sözleşmesini okuyacak.



Örneğin tip:



```text

layout = opaque

nativePolicy = native_x64

wasmPolicy = fail_closed

```



ise:



```basic

REM %%ATTR EXPORT WASM

```



yazmak bu yasağı sihirli şekilde aşamaz.



Hata verir.



Meta sistemi mevcut kütüphane sözleşmelerinin **üstünde**, onları geçersiz kılan ayrı bir dünya olmamalı.



---



# Birleşik sistemin son hali



```text

                         uXBasic kaynak

                              │

             ┌────────────────┴────────────────┐

             │                                 │

           %%...                           REM %%...

             │                                 │

             ▼                                 │

   BİRLEŞİK ÖNİŞLEMCİ                          │

   kaynak üretimi                              │

   dosya/blok/asset                           │

   template/web                                │

             │                                 │

             ▼                                 │

       expandedSource                          │

             │                                 ▼

             │                         META SCANNER

             │                                 │

             ▼                                 │

           LEXER                               │

             ▼                                 │

           PARSER                              │

             ▼                                 │

            AST ◄──────────────── MetaBindAST ─┘

             │

             ▼

  SEMANTIC / TYPE / LAYOUT / LIBRARY

             │

             ▼

        ╔═══════════╗

        ║    MIR    ║ ◄──── MetaBindMIR

        ╠═══════════╣

        ║ kod       ║

        ║ tipler    ║

        ║ semboller ║

        ║ metadata  ║

        ╚═════╤═════╝

              │

       ┌──────┼───────┬─────────┐

       ▼      ▼       ▼         ▼

     MIR     x64      JS      WAT/WASM

   yürütme

       └──────┬───────┴─────────┘

              ▼

        MetaEmitArtifacts

              │

      HTML / CSS / JS

      manifest / bridge

      reflection / tests

      documentation

```



## En önemli sınır



Burada "AST ve MIR'den bilgi alıp verebilir" cümlesini de gerçekçi tanımlamak gerekiyor.



`REM %%`:



**AST/MIR'e meta bilgi verebilir.**  

**AST/MIR'den çözümlenmiş bilgi okuyabilir.**  

**Bu bilgiden belge, test listesi, serializer, bridge, manifest, JS/WASM bağlantısı gibi ürünler üretebilir.**



Ama MIR oluştuktan sonra:



> "Şimdi AST'yi geçmişe dönüp değiştireyim, tekrar kaynak oluşturayım, sonra tekrar MIR oluşturayım"



gibi sınırsız döngü ilk sürümde olmamalı.



Bu ikinci derleme geçişi ve sabit nokta problemi yaratır. Derleyiciyi akıllandırmaya çalışırken Ouroboros yazmaya gerek yok.



Kaynak üretimi için zaten güçlü:



```text

%%

```



sistemimiz var.



Yeni sınır çok temiz:



```text

%%          → programı oluşturur.

REM %%ATTR  → oluşan programın ne olduğunu açıklar.

REM %%MIR   → MIR/arka uca politika verir.

MIR meta    → oluşmuş programı inceleyip dış ürünlerini üretir.

```



Bu sistem **kendini geliştirebilen uXBasic** fikrine de yeterli temel sağlar. Çünkü önişlemci uXBasic kaynak üretebilir; meta sistemi derlenmiş programın yapısını okuyabilir; MIR bütün hedeflere ortak bilgi sağlar; artifact sistemi bu bilgiden JS/WASM/browser/native bağlantılarını ve yardımcı kaynakları üretebilir. Ama bunların hiçbiri birbirinin görevini çalmıyor.



Kaynak incelemesine dayalı ayrıntılı teknik yeniden yapılandırma belgesini de oluşturdum:



:chatgpt-content-reference{index="0"}[**uXBasic Birleşik Önişlemci + REM Meta + MIR Yeniden Yapılandırma Belgesi**](sandbox:/mnt/data/UXB_META_PREPROCESSOR_MIR_YENIDEN_YAPILANDIRMA_20260924.md)



Bir sonraki kodlama aşamasında önce **A/B ayrımını kaldıran ama bütün eski `%%` testlerini koruyan küçük yama**, ardından `MetaScanExpandedSource → MetaBindAST → MetaBindMIR` zinciri gelmeli. Bu sırayla yapılırsa sistemi bir kerede parçalayıp sonra parçaları yerden toplamamız gerekmez.



kisaca preprpcessor birlesecek %% preprocessor, rem %% meta komut  yapilacak gerekli planlama yapin. sorun defterlerinde ilgili maddeleri guncelleyin.

tasarim belgesi doc\tasarim klasorunde.





## 2026-10-07 — Mete'nin önerilen çözümlerle devam talimatı (Codex)



Mete'nin "sorunlari cozmeye onerilenlerle devam et" yönlendirmesi,

`docs/tasarim/UXB_INCELEME_KARAR_ONERILERI_20261006_TR.md` içindeki önerilen

uygulama yönünü yetkilendirir. Alternatifler seçilmiş sayılmaz. Yeni talimat,

eski KARAR-BEKLIYOR kayıtlarından önce gelir; Codex tek sorumludur.



B01 sabit adresli sayfalı hücreler; H01-H03 uyumlulukla yapılandırılmış hata

merkezi; D01 aralığa sığan sabit tamsayı istisnası; D02 RETURN'de atama kuralı;

D07 yalnız seçilen dalı çalışan IFF uygulanmaya başlandı. D03-D06 ve önceki

T01-T14 tasarımları aynı yetki kapsamında açık işlerdir. İlgili kodun çalışır

olduğu ayrıca kanıtlanmadan hiçbir madde tamamlanmış sayılmaz.



Uygulama kaydı: `docs/tasarim/UXB_ONERILER_UYGULAMA_20261007_TR.md`.





### 2026-10-07 Codex — kalan öneriler uygulaması sürüyor



Mete kalan işlerin önerilere göre tamamlanmasını açıkça istedi. D03-D06 ve D01

uygulaması kaynakta ilerletildi; ana binary önceki doğrulanmış yayın olarak korunuyor.

Yeni kayıt: `docs/tasarim/UXB_KALAN_ISLER_UYGULAMA_20261007_TR.md`.

`reports/remediation_20261007_remaining/book_h.json`: 98/98 beklentili kitap örneği

AST/MIR/native; 32 beklentisiz dosya kabul sayılmadı. `language_i.json`: 199/199;

`diagnostics_i.json`: 27/27. Sonrasında eklenen sınıf STATIC, koşul ve FINALLY

kapsam testleri ayrı adaylarla tamamlanıyor. Yeni kaynak ana yayına aktarılmadı.

Başka AI ortamı çağrılmadı; dosya silinmedi. Yönetilen sağlayıcı yaşam döngüsü,

web genişliği, yüzey matrisi, büyük kaynak performansı ve S-194 halen açık.



### 2026-10-07 Codex — çalışma sahipliği uygulanması



Tam workspace yolu ile ilişkilendirilen mevcut Claude Code PID 26052 ve

alt süreçleri, Mete'nin tek AI/Codex talimatı doğrultusunda durduruldu.

Masaüstü uygulamalarının genel kapanışı yapılmadı; dosya silinmedi.

Süreç argümanlarının ham metni/gizli bilgiler rapora yazılmadı.



## 2026-10-07 Codex — Mete'nin son görev ayrımı ve kabul hedefi



Son kullanıcı talimatı önceki tek-ortam kısıtına açık istisnadır: mevcut Claude

Code görevi tasarım/belge/özellik taraması ve kendi derlenmiş binary testlerini

yürütebilir. Codex o görevi durdurmaz, yeniden başlatmaz veya yönlendirmez;

kendi kalan kaynak işleri, koordinasyon kayıtları ve gerçek motor kabulüne

odaklanır. Önceki PID 26052 durdurma kaydı tarihsel olarak korunur; yeni görev

ayrımında geçerli çalışma yöntemi değildir. AGENTS ve politika buna göre güncellendi.



Altı motor (AST, MIR, MIR-x64, AST-x64, JS, WAT/WASM) aynı dil davranışını

sağlamalıdır. Açık ret güvenli bir ara durumdur; çalışan özellik/parite kapanışı

sayılmaz. Pseudo/TODO/sessiz başarı kabul edilmez. Tasarımdaki yeni kararlar eski

planlardan önce gelir. Codex kendi aday çıktısı ve ayrı build scratch kullanır;

Claude'un belge/eğitim çıktıları veya compiler/test süreçleri değiştirilmez.

GitNexus MCP bağlantısı doğrulandı; başlangıçta yalnız başka bir repo indeksli.

Aktif uxb kaynak kapsamı ayrıca kurulup ölçülecek; var olan tekdosyaklsoru

analizleri canlı kaynakla doğrulanarak kullanılacak.



## 2026-10-11 Mete - altıncı madde için bağlayıcı karar



Motor sadelestirme onerisi icin henuz onay verilmedi; onceki karar gecerlidir.

Tum uretim kurallari tum motorlara uygulanacak. AST, MIR, MIR-x64, AST-x64, JS

ve WAT/WASM bir komutun tasarlanan davranisini kendi katmaninda saglamali.

Tasarim disi calisma veya hedef destegi yoksa katmana gore degisen sessiz

basari yerine ayni canonical diagnostic code, mesaj semantigi, cikis durumu ve

structured output sozlesmesi kullanilacak.



Codex bu karari S-410 library type provider tanilarinda uygulamaya aldi.

S-409/T09 halen oneridir ve koddan kaldirilmayacak veya motorlar birlestirilerek

yonlendirilmeyecek.



## 2026-10-12 Mete - parantezsiz cagri icin baglayici karar (sohbetten; Claude kaydetti)



Mete, Kilavuz V2 oturumunda su karari verdi: parantezsiz `Selam "Ayse"` gibi bir

fonksiyon calismamali, derleyici parantez istemeli. Anlami: `SUB`, `FUNCTION` ve

metot cagrisi parantezle yazilir; parantezsiz bicim (`Selam`, `Selam "Ayse"`,

`Yaz k`, `Artir n`, `o.Selam`, `o.Yaz 5`) bir dil ozelligi DEGILDIR ve sessizce

yok sayilmayacaktir, acik derleme hatasi verecektir. `CALL Ad` zaten

"CALL: missing (" ile reddediliyor.



Bugunku davranis (bin/uxb_kilavuz_20261007.exe, AST/MIR/x64/JS): parantezsiz cagri

cikis kodu 0 ile hicbir sey yapmadan geciyor; BYREF degisken degismiyor. Bu karara

aykiri bir sessiz kusurdur: SORUN_TAKIP S-440 (durum ACIK-TASARIM-KARARI-KAYITLI).

Kabul olcutu: kayittaki programlar altı yolun hepsinde ayni canonical diagnostic

code ve ayni mesaj semantigiyle derlenmez (2026-10-11 ortak tani kodu karari);

parantezli bicim degismeden calisir; yeni model testi eklenir. Kod degisikligi

Codex'tedir; Claude yalniz kilavuz (Bolum 8.1, 23.3, 23.6) ve kayitlari guncelledi.



## 2026-10-13 Codex uygulama notu - S-440 / S-479



S-440 karari uygulandi: `IDENT` veya `FIELD_EXPR` olarak kalan callable-shaped

statement'lar ortak parser sinirinda `UXB_CALL_PAREN_REQUIRED` ile reddediliyor.

Tanı katalog, parser bridge, parser JSON ve ortak failure JSON yollarinda ayni

kodu tasiyor. Iki negatif ornek yedi hedef fiilinde 14/14, parantezli pozitif

ornek 1/1 gecti. `run_all_model_tests.ps1` icinde `diagnostics` paketi olarak

kalici regresyon testi bulunuyor.



S-479 icin runtime execution sozlesmesi geri baglandi ve `build_64.ps1 -Force`

exit 0 verdi. Secili model regresyonu 138/138 PASS'tir. Kilavuz V2'nin tum

yeniden olcumu ayri belge/olcum gorevi olarak acik tutulur.



## 2026-10-13 Codex uygulama notu - S-441



Mete'nin tum uretim yollarinda ayni tasarim disi davranis icin ortak ret ve

canonical tani kodu karari uygulanmistir. `CONST` salt okunur kabul edilir;

`A = 4`, `A += 1`, yordam ici yazma ve bilinen `BYREF` parametresine `A`

aktarimi `UXB_CONST_ASSIGNMENT` ile reddedilir.



Parser kapisi AST yolunu da kapsar; semantic Step3 ayni kontrolu koruyucu

olarak tekrarlar. Lexical scope owner AST parent zincirinden bulunur. Yerel

`DIM`/parametre ust kapsam `CONST` adini golgeler; bu nedenle genel string

aramasi kullanilmaz.



Kanit: S-441 matrisi 35/35 PASS, S-440 + numeric/library/iterator/routine/

exception secili regresyonu toplam 188/188 ve 7/7 paket PASS. Ayrintili

uygulama belgesi: `docs/tasarim/UXB_S441_CONST_YAZMA_TANI_DIKEYI_20261013_TR.md`.



## 2026-10-13 Codex uygulama notu - S-442 UNION ortak MIR



UNION alanlari sinif `FIELD_LOAD/STORE` veya `U.B` pseudo-variable degildir.

Baglayici canonical sozlesme `MIR_UNION_FIELD_LOAD/STORE(root, field, offset,

width, type)` olarak kilitlendi. Bilesik atama, `INCDEC_STMT` ve

`INCDEC_EXPR` bu sozlesmeye iner; hedef backend'ler kendi storage modeline

uygular. WAT ilk halkada her UNION kokunu 256 byte'lik linear-memory lane'e

baglar ve 1/2/4-byte integer alanlarin layout offset'lerini uygular. 8-byte,

F32/F64 typed storage ve UNION dizi/index semantigi sonraki gorevdir.



Kanit: `run_union_overlay_tests.ps1` 6/6; secili regresyon 174/174, 7/7;

`build_64.ps1 -Force` exit 0. Ayrinti:

`docs/tasarim/UXB_S442_UNION_ORTAK_BELLEK_MIR_20261013_TR.md`.



## 2026-10-13 Codex uygulama notu - S-443 MAGIC bitwise coverage



Overloaded `MAGIC AND`, `MAGIC OR` ve `MAGIC XOR` ifadeleri primitive opkod

degil canonical `CALL` olarak lower edilir. ADIM25 `BINARY` beklenen opcode

ailesine `CALL` eklendi; primitive opkod delilleri korunuyor. Iki fixture,

AST/MIR/MIR-x64/JS yuzeylerinde toplam **8/8 PASS**. `MAGIC CALL/GET/SET`

bu karar tarafindan kapanmis sayilmaz. Ayrinti:

`docs/tasarim/UXB_S443_MAGIC_BITWISE_OPERATOR_MIR_COVERAGE_20261013_TR.md`.



## 2026-10-13 Codex uygulama notu - S-444 JS uncaught exception



S-444 için bağlayıcı sınır: üst düzey yakalanmayan `THROW` ve başarısız

`ASSERT` tüm üretim kuralları gereği JS'te sessiz başarı olamaz. JS `RET`

üreticisi ortak MIR exception durumunu denetleyip `Error` fırlatacak şekilde

güncellendi. İki fixture JS/Node'da **4/4 PASS** verdi.



Kullanıcı yordamı async `await` çağrısından çıkan hatanın çağıranın

`TRY/CATCH`'ine aktarılması ayrıca planlanacaktır; bu kayıt tam JS exception

parity'si iddiası taşımaz.



## 2026-10-13 Codex uygulama notu - S-445 DLL argüman tip listesi



Typed `CALL(DLL)` metadata konumunda bilinmeyen tek öğeli argüman tipi, gerçek

çalışma zamanı STRING argümanı gibi ABI'ye sızamaz. Ortak parser tanısı

`UXB_FFI_ARGUMENT_TYPE_LIST` olarak bağlandı; x64 planlayıcısında da bağımsız

savunma kapısı bulunuyor. Beş hedef yüzeyli negatif test **5/5 PASS** verdi.

Geçerli tip listelerinin ABI davranışı mevcut FFI testleriyle korunur.



## 2026-10-13 Codex — S-446 F32 parity kararı



F32 saklama sınırı ve yedi anlamlı hane metin çıktısı AST, canonical MIR,

MIR-x64 ve JS yollarında aynıdır. F32 aritmetik sonucu MIR `resultType` ile

korunur; JS `Math.fround`/`ux.formatF32` kullanır. Kabul kanıtı

`run_s446_f32_tests.ps1`: **4/4 PASS**; çıktı

`1.677722e+07 | 1 | 0.1 | 1.25`. WASM aynı karara dahil edilecek ayrı test

halkasıdır ve bu kayıtta kapanmış sayılmaz.



## 2026-10-13 Codex — S-480 geri bağlama kararı



S-480'de eski çalışma zamanı davranışı geri bağlandı, fakat kapasite ve hata

bildirimi sessiz taşma bırakmayacak şekilde açık kurala bağlandı: AST dizi

indisleri başarısızlıkta başarı gibi kullanılamaz, çok boyutlu diziler ortak

düz indis hesabına iner, `I32` ondalığı sıfıra doğru keser, `CONTINUE` eşleşen

döngüde gövde sonrasına gider, 1024 sıradan değişken kapasitesi aşılırsa

canonical çalışma zamanı tanısı verilir ve DLL PTR/I64/U64 temsilleri ABI'ye

uygun biçimde geri geçirilebilir. Kanıt: S-480 **8/8**, array params

**63/63**, AST/MIR continue ve değişken/PTR probları. Tam külliyat ve WASM

paritesi bu kararla kapanmış sayılmaz.



## 2026-10-13 Codex — S-483 OOP sessiz davranış kapıları



Alan gizleme varsayılan olarak hatadır: türetilmiş sınıf aynı adlı taban alanı

veya özelliği yeniden bildiremez. Kurucu gövdesindeki `ME.Metot()` sanal çağrısı

da kurulmamış/yarı kurulmuş nesne üzerinde dispatch belirsizliği yaratmaması

için reddedilir; `ME.alan` erişimi serbesttir. Kanıt: iki yeni negatif vaka ile

OOP parity **122/122**. Parametreli taban kurucusu ve `SUPER(...)` lowering'i

henüz bu kararla uygulanmış sayılmaz; S-485/S-487 devam eder.



## 2026-10-13 Codex — S-485 ve S-497 uygulama kararları



`NEW Child()` için parametresiz taban kurucuları örtük olarak tabandan

türetilmişe doğru çağrılır. Parametreli taban kurucusu argümansız çağrılmaz;

çağrı sözleşmesi `SUPER(...)` lowering'i ile ayrıca tanımlanacaktır. Kanıt:

OOP parity 126/126 ve `constructor_inheritance_chain` dört OOP yüzeyinde

geçti; JS/Node da doğru sırayı verdi.



Parser, alan atamasında gömülü `=` ile en üst düzey `AND`/`OR`/`XOR` ağacını

yanlış ilişkilendiremez. Atama sağ tarafa kaldırılır ve `ASSIGN_STMT` olarak

korunur. S-497 koşucusu AST, MIR, MIR-x64, AST-x64, JS ve WAT/WASM artifact

yüzeylerinde 6/6 PASS verdi.



## 2026-10-13 Codex — S-504 karşılaştırma sonuç türü



Ondalık operandlar yalnız kıyaslama domain'ini belirler; `EQ/NE/LT/LE/GT/GE`

sonuçları her zaman canonical `BOOLEAN`'dır. Bu sözleşme, x64'te Boolean'ın

`-1/0` bit deseninin F64 slotuna yazılmasını engeller. Kanıt:

`run_s504_f64_compare_tests.ps1` dört yüzeyde 4/4 PASS.



## 2026-10-13 Codex — S-498/S-499 tanı ve provider kapıları



Çalışma anı AST/MIR hataları compiler'ın ortak tanı listesine eklenir ve hem

`all_diagnostics.json` hem `vscode_diagnostics.json` yazılır. Ayrı native/JS/WASM

süreçlerinin tanıları compiler dosyasına ait sayılmaz; bunlar hedef koşucusunun

kanalıdır. S-498 koşucusu **4/4 PASS** verdi.



Birinci sınıf kütüphane tipi manifestindeki `*_provider` alanları yalnız ABI

iddiasıdır. Her hedef için provider registry'si ve type capability kontrolü

zorunludur. `RATIONAL` için kayıtlı provider yalnız MIR olduğundan AST, native,

JS ve WAT/WASM hedefleri yanlış scalar lowering'e düşmeden

`UXB_LIBTYPE_PROVIDER_UNAVAILABLE` / `target_validation` ile reddedilir. S-499

koşucusu MIR başarı yolu ve yedi açık ret yolu dahil **8/8 PASS** verdi. Kapı,

otomatik yüklenen ama kaynakta kullanılmayan referans tipleri denetlemez; aksi

halde sıradan `F64` ve diğer ilkel programlar gereksiz yere bloke olur.



## 2026-10-13 Codex — S-505/S-506 kanonik sonuç ve dönüşüm kararı



Karşılaştırma sonuçları `BOOLEAN` olarak üretilir; fakat bu değere uygulanan

tekli `-` aritmetik `NEG` işlemidir ve sonucu `I64` olmalıdır. MIR modülünün

sonlandırma kapısı, semantik metadata sızıntısından bağımsız olarak

`BOOL/BOOLEAN` işaretli `NEG` sonuçlarını `I64`'e normalize eder. Böylece

MIR yorumlayıcı, MIR-x64 ve diğer tüketiciler aynı kanonik değeri kullanır.



AST çalışma zamanında FLOAT'tan `I8/I16/I64/U8/U16/U32/U64` dönüşümünün ortak

yardımcıları `Fix` kullanır; genişlik maskesi ve signed yorumu sonradan

uygulanır. Bu, FreeBASIC `CInt/CLngInt` yuvarlamasını dilin sıfıra doğru kesme

sözleşmesinden ayırır. Kanıt: S-505 **7/7**, S-506 **5/5**, seçili model turu

**20/20**.



## 2026-10-14 Codex — güncel uygulama kanıtı



S-502, S-503, S-508 ve S-509 kapanışları sonraki uygulama halkasına işlendi.

F32 dizi yükleri fiziksel F64 çalışma yuvasında mantıksal F32 türünü korur;

`FIX` artık builtin registry ve legacy AST-x64 dönüş yolu tarafından I32

olarak tanınır. Beş yüzeyli koşucular S-502/S-503/S-508 için **5/5 PASS**;

seçili merkezî model turu **27/27** ve **5/5 paket**; tam derleme başarılıdır.

S-509, S-503 ile ilişkili tarihsel bir MIR-x64 gerilemesiydi ve güncel

`isFloatWide` sözleşmesiyle kapatıldı. Sıradaki aktif kaynak işi S-219

ROL/ROR genişlik semantiğidir; kabul ölçütü bütün üretim yollarında aynı

sonuç veya aynı açık ret olacaktır.



## 2026-10-14 Codex — S-219 uygulama kararı ve kapanış



`ROL/ROR` genişliği hedef backend'e bırakılmayacak; canonical tür sonucu tüm

üretim yollarının bağlayıcı girdisi olacaktır. AST runtime, semantik MIR,

MIR-x64 yüzey emitter'ı, JS ve WAT aynı genişlik/signedness sözleşmesini

uygular. `ROL=`/`ROR=` de bu kapsamdadır. Kanıt koşucusu **6/6 PASS** verdi.

S-219 artık `YAPILDI-DOGRULANDI`; sonraki açık halka sorun listesindeki bir

sonraki kaynak düzeltmesidir.



## 2026-10-14 Codex — S-510/S-511/S-512 F32 değeri kanonikleştirme kararı



`F32`, çıktı biçimi değil saklama türüdür. Bildirim, açık dönüşüm, alan veya

dizi saklama sınırında IEEE tek duyarlık yuvarlaması yapılır; sonraki aritmetik

aynı yuvarlanmış değeri görür. Bu karar tüm gerçek üretim yollarının ortak

MIR sözleşmesine bağlandı.



- MIR interpreter: `UXBInterpApplyDeclaredType` F32 değerini `CSng` ile

  yuvarlar.

- Semantic MIR: `F32(...)` çıkarımı F32 arithmetic opcode seçimini korur.

- Legacy AST-x64: DIM initializer store gerçek `initFloatKind` ile seçilir;

  F32 `MOVSS`, F64 `MOVSD` kullanır.

- Kanıt: S-510 runner **5/5**, merkezi seçilmiş tur **46/46, 8/8**, build exit 0.



S-510, S-511 ve S-512 `YAPILDI-DOGRULANDI` kabul edilir. WAT/WASM F32

runtime yürütmesi bu halkadan ayrı açık görevdir. Tasarım belgesi:

`docs/tasarim/UXB_S510_S511_S512_F32_DEGER_PARITESI_20261014_TR.md`.



## 2026-10-14 Codex — S-459/S-460 örtük STRING-sayı dönüşümünü kapatma



`STRING`/`WSTRING` ile numeric operand aynı ikili ifadede örtükçe karışmaz.

Sayıya metin, metne sayı dönüşümü kaynakta açıkça `STR`/`VAL` ile yazılmalıdır.

Registry/provider tarafından çözülen birinci sınıf kütüphane operator'ü bu

genel primitive kuraldan önce gelir; çekirdek özel tip yığını büyütmez.



Canonical hata `UXB_MIXED_STRING_NUMERIC` hem terminal hem structured

diagnostics kaydında aynıdır. Kanıt **29/29 PASS**: AST, MIR, MIR-x64, AST-x64,

JS ve WAT negatifleri ile AST/MIR/native/JS pozitif açık dönüşüm yolu.

S-459 ve S-460 `YAPILDI-DOGRULANDI` kabul edilir. Tasarım belgesi:

`docs/tasarim/UXB_S459_S460_KARISIK_STRING_SAYI_TIP_KAPISI_20261014_TR.md`.



## 2026-10-14 — S-464 kararı: BOTH sonucu süreç kapısıdır



`--interpreter-backend BOTH` karşılaştırma raporu yalnız gözlem dosyası değildir;

AST ve MIR'in gözlenebilir program çıktısı eşleşmiyorsa çalıştırma başarılı

kabul edilmez. Satır sonları normalize edilir, wrapper metadata'sı

(`result_type`, `return_value`) tek başına mismatch sayılmaz. Gerçek ayrışma

`UXB_INTERPRETER_COMPARE_MISMATCH` ile ortak tanı sözleşmesine, layer event'e,

structured diagnostics'e ve çıkış 25'e yazılır. S-464 kanıtı 3/3 PASS'tir;

güncel pozitif külliyatta eşzamanlı gerçek mismatch fixture bulunmamaktadır.



## 2026-10-14 — S-500 kararı: provider tanısı da ABI sözleşmesidir



Birinci sınıf kütüphane tipi provider sözleşmesi yalnız provider adını ve çağrı

ABI'sini değil, hedef kapısı ve çalışma zamanı hatalarının structured tanı

alanlarını da kapsar. `MISSING`, `TYPE_MISMATCH` ve `UNAVAILABLE` aynı

`library_type` alan ailesinde, doğru aşama ve iki dilli mesaj/ayrıntı/hint ile

üretilir. Kanıt **2/2 PASS**. S-501'in gerçek Türkçe harf politikası ayrı karar

olarak açık kalır.



## 2026-10-14 — S-134 B3 bağlayıcı lifecycle lowering kararı



Birinci sınıf kütüphane tipi için implicit sahiplik aktarımı canonical MIR'de

manifest `copy_model` değerinden türetilir: `clone -> TYPE.CLONE`,

`retain -> TYPE.RETAIN`. `TYPE.COPY` yalnızca kaynakta açıkça çağrılan

provider hook'udur.



Managed scalar local ve BYVAL parametreler lifetime sınırında `TYPE.DROP` alır.

Temizleme ters bildirim sırasındadır. BYREF parametre caller storage alias'ıdır;

callee DROP üretmez. Explicit DROP sonrası tekrar gelen cleanup provider

değeri boşalttığı için güvenli no-op olmalıdır.



Bu kararın uygulama kanıtı: `build_64.ps1 -Force` exit 0 ve library type

koşucusu **43/43 PASS**. JSON MIR kontrolleri `CLONE`, `RETAIN`, `DROP` ve

exception propagation sentetik RET yolunu doğrudan doğrular. Tasarım belgesi:

`docs/tasarim/UXB_S134_B3_LIFECYCLE_LOWERING_20261014_TR.md`.



Takip işi B4'tür: provider ABI kaydı manifest provider adını gerçek target

registry, sürüm, paket, capability ve lifecycle operation tablosuyla

eşleştirecek. Native/JS/WASM runtime provider'i bulunmayan hedefte başarı

değil, hedef-adlı structured red bağlayıcıdır.



## 2026-10-14 — B4.1 provider operation ABI kararı



Provider ABI'nin minimum bağlayıcı sırası: hedef/provider kaydı, statik tip

eşleşmesi ve operation eşleşmesidir. Provider adı kayıtlı diye manifestin

ilan ettiği her `TYPE.OPERATION` çalışıyor kabul edilmeyecek. MIR provider

dispatch'inden önce operation registry kontrolü yapılacak; yoksa

`UXB_LIBTYPE_PROVIDER_OPERATION_UNAVAILABLE` canonical kodu, `library_type`

katmanı, `provider_call` aşaması ve iki dilli structured ayrıntıyla verilecek.



B4.1 uygulama kanıtı: `RATIONAL.CMP` negatif fikstürü; library suite

**44/44**, S-500 tanı koşucusu **3/3**. B4.2 görevi manifest sürüm/

dependency/capability alanlarını target provider registry ile bağlamaktır.

Gerçek native/JS/WASM provider parity'si ancak bu metadata kapısı ve runtime

oracle'i kapandıktan sonra kabul edilecektir.



## 2026-10-14 — B4.2 capability metadata kararı



Manifest `capabilities` alani doluysa hedef provider ABI'sinin zorunlu

iddiasidir. MIR hedefi icin `MIR_PROVIDER` token'i bulunacak ve registry bunu

secilen provider icin tanıyacak; aksi halde `UXB_LIBTYPE_PROVIDER_UNAVAILABLE`

ile ortak hedef reddi verilecek. Capability alani boş olan eski manifestler

geriye uyumlu kalacak.



Kanıt: capability eksik negatif manifestiyle library **45/45**, S-499 **8/8**,

S-500 **3/3**. B4.3 version/dependency solver'i ve B5 gerçek hedef provider

runtime parity'si bu kararın sonraki görevleridir.



## 2026-10-14 — Genel veri tipi ve birinci sinif kutuphane tipi tasarim karari



Yeni baglayici tasarim belgesi:

`docs/tasarim/UXB_GENEL_VERI_TIPI_VERI_YAPISI_VE_BIRINCI_SINIF_KUTUPHANE_TIPI_SISTEMI_20261014_TR.md`.



Karar: primitive, TYPE/STRUCT/UNION, CLASS/INTERFACE, ARRAY, collection,

handle, TASK ve library tipleri ortak TypeDescriptor + StorageDescriptor +

ownership/lifecycle + operation/conversion + ABI/provider sozlesmesinden

gececek. Semantic type identity ile native/JS/WASM fiziksel storage'i

ayrilacak. `PTR` raw byte pointer olarak kalacak; typed pointer/MemRef ayri

provenance ve bounds metadata tasiyacak. `RATIONAL`, `COMPLEX`, `MATRIX`,

`TENSOR`, `POLYNOMIAL` gibi tipler cekirdege ozel TypeKind yiginina

eklenmeyecek; provider ve canonical MIR operation olarak eklenecek.



Mevcut parser/AST ve MIR opcode'lari additive adapter ile korunacak. Tasarim

geregi tum degerler zorunlu 16-byte descriptor'a cevrilmeyecek; POD direct,

managed/opaque tipler descriptor veya handle kullanacak. `STRING` canonical

UTF-8, `LEN` code point, `BYTELEN` byte sayisi olacak; WSTRING ayri wide-text

ABI'si olarak kalacak. Managed raw MEMCOPY yasak; clone/retain/move/drop

descriptor-driven olacak. Alti hedefte feature destegi veya ayni canonical

diagnostic zorunlu.



Durum: belge hazir, kod uygulamasi baslamadi. Siradaki uygulama gorevi

TypeDescriptor v2 + StorageDescriptor metadata'sini mevcut type registry,

layout ve MIR modeline additive baglamak; sonra string descriptor/WASM POD

linear-memory ve provider parity halkalarina gecmektir. B4.3 version/dependency

solver, B5 gercek native/JS/WASM provider parity'si ve TASK OF T hala aciktir.





## 2026-10-14 Mete kararı — eski AST-x64 dondurulmaz

Eski AST-x64 (`bld --build-x64 --x64-mode AST`) dondurulmayacak; tüm motorlar gibi aynı dil davranışını verecek şekilde çalışacak ("açık ret" kalıcı çözüm değil, ara durumdur). Önceki bekleyen soru: S-157-L. Uygulama sahibi: Codex (kaynak), doğrulama: Claude (değer düzeyinde, altı yolda). Ayrıntı: `ai_koordinasyon/DURUM.md` 2026-10-14 17:04.



## 2026-10-15 Mete kararları — temizlik, yayın ve tasarım istekleri

Kaynak: Mete'nin sohbet mesajı (2026-10-15). Uygulama ve kanıt: `ai_koordinasyon/DURUM.md` 2026-10-15 14:46, `TEMIZLIK_GUNLUGU_20261015.md`, `DOSYA_ENVANTERI_VE_TEMIZLIK_ONERISI_20261014.md` bölüm 11, `TASARIM_SORULARI_CEVAPLAR_20261015.md`.



**Verilen kararlar.**

1. 14 Ekim envanterindeki öneriler aynen uygulanır; **zip dosyaları silinmez**, "sor" satırları kalır, "temizle" kararı olanlar kaldırılır. Uygulandı (≈ 35,5 GB).

2. Kaynak, kütüphaneler, **tasarım belgeleri ve tüm dokümantasyon** GitHub'a gönderilir. Bu, 14 Ekim önerisindeki "tasarım belgeleri özel kalsın" maddesini ve `.gitignore`'daki `/ai_koordinasyon/`, `/docs/tasarim/`, `/spec/` dışlamalarını geçersiz kılar. Uygulandı: `yayin/20261015` dalı.

3. Claude, Codex ve ChatGPT konuşma/hafıza dosyaları da gönderilir; dosya başına GitHub sınırı 100 MB. Uygulandı (`konusma_arsivi/`; gizli anahtarlar yayın kopyalarında silindi).

4. **OOP çok güçlü olacak**: uXBasic nesne yönelimli paradigmayla doğdu; çoklu kalıtım, çoklu miras ve karışım (`MIXIN`) dahil zengin bir nesne sistemi hedeflenir. 15 Eylül önerisindeki "çoklu durum kalıtımı yoktur" maddesi geçersizdir. Seçenek A/B/C kararı bekliyor (S-555).

5. `SUB` ve `FUNCTION` önden `DECLARE` ile bildirilmelidir (S-544; sıkı kural mı, uyarı mı: bekliyor).

6. İstenen yeni özellikler ◇ HEDEF ve ayrı kayıt olarak girdi: dosya kanalı için değişken/`TYPE` tutamacı (S-548, S-549), Python tarzı `{}`/`[]`/`()` veri sabitleri ve `LIST`/`DICT`/`SET`/`TUPLE`/`DATAFRAME` (S-551, S-552), `DATA`/`READ`/`RESTORE` (S-550), `NONE`/`NODE`/`NAN` tipleri (S-553, S-554, S-564).



**Bekleyen kararlar (Mete).** S-544 (öneri: sıkı kural), S-555 (öneri: seçenek C), S-554/S-564 (öneri: `NONE`/`NODE` eklenmesin, `NULL`/`NOTHING` çalışsın), S-549 ve S-551 tasarım onayı, eski `DATA`/`READ`/`RESTORE` kaynağının yeri, konuşma kayıtlarında görünen hizmet anahtarlarının yenilenmesi, `yayin/20261015` dalının `main`'e birleştirilmesi, DLL paketlerinin GitHub Release olarak yüklenmesi (önce üçüncü taraf lisans kontrolü).



**Görev sahipleri.** Kaynak düzeltmeleri: Codex. Altı yolda değer düzeyinde doğrulama ve kitabın yeniden üretimi: Claude. Yerel `main` (07550bb) gerçek e-postalı bir commit taşır ve olduğu gibi gönderilmemelidir; yayın `yayin/20261015` dalındadır.



## 2026-10-15 (akşam) Mete kararları — sıkı DECLARE, tasarım onayları, NULL/NOTHING, anahtarlar

Kaynak: Mete'nin sohbet mesajı (2026-10-15 akşam). Uygulama ve kanıt: `ai_koordinasyon/DURUM.md` 2026-10-15 18:35; sözleşmeler: `docs/tasarim/UXB_S544_S549_S564_DECLARE_DOSYA_TUTAMACI_NULL_20261015_TR.md` ve `docs/tasarim/UXB_S550_S551_DATA_READ_RESTORE_VE_VERI_SABITLERI_20261015_TR.md`.



**Verilen kararlar.**

1. "Kararların hepsi önerdiğim gibi olsun": önceki turdaki öneriler geçerlidir. Sonuç: `NONE` ve `NODE` **eklenmeyecek**; yokluk `NULL`/`NOTHING` ile, düğüm `CLASS`/`TYPE` ile ifade edilir (S-554).

2. **`DECLARE` kuralı sıkı olacak:** tanımdan önce `DECLARE`siz kullanım derleme hatasıdır; tanım çağrıdan önce geliyorsa `DECLARE` gerekmez (S-544).

3. **`NULL` ve `NOTHING` çalışacak** (S-564); `NIL` istenmedi.

4. **Tipli dosya tutamacı (`FILE_HANDLE`) ve `FREEFILE`** (S-549, S-548) ile **Python tarzı veri sabitleri** (S-551) tasarımları onaylandı.

5. **`DATA` / `READ` / `RESTORE` etiket tasarımlı olacak** ve BASIC tarzında program içi veriyi okuyacak; dizilere, `LIST`, `DICT`, `SET`'e aktarım için kullanılabilecek (S-550). Eski uygulamanın kaynağı aranmaz, yeniden tasarlandı.

6. Parantez, küme parantezi ve köşeli parantezle yazılan sabitler `LIST`, `DICT`, `SET` yapılarına kolayca yüklenecek; sabit hedef tipe göre yorumlanır (S-551).

7. **Anahtarlar:** yapay zekâ hizmeti anahtarları GitHub'a **gönderilmez**; yerel belgelerde olduğu gibi **kalır** (yenileme istenmedi). Yayın kopyalarında anahtarlar silinmeye devam eder, özgün dosyalar değiştirilmez.

8. **Çoklu kalıtım (A/B/C):** seçeneklerin içeriği anlaşılmadı; sade anlatım kitabın 11.12 bölümüne yazıldı. Son onay bekleniyor (S-555, varsayılan C).



**Bekleyen kararlar (Mete).** S-555 son onay (A/B/C); kararın kapsamı dışında kalan küçük öneriler: tanımsız `DECLARE` için derleme hatası (belge 1.7), `DELETE k` sonrası `k = NOTHING` otomatiği (belge 3.4), DATA ve veri sabitleri belgesindeki varsayılanlar V1–V8; bu turun belgelerinin GitHub dalına eklenmesi; `yayin/20261015` dalının birleştirilmesi; DLL paketleri için GitHub Release (önce üçüncü taraf lisans kontrolü, "önerdiğin gibi" kapsamında ama henüz yapılmadı).



**DLL Release (aynı akşam, ikinci mesaj).** Mete: DLL paketleri GitHub Release olarak yüklensin; **lisans kontrolü gerekmiyor** (kütüphaneleri seçerken lisanslara göre seçti); **e-posta adresinin belgelerde geçmesi sorun değil**; GitHub hesabını bugüne dek yalnız Mete, Claude, Codex ve GitHub Copilot kullandı (bu yüzden `gh` oturumuyla Release ve dal işlemleri yapılabilir). Sonuç: `libraries-win64-20261015` Release'i yayında (DURUM 2026-10-15 18:48). Yukarıdaki bekleyenler listesinden "DLL Release (lisans)" maddesi düştü.



**Uygulama sırası önerisi (Codex karar verir).** (1) `NULL`/`NOTHING` anlam kapısı, (2) tanımsız rutin çağrısı açık ret (S-545/S-329) ve `DECLARE THREAD/…` biçimleri (S-395), (3) sıkı `DECLARE` ve üç dosyanın güncellenmesi, (4) `FREEFILE` ve `FILE_HANDLE`, (5) veri sabitleri ve etiketli `DATA`/`READ`/`RESTORE`. Altı yolda doğrulama ve kitap: Claude.





## 2026-10-16 (gece) Mete kararları — çoklu kalıtım B, çakışma anahtar sözcükleri, varsayılanlar, belgelerin GitHub'a eklenmesi

Kaynak: Mete'nin sohbet mesajı (2026-10-16 23:03). Uygulama ve kanıt: `ai_koordinasyon/DURUM.md` 2026-10-17; plan: `ai_koordinasyon/OOP_DUZELTME_PLANI_20261016.md`; tasarım: `docs/tasarim/UXB_S555_COKLU_KALITIM_B_VE_CAKISMA_DENETIMI_20261016_TR.md`.



**Verilen kararlar.**

1. **Çoklu kalıtım: B seçeneği** («b ile devam»): gerçek çoklu kalıtım. Karar S-555'e (`ACIK-TASARIM-KARARI-KAYITLI`) işlendi.

2. **Çakışma:** aynı adlı iki metot çakışırsa derleyici onları sessizce birleştirmez; miras alan sınıf anahtar sözcüklerle kararını yazar (`OVERRIDE`, `PREFER`, `RENAME … AS`, `EXCLUDE`, `SUPER[Taban]`; bağlamsal sözcükler, yeni ayrılmış sözcük yok). Mete'nin sorusuna cevap: **evet**. Kayıt S-595.

3. **«Sorularının cevapları varsayılanlarını uygulamandır»:** önceki turlarda önerilen varsayılanlar geçerlidir. Sonuçlar: tanımsız `DECLARE` derleme hatası (`UXB_DECLARE_MISSING_DEFINITION`, S-544 notu); `DELETE k` sonrası `k = NOTHING` (S-574 hedefi, `NOTHING` için S-564); yapısal arayüz eklenmez (S-590, nominal kalır); DATA/READ/RESTORE ve veri sabitleri belgesindeki V1–V8 varsayılanları.

4. **Belgelerin GitHub'a eklenmesi:** evet (bu turun belgeleri `yayin/20261015` dalına). Mete'nin yapıştırdığı başka bir yapay zekâ analizi de çoklu kalıtım için seçenek C, belgelerin gönderilmesi, tanımsız `DECLARE` hatası, `DELETE` sonrası `NOTHING` ve DLL Release için «evet» demişti; çoklu kalıtımda Mete'nin kendi cümlesi «b ile devam» olduğundan karar **B**dir.

5. **`THIS` doğrudan / `ME` sanal:** karar Mete'nin kendi tasarım belgesinde yazılıdır (`UXB OPP SISTEMI TASARIM VE TARTISMALARI.md`, `THIS vs ME`); uygulandı (S-484, S-576, 2026-10-17). Niteliksiz metot çağrısı `ME` gibi sanaldır; kurucu ve yıkıcıda sanal hedefe `ME`/niteliksiz çağrı derleme hatasıdır.



**Hâlâ Mete'nin kararını bekleyenler.** Türkçe harfli tanımlayıcı (S-579; önerim evet), deneysel öneriler (S-590 … S-593), kaynak düzeltmelerinin ve testlerin `yayin/20261015` dalına eklenmesi (yalnız belgeler istendi), `yayin/20261015` dalının `main`'e birleştirilmesi.



**Görev sahipleri.** Bu turun kaynak düzeltmelerini Mete'nin açık isteğiyle (2026-10-16 «çözmeye başla») Claude yaptı; kalan uygulama kuyruğu (S-544, S-564, S-574, S-485/S-487, S-578, S-585, çoklu kalıtım M0 … M3) Codex'te ya da Mete'nin göstereceği ajanda; her teslimde altı yolda doğrulama ve kitabın yeniden üretimi.





## 2026-10-17 (öğleden sonra) Uygulanan karar — sıkı `DECLARE` (S-544)

Kaynak: Mete'nin 2026-10-15 kararı («`DECLARE` kuralı sıkı olmalı»), 2026-10-16 «sorularının cevapları varsayılanlarını uygulamandır» kuralı ve 2026-10-17 «hedeflenen tasarım sistem kullanım kılavuzundaki hedeflere ulaşmak için gerekenleri yap» isteği. Uygulama ve kanıt: `ai_koordinasyon/DURUM.md` (2026-10-17, sıkı `DECLARE` raporu); plan: `ai_koordinasyon/OOP_DUZELTME_PLANI_20261016.md` (P1, bölüm 4 ve 6); tasarım: `docs/tasarim/UXB_S544_S549_S564_DECLARE_DOSYA_TUTAMACI_NULL_20261015_TR.md` Bölüm 1.



**Uygulandı (kaynakta; `bin\uxb_oop1061.exe`, altı yol).** Tanımı kullanımından sonra gelen `SUB`/`FUNCTION` için çağrıdan önce `DECLARE` gerekir, aksi derleme hatasıdır (`UXB_DECLARE_REQUIRED_BEFORE_USE`); hiçbir yerde tanımlanmayan `DECLARE` da öyle (`UXB_DECLARE_MISSING_DEFINITION`, 1.7 varsayılanı). Tek ön uç kapısı (`src/semantic/semantic_declare.fbs`) olduğundan altı yolda aynı ret. Testler: `tests/declare_siki` (31 program, altı yolda 180 kontrol).



**Uygulama sırasında verilen varsayılanlar (onayınıza sunulur).**

1. Bir rutin **adı ve parametre sayısıyla** tanınır (mevcut aşırı yükleme eşlemesiyle aynı): `DECLARE FUNCTION F(a, b)` yalnız iki parametreli `F`'yi bildirir. Parametre sayısı uyuşmayan `DECLARE` bu yüzden «tanımsız `DECLARE`» hatasıdır.

2. `LIB`, `ALIAS`, `CDECL` ya da `STDCALL` taşıyan `DECLARE` dış C içe aktarmasıdır; tanım aranmaz (külliyat taramasında `tests/probes/ffi_ptr64_probe.bas` ve `tests/adim15/positive/adim15_import_c.bas` bu muafiyeti gerektirdi).

3. Rutin gövdesi içine yazılan `DECLARE` o noktadan sonrası için bildirimdir (motorlar bunu zaten kabul ediyor).

4. Görev yordamları (`THREAD`, `PARALEL`, `EVENT`, `PIPE`, `SLOT`) kapsam dışıdır: `DECLARE THREAD …` biçimleri gelene dek (S-395) tanımdan önce `SPAWN` DECLARE'siz çalışır.

5. Dondurulmuş `tools/uxotcc_final_release` paketine dokunulmadı (S-620): kaynağı kuraldan bağımsız olarak zaten eski lehçesi yüzünden (`INPUT` değer olarak) derlenmiyordu; kural ayrıca üç ileri kullanım bildirir.



**Hâlâ Mete'nin kararını bekleyenler.** S-620 (UXOTCC Stage-0 kaynağı: A güncelle + sağlama toplamı, B dondurulmuş kalsın [varsayılan uygulandı], C güncellenmiş kopya ekle [önerim]); Türkçe harfli tanımlayıcı (S-579; önerim evet); deneysel öneriler (S-590 … S-593); kaynak düzeltmelerinin ve testlerin `yayin/20261015` dalına eklenmesi.



## 2026-10-17 (akşam) Uygulanan karar — `FREEFILE` ve `FILE_HANDLE` (S-548, S-549)

Kaynak: Mete'nin 2026-10-15 onayı (tasarım: `docs/tasarim/UXB_S544_S549_S564_DECLARE_DOSYA_TUTAMACI_NULL_20261015_TR.md` Bölüm 2) ve 2026-10-17 «hedeflere ulaşmak için gerekenleri yap» isteği. Uygulama ve kanıt: `ai_koordinasyon/DURUM.md` (2026-10-17, `FREEFILE`/`FILE_HANDLE` raporu).



**Uygulandı (kaynakta; `bin\uxb_oop1065.exe`).** `FREEFILE` ve `FILE_HANDLE` tasarım belgesindeki F1 … F8 kurallarıyla; motorlara dokunmadan, ön uç yeniden yazımıyla. Testler: `tests/dosya_tutamaci` (20 program, 86 kontrol).



**Uygulama sırasında verilen varsayılanlar (onayınıza sunulur).**

1. **`#` işareti anlamı belirler:** `OPEN … AS #f` ve `CLOSE #f` her zaman «numara sizin» anlamındadır (tutamaç sayılmaz, `CLOSE #f` değişkeni sıfırlamaz); işaretsiz biçim (`AS f`, `CLOSE f`) ve işlenen bir `FILE_HANDLE` ise tutamaç davranışı uygulanır. Tasarım belgesi `CLOSE #f` için açık değildi.

2. Kanal defteri program metnini izler (çalışma anında başarısız bir `OPEN` kanalı programın `CLOSE`una kadar dolu bırakır); `FREEFILE` hiçbir motorun gerçek dosya tablosuna bakmaz, bu yüzden dört motorda aynı sonucu verir.

3. Tutamaç dizi öğesi ya da çağrı olamaz (`UXB_FILE_HANDLE_TARGET`); `FREEFILE` ve `AS #n` kullanılır.

4. `FREEFILE` adlı bir değişken/alan bildirilmişse o ad kendi anlamını korur.



**Yan bulgular (yeni kayıtlar):** S-621 ve S-622 düzeltildi; S-623 kısmen; S-624 (`TIMER` motorlara göre farklı), S-625 (kanal aralığı denetimi) açık.



## 2026-10-17 23:21 +03:00 — Mete'nin Codex devralma talimatı ve Türkçe ad uygulama varsayılanı



Mete: Claude haftalık sınırda; birkaç gün kaynak geliştirme ve doğrulama Codex'te, Claude'un kaldığı yerden tasarım/kılavuz hedeflerine ilerlenir. Bu talimat geçmiş CLAIM kayıtlarının devralmaya engel olduğu yorumunu kaldırır. Başka bir AI ortamı başlatılmadı; eski kaynak değişiklikleri ve referans ikilileri korunarak ayrı aday üretildi.



Türkçe adlarda Claude'un yarım kalan I/İ/i aynı, noktasız ı ayrı kuralı korunup açıklığa kavuşturuldu (işletim sistemi dili değiştirmez). ASCII `uXXXXx` adları yasaklanmadı, kayıpsız kaçırılarak Türkçe adlardan ayrıldı. Kanıt ve değişen dosyalar: `CODEX_DEVIR_VE_UYGULAMA_20261017.md`. Bu uygulama varsayılanı, Türkçe yerel ayara göre I/ı eşlemesi için yeni bir Mete kararı varmış gibi sunulmaz.



## 2026-10-18 00:05 +03:00 — Mete kararı: kılavuzdaki tüm tasarım önerileri uygulama hedefidir



Mete açıkça: "kılavuzda tasarım önerisi olmaları uygulanması gerektiği anlamına gelir". Deneysel ACTOR CLASS, DATA_PARALLEL, yapısal arayüz ve OWNED/BORROWED de kapsamdadır; eski "ayrı onay bekliyor" notları uygulamayı erteleme gerekçesi değildir. Öncelik OOP planının gerçek kalanları, kaynak kök nedenleri ve altı motorun gerçek çalışmasıdır. Eksik tasarımda somut plan hazırlanıp sunulur; placeholder/dummy veya yalnız ret testiyle özellik tamamlandı denmez. Her değişiklik koordinasyona ve kitap V2'nin ilgili şablonlarına kanıtla yazılır. Önce tek dosya haritası, bekçi/RAG ve güncel bulut eğitim verisi/paketi hazırlanıp raporlanacak; ardından OOP kodlamasına dönülecek.



## 2026-10-18 Codex — OOP gerçek düzeltmeler ve bilgi sistemi kabulü



Mete'nin deneysel öneriler dahil bütün tasarım hedeflerinin uygulanması talimatı yürürlükte. `OOP_HEDEF_IMALAT_VE_KABUL_20261018.md` gerçek kalan işler ve ayrıntısı eksik deneysel sözleşmeler için imalat/kabul önerisidir; özellikler uygulanmış sayılmaz. S-578 eski x64 arayüz kimliği/vtable/ABI, S-585 kök USING çözümlemesi, S-627 ortak arayüz sonuç türü kaynakta düzeltildi. Ayrı ikili `bin/uxb_codex_20261018_oop1.exe`, SHA256 `e7f89d390716ef10960f18b2b3f70f121c4b61a646c907e8b3e7ba756d08373a`; 9 program × 6 motor 54/54 hedef kontrol (45 çıktı, 9 açık ret), `reports/knowledge_20261018/oop_verification.json`. S-336 MIR kalıtımı/WASM F64 bu retlerle kapanmaz. Geniş OOP ve consolidation koşuları devam ediyor; large_local_frame x64 süre aşımı aynı sınırla yeniden sınanıyor, sonuç henüz kapanış kanıtı değil. Ana/eski ikili SHA256'ları korundu.



Harita bekçisi yeni kaynakları işledi: 733 modül, 162546 satır, 7087 rutin; kaynak parmak izi güncel. Bulut eğitim verisi yeni ikiliyle yeniden üretildi: 7139 train + 287 valid, 871 semantik kontrolden 781 kabul; kaynak/yanıt/grup kesişimi 0/0/0. Son zip SHA256 `3c5e48b124d7c7aa4c75134cb00423f29e5c1de540f19a8b64d2da513552ca9b`. Defterin gerçek veri kontrolü bu zip ile geçti; GPU eğitimi yapılmadı. Tarayıcı aracı iki kez kernel-assets hatası verdi; Colab hesabı/GPU erişimi doğrulanamadı.



RAG indeks güvenliği/devamı, tam sembol önceliği, yolun katman önceliği, bağlamda cevap talimatının korunması ve model hatasının hata çıkışı olması düzeltildi: 6/6 odak testi. Gerçek qwen2.5:3b soru-cevap koşusu doğru dosya/satırı verdi ama çelişkili “kanıt yok” notu ekledi; model cevap kalitesi açık iş. Bekçi PID 13152 aktif, vektör indeks yenilemesi kısmi, bulut bayat kaynak listesi son kontrolde boş. Dış AI/Claude işi başlatılmadı veya durdurulmadı. Rapor: `BILGI_SISTEMI_VE_BULUT_EGITIM_20261018.md`. V2 ilgili şablonları/gövdesi ve sorun eşlemesi güncellendi; sert üretim ve tablo denetimi geçti (197 örnek eski tarihli ölçümdür, yeni toplu motor ölçümü değildir).



## 2026-10-18 01:33 Codex — tur sonu kabul ve kalanlar

OOP geniş koşusu tamamlandı: oop_parity 779/779 + oop_remaining 54/54 = **833/833**. Son 54 tam manifest ve gerçek ikili SHA256 ile kaydedildi (`reports/knowledge_20261018/regression/oop_remaining_full.json`); önceki bölünmüş ölçümle çift sayılmadı. Eski AST-x64 Türkçe ad gerilemesi ayrıca 23/23. Consolidation ilk sonuç **265/268**; native large_local_frame aynı 420 sn sınırıyla 319,937 sn'de derlenip 20 verdi, MIR stable_cells aynı 120 sn sınırıyla 56,594 sn'de 23/23/23 verdi. İlk raporlar korundu; tekrar sonrası benzersiz durum **267/268**, AST S-540 açık. Bütün compiler veya bütün OOP hedefleri tamamlandı denmiyor.



RAG tanım yeri soruları canlı kaynak tanımından cevaplanır; DECLARE ve belge örnekleri tanım sayılmaz. Son gerçek cevap code_generator.fbs:167, EXIT=0; genel açıklama yolunda model yokluğu 404/EXIT=1. Odak testleri **8/8**. Bakım bekçisi geçici test arasından sonra PID **46360** ile aktif; kaynak parmak izleri güncel, bayat eğitim kaynağı listesi boş; vektör yenilemesi kısmi. GPU eğitim hücreleri çalıştırılmadı (tarayıcı kernel-assets hatası). Son bulut verisi 7139/287; zip SHA256 3c5e48b124d7c7aa4c75134cb00423f29e5c1de540f19a8b64d2da513552ca9b.



Raporlar: CODEX_OOP_UYGULAMA_VE_KALANLAR_20261018.md; BILGI_SISTEMI_VE_BULUT_EGITIM_20261018.md. Ayrıntısı eksik deneysel hedef sözleşmeleri OOP_HEDEF_IMALAT_VE_KABUL_20261018.md içinde sunuldu. P0.1/P0.2/P0.7 üst durumları açıkça kısmen yapıldı; S-336, S-617, kurucu hata temizliği ve aşırı yükleme sıradaki gerçek kaynak işleridir.



## 2026-10-18 Codex — OOP devamı başladı

Mete'nin son compiler/OOP odak talimatıyla `OOP_UYGULAMA_PLANI_20261018_DEVAM.md` yazıldı. İlk imalat S-336 MIR gerçek yöntem sahibi, ardından S-617 sınıf dizisi başvurusu ve yaşam döngüsüdür. Yeni pozitif kabul vakaları eski ikiliyle ölçülüyor; ayrı aday/çıktı kullanılacak. Beklenen MIR hatası başarı sayılmayacak; mevcut S-336 istisnası gerçek destek geldiğinde kaldırılacak. Kanıt kökü reports/oop_dev_20261018/.





## 2026-10-18 Codex — OOP imalatı ve son kabul

S-336 MIR gerçek yöntem sahibi + AST taban/vtable zinciri; S-617 tek boyutlu

sınıf dizisi başvurusu/alan/yöntem/alias/NULL/dinamik indeks/DELETE; S-628 WASM

TRUE maskesi/NOT ve iki işaretsiz işlenenin MIR seçimi kaynakta düzeltildi.

Son ayrı aday oop6, SHA256 8825a08250a678f6a504c33b9f36cb28c527f91751d463b844d0ff429fa2172b.

Aynı ikili aktif bin/uxb.exe oldu; eski ana ikili build/codex_oop_20261018_dev6/

baseline_uxb_before_promotion.exe altında hash ile korundu. Çalışma alanı dosyası silinmedi.



Tekilleştirilmiş son kabul **1115/1115**: geniş OOP 780, oop_remaining 72,

oop_class_arrays 72, numeric 20, ABI 23, memory 28, array_params 63, WASM 57.

Son iki hedef paketin toplam 144 kontrolü 112 gerçek çıktı + 32 beklenen hatadır;

beklenen hata eksik bir özelliğin çalışması diye sayılmadı. Geniş OOP ham adım,

çıkış kodu ve kaynak kimliğiyle; diğer eski paketler kendi standart koşucularıyla ölçüldü.

Disk dolmasıyla kesilen ilk koşu saklandı; kayıpsız NTFS sıkıştırmasıyla yaklaşık

1,1 GB açıldı, örnek hash'ler aynı. 672 geçerli kontrol korundu, 108 kontrol

tekrar yürütüldü; hiçbir sayı iki kez toplanmadı. İlgili model kabulü ilk üç paket

71/71 + kesinti sonrası dört paket 264/264 = 335/335. Ham kayıtlar SONUC.md'de bağlı.



Plan/rapor: OOP_UYGULAMA_PLANI_20261018_DEVAM.md ve

reports/oop_dev_20261018/SONUC.md. Sınıf dizisinin çok boyut/REDIM/karmaşık zincir/++--

bileşimlerine bu ölçümden destek çıkarılmaz. Sıradaki işler: bu kapsam taraması,

kurucu hatasında kısmi kurulumun temizliği, yöntem/kurucu aşırı yükleme ve kalan

V2/deneysel hedefler. S-540 AST kapasitesi ve önceki başka açıklar bu tur kapatılmadı.

Bütün compiler veya bütün OOP tamamlandı denmiyor.





## 2026-10-18 — Mete devam talimatı: çok boyutlu CLASS ve görünür takip

V2 ana hedef olmaya devam eder; çalışan davranış geriye düşürülmez. Yeni

imalat S-629 / G-NESNE-63, OOP_COK_BOYUTLU_IMALAT_20261018.md M1–M7 ile

izlenir. CANLI_TAKIP.md plan/karar/sorun/ham test bağlantılarının tek girişidir.

Bir sınıf dizisi biçiminin kabulü diğer biçimlerin kabulü değildir; statik

şekil, REDIM/runtime şekil, parametre ve WASM F64 kanıtları ayrı tutulur.

S-118'in iki konuya atanması tarihçe silinmeden niteleyiciyle uzlaştırılır.

Deneysel tasarım önerileri uygulama hedefidir; eski “ayrı karar bekler”

ifadesi bu Mete talimatını geçersiz kılamaz. Son ikili ancak gerilemeden sonra

ana ikiliye alınacak; Claude inceleme ortamına müdahale edilmez.



## 2026-10-19 Codex — S-629 son gerileme kabulü

Aynı aday9 ikilisiyle geniş OOP 780/780, model paketleri

377/377, yeni çok boyutlu CLASS 78/78: tekilleştirilmiş

**1235/1235**. Hedef paketi 53 gerçek çıktı + 24 sözleşme hatası + 1

WASM F64 destek kapısıdır; bu ret F64 desteği sayılmaz. Compatibility 3/3

ayrı karşılaştırmadır ve toplama eklenmedi. SHA256 `10962ba92909fd977a06fd71224c5e5dad6e90c4fb9697455f91b5c3e0acbad8`.

571 compiler/runtime kaynağı derlemeden sonra değişmedi.



S-629 KISMEN: statik 2D/3D kabulü tamam; M7 REDIM/PRESERVE/runtime şekil ve

parametreler açık. Normal kurucu zinciri/DELETE kabulü bütün ownership,

geri kazanım, kurucu hata temizliği veya aşırı yükleme desteği sayılmaz.

M5 tamamlandı; belge kapıları yeniden doğrulanacak, ardından ana ikili

terfisi `promotion.json` ile kaydedilecek. Son rapor

`reports/oop_multidim_20261018/SONUC.md`, güncel giriş `CANLI_TAKIP.md`.

197 eski kitap örneği bu tur yeniden ölçülmüş değildir.



### 19 Ekim ana ikili geçişi ve belge kapıları

19 Ekim kabul edilen aday9 ana `bin/uxb.exe` oldu; SHA256

`10962ba92909fd977a06fd71224c5e5dad6e90c4fb9697455f91b5c3e0acbad8`. Eski oop6 `build/codex_multidim_20261018/baseline_uxb_before_promotion.exe` altında,

SHA256 `8825a08250a678f6a504c33b9f36cb28c527f91751d463b844d0ff429fa2172b` ile korundu. Terfi sonrası aktif yoldan AST ve MIR

özyineleme 60 çıktısı verdi (2/2); bunlar 1235 toplama yeniden eklenmedi.

Belge sert üretimi EXIT=0, tablo sorunu 0; 426/426 eşleme. Kaynakta sonradan

değişiklik yok. Son bağlam indeksi kaydı `context_index.log`, terfi kanıtı

`promotion.json`. S-629 KISMEN ve M7 açık; bütün OOP/derleyici bitti denmez.



## 2026-10-19 Codex — yeni öncelik, S-001 ve WASM tip/metin imalatı (devam)

Mete'nin son talimatı: WASM metin ve ondalık değerleri çalıştıracak; G/S kayıtları

küçük numaradan ele alınacak. Aktif plan WASM_TIP_METIN_VE_SIRALI_SORUN_PLANI_20261019.md;

önceki OOP/M7 işleri korunur. Başlangıç 606 başlık sayısal sıraya kondu,

G→S bağları ascending_queue.json içinde; bu dosya eski durum envanteridir.

İlk S-001 gerçek altı motor ölçümü 4/6: JS/WASM Dar(255 AS I8) yanlış 255.

JS parametre girişinde mevcut scalar cast, WASM girişinde işaret/genişlik

normalleştirme eklendi. Aday1 iki S-001 vakası JS/WASM 4/4 gerçek çıktı verdi.

Tipli WAT F32/F64 yerel/global/parametre/dönüş ve sayısal host ABI imalatı sürüyor.

Metin tasarım kaynağı: docs/tasarim/uXBasic WASM hedefi Metinler için doğrusal bellek mimarisi.md.

Sabit/dinamik metin 16 baytlık {ptr,byte_len,capacity,flags} tanımlayıcıya geçiyor;

WASM allocator/birleştirme/karşılaştırma/slice kodu eklendi. Arena geri kazanımı,

ortak Unicode kod noktası semantiği (S-289) ve bütün metin yüzeyi henüz kabul değil.

AST'de DIM s AS STRING başlangıç değeri eksikliği de bulundu: LEN(s)=1;

ExecValueInit tamsayı 0 taşıyor. Scalar text varsayılanı boş metin yapıldı.

Adaylar ayrı; ana ikili önceki kabul edilmiş aday9, değiştirilmedi.

İlk hata koşuları reports/wasm_types_20261019 altında korunur; genel kapanış yok.



## 2026-10-19 Codex — WASM metin/F32/F64 imalatı, son kabul ve ana ikili



Aktif bin/uxb.exe = aday7, SHA256

030532dda65f5e19d354fc2f6e7c4ea7fbfab851763231457f55275ef3bae11d.

Önceki aday9 (10962ba92909fd977a06fd71224c5e5dad6e90c4fb9697455f91b5c3e0acbad8)

build/codex_wasm_types_20261019/baseline_uxb_before_promotion.exe altında korundu.

Terfi sonrası ana ikiliyle iki WASM metin/F64 programı 2/2 gerçek çıktı.



Aynı ikili: geniş OOP strict 780/780; 11 model paketi 462/462;

yeni tip/metin paketi 135/137 (WASM 23/23). Birleşik 1377/1379;

2 kalan eski ana ikilide de aynı olan native embedded NUL S-630/G-METIN-7.

Başarısız test korunur; expectation/engine listesi bu açığı gizlemek için

düşürülmedi. Host string_op kapalı 5/5 ve smoke 2/2 toplama tekrar eklenmedi.



S-001 JS/WASM parametre daraltma; S-007 CLNG/FIX/INT; S-524 legacy unary

F32/F64 ve ABS dönüş tipi; varsayılan AST boş STRING; etkin JS STR(F32)

yolu düzeltildi. WASM typed f32/f64 yerel/global/parametre/dönüş ve host ABI;

STRING descriptor/UTF-8 linear memory, allocator/concat/compare/slice gerçek

koddur. S-344/S-345 kısmi: tüm metin yüzeyi/Unicode/arena reclaim ve geniş

tipler tamamlanmış değildir. S-629 statik multidim 78/78 artık 54 çıktı+24

tanı; eski F64 ret gerçek 1.5/3.75 çıktısına dönüştü. M7 hâlâ açık.



Kaynak 593 dosya build sonrası değişmedi. Ayrı release derlemesi ve ilk

başarısız koşular korundu; workspace dosyası silinmedi. Claude inceleme

ortamına/ikilisine müdahale edilmedi. V2 ilgili 04/11/21 bölümleri ve katalog,

plan ve S kayıtları güncellendi; sert üretim/table 0, 427/427 G→S bağı.

197 eski kitap örneği bu tur yeniden koşturulmadı. Harita bekçisi aktif;

cloud eğitim snapshot'ı bayat, model eğitildi/indeks bitti denmedi.



Rapor reports/wasm_types_20261019/SONUC.md ve acceptance.json/promotion.json.

Aktif sıra WASM_TIP_METIN_VE_SIRALI_SORUN_PLANI_20261019.md;

G-WASM'da ilk açık G-2/S-251 PRINT kolon/virgül, sonra numara sırası.

Erken diğer S açıkları sayısal kuyrukta korunur; bütün compiler bitmedi.



## 2026-10-19 Codex — S-630 / S-629 M7 / S-251 imalatı ve aday14 ara ölçümü



Mete'nin NUL → M7 → PRINT önceliği uygulanıyor. Native uzunluklu STRING

geçici/sahipli/literal sınırları ve gerçek byte PRINT; ortak dinamik CLASS

şekil/REDIM/PRESERVE indirgemesi; altı motorda 14 kolon PRINT bölgesi kaynakta

imal edildi. Ayrı DLL runtime3, ayrı compiler aday14; aktif bin/uxb.exe hâlâ

önceki kabul edilmiş WASM tip/metin aday7, değiştirilmedi.



Aday14: NUL 36/36; PRINT ham stdout 24/24; tip/metin 138/138.

M7 107/108: eski AST-x64 global diziyi SUB içindeki REDIM sırasında yerel

slot sayıp geçersiz bellek erişimi yapıyor; kapanış yok. Global/yerel descriptor

bağı düzeltiliyor; PRESERVE yanında sıfırlayan global REDIM kabulü de ekleniyor.

İzole runtime seçiminin eski DLL tarafından üzerine yazılmasını engelleyen

build düzeltmesi ayrı aday15'te. Son kaynak adayı bütün hedef ve geniş gerileme

ölçümlerinden geçmeden üç kayıt kapatılmayacak, ana ikili terfi etmeyecek.



Kanıt: reports/nul_redim_print_20261019/{redim14,nul14,print14,types14}/summary.json;

C ABI runtime3 18/18 ayrıca native_abi3.json. Ara aday sonuçları birleştirilip

son ikili kabulü diye sunulmaz. Geniş gerileme henüz son adayda başlamadı.



## 2026-10-20 Codex — aday16 hedef kabulü ve gerilemede yerel CLASS başlatma kökü



Aday16/runtime3 hedef 312/312: M7 114/114 (78 çıktı + 36 hata), NUL 36/36,

PRINT 24/24 ham stdout, tip/metin 138/138. C ABI 18/18, host text kapalı

WASM 5/5 ve derleyicinin izole runtime DLL seçimi ayrıca geçti. Kaynak

snapshot'ı 602 dosyaydı; sonradan aşağıdaki kaynak düzeltmesi yapıldı, aday16

artık son kaynak adayı değildir. Hedef kanıt target_acceptance16.json.



Geniş gerilemede oop_class_arrays 71/72: AST-x64 local_lifetime ilk boş hücreyi

NULL saymıyor (0/9/-1 yerine -1/9/-1). Eski kabul edilmiş aday7 bu vakayı geçti;

yeni aday16'nın gerçek ayrışması korunuyor. Üretilen assemblyde yerel CLASS

DIM yalnız stack ayırıyor, hücreyi sıfırlamıyor: sonuç stack eski içeriğine

bağlı. Düzeltme gerçek yürütülen statik CLASS DIM'de bütün başvuru hücrelerini

memset ile NULL başlatmak; dinamik descriptor aynı calloc/resize yolunda kalır.

Mevcut local_lifetime testi ve beklentisi değişmedi.



Sadece bu turun doğrulanmış üç gerileme koşusu durduruldu; süreç kimliği ve

başlama zamanı doğrulaması regression16_superseded.json içinde. Claude ve

harita/RAG süreçlerine müdahale yok. Ara sonuçlar son kabul toplamına

aktarılmaz. Ayrı aday17 derleniyor; aynı son ikiliyle hedef ve geniş

kontroller yeniden ölçülecek. Aktif bin/uxb.exe hâlâ eski aday7. Üç ana

sorun ve yan PRINT kayıtları kapanış/terfi bekliyor; bütün compiler bitmedi.



## 20 Ekim numaralı kuyruğun düzeltilmesi



Koordinasyon envanteri yalnız `## S-...` başlıklarını okuyordu; erken

aktarılmış `### S-020..S-045` ve başka üçüncü düzey kayıtlar görünmüyordu.

Kaynak araç hem iki/üçüncü düzey asıl başlıkları hem S-142b gibi nitelikli

kimliği okur; tarihli güncelleme başlığı yeni sorun sayılmaz. Yeni mekanik

sayım 649 başlık, 631 benzersiz nitelikli kimlik; 13 tekrar eden kimlik,

427/427 G→S bağı, eksik eşleme 0. Bu bir özellik başarı yüzdesi değildir.

Eski 607 başlık/599 kimlik sayımı eksik envanterdir, silinmeden tarihçede kalır.



Üç Mete önceliği kapandıktan sonra ilk açık **S-021** yeniden üretim/kaynak

ve gerçek motor karşılaştırmasıyla ele alınacak. Sonra S-023, S-024, S-027,

S-028 ve S-030; aradaki kapanmış kayıtların kanıtı korunur. Tasarım/kısmi

kayıt kapanmış sayılmaz. S-030 başlıklarının tarihsel aşamaları birbiriyle

karıştırılmadan MIR/native mevcut imalat ve eksik sağlayıcı kapsamı ayrılır.

S-052/S-056 ve sonraki işler sıralarını korur. Eski kayıtlar/kimlikler silinmez

ve yeniden numaralanmaz. Her kayıt tam başlık, satır ve kapsamıyla izlenir.



S-030'un bu tur ölçülen native kısmı 54/54; NUL argüman/JOIN AST/MIR/native

3/3. Bunlar mevcut gerçek havuz ve STRING aktarımıdır; bütün görev/Model D,

JS/WASM/legacy hedeflerinin kapanışı değildir. S-021 ölçümü yeni adayda gerçek

çıktıyla desteklenmeden yalnız eski tanı kaydı üzerinden kapatılmayacak.



## 2026-10-20 Codex — aday17 geniş sonuçları, iki dizi-parametre ayrışması ve aday18



Aday17/runtime4 hedef 315/315; geniş OOP 780/780; model B 328/328; native

görev tekrarı 54/54. Bellek strict S-021 28/28: 1/2/4/8 byte gerçek okuma/yazma,

kopya/doldurma; çıktı ve exit=0, aynı candidate/DLL hash'iyle. Bu strict bellek

koşusu model memory_model ile aynı programları tekrar saymaz.



Model A'da array_params 61/63: AST-x64 F64[] parametre indeksi F64[] yerine

F64 eleman türü olarak çözülmedi; sayısal genişletme IEEE bitlerine uygulanıp

6.75 yerine 1.38e19 üretti. CALL_EXPR eleman türünden [] eki çıkarılıyor.

Diğer ayrışma: CLASS[] alan düzeltmesi TYPE[]'ı da yanlışlıkla etkinleştirip

geçerli stride ABI'si olmadan çöp alan okudu. Alan çözümündeki [] indirgemesi

CLASS ile sınırlandı; TYPE[] S-103'ün mevcut açık ve temiz tanı sınırında

kalır. TYPE desteği uygulanmış denmeyecek; eski tanı beklentisi gevşetilmedi.



Ayrı aday18 derleniyor. Yeni float_param_contexts testi F32[] okuma/yazma,

F64[] aritmetik ve I32[] → F64 genişletmeyi pozitif çıktıyla sınar (4 motor).

Önce iki eski vaka + yeni vakanın sıkı koşusu; sonra bütün hedef ve ilgili geniş

kabul son adayda yeniden ölçülecek. Aday17 sonuçları aday18'e aktarılmaz.

DLL runtime4 C++ kaynakları değişmedi; aktif ana ikili hâlâ önceki aday7.



## 2026-10-20 Codex — aday18 odaklı dizi kontrolü ve aday19



Aday18 array_probe18: 11/12. İki eski dizi-parametre ayrışması giderildi:

element_types doğru çıktı; TYPE[] bozuk kod yerine mevcut S-103 temiz tanısı.

Yeni float_param_contexts AST/MIR/MIR-x64'te geçti; legacy CSNG sembolü

bağlanamadı. Kök: indeksli LHS atamasında F32[] dizi tipinin eleman tipi

çözülmüyor, RAX/tamsayı yola düşüyordu. Atama artık indeksli okumayla aynı

X64InferFloatKindOfExpr sözleşmesini kullanır; gerçek XMM dönüşüm/store yolu.

Test ayrıca F64[] üzerinden yazmanın çağırana yansımasını da denetler.



Ayrı aday19 derleniyor; önce 12 sıkı kontrol, sonra son ikiliyle tam kabul.

Beklenti gevşetilmedi; TYPE[] ret desteğin çalışması diye sayılmayacak.

Aday17 eski geniş ölçümü 780/780 OOP, 328/328 model B, model A 167/169;

aday18/19 için bu sayılar devralınmaz. DLL runtime4 kaynağı hâlâ aynı.


## 20 Ekim son kabul — compiler19/runtime4

S-630, S-629/M7, S-251; bağlantılı S-180/S-342 ve eski denetim kaydı S-021
kanıtlı kapsamıyla kapandı. 1596/1596: hedef 315, OOP 780, 13 model 501.
Native 54/C ABI 18/host kapalı WASM 5/strict bellek 28 tekrar sayılmaz.
Compiler `7308c7a4235ec9d54c6022787dc90979b3624d706e28b83c0027eb3c47417bda`; DLL `4a934e99650c2cc4bd17a53dbbc0d45b2a0ac5071c204bb092a289ce68a96c52`. Kaynak 603 dosya değişmedi.
İlk başarısız adaylar korunur; beklenti düşürülmedi. F64[] eleman türü,
F32[]/F64[] yazma, yerel CLASS DIM NULL başlatma ve görev NUL kopyası
gerilemede bulunup kaynakta düzeltildi. TYPE[] S-103 retleri destek sayılmaz.

**Sonraki ilk açık S-023**; ardından S-024, S-027, S-028 ve S-030 kapsamları,
sonra numara sırası. Kapanmış S-022/S-025/S-026 kayıtları silinmez; eksik
pozitif kapsam varsa kendi kimliğiyle genişletilir. Tasarım ve deneysel
özellikler uygulama hedefi olarak kalır. M7.1–M7.6 CLASS kapsamıyla tamam.
İzleme aracı artık üçüncü düzey başlıkları ve S-142b'yi içerir; eski eksik
607/599 sayımı başarı yüzdesi değildir. Yeni döküm tracking/status.json;
G→S 427/427. Eski 197 kitap örneği yeniden yürütülmedi.
Ana ikiliye geçiş kitap/tablo/eşleme kapıları ve yedeklerden sonra yapılır;
son gerçek geçiş ayrıca promotion.json ve active_smoke kayıtlarıyla yazılır.

## 2026-10-20 Codex — ana ikili geçişi ve gerçek aktif yol

Compiler19/runtime4 1596/1596 ve belge kapıları geçti. Aktif bin/uxb.exe
SHA256 7308c7a4235ec9d54c6022787dc90979b3624d706e28b83c0027eb3c47417bda; DLL 4a934e99650c2cc4bd17a53dbbc0d45b2a0ac5071c204bb092a289ce68a96c52. Eski ana ikili build\codex_nul_redim_print_20261019\baseline_before_promotion19\bin\uxb.exe
altında korundu; 32 dosyanın eski/yeni hash ve yedeği promotion.json'da.
Aktif yoldan override olmadan NUL/native-MIR, dinamik CLASS/AST-x64,
F32/F64 dizi parametresi/AST-x64, yerel CLASS NULL başlatma/AST-x64 ve
WASM PRESERVE gerçek yürütme 5/5. Bu beş kontrol tekrar toplama eklenmedi.
S-630/S-629/S-251/S-180/S-342 ve S-021 kanıtlı kapsamıyla kapalı; ilk açık S-023.
Genel compiler/OOP/deneysel hedeflerin tamamı bitmedi. RAG kısmi, bulut
snapshot'ı 36 kaynakta bayat; harita bekçisi aktif. Son rapor
reports/nul_redim_print_20261019/SONUC.md; bağlam indeksi kapanışta yenilenir.


## 2026-10-20 Codex — S-023/S-024/S-027 imalatı sürüyor

S-023 gerçek güncel helper emitter→wat2wasm→validate→Node PASS:
reports/coordination_20260913/wat_20261020_071855_389726/acceptance.json.
S-024 compiler19 geçersiz STRING→I32 programına exit0/semantic=false verdi.
Kaynakta mirVerifyRequested semantik ön koşuluna eklendi; ayrı aday1 CLI12/12,
altı motor18/18. S-027 aktif web raporuna mevcut düz alanları koruyarak
verification.mir_static_passed/mir_interpreter_passed ayrımı ekleniyor; aday2
ayrı derleniyor. Aktif bin henüz compiler19, değiştirilmedi. VIRTUAL legacy
kurulum eksiği S-631 açıldı; önce/sonra aynı 4/5 kanıt korunuyor.


## 2026-10-20 Codex — S-023/S-024/S-027/S-322 kabul ve ana ikili geçişi

S-023 mevcut WAT helper düzeltmesi güncel gerçek emitter/WABT/Node ile
yeniden doğrulandı. S-024 MIR isteklerinde ortak semantik kapı zorunlu;
G-CLI-1/S-322 parametreli FUNCTION da aynı kökte giderildi. S-027 aktif
web JSON'u statik doğrulama ile MIR yorumlayıcı çalışmasını ayrı gösterir.
Son adayda 477 kontrol geçti, toplam 478'de eski legacy VIRTUAL eksiği
S-631 bir bilinen hata olarak açık kaldı (eski/yeni aynı 4/5; ret destek değildir).
NUL36/36, PRINT24/24, dinamik CLASS114/114, F32/F64/STRING138/138,
altı motor18/18, altı model143/143. Direkt CLI12/web6 tekrarı tekrar sayılmadı.
603 kaynak dosyası adayla aynı; kitap sert üretim/tablo/eşleme geçti.
G→S 427/427; mekanik envanter650 başlık/632 kimlik başarı yüzdesi değildir.

Aktif bin/uxb.exe SHA256 `c586a5281c8ed72dd8a9c4fc16d305876b59bd777e6daef87bdbfb73251a05be`; runtime4 değişmedi.
Eski compiler19 `build/codex_s024_20261020/baseline_before_promotion2/bin/uxb.exe`
altında korundu. Sadece compiler ana ikilisi değişti. Aktif yoldan native
runtime override olmadan CLI12 + web6 + altı motor FUNCTION6 = 24/24 gerçek
tekrar kabulü; ana toplama eklenmedi. Tam kayıt promotion.json.
Rapor: reports/s023_s024_20261020/SONUC.md; acceptance.json sınırlı kabulü,
final_verification.json geçiş ve son bağlam indeksi sonucunu taşır.

**Sonraki açık S-028**, ardından S-030 kalan kapsamları ve numara sırası.
TYPE[] S-103, S-631, ownership/geri kazanım, geniş tipler ve deneysel dil
önerileri uygulama hedefi olarak açık kalır. Genel sistem tamamlandı denmedi.
Önceki compiler19/runtime4 1596/1596 raporu ayrı tarihsel kanıttır; yeni
adaya 1596/1596 devralınmadı. Eski kitap197 örneği yeniden yürütülmedi.


## 2026-10-20 Codex — S-028/S-632/S-368 kabul; S-030 sıradaki görev

S-028 native lock/interop dizin ve FFI default yol kökleri düzeltildi.
S-632/G-ONISLEM-19/S-368 INCLUDE nesne-makro kapsamı giderildi. Aday2:
model9 paket425/425 + native gerçek worker18/18 + yüzde-INCLUDE6/6 +
gerçek kaynak reset probu1 =450/450. Ayrı izolasyon52 tekrarı eklenmedi.
İlk aday36/52 ve baseline2/6 başarısız kanıtları korunur; beklenti düşürülmedi.
603 kaynak dosyası adayla aynı; runtime4 değişmedi; kitap sert üretim,
tablo0 ve G→S427/427 geçti. Eski197 kitap örneği yeniden yürütülmedi.
Aktif bin/uxb.exe SHA256 `31bab26b4895d5082b89c1db6854f750590b332237d43f6e85fa663321b882a2`; önceki c586a528 sürümü
build/codex_s028_20261020/baseline_before_promotion2/bin/uxb.exe altında yedek.
Aktif yoldan native override olmadan izolasyon52 + yüzde-INCLUDE6 =58/58.
Son rapor reports/s028_20261020/SONUC.md; promotion/final_verification ayrı.

S-028 görev alt adımları tamam. İlk açık **S-030**: somut plan
S030_SAGLAYICI_TAMAMLAMA_GOREV_PLANI_20261020.md. Pozitif provider baseline
eski ana/yeni aday ikisinde3/6: AST/MIR/native42, legacy SPAWN ret,
JS/WASM SLOT_DEF eksik. Üç ret S-030 imalat açığıdır, destek sayılmaz ve
450 kabulüne eklenmedi. Native18 yalnız mevcut gerçek havuzun doğrulamasıdır.
Model D nihai Mete kararları korunur; sıradaki S-031 sonra numara sırası.
S-631 VIRTUAL, TYPE[] S-103 ve diğer tasarım/deneysel hedefler açık.


## 2026-10-20 Mete talebi — programlanabilir ortak META tasarımı

META mevcut önişlemci komutlarını da kullanacak. Ayrı parser/işleyici motoru
çoğaltmadan tek registry/MetaSession ve PP_RUN; typed AST/MIR sorguları,
kaynak/unit/artifact üretimi, modül/komut/generator/pass uzantıları,
transaction/invalidation, cache/origin, gerçek check/target compare ve
compiler patch/bootstrapping araçları plana eklendi.
Normatif ek ana META planı §16–25; ayrıntılı komut kataloğu PLAN_20261020.json;
uygulama takibi META_BIRLESIK_IMALAT_PLANI_20261020.md M0–M10.
125 canlı tanınan ad ve37 yeni tasarım başlığı ayrı; yeni kayıtların tamamı
PLAN-NOT-IMPLEMENTED. Compiler kodu/aktif binary bu plan turunda değiştirilmez.
S-136/S-286/S-321/S-403/S-404(G-HEDEF-14)/S-405 açık kalır. Diğer S-404 tarihsel
kimliğiyle karıştırılmaz. Yeni ayrıntılı ad/gramerler bu talebe hazırlanan
plan önerisidir; uygulanmış veya her ayrıntısı kullanıcı tarafından tek tek
onaylanmış bir dil özelliği olarak sunulmaz.
Bu tur planlama görevi ele alındı; compiler S-030/S-031 kuyruğu değiştirilmedi.


### 20 Ekim META planı belge kabulü

§16–25,37 aday başlık kataloğu, M0–M10 ve14 kabul senaryosu tamamlandı.
Katalog/ana plan37/37, kitap sert üretim, tablo0 ve G→S427/427 geçti.
Bu yalnız plan/doküman kabulüdür. S-136/S-286/S-321/S-405 açık; S-403 ve
S-404/G-HEDEF-14 asıl kütüphane tipi/paket bağımlılıkları olarak açık/kısmi
kaldı. META koleksiyonu/kaynak enjeksiyonu yanlışlıkla bu ikisine mal edilmez;
S-136/S-405'tedir.603 compiler/runtime kaynağı ve aktif binary değişmedi.
Son rapor reports/meta_plan_20261020/SONUC.md; hash ve kapılar yan JSON'larda.
Bağlam indeksi bu kayıtlardan sonra yenilenir. S-030/S-031 kodlama kuyruğu korunur.


### 20 Ekim — S-030 AST-native v2 imalatı ve PP kararı

S-028 kabulünden sonra S-030'a devam. Legacy SPAWN/typed TASK için mevcut
native v2 havuzunu kullanan adapter ve thunk imalatı başladı; ayrı aday1
derleniyor. Pozitif task_legacy_v2 testleri hazırlanıyor; test sonucu gelmeden
sağlayıcı tamamlandı denmez. JS/WASM ve Model D adapter kapsamı açık.
Yeni kullanıcı kararı: %%PP A/B ve --pp/--preprocessor tamamen kaldırılacak,
no-op uyumluluk kararı iptal. META/preprocessor kendi sorun sırasında
(S-321/M1) uygulanacak; M0–M10 planı/ana tasarım/V2 kaynak şablonu düzeltildi.


### 20 Ekim — S-030 native v2 adapter, kısmi imalat kanıtı

Kod adayı bin/uxb_codex_s030_20261020_5.exe (260965df...), ana S-028 binary
31bab26b... korunuyor; yayımlama yapılmadı. Legacy task v2 ABI/thunk,
handle/grup temel işlemleri, normal kapanış, iptal noktası ve görev hata
kaydı imal edildi. FOR geçicileri/local DIM başlangıcı ile FFI AST çağrı
kimliği/çağrıya ait argüman yığını kök nedenleri düzeltildi.
Görev/ABI54/54 (46 başarılı yürütme,8 beklenen hata), gerçek native işçi/
örtüşme/başlamış görevin iptali36/36, eski native paket18/18, FFI10 sözleşme
2/2. Basit altı hedef4/6, Model D LOCK3/6; retler destek sayılmadı.
S-030 KISMEN, T2.6 otomatik paylaşılan depo/STATIC, sonra açık LOCK/MUTEX/
ATOMIC, konsol/scratch/ownership ve JS/WASM sağlayıcıları zorunlu açık işler.
S-031'e atlanmaz. Plan S030_SAGLAYICI_TAMAMLAMA_GOREV_PLANI_20261020.md;
rapor reports/s030_20261020/SONUC.md; daha geniş regresyon sonucu raporda.
PP seçicileri için son karar no-op değil kaldırma; S-321/M1 sırası korunur.


### 20 Ekim — S-030 aday6 son doğrulaması

Son aday bin/uxb_codex_s030_20261020_6.exe; SHA256 4d071e7993cce43b5f2547f41bfbdb651a0921b51b4de13ed15e3e2e3c628af0.
Son adayda görev/tür54/54, gerçek OS işçisi/örtüşme/iptal36/36, eski TRIGGER
ve PIPE sonuç uyumu14/14, FFI10 sözleşme2/2, eski native havuz18/18: toplam
124/124 kapsam kontrolü.54 paketinde46 başarılı yürütme,8 beklenen hata var.
Önceki aday5 geniş regresyon425/425; aday6'da425'in tamamı yeniden koşulmadı.
İki adayın tek ortak kaynak farkı PIPE sonuç yuvası yamasıdır; ilgili kontroller
aday6'da yeniden çalıştı. Eski ana sürümde de hatalı olan PIPE TASKOUT/adla
atama sonucu ortak yerel sonuç yuvasıyla düzeltildi; son atama ve RETURN korunur.
Temel görev4/6, Model D LOCK3/6: genel S-030 KISMEN ve beş konformans hatası açık.
T2.6 paylaşılan depo/STATIC, sonra LOCK/MUTEX/ATOMIC, konsol/scratch/ownership
ve JS/WASM gerçek sağlayıcıları sıradadır. PIPE geniş tip/SLOT aktarımı ayrıca
doğrulanacak. Ana bin/uxb.exe 31bab26b... korundu; aday yayımlanmadı.
Kanıt reports/s030_20261020/SONUC.md ve final_verification.json;604 dosyalı
kaynak/derleme manifesti eşleşti. PP kaldırma S-321/M1 sırasında, no-op yok.


20 Ekim S-030 belge doğrulaması: V2 sert üretim, tablo0, G→S427/427 ve
koordinasyon envanteri geçti. Bunlar belge kapılarıdır;197 eski kitap örneği
bu dilimde yeniden yürütülmedi. Son aday124/124 kapsam, önceki aday425/425
geniş regresyon ayrımı raporda korunur. S-030 genel KISMEN.
Bağlam indeksi bu son kayıttan sonra yenilenir.


## 21 Ekim — ortak PP ve MIR sadeleştirme imalatı sürüyor

Son kullanıcı yapısal önceliğiyle S-321/M1 öne alındı; S-030 açık işler ve aday6
korunuyor. MIR_PP_SADELESTIRME_GOREV_PLANI_20261020.md P0/P1/M1/V1/D1 adımlarını
izler. Tek PP motoru/selector kaldırma, ortak blok tarayıcısı ve canonical MIR'in
bir kez üretilip JSON/yorumlayıcıda paylaşılması kaynakta uygulandı.
GCC16 cc1, clock_gettime64'ü libwinpthread'den istiyor; eski FBC DLL'inde yok,
MSYS2 DLL'inde var. Yerel PATH ve üretilen toolchain ortamı düzeltildi; gerçek
C derleme+çalıştırma geçti. Sistem DLL'i değiştirilmedi.
İkinci aday görev kapsamı52/52 geçti; üçüncü aday PP sözleşmesi29/29
(17 pozitif,12 beklenen ret) geçti. Regresyon ve hız ölçümü sürüyor.
Ara başarısız deneyler reports/mir_pp_20261020 altında korunur.
Tam MIR birleşmesi, REM META ve S-030 sağlayıcı kapanışı henüz iddia edilmez.


## 21 Ekim — S-321 ortak motor kabulü ve MIR yapısal ilk adımı

Son aday bin/uxb_codex_mir_pp_20261020_4.exe; SHA256 f938ee7a94d1bb809ceb518381cc4966c040c4175ddaa582c0263ea6f74ce48c.
Özgün S-321/G-ONISLEM-15 A/B ayrımı YAPILDI-DOGRULANDI (aday): PP ve CLI
seçicileri kaldırıldı, blok aileleri tek tarayıcı/kapanış tablosuna bağlandı;
boş kabul dalları ve mükerrer JS denetimi kaldırıldı. Son aday PP40/40
(17 pozitif,23 ret), gerçek altı motor çıktı izolasyonu52/52, web6/6,
CLI12/12:110/110. Önceki aday3 geniş regresyon508/508 ayrı kapsamdır;
508'in tamamı son adayda yeniden koşulmuş sayılmaz. Fark yalnız iki PP
kaynağıdır;604 girdili son kaynak manifesti eşleşti.

MIR JSON ve yorumlayıcı aynı bir kez doğrulanmış canonical görünümü kullanır;
ikinci dönüşüm ve ikinci context/metadata kurulum kodu kaldırıldı. MIR/BOTH
boş/çıktı/hata6/6. İki ana MIR veri temsili hâlâ var; tam sözleşme birleşmesi
ve yorumlayıcı profili M2/M3 açık. Uzun döngüde yürütme~9sn, dönüşüm20–25ms.
Trace kapalı altışar kısa koşuda eski/yeni2,135/2,172sn ve CPU1,016/1,023sn;
bütün compiler için hızlanma iddiası yok.

clock_gettime64 için cc1 importu/MSYS2 ve eski FBC DLL export farkı kanıtlandı;
çalışma alanı araç yolları düzeltildi, gerçek GCC derleme/çalıştırma geçti.
Sistem DLL'i değiştirilmedi. Ana S-028 binary ve runtime korundu; aday yayımlanmadı.

S-030/T2.6'ya dönüldü: yeni OS olaylı kabul MIR-native1/1/2, AST-native1/1/1
veriyor (açık1/2). ASM ortak okumanın kullanıcı çağrısından önce yapıldığını
ve doğru MIR yolundaki call→SYNC_ENTER→oku/yaz sırasını gösteriyor. Kalıcı
open_native/auto_sync_call_snapshot.uxb ve alt plan T2.6.1–5 eklendi.
S-283/G-ONISLEM-14 de gerçek browser manifestinde BUNDLE_NAME/VERSION'un
bulunmamasıyla yeniden doğrulandı; üretim çıkışı0 hedefin çalıştığı demek değil.
Bu açıklar geçer kontrollere katılmadı. REM META/37 aday ve124 komutun tam
etki matrisi açık; yalnız A/B ayrımının kapanışı genele yayılmaz.

Rapor reports/mir_pp_20261020/SONUC.md; final_verification.json ayrı kapsamları
ve kimlikleri tutar. Ana mimari§7/8/9/26, META/MIR_PP/S030 alt planları, V2
17/18 şablonları ve katalog güncellendi. G→S427/427, sert kitap üretimi ve
tablo0 geçti.197 eski kitap örneği bu dilimde yeniden yürütülmedi.
Koordinasyon envanteri ve bağlam indeksi bu son kayıttan sonra yenilenir.


### 21 Ekim — Codex S-030/T2.6 sayısal depo ve çağrı snapshot kabulü

Legacy AST-x64 iki gerçek işçide total=total+WaitPeer için1 yerine2 üretir.
Aynı semantik depo/lockOrder kimlikleri ve native sync ABI kullanıldı; çağrı
önce, sonuç çağrı yığınında, ortak okuma-yazma kilit içinde. Sayısal skaler
=/+=/-=/*= ve eager sayısal ifadelerin sınırlı kapsamı; yeni MIR/havuz yok.
Tek argümanlı F(x) yeni planlayıcıda gerçek dönüş tipiyle ayrılır. MIR-native
F64 ara sonuç yüzünden F32 deponun tipini değiştiren çıkarım da düzeltildi;
parametre/yerel/global bildirim tipi otoritedir. Kodlar x64_codegen_sync.fbs,
legacy ifade/atama dispatch ve MIR-x64 context/type inference içinde.

Aday uxb_codex_s030_sync_20261021_4.exe, SHA256
a88a7099280b54ccdba471f0111635b8f3f99d258d0c402a632fb6663e5075b3.
605 derleyici kaynak manifesti canlı kaynakla eşleşti. Yeni kayıtlı paket28/28;
1/AUTO alt kümeleri32/32; OS işçisi/örtüşme/iptal36/36; TRIGGER/PIPE14/14;
FFI2/2. Geniş model430/431 (önceki54 görev kabulü bu sayıya dahil); tek kalan
AST stable_cells_byref_pointer/S-540, önceki adayda da max1024 ile tekrarlandı.
Ret kabulleri özellik desteği, eski508 sayısı bu adayın sonucu sayılmadı.

İlk geniş koşu disk dolmasından kesildi; ham models4.md korundu. Kendi test
sürecindeki eksik libstdc++ DLL'si kaydedildi. Dosya silinmeden kendi üretilen
kanıt/adaylar kayıpsız sıkıştırıldı. Consolidation koşucusu örnek başına sistem
geçici alanı ve atomik JSON yazımı kullanabilir; raw çıktı/hashler korunur.
Kurtarmada aynı adayın kaynak snapshot'ı eşleşen native çıktıları yeniden
gerçekten yürütüldü; diğer motorlar/eksikler yeniden derlendi/çalıştırıldı.
Sayısal20/20, matris3/3, tanı27/27 ayrı temiz ölçümlerle tamamlandı; S-540
başarısızlığı açık kaldı. models4_resolved.md kaynak kapsamlarını açıkça ayırır.

S-030 KISMEN. Sıradaki T2.6.3a INCDEC ve ortak depolu çağrı argümanı snapshot;
sonra STRING/dizi/alan, koşullu/faulting akış, STATIC_INIT ve hata/iptal
bırakma; T2.7/T2.8 LOCK/MUTEX/ATOMIC, konsol/scratch/ownership ve JS/WASM
gerçek sağlayıcıları. Ana S-028 bin/uxb.exe ve runtime hashleri korundu.
MIR M2/M3, META etki matrisi ve S-283 manifest tüketicisi kendi açık sırasını
korur. Plan S030_SAGLAYICI_TAMAMLAMA_GOREV_PLANI_20261020.md; V2 kaynak04/15
güncellendi. Rapor reports/s030_sync_20261021/SONUC.md; final_verification.json.

21 Ekim kapanış kapıları: G→S427/427; V2 sert üretimi çıkış0, tablo0 hata.
197 kitap örneği önceden kayıtlı kabul önbelleğidir; bu dilimde197 örnek yeniden
yürütülmedi. S-030/S-540 kayıtları, V2 kaynak04/15 ve model430/431 ayrımı
güncel. Koordinasyon envanteri yenilendi; bağlam indeksi bu son kayıttan sonra
yenilenir. Son rapor reports/s030_sync_20261021/SONUC.md.


### 21 Ekim — TBB giriş noktası ve S-030 INCDEC: son aday3

Kullanıcının _ZSt15__get_once_callv / libtbb12.dll hatası PE ile incelendi.
TBB bu export'u libstdc++-6.dll'den ister; kurulu eşleşen çiftte export var.
Eski testte eksik C++ DLL kopyası biliniyor; kullanıcının eski sürecinde
hangi PATH DLL'sinin yüklendiği kesin kanıtlanmış değil. Asıl düzeltilen
açıklar kontrol edilmeyen kopya ve doğrulanmayan DLL paketidir.

Seçilen import library/runtime çifti kullanılır; PE transitif kapanışının
kopyaları hatada build'i durdurur ve eski hedef kopyaya sessizce güvenmez.
Ortak GCC DLL'lerini BigFP kopyası ezmez. Ayrı C-only süreç gerçek Windows
yüklemesini DLL klasörü+System32 ile doğrular; PATH ve ana süreçte önceden
yüklü C++ DLL'sine dayanmaz. CLI neden verir: win32=127 entry point missing.

T2.6.3a1 skaler sayısal INCDEC_STMT aynı otomatik atama kilidine bağlandı.
Legacy F32/F64 bit artırımı ve AST'nin kesir atması düzeltildi. Son aday
uxb_codex_s030_loader_20261021_3.exe; SHA256
fe09ecc603032aca628dff760ff68c02a56f8cf8250b33d06bcbd230ebb38591.606
derleyici girdisi canlı hashleriyle eşleşti; ana S-028 bin ve runtime korundu.

Seçili8 model paketi213/213. Yeni kayıtlı22 (INCDEC16 + loader6), önceki
scalar28 ve legacy54 bu213'e DAHİL. Loader6'da2 çalışan paket ve4 gerçek
hata enjeksiyonu var; ret dil özelliği sayılmaz. Eski aday iki motorda
build0 bildirip aynı eksik export ile STATUS_ENTRYPOINT_NOT_FOUND üretti;
yeni aday build'i reddetti, GUI açılmadı. Sağlam paketler boşluklu ASCII
yolda ve yalnız System32 PATH ile42 yazdı. Gerçek OS işçisi/örtüşme/iptal
36/36, INCDEC1/AUTO alt kümeleri16/16 ayrı kapsamlar. Önceki430/431 bu
adaya taşınmadı; S-540 bu dilimde kapanmadı.

Ek S-633 AÇIK: Türkçe --out-root içinde NASM nesne çıktısı açılamıyor;
eski aday, ara aday2 ve son aday3 aynı build14 verdi. Hedef korunur;
ASCII testinin geçmesi Unicode desteği diye gösterilmedi.

S-030 KISMEN. Sonraki T2.6.3a2 ortak çağrı argümanı snapshot ve INCDEC_EXPR;
dizi/alan, STRING/STATIC_INIT/istisna/iptal, LOCK/MUTEX/ATOMIC, konsol/
ownership ve JS/WASM gerçek sağlayıcıları devam eder. Plan ve V2 kaynak
02/04/15 güncellendi. Rapor reports/s030_loader_20261021/SONUC.md ve
final_verification.json; raw kod/test kimlikleri ve kaynak hashleri raporda.

21 Ekim loader/INCDEC kapanış kapıları: G→S427/427; sert V2 üretimi0,
tablo0 hata.197 kitap örneği eski kabul önbelleğidir; bu dilimde yeniden
yürütülmedi. S-030/S-633 ve V2 02/04/15 güncel; envanter yenilendi. Bağlam
indeksi bu son kayıtların ardından yenilenir. Son rapor
reports/s030_loader_20261021/SONUC.md; genel S-030 açık kalır.


## 2026-10-21 — S-030/T2.6.3a2 Codex uygulaması

Sayısal ortak çağrı argümanı snapshot ve skaler INCDEC_EXPR args4 adayında
uygulandı. Değerlendirme sırası gerçek baseline ile ölçüldü; iç içe çağrı
cache'i, kısa kilit ve RBP geçicileri mevcut ortak depo analiziyle kullanılır.
INCDEC hedef tipi ve prefix/postfix sonucu AST/ortak MIR/native'de düzeltildi;
deyim/ifade skaler üretimi ve iki AST yürütme yolu sadeleştirildi.
S-030 KISMEN kalır; sıradaki T2.6.3b1 dizi/alan lvalue tek çözme kabulüdür.
İlk örnekte legacy iki indeks çağrısı yapıyor, diğer üç motor doğru. S-245/
S-346 geniş web tamsayı açıkları ayrı ölçüldü ve açık bırakıldı. Ana bin ve
runtime korunur. Plan: S030_SAGLAYICI_TAMAMLAMA_GOREV_PLANI_20261020.md;
kanıt/son ayrık sayılar: reports/s030_args_20261021/SONUC.md.


21 Ekim T2.6.3a2 son kabul: args4 adayı,606 canlı derleyici girdisi eşleşti.
Güncel kayıtlı çağrı/INCDEC çekirdeği48/48; diğer8 seçili paket213/213;
ayrık seçili toplam261/261. İlk toplu9 paket257/257 idi (o andaki44 çekirdek);
son4 tipli dönüş testi eklenince kayıtlı çekirdek48 yeniden geçti. OS36/36,
işçi1 ve AUTO16+16/32 ayrı;261'e tekrar eklenmez. Web6/10 (eski4/10):
4 geniş tamsayı kontrolü S-245/S-346 açık. Sonraki dizi lvalue tek çözme3/4;
legacy indeks çağrısı2, beklenen1. Bunlar pozitif kabul sayılmaz.
Ana bin/runtime hashleri korundu; genel S-030 KISMEN ve S-161 açıktır.
Rapor reports/s030_args_20261021/SONUC.md; final_verification.json raw
kimlikleri doğrular. V2 04/06/08/15 ve plan güncel; belge kapıları ve bağlam
indeksi bu son kayıtlar üzerinden yenilenir.197 kitap örneği önbellektir,
bu dilimde yeniden yürütülmedi.

21 Ekim args4 belge kapanış kapıları: G→S427/427; sert V2 üretimi0,
tablo0 hata,26 bölüm güncellendi.197 örnek önceki önbellektir; yeniden dil
yürütmesi sayılmaz. documentation_checks.json komut/çıkış/logları saklar.
Koordinasyon envanteri ve bağlam indeksi bu son kayıtların ardından yenilenir.


## 2026-10-21 — S-030/T2.6.3b1 Codex uygulaması sürüyor

INCDEC dizi/alan tek çözme çalışmasında S-634–S-644 ayrı numaralandırıldı.
Hedef tekrarı, gerçek alan yazısı, FP kopya/TYPE alan metadata'sı, property
VALUE kapsamı, accessor tipi/ABI'si, alıcı sahibi ve AST→MIR kapsama tablosu
kök nedenleri kaynakta düzeltildi; son aday9'un kabulü bekleniyor.
Önceki kaynaklar, başarısız başlangıç/ara testler ve üretici assembly kanıtı
reports/s030_lvalue_20261021 altında saklanır. Kapıyı kapatmak veya yanlış
sonucu beklenti yapmak çözüm sayılmaz. Çalışan pozitifler ve beklenen
NULL/DELETE/kapsam retleri ayrı sayılacak. S-146 CLASS görev paylaşımı ve
genel S-030 KISMEN kalır. Plan aynı S030_SAGLAYICI_TAMAMLAMA_GOREV_PLANI_20261020.md.


## 2026-10-21 — T2.6.3b1 son kabul / lvalue9

S-634–S-644 ayrı kök nedenleri kaynakta giderildi ve YAPILDI-DOGRULANDI
olarak kapatıldı. Tek çözümlenen sayısal dizi/alan INCDEC, gerçek CLASS/TYPE
alan yazısı, F32/F64 saklama/kopya, PROPERTY VALUE kapsamı/tipi/gölgeleme,
GET/SET ABI ve AST→MIR gerçek opcode kapsaması düzeltildi. Yeni MIR katmanı
oluşturulmadı;16 kaynak net-24 satır. Hızlanma ölçülmedi.

Son aday bin/uxb_codex_s030_lvalue_20261021_9.exe, SHA256
926d5e785eea30e1d10cf7e50aa5efba5fb7924f2fed8ed563baec67732cedd9.
606 canlı derleyici girdisi snapshot'la eşleşti. Seçili13 paket363/363;
yeni çekirdek86 dahildir:70 pozitif yürütme,8 NULL/DELETE runtime denetimi,
8 VALUE semantik kapsam reddi. Native runtime retlerinde derleme0, program
çıkışı hatadır; ret çalışan özellik sayılmaz. OS36/36; işçi1 ve AUTO görev
alt kümeleri16/16; JS/WASM sayısal ek yürütme8/8; yeni kılavuz bloğu4/4
ayrıdır ve örtüşen sayılar yeniden toplanmaz.197 kitap örneği önbellektir.

CLASS görev paylaşımı0/2 (S-146 adım5), geniş JS/WASM tamsayı6/10
(S-245/S-346,4 açık) son adayda yeniden doğrulandı; beklentiler korunur.
S-030 KISMEN; S-161/S-540/S-633 ayrıca açıktır. Ana bin/runtime korundu,
aday yayımlanmadı. PROPERTY blok VALUE çalışır; adlandırılmış SET(v)
G-HEDEF-3 hedefi hâlâ açıktır. V2 04/06/08/11/15 ilgili bölümler güncellendi.
Kaynak öncesi/yama/ham başlangıç ve ara başarısızlıklar korunur.

Rapor reports/s030_lvalue_20261021/SONUC.md; makineyle doğrulama
final_verification.json; sorun/test bağı ISSUE_STATUS.md. Mevcut plan
S030_SAGLAYICI_TAMAMLAMA_GOREV_PLANI_20261020.md üzerinden sürer.



## 2026-10-22 — T2.6.3b1.2 son kabul / assign7

S-645–S-650 kök nedenleri kaynakta giderildi ve son aday7 ile
YAPILDI-DOGRULANDI olarak kapatıldı. Genel S-030 KISMEN; S-031'e geçilmedi. Sonradan yakalanan S-650 de
aynı kaynak planında giderildi; çağrı INCDEC yazısının önüne taşınmaz.
ASSIGN/INCDEC tek numeric lvalue, AST çözülmüş alan read/write, kısa depo
kilidinde dizi/TYPE alanı RMW ve ortak MIR CAST kullanır. JS/WASM sayısal
TYPE dizisi alanı gerçek byte saklama/yükleme ile çalışır; no-op/placeholder
yoktur. Yeni MIR katmanı/opcode üretilmedi.

Son aday bin/uxb_codex_s030_assign_20261022_7.exe SHA256
1568308b0a32704ef7bbffb5b9a8c5075f860543ddf757d9da63e785a9e5c4e0.
Sabit snapshot7'nin608 girdisi tam içerik/hash ile doğrulandı. Ayrı
yetkili S-624/TIMER ABI'si bu snapshot'a ait private runtime7 ile eşleşir;
TIMER özelliğinin kapanışı burada iddia edilmez. Diğer iş korunur; ana bin/runtime
korundu, aday yayımlanmadı. Seçili15 paket490/490; yeni70 bu toplamın
içindedir (62 çalışan program/8 NULL-DELETE runtime denetimi ayrı). Ek
UNION/bellek/altı motor tip paketleri172/172; web12/12, OS36/36,
işçi1/AUTO ve tekrarlı2 işçi alt kümeleri20/20 ayrı. Örtüşen kapsamlar
yeniden toplanmaz.197 kitap örneği önceki önbellektir, yeniden yürütülmedi.

İlk22 ve12 kontrollük baseline dizi ve alan tekrarını/rendezvous kaybını kanıtladı.
TYPE field rendezvous aday5'te de1 verdiği için dizi başarısıyla kapanış
yapılmadı; son6 alan RHS planını da aynı kilide bağlar. Önce/sonra kaynaklar,
ara yanlış sonuçlar ve son kimlikler reports/s030_assign_20261022 içindedir.
SONUC.md, ISSUE_STATUS.md ve final_verification.json ayrıntılı kanıttır.

Sıradaki açık S-030 işi STRING snapshot/referans ömrü ve nesne sahibi/
generation/alias/DELETE; sonra koşullu/faulting, STATIC_INIT, exception/
cancel bırakma, LOCK/MUTEX/ATOMIC, konsol/FFI ownership ve gerçek JS/WASM
worker sağlayıcıları. S-146 adım5/S-161/S-245/S-346/S-540/S-633 açıktır.

Önceki plan ifadesi düzeltmesi: MIR_PP_SADELESTIRME_GOREV_PLANI_20261020
ve S-321'in21 Ekim son kabulü, tek PP motorunda A/B/CLI seçicilerinin zaten
kaldırıldığını gösterir (önceki PP40, ilgili110/110 kanıtı; bu turda yeniden
koşuldu denmez). P1/M1 yeniden yapılacak iş değildir. Tam MIR birleşmesi
M2/M3, REM META etki matrisi ve S-283 tüketici açığı kalır. Kullanıcının
MIR/preprocess birleşmesi ve küçük S'den büyüğe sıra kararı aynen geçerlidir.


### 2026-10-22 Codex — HDD / eşzamanlı Claude çalışma kuralı

Mete'nin doğrudan talimatıyla önceki kendi derleme ikilileri temizlendi:
bin altında 94 eski uxb_codex_*.exe silindi; mantıksal toplam
1.180.821.504 bayt, ölçülen C: boş alan farkı +340.148.224 bayt.
Son doğrulanmış aday7, runtime7 bağımlılıkları, launcher/snapshot7 ve
bütün kaynak/test raporları korundu. Ana bin/runtime ve korunan aday/DLL
hashleri değişmedi. Claude'un S-624 çalışmasına/ikililerine dokunulmadı,
hiçbir çalışma süreci durdurulmadı. Silinen tam yollar+önceki SHA256:
reports/codex_build_cleanup_20261022/manifest.json; açıklama SONUC.md.
Eski raporlardaki silinen aday yolları artık mevcut olmayabilir.

Bundan sonra yeni kendi adayımız gerekli testlerle doğrulandıktan sonra
kullanımda olmayan eski Codex ikilileri kaldırılır; son doğrulanmış aday
ve gerekli çalışma zamanı korunur. Claude güncel CLAIM/diff sınırları ve
ayrı çıktı yolları geçerlidir. Genel kaynak/RAG/rapor silme yetkisi yoktur.
S-030 sırası değişmedi; compiler özelliği kapanışı iddia edilmedi.

### 2026-10-24 Mete talimatı — uygulama kuralı ve sıra
Claude MEMORY.md ve kök AGENTS.md güncellendi. Tek araç rehberi docs/SON_DAGITIM_DERLEME_VE_TEST_REHBERI_20260729_TR.md;573 betik kaynak/CLI dökümü aynı dosyada (573 yürütme kabulü değildir). CLI S-325/S-661–66339/39; hooks/wrappers src altındadır; test kaynakları tests/xtestx.10620 aynı ikili kopyası kaldırıldı,2766 benzersiz doğru build alanında korundu; dört eski kendi compiler EXE'si ayrıca kaldırıldı, kanıtlar silinmedi. S-656/S-659/S-660/S-664/S-665 bakım kök nedenleri kapandı. S-657/S-658 STRING ömrü/saklama son aday4 altı paket333/333; genel S-030 açık. Güncel pano S030_SAGLAYICI_TAMAMLAMA_GOREV_PLANI_20261020.md başındadır. Model D §10.1 değişmez, yeni dil kararı Mete'ye gerekçeli sorulur. Claude'un35 dosyalık inişi ve x86 emeklilik/S-666 işi korunur. Sıradaki T2.6.3b2 ortak STRING erişimi sırasında bulunan S-667 AST/legacy çağrı sırası için aday5 üzerinde çalışılıyor; S-031'e geçilmedi.


### 2026-10-28 — Mete: verilen TUR1/TUR2/S288 yamaları ve son DECLARE kararı

DECLARE önerilir; tanımdan önce çağrıda da zorunlu değildir. Yazılmış bildirim imza/tanım tutarlılığını korur, yerel gövdesi olmayan bildirim hata verir; dış C istisnaları sürer. 15–17 Ekim zorunlu ön bildirim kararı bu son açık talimatla değişmiştir. Gelecek EVENT/PIPE/THREAD/PARALEL bildirimi aynı isteğe bağlılık ilkesini izler; OF SHADOW için yeni sözdizimi eklenmedi.

Mete verilen kaynak araştırmalarını yeniden yapmadan yamaları uygulama talimatı verdi. TUR1 iki semantic dosyası, TUR2 MemoryRef span guard ve S288 iki parser farkı canlı kaynağa uygulandı; eski tam kaynak kopyaları üzerine yazılmadı. S288 A politikası: küresel yerleşik yordam adı reddi, namespace nitelikli yordam/alan/değişken adları serbest. Kabulde bağımsız S-702 owner sızıntısı ve eski S-223 arite bağlama kusuru giderildi. Compiler20: yeni DECLARE50/50, eski DECLARE176/176, S28884/84, MemoryRef engine9/9 ve gerçek FB12/12. Bu sayılar genel S-030 veya S-094 kapanışı değildir.


### 2026-10-28 Codex — son kabul, günlük başlatıcı ve çıktı ömrü
Compiler21/runtime5 kaynak yamalarıyla7 paket1152/1152 geçti; ayrıca konsol12/12 ve gerçek OS worker/örtüşme/iptal36/36. Başlatıcı artık bu adayı seçer, @ ve doğrudan .uxcli UXCLI_OK verir.148 kendi eski/aynı çıktı hash/etkin kullanım/bağımlılık kontrolüyle kaldırıldı;17 önceki compiler ve116 aynı dependency kopyası dahildir. Mantıksal347604391 byte, C: boş alan+347852800 byte. Son hashler, kaynak/test/belge/ham FAIL ve Claude işi korundu; runtime_auto aynı DLL kopyası kaldırıldıktan sonra iki native gerçek ekran/tuş yürütmesi2/2 geçti. Genel S-030/S-094 kapanmadı; kalan owner/generation/alias/DELETE, hata/iptal cleanup, FFI ve JS/WASM worker planın canlı panosundadır. S-655 Türkçe metin/WASM test beklentisi gerçek çıktıya düzeltildi,1/1; dosya tutamacı/WASM0/1 açık tutuldu. Kanıt: reports/workspace_maintenance/current_acceptance.json ve codex_retirement28.json.


### 2026-10-28 — S-703 mevcut indeks aracının kaynak düzeltmesi
Word ~$ sahiplik kaydı belge değildir; tarama dışında tutulur. Gerçek okunamayan DOCX dosya/hash/hata raporuyla görünür kalır, sağlam belge taraması bütünüyle durmaz; arama da eksik belge uyarısını taşır. Gerçek corpus1298 dosya/731 benzersiz belge, belge hatası0 ve güncel karar aramasıyla doğrulandı. Kaynak/test/belgeler korunur; compiler21/runtime5 ikili kimliği ve7 paket1152/1152 kabulü değişmedi.


### 2026-10-28 — Mete açık cevabı: gerçek WASM dosya sağlayıcısı
Mete, S-655 için gerçek WASM dosya sağlayıcısını uygulama önerisini seçti. Önceki S-549/F8 WASM dosya reddi bu kapsamda değişir: Node hedefinde gerçek dosya okuma/yazma, tarayıcıda sağlayıcı yoksa açık capability hatası. JS dosya sağlayıcısı bu seçimle otomatik uygulanmış sayılmaz. Mevcut 1..255 kanal/FILE_HANDLE ve byte/record pozisyon sözleşmesi korunur; yeni dil sözdizimi/MIR katmanı eklenmez. Compiler22 kaynakta bu sağlayıcıya sahiptir; erken Node8/8, gerçek browser eksik sağlayıcı ve normal/END/THROW tanıtıcı kapanışları4/4 geçti. Ham ara FAIL raporları korunur; genel S-030 kapanmadı.


### 2026-10-28 — Codex: S-655 kapanışı, gerçek dosya sağlayıcısı ve verilen TUR3/TUR4

Mete’nin seçtiği gerçek Node/WASM dosya sağlayıcısı uygulandı: OPEN/CLOSE/INPUT#/PRINT#/EOF/LOF/SEEK ve mevcut I32 binary/RANDOM sözleşmesi gerçek fs ile çalışır. Tarayıcıda sağlayıcı yoksa açık yetenek hatası, JS dosya reddi korunur. Kaynaklar tek host ABI ve mevcut runtime bundler kullanır. WASM byte/işlem/hata8/8; gerçek fd normal/END/THROW kapanışı ve browser4/4.

Geniş compiler23 raporu885/888; üç legacy hata adı S-709 ile düzeltildi, compiler24 görev paketi192/192 ve katı çıkış/tanı12/12 geçti. S-655 bütün özgün hücreleriyle kapalıdır; bu artımlı kabul yeni24 tam888/888 koşusu değildir. TUR3+ekler40/40, TUR4+1000 sorgu altı motor29/29. SEM1000 üçer tekrar ortancası17.052→13.270sn, yalnız bu programda%22.2. S-704 FP80 kaynak çözümü ve S-105 mevcut interface alt kapsamı kapalı; ana S-030/S-094 ve parametre/rank/derin yığın/genel performans açık.

uxb.cmd24/runtime5 seçer. Yetkili çıktı temizliğinde481 tamamlanmış kendi ürün dosyası84825075 byte kaldırıldı;21 karşılaştırma/Claude girdisi,24 ve runtime5/dependency seti korundu. Temizlik sonrası native3/3 ve CLI UXCLI_OK. Kanıt: reports/workspace_maintenance/current_acceptance.json, codex_retirement34.json. Claude’un705–708 belge inceleme kayıtları ve testleri değiştirilmedi. Yeni dil kararı alınmadı; eski kümülatif kaynak paketi canlı dosyaların üzerine yazılmadı.


### 2026-10-29 — Mete: CSRLIN/POS güncel konum
Mete, PRINT/LOCATE/CLS ve yazdırma bölgelerini hesaba katan 1’den başlayan güncel imleç konumunu seçti. Paket1'in yalnız son LOCATE izini döndüren önerisi uygulanmaz. Paket yüzeyi CSRLIN()/POS() argümansız I32 sorgularıdır; ayrı MIR modeli/opcode eklenmez. Bütün motorlarda mevcut konsol çıkışı ve konum taşıyan sağlayıcı tamamlanır. Mantıksal konsol, yönlendirilmiş çıktıda da ölçülebilir; dış terminalin genişliği/sarma ve dış uygulamaların hareketi bu taşınabilir durumun parçası değildir.

### 2026-10-28 — Mete: EXIT FUNCTION mevcut RETURN davranışı
Mete önerilen seçeneği açıkça seçti: EXIT FUNCTION mevcut değersiz RETURN ile aynıdır; işlev adına atanmış sonuç varsa o, yoksa tipin varsayılanı döner; FINALLY/kilit/managed cleanup mevcut yolundan işler. Kaynaktaki çelişkili yerel toplam/0 örneği dil kararı değildir. SUB/FUNCTION yanlış gövdede ve yordam dışında ortak semantik hata olmalıdır. Yeni opcode veya ayrı MIR katmanı yoktur.


### 2026-10-28 — Codex: TUR5–9 ve EXIT kabul kapanışı

2026-10-28 Codex SONUC — TUR5–9 yeni farkları ve Paket1 A-1 EXIT SUB/FUNCTION uygulandı. Son compiler29/runtime5 hedef262/262; namespace6/6, GOSUB16/16, gerçek FB helper31/31. Geniş29 ham1222/1227 korunur; eski TYPE[] ret ve sıfır-boyut ileti beklentileri uzlaştırılıp iki etkilenen paket aynı29 ile101/101 geçti; yeni tam1227/1227 koşusu değildir. OOP780/780, ek sınıf dizisi/REDIM/çok boyut264/264. S-710/711/712/713 dar kökler YAPILDI-DOGRULANDI. SEM1000 iki-argüman sorgu beşer tekrar20.466→18.099sn (%11.56), genel S-111 açık. uxb.cmd29/runtime5 terfi ve CLI kontrolleri geçti. İşi biten484 kendi ürün dosyası204603572 byte kaldırıldı; son29/runtime5/21 ve37 gerekli hash korundu;12 timing JSON rapora saklandı. Temizlik sonrası native3/3 ve WASM dosyaları8/8. Genel S-030 sahiplik/FFI/worker, S-097 rank/scope, S-101 DIM a(), S-103 managed TYPE, S-245/S-346 web STATIC açık. Paket1 A-2 gerçek imleç kararı cevap bekler; A-3 SLEEP/A-4 DATA ve Paket2 PALETTE uygulanmış sayılmaz. Plan, CANLI_TAKIP ve mevcut tek araç rehberi güncellendi; Claude işi değiştirilmedi. Güncel kanıt current_acceptance.json ve round5_9_acceptance.json. Aşağıdaki CLAIM ve önceki24 notları tarihsel kayıttır.


### 2026-10-29 — Codex: A-2 güncel konum kabul kapanışı

2026-10-29 Codex SONUC — Mete seçimiyle Paket1 A-2 CSRLIN()/POS() güncel 1-based mantıksal konsol konumunu döndürür. PRINT/LOCATE/CLS/bölgeler, Unicode/CR/TAB/BS/NUL ve dosya/ekran ayrımı bağlandı. Compiler31/runtime6 hedef35/35 + yeni inline PRINT6/6; seçili5 paket347/347 (legacy54, görev192, PRINT24, istisna20, WASM57), EXIT/FINALLY66/66, WASM dosyaları8/8. Merkezi paket/vaka filtresi6/6 ayrıca geçti; örtüşen sayılar toplanmaz. S-716/S-717 YAPILDI-DOGRULANDI; S-717 mevcut koşucunun CR→LF text-mode kaybını byte yakalamayla giderir. Günlük uxb.cmd31/runtime6, @ ve doğrudan .uxcli/help0. İşi biten deneme compiler30,13306880 byte kaldırıldı; Claude21/29 ve runtime5/6 korunur. V2 konsol bölümü ve tek araç rehberi güncel;198 kitap örneği önbellek kanıtıdır. Genel S-030 sahiplik/FFI/worker ve S-714/S-715 inceleme kayıtları açık; A-3 gerçek SLEEP sırada, DATA/PALETTE yapılmış sayılmaz. Kanıt current_acceptance.json ve cursor_acceptance.json.


## 29 Ekim 2026 — GitHub geçmişi ve TUR16 için Mete kararı

Mete16. turu sonraki mesajında vereceğini bildirdi. Downloads.zip içindeki10–15 dosyaları kullanılır;16 tamamlanmış sayılmaz ve aynı eksik için tekrar soru sorulmaz.

Mete eski sürüme dönebilmek için ayrı dallar açtığını, Git geçmişi korunuyorsa yeni dal yerine main'e gönderilmesini istedi. fd42dee önceki uzak main'in6e5a428 atası olduğu doğrulandı; normal fast-forward push başarılı. yayin/20261015=1b9dc795 değişmedi. Force-push, geçmiş silme veya eski release dalını değiştirme yetkisi çıkarılmaz. İlk otomatik yayın reddi, bu somut kullanıcı cevabından ve soy kontrolünden sonra normal main gönderimiyle çözüldü.

Yayın kapsamı aktif compiler/runtime/test kaynakları ve ortak araç rehberidir; EXE/DLL, RAG ve özel tasarım/koordinasyon belgeleri kapsam dışındadır. Doğrulanmış dar yama6b7436e aynı main geçmişine gönderildi; uzak main ve önceki main ata zinciri doğrulandı.


## 2026-11-02T03:29:54.971484+03:00 — Mete doğrudan kararları: TUR17 C01–C03

C01: BREAK döngüyü erken bitirir; ELSE çalışmaz. CONTINUE sonraki iterasyona geçer; EXIT tamamen terk eder. BREAK duraklatma/resume değildir.

C02: Normal runtime çalışma otomatik40000 tur sınırına bağlanmaz. CLI ve önişlemciyle açık girilen limit ilgili iş/faz/birimde uygulanır; standart ve düşük maliyet hedeflenir. Mevcut --max-steps0=sınırsız ile %%EXPANDLIMIT varsayılan100000/aralık1…10000000 farklı fazlardır. Yeni limit kapalıyken ek instrumentation eklenmez; açıkken doğruluk/maliyet ölçülür. Kaynakta istenen sınır uygulanamıyorsa sessiz yok sayma yoktur. Qwenin toplu saat kontrolü exact adım/tur sayımının yerini alamaz.

C03: Değer üreten WHILE boş veya doğal bittiğinde sonuç ELSEde açık verilir; bütün mümkün normal bitiş yollarında sonuç gerekir. Fonksiyon RETURN anlamı değişmez. Kesin sonuç/etiket/generic/pattern token ve schema yüzeyleri henüz v0.2 önerisidir.

Kaynak: bu Codex sohbetindeki2 Kasım doğrudan kullanıcı cevapları. Devir: C:/Users/mete/Downloads/mete-beyin/10-Projeler/uxbasic/40-Tasarimlar/20261102-TUR17-Inceleme/LLM-UYGULAYICI-DEVRI.md. Bu kayıt compiler imalatı/parite kabulü değildir; S-030/S-031 sırası korunur.


## 2026-11-04 — Codex BSS17/S030-A ilk kod teslimi: doğrulandı

Mete plan modundan çıkıp uygulama istedi; eski16 sonrası sıra korunarak runtime imalatı başladı. __uxb_rt_str_store yeni sahiplik kaydını eski tampon bırakılmadan kurar; snapshot ve registry bad_alloc yolları mevcut fatal runtime tanısıyla exit1 verir. Gerçek allocator enjeksiyonu HEAD önce iki uncaught/exit9, sonra iki kontrollü exit1 ve eski sahipliğin korunması; beklenen fatal ret program başarısı sayılmaz. Son runtime8 auto(std/libuv/TBB), compiler33 aynı: ABI20/20, native C++128NUL ve iki OS thread8192işlem, altı motor olağan program36/36. Günlük runtime7/launcher korunur. RAM/throughput ölçümü veya genel shared-slot/CLASS/FFI/S030 kapanışı iddia edilmez. CLAIM bu dar kökte tamamlandı. Kanıt reports/bss17_s030/SONUC.md ve manifest.json; kasa IMALAT-17-S030-STRING. Sıradaki STRING kaynak-slot kilidi→son tüketim/cleanup, sonra CLASS pin/generation; eski SLEEP/DATA/PALETTE alt kuyruğu korunur.


## 2026-11-04 — Codex SONUC S-722 / S-030-A DIM STRING tüketicisi

Mete sonraki adımı istedi. X64EmitDimStmt raw initializer yerine mevcut X64SyncEmitArgument + owned call-text slotu STRING başlangıcına bağlandı. Başlangıç33: dim_shared_order3/4, storage_wait1/2; iki gerçek OS işçisinde AST-x64 eski21byte, MIR-x64 doğru17byte. Yeni34/runtime8: expression30/30 (29olumlu+1eski S-160-L ret);snapshot54/54,storage40/40,NUL36/36,exception20/20. Index2kez/toplam2,4NUL/komşu42-17 ve260geçici doğrulandı. Koşullu dal seçimi korunur. Yeni runtime/ABI/opcode yok. Hata sonrası devam AST/MIR/MIR-x64 olumlu; legacy S-160-L eski33'te de reddedilir, kapı kaldırılmadı. İlk geçersiz test RETURN'ü ve eski ret beklentisiyle alınmış ham FAIL raporları korundu; son kabul ayrı expression_acceptance. Yeni34 ayrıdır;33/günlük runtime7/launcher ve runtime8 korunur. Kaynak/test kimlikleri reports/bss17_s030_next/manifest.json; ayrıntı SONUC.md ve kasa IMALAT-17-S722-DIM-STRING. S-722 bu dar kapsamda YAPILDI-DOGRULANDI; CLAIM bitti. Genel faulting ifade, bütün THROW/cancel geçici cleanup, CLASS pin/generation ve FFI ömrü açık. Yeni tüketici geçici kopya/frame slotu kullanır; RAM/hız benchmark'ı yapılmadı. Sonraki ana iş STRING normal/THROW/cancel cleanup kabulü; eski alt kuyruk korunur.


## 2026-11-05 — Codex SONUC S723/S724/S725, S030 genel açık

S723 ortak kök: legacy scalar STRING owner slotları prologda1kez başlar; normal/hata/cancel epilogda release, dönüşSTRING/F64 korunur, cleanup→SECSTACK. S723.1–4 kapandı; tekrarlıDIM99kayıt/405702byte kaybı gerçek testte0/0 oldu. S724 ortak JSONescape0x00..1F kayıpsız; S725 eskiPASS post-CLI girişimde RUNNING ile yenilenir, interpreter hataları terminalFAIL; yazılamayanreport açıkerror+nonzero. Parse/PP/source erkençıkışları incomplete/RUNNINGdir, başarı sayılmaz; tamterminalveexternalruntimejournal açık. Soncompiler37/runtim8; probeayrıtestDLL. Finalnative14/14(13olumlu+1S160Lret),altımotorSTRING42/42(41olumlu+1S159Lret),NUL36/36; JSONbyte69/69,lifecycle69/69kontrol. Ara35 OOP282/282 veexpression30/30 ayrı kimliklerdir, son37de tekrarlanmış sayılmaz. Gerçekworkerkanıtı Windowsx64; AST/MIRsıralı,webworkerlar açık. HamFAILlerkorundu;ilkprobeMAINmetadataölçümyan etkisihelperscope ile ayrıldı. Son37 SHA1ab92ceaf44593db970c4228a7030f397a8c9d34b87e16f35ac75df05ca32480; eski34/33 ve üretimruntime8/7 korundu, launcher değişmedi. Kaynak+kanıthashleri reports/bss17_s030_cleanup/manifest.json; rapor SONUC.md; ana takip S030_KAPANIS_MATRISI_20261105.md. Altajan uyarıları karşılandı; CATCHcanlıyerellerierkenbırakılmadı, THROWpayload korunmadanfree yok. GenelS030 aggregate/ifadeunwind,CLASS pin/generation,ctor/dtor/FFI,JS/WASMworker ve fullreportlifecycle açık. TUR16nümerikyardımcıları/BSS17bağımlılıkları,SLEEP→DATA/RESTORElabel→PALETTEaltkuyruğuve artanS sırası korunur. Bu paket CLAIM tamamlandı; genel S030 tamamlandı değil.


## 2026-11-05 — S-726 STRING hata/iptal geçicileri

Mete yalnız STRING hata/iptal temizliğine odaklanılmasını istedi. Plan BSS17/S030/A3 içinde kaldı. Compiler38: aynı pozitif stmtSeq ifadesinin private STRING temp'leri hata kenarında release edilir; declared/live başka statement korunur. MIR helper backedge iptali ve iki native caller cancel yayılımı ortak epilog temizliğine bağlandı. Kaynakta yeni GC/ABI yok. Önce37 CATCH8192byte farkı, MIR8sn timeout ve legacy AFTER-CANCEL çıktı; son38 fark0/0, WAIT tamam ve CANCELLED, yan etki yok. Son24/24(21gerçekçalışma+3mevcutlegacyret), ifade regresyon30/30(29çalışma+1ret). RETURN-FINALLY içi içhata sırasında NULsonuç beş motorda doğru; legacyS160L açık. Array/TYPEdrop, kullanıcıcancelFINALLY, importedMIRkesinliveness,CLASS/FFI/webworker genelS030açık. __ERR_VALUE_TEXT native görünümü ayrı eksik olarak kaydedildi, cleanup testinden ayrıldı; düzelmiş sayılmaz. Kanıt reports/bss17_s030_expression/SONUC.md ve manifest.json. Günlük launcher korunur; yeni38 ayrıdır.


## 2026-11-05 — S-728/S-729 STRING dizi ve TYPE alt kabulü

S-030/A3 içinde kalındı. Mevcut layout/store/release/temp ile owned STRING dizisi ve nested TYPE alanları bırakılıyor; borrowed parametre/hidden ABI slotları korunuyor. Tekrarlı DIM önce drop eder. REDIM PRESERVE owner hücre adresini yeni blokta aynı mantıksal indis/alan konumuna taşır; daraltma/non-preserve/boş DIM eski sahipliği bırakır. Dizi bloğunu ayıran runtime modülü bırakır. Yeni tracingGC veya dil yüzeyi yok. Son compiler49/runtime12: sahiplik38/38 (34olumlu+4eski S160Lret), depo40/40, altı motor ömür42/42 (41olumlu+1S159Lret), dizi parametre67/67 (olumlu+beklenen hata), runtime span20/20. Önceki JSON46=69/69 ve OOP44=282/282 tarihsel kimliklerdir;49da tekrarlanmış sayılmaz. Başlangıç owned local native3/18 ve6/36, tekrarlı DIM198/1188 ve297/1782, REDIM4/28, boş DIM198/1386 kayıt/bayt farkları son49da0/0. Bu registry payload+NUL metriğidir; toplam RAM/hız ölçümü değildir. S728.1–3 ve S729.1–3 dar kapıları doğrulandı; genelS030 açık. Kaçan/dizi dönüşü/kopya ömrü, cancel kullanıcıFINALLY, importedMIR kesin yaşam, CLASS/UNION/FFI/webworker ve S727 açık. Günlük launcher33/runtime7 korunur;49/runtime12 ayrı aday ve birlikte seçilmelidir. Kaynak snapshotı son49 ile aynı; hashler ve gerçek komut/çıktı/exit kanıtları reports/bss17_s030_aggregate/manifest.json. Ayrıntı reports/bss17_s030_aggregate/SONUC.md; canlı pano S030_KAPANIS_MATRISI_20261105.md. S031e geçilmedi; V2→TUR16→BSS17 ve eski alt sıra korunur.


## 2026-11-05 — Son51: S-030/A3 kabulü ve S-227 açık ret koruması

Son izole aday compiler51/runtime12. Owned STRING dizi/TYPE ve tekrar DIM/REDIM temizliği son adayda38/38 kontrol geçti:34 gerçek çalışma,4 mevcut legacy ret. S-728.1–3 ve S-729.1–3 dar kapıları doğrulandı. Eski V2 S-227, kaçan kayıt sonucu incelemesinde aynı sessiz sıfırlarla yeniden üretildi; yeni issue açılmadı. Gerçek kayıt dönüşü desteği açık kalırken ortak semantic ret uygulandı. Ayrı kapı12/12:altı gerçek skaler sonuç programı ve altı açık ret. Ana model koşucusuna record_return_gate eklendi ve12/12 geçti; aynı kontrollerdir. Strict JSON semantic hatası source5:26/known=true verir; LIBTYPE, CLASS reference ve dışABI örnekleri üç olumlu semantic kabul aldı. Bu üçü runtime yürütmesi sayılmaz.

Önceki49 depo40/40, ömür42/42 ve dizi parametresi67/67 ayrı tarihsel kanıtlardır. Compiler50 ömür ilk41/42de MIR60s timeout, tek hücre180s tekrar1/1 doğru; ham hata ve çıktı korundu, performans nedeni kesin sınıflandırılmadı. Aynı50 sahiplik38/38 geçti. Son51 kaynak snapshotı değişmedi. Günlük launcher33/runtime7 korunur; aday51 ile runtime12 birlikte açıkça seçilir. Genel S-030, gerçek kayıt/kaçan dizi dönüşü, cancel kullanıcı FINALLY, CLASS/UNION/FFI/webworker ve S727 açıktır. S031e geçilmedi. Kanıt reports/bss17_s030_aggregate/SONUC.md, S227_EK.md ve manifest.json; canlı pano S030_KAPANIS_MATRISI_20261105.md.


## 2026-11-05 — S-030/A3 sayısal dizi blokları doğrulandı (compiler52)

S-030un bellek ömrü planında kalındı; bağımsız özellik imalatına geçilmedi. STRING tamponu sayacı metinsiz dizi bloğunu ölçmüyordu. Aynı test probeuyla eski51de normal çağrı201blok/105728bayt, THROW100blok/102400bayt, iptal MIR2blok/2176bayt ve legacy1blok/2048bayt kaldığı ölçüldü. İki native codegen epilogu düzeltildi: STRING hücresi varsa önce bırakılır; owned sayısal dizi bloğu hücre sayısı0 olsa da runtimeın mevcut release yolunda bırakılır. Borrowed parametreler ve dönüş kayıtları korunur. Üretim runtime12 kaynak/ABI/DLL değişmedi; tracingGC eklenmedi.

Son52/runtime12: yeni paket16/16 (15olumlu+1eski legacyret), özyineleme2/2, önceki STRING38/38 (34olumlu+4ret), dizi parametresi67/67 karışık kontrol, native CLASS-array regresyon24/24 (16olumlu+8beklenen hata). Üretim runtimeıyla aynı değer örneği altı motorda6/6; ayrı6özellik sayılmaz. Ölçülen kalan dizi blok/bayt farkı0/0. Bu RSS veya tüm allocatorlar için RAM ölçümü değildir. Kaynak snapshotı ve runtime12 kimliği korundu; günlük launcher33/runtime7 değiştirilmedi. Ortak kök S-730 alt kaydında normal/borrowed/özyineleme/hata/çalışan iptal kapıları kapandı. Genel S-030 açık; iptal sırasında kullanıcı FINALLY akışı, kalan kaçan değer/ömür ve CLASS/FFI/webworker kapıları yerinde durur. Bu tur S227ye veya S031e yeni kod yazılmadı.

Kanıt: reports/bss17_s030_frame_arrays/SONUC.md ve manifest.json. Güncel pano: S030_KAPANIS_MATRISI_20261105.md; kasada CANLI-ILERLEME.md.


## 2026-11-05 — S-735 iptal FINALLY dar kabulü tamamlandı, genel S-030 açık
Son55/runtime14: üretim14/14, ayrı STRING+dizi sahiplik2/2 (kayıt/bayt/blok/bayt0/0), STRING regresyon38/38 (34gerçek+4ret), sayısal dizi16/16 (15gerçek+1ret), lock_lifetime22/22. Toplam92/92:87 gerçek çalışma+5 beklenen eski ret. İptal CATCH'i atlayıp içten dışa FINALLY çalıştırır; helper çağrısı iptalle yarıda kesilmez, I64/F64/NUL korunur, normal FINALLY sonrası iptal hâlâ işler, dış LOCK bırakılır. S735.1–4 kendi S735 maddesinde kapandı; S727 payload dar kapısı Claude S732/733 koduyla son55te altı motor6/6 yeniden doğrulandı. JSON MIR hedefleri ayrı yapısal kontrolde geçti. Yeni dil/GC yok. Kaynak55 sonrası iki catch dosyası Claude tarafından değişti; bu sonraki ağaç test edilmiş sayılmaz. Claude S734 yeniden üretiminde, genel S030 CLASS/FFI/webworker/importedMIR ve kalan hata ömürleri açık. Günlük33/runtime7/launcher değişmedi. Rapor reports/s030_handoff_20261105/SONUC.md; kaynak/test/DLL kimlikleri manifest.json. Plandaki yer V2→TUR16→BSS17→S030/A3; S031e geçilmedi. Bekçi25224 harita/paket/eğitim/RAG yenilemesinde, GPU eğitimi yapılmadı; eğitim önce yedeklendi. CLAIM bu dar kabul için tamamlandı.


## 2026-11-05 — Son56: S735.5 etiket uyumluluğu ve nihai kabul
Son56/runtime14, testprobe cancel_finally14:94/94 kontrol geçti (89 gerçek çalışma+5 mevcut ret). Üretim16/16, ayrı sahiplik2/2, STRING38/38, sayısal dizi16/16, lock_lifetime22/22. Temel/iç içe/helper/normal FINALLY sonrası iptal/kilit ve etiketli FINALLY iki native motorda olumlu; dört kalan sahiplik metriği0/0. S735.1–5 aynı S735 maddesinde kapandı; S727 payload son56te altı motor6/6.55'in etikette yanlış legacy ret veren inline-RETURN yolu56'da tek ortak FINALLY etiketiyle değiştirildi; yeni global/dil özelliği yok. JSON243 talimat/81 hedef/43 cleanup/2 bitiş kenarı doğrulandı; kaynak paketi742 dosya byte+SHA ile donduruldu. Sonraki canlı JS VAL(S736) değişikliği bu adaya dahil değildir, binary runtime sabitiyle ayrıldı. Genel S030/S734 ve diğer ömür kapıları açık, S031e geçilmedi. Günlük33/runtime7 korunur; son aday56/runtime14 birlikte seçilir. Rapor reports/s030_handoff_20261105/SONUC.md, manifest.json ve source_snapshot56.zip; önceki55 ayrıSONUC55/manifest55 olarak korundu. Bekçi25224 çalışıyor;1194modül/8adet2MiBpaket/56kütüphanegrubu/eğitim train-valid-fim yenilendi;13839/482/450 JSONL satırı kontrol edildi. RAG kısmi, cloud tazeliği yeniden eşitleniyor; GPU/model eğitimi yapılmadı. Araç testleri9/9; yama dry-run geçti, geriye uygulanmadı. Dar CLAIM tamamlandı.

## 2026-11-06 — Codex dönüşüm ailesi / S734 ömür kabulü
Mete tüm aileleri kaynak/kütüphane dahil sordu. Ana rapor docs/control/TIP_DONUSUM_AILELERI_20261106.md; kütüphane incelemesi reports/type_conversion_20261106/LIBRARY_AUDIT.md. CSNG MIR/JS ve Boolean→float MIR düzeltildi. Son58/runtime15: CSNG6/6,Boolean6/6,numeric20/20,float18/18,VAL18/18; snapshot2/2,CATCH15/15,iptal-sahiplik6/6. Toplam91/91motorhücresi(85normal+6beklenenhata);özelABI7/7 ayrı. DON01/02kapandı;DON03..11 açık. Snapshot same-owner/frame/task cleanup özel ABI ister;58runtime15ile eşlenir. Eski57genişCATCH64/65,MIRgorev_esz90/120sn timeout kapanmadı. GenelS030 CLASS/FFI/webworker/importedMIR/kaçanömrü açık. Günlüklauncher33runtime7korundu. ClaudeCLAIM alanlarına dokunulmadı;FIXtextveABIuyarısı ortaknotta. Yeni kaynak için eğitim4kayıt,modelGPUeğitimi yok. Bekçi25224 paket/eğitim yeniliyor;RAGkısmi. Geceişçisi gerçekbaşlatıldı fakat ilkKimi/Gemini/yerel denemeleri başarısız,başarılıinceleme diye yazılmadı. Kanıt reports/type_conversion_20261106/SON_KANIT.md ve manifest.json.




## 2026-11-15 — Görev kaydı: tasarım → canlı kod uygulama planı
**İstek kapsamı:** 9 Kasım birleşik karar belgesi ve ona bağlı mevcut ana planların dışında kalan uXBasic tasarımlarını mevcut compiler/runtime/kütüphane koduna bağlayan ayrıntılı ve izlenebilir plan hazırlamak. Bu kayıt yeni dil semantiği kararı değildir; tip dönüşümü ve yeni veri tipi tasarımı bu çalışmanın kapsamına alınmadı.
**Plan:** `doc/tasarim/UXB_TASARIMDAN_CANLI_KODA_UYGULAMA_VE_TAKIP_PLANI_20261115.md`. Her halka için kod alanları, önkoşul, karar/issue bağlantısı ve doğrulama/kapanış ölçütleri yazıldı. Mevcut 10 Kasım kodlama sırası korunup OOP, iterator/MemoryRef, META, JS/WASM, library/provider, CLI ve kılavuz yüzey planları aynı izleme zincirine eklendi. Tasarım çatışmaları ve tarihli kaynak/indekslerin kanıt sınırı ayrıca işaretlendi.
**İşlem durumu:** Plan hazır; kaynak kodu değiştirilmedi, test/build çalıştırılmadı, issue kapatılmadı. RAG ve eğitim yapılmadı. Sonraki uygulama işi: P00 güncel kaynak/runtime/issue sınırını kaydetmek; sonra P11 AST typed scalar EACH ve P12 legacy AST-x64 typed snapshot düzeltmesi. Her iş mevcut özgün issue kimliğinde kanıtla kapanır.

### 18 Kasım 2026 — S-227 canonical MIR imza metadata halkası (kaynak hazır, doğrulama bekliyor)
`src/semantic/semantic_to_canonical_mir_bridge.fbs` artık canonical function record içine semantic MIR `fn.returnType` değerini taşıyor; canonical bridge JSON üreticisi de `functions` alanında her fonksiyonun `name`, `return_type`, block/parameter/local sayılarını yazıyor. Önceden yalnız `function_count` görünüyordu, yani kanonik MIR imza taşıyıcısı JSON incelemesinde kayboluyordu. `tests/cli_mir_semantic/run_tests.py`, mevcut `function_parameter.uxb` içindeki `Echo AS I32` için `canonical_mir.json` return_type kontrolü ekledi ve bütün CLI aliaslarıyla çalıştırılacak. Kaynak/t test dosyası diff-check temiz; bu yeni compiler değişikliği P13-c'nin sabit CE315+DLL kompozisyonuna dahil değil. Test sahibi P13-c motor CALL/API kabulini bitirdikten sonra ayrı tek aday derleyip bu CLI testini ölçmeli. Bu halka yalnız imza metadata'sıdır; caller-allocated hidden slot, owning aggregate copy/drop, record RETURN yürütmesi değildir. `UXB_RECORD_RETURN_UNSUPPORTED` ve tüm motor fail-closed semantiği korunur; S-227 açık.

### S-227 — canonical function return metadata JSON alt kapısı PASS (18 Kasım 2026)
Aday `build/compilers/codex_s227meta_20261118/uxb.exe` SHA256 `09bf7292a8841fbf00bb8f30ae642a6aa4c8f90459818334c667c75899201b82`, snapshot `build/compilers/codex_s227meta_20261118/SOURCE_SNAPSHOT_PREBUILD.json` SHA256 `cc76bc509336ca23b0a3d94b0262c04976fe1e0dc2946a2db197a21797763d82`. Düzeltilmiş runner `tests/cli_mir_semantic/run_tests.py` SHA256 `3954274cbe67049802a8e859763d43d6c16a1c8d180bf8534adb5d6bd3c4bb67`; fixture `function_parameter.uxb` SHA256 `e093a838d18ee3f9b97612cfec843d286264b32430b05442da1f0e0d9c6cd094`. Fresh `build/s227_meta_json_09bf_v2_20261118/summary.json` **12/12 PASS**, SHA256 `277f718ee11ee3dd2265b832cd7532e8924ea7e6f969501a4c90298c5a9c725f`; EXE identity report matches. `verb`, `flag`, `verify_json`, `full_json` yollarının her birinde `ECHO` için canonical JSON `return_type=I32`; function label büyük harfli olduğu için ilk 8/12'deki `Echo`/`ECHO` duyarlı assertion hatası düzeltildi, eski summary korunuyor. Bu sadece semantic MIR → canonical function signature/JSON metadata kanıtıdır; `FUNCTION ... AS TYPE` çalıştırma değildir.

Test sahibi ayrıca S-227 fail-closed regression'ı (`aggregate_fail_closed` 12 motor hücresi) ve scalar return doğrulamasını tamamlıyor. Bu metadata alt kapısı PASS olsa da S-227 issue açık; owning aggregate copy/drop/rollback, caller-allocated hidden slot, gerçek TYPE dönüşü ve bütün motor davranış/diagnostic parity henüz doğrulanmış değildir. Genel S-030 da açık.

### S-227 — metadata ve fail-closed taban kapıları PASS (18 Kasım 2026)
Aday `codex_s227meta_20261118/uxb.exe` SHA `09bf7292a8841fbf00bb8f30ae642a6aa4c8f90459818334c667c75899201b82` ve kaynak snapshot SHA `cc76bc509336ca23b0a3d94b0262c04976fe1e0dc2946a2db197a21797763d82` ile iki dar paket tamamlandı. Canonical function signature JSON CLI route paketi 12/12 PASS (`build/s227_meta_json_09bf_v2_20261118/summary.json`, SHA `277f718ee11ee3dd2265b832cd7532e8924ea7e6f969501a4c90298c5a9c725f`); düzeltilmiş test runner SHA `3954274cbe67049802a8e859763d43d6c16a1c8d180bf8534adb5d6bd3c4bb67`, fixture SHA `e093a838d18ee3f9b97612cfec843d286264b32430b05442da1f0e0d9c6cd094`. Dört CLI rotası ECHO/I32 canonical metadata'sını doğrular. İlk 8/12 casing test oracle hatasıydı ve korunmuş eski rapor olarak superseded.

Record guard paketi 12/12 PASS (`build/s227_record_guard_09bf_20261118/summary.json`, SHA `c6fb2769111d8bebfd2077c18f4baa623a35378ef594f14969d86887408e8ce5`; identity compiler `09bf...`, case SHA `aa1fe43fa545dfcbaa1360bb05b5d17156456f3315c005ec3cf98bf7087f1521`, runtime SHA `de02ee5c0ab0a0b980e01dd947e5775a1b5f97b61e57b79fec6e2480055a0e20`). `FUNCTION ... AS TYPE` altı motorun tümünde `SEM_E_BAD_RETURN_TYPE` ile fail-closed kaldı; altı motor skaler sonuç oracle'larını geçti. Bunlar S-227 metadata preservation + mevcut ret/scalar parity alt kapılarını kapatır; TYPE result çalıştırması değildir.

S-227'nin sonraki uygulama halkaları açık: caller-allocated hidden slot için ortak MIR CALL/RET transport, owner-aware recursive TYPE/STRING copy/drop ve partial rollback, callee/caller lifetime, AST/MIR/native/JS/WASM gerçek sonuç parity ve error/cancel/recursive coverage. Bu nedenle S-227 ana issue ve genel S-030 açık; test owner tek adayın final hash/input proof'ını derliyor.

### S-227 metadata + fail-closed guard alt kapıları — FINAL PROOF PASS (18 Kasım 2026)
Final proof `doc/tasarim/UXB_P13_20261118_KANIT/S227_METADATA_BITIS_DOGRULAMA.json` SHA256 `dab1719471457906a7eca9c197c7fb4b3cb7d6dd92dbcfa99861b11796167893`. Compiler SHA `09bf7292a8841fbf00bb8f30ae642a6aa4c8f90459818334c667c75899201b82`; exact source count1223, source drift0, private dependency drift0. Corrected runner SHA256 `3954274cbe67049802a8e859763d43d6c16a1c8d180bf8534adb5d6bd3c4bb67`; test oracle revision proof and both metadata/record-guard summaries bound. Canonical metadata 12/12, record guard 12/12, four CLI routes agree ECHO:I32. Record guard is six semantic `UXB_RECORD_RETURN_UNSUPPORTED` rejections plus six actual scalar executions (5/NUL0/42); it does not execute a TYPE return. Original 8/12 casing-oracle run retained; corrected 12/12 rerun retained. **Only S-227 metadata preservation and fail-closed/scalar-baseline subgates are closed. Full S-227 remains open** for hidden-slot MIR CALL/RET, owner-aware aggregate copy/drop/rollback, frame escape and AST/MIR/native/JS/WASM real record return/error parity. General S-030 remains open; proof explicitly says so.
### 2026-11-18 — CL-07 Boolean aritmetiği kararı

Mete'nin kararı: `+`, `-`, `*` işleçleri BOOLEAN operandını örtük biçimde sayıya çevirmeyecek. Gerekirse `CINT(b)` / `CLNG(b)` gibi açık dönüşüm kullanılacak. `IIF` ile koşullu seçim ayrı geçerli yol olarak kalır. Kaynak uygulaması `type_infer_expr.fbs` içindeki `+` operand kapısında; `-` ve `*` zaten sayısal operand şartı uyguluyor. STRING birleştirme ve PTR aritmetiği etkilenmemeli. Kabul: sabit/degisken BOOLEAN sol ve sağ operandı altı motorda aynı hata ailesiyle reddet; açık dönüşüm, STRING birleştirme ve PTR regresyonları çalışmalı. Test sahibi tek compiler candidate ile doğrulayacak; sonuç öncesi CL-07 açık.


## 2026-11-29 — Birleşik dil sözleşmesi izleme kararı

24.11 birleşik sözleşmesi ve paylaşılan karar konuşması, [`UXB_BIRLESIK_SOZLESME_KOD_UZLASTIRMA_VE_TAKIP_20261129_TR.md`](../doc/tasarim/UXB_BIRLESIK_SOZLESME_KOD_UZLASTIRMA_VE_TAKIP_20261129_TR.md) üzerinden canlı koda eşlendi. Bu kayıt eski kullanıcı kararlarını değiştirmez. Sözleşmenin K-01…K-12 maddeleri korunur; A-01…A-20 açık kalır; T önerileri yeni onay olmadan dil sözleşmesi olmaz.

Birinci sınıf kütüphane tiplerinde `manifest/registry → type binding → canonical MIR CALL → provider` hedefi korunur. RATIONAL/MIR ve lifecycle kaynak halkaları mevcut görünse de yeni build/test kanıtı olmadan tamamlandı denmez. S-112/S-134/S-114/S-115 açık/parsiyel olarak izlenir. K-01’in eski snapshot kapsamı sorusu 30.11.2026 tarihli kullanıcı kararıyla kapandı: FOR EACH sığ value snapshot, FOR EACH STATIC no-copy + programcı değişmezlik garantisi, DO EACH live. S-135 artık karar beklemiyor; mevcut koda uygulama ve tek sahip parity kabulü açık.


### 30.11.2026 — K-01, K-MEMORY kesin kararları
Kullanıcı üç eki kabul etti. `FOR EACH` sığ değer snapshot; `FOR EACH STATIC` kaynak kopyalamadan gezinir ve değişmezlik garantisi programcıdadır; `DO EACH` canlıdır. Derin kopya yalnız açık kütüphane işlemidir. Raw PTR/typed PTR/doğrudan FFI bellek bozulması ve geçersiz erişim riski programcı sorumluluğunda; güvenli container/REF garantileri devam eder. Birebir ekler iterasyon ve pointer tasarım belgelerine taşındı. S-135 uygulama işi açık kaldı.

`CALL(API)` kaybolmuş tasarım yüzeyi değildir; CALL_API AST/MIR ve runtime/native FFI yolu vardır. Önişlemci `ALIAS`, dil `ALIAS` ve `SHADOW` ayrı kavramlardır: kaynak genişletme, simgeye alternatif ad, dış adı gölgeleme.


## 2026-12-01 — DESIGN-FROZEN R1 sınırlı belge revizyonu
Mete'nin önceki konuşma ve güncel açık onayıyla META/PP, INLINE/ATTR, CLI/runtime/altı motor ve dil yüzeyi hedef matrisleri `doc/tasarim/UXB_20261201_DESIGN_FROZEN_R1/` altında additive ek olarak yayımlandı. 124 PP adı özgün katalogla isim/sıra bakımından eşleşti; 37 ileri META hedefi korunur. 96/64 uXm aidiyeti, 129/84 öğe özniteliği ayrımı korunur. Özgün FINAL ZIP erişilemedi: bu ek birebir FINAL merge'i değildir; denetim ZIP'i ve özgün karar/kataloglar tekrar açıldı. 341 benzersiz surface,115 builtin,88 kart ve46 library/2423 bildirim-gövde kaydı hedef tabloda; 2505 eski kapsamı bağımsız doğrulanmadı. Compiler kaynakları/build/program testleri ve model ağırlıkları değiştirilmedi. Bekçi/OpenViking başlatma otomatik onay denetimince “blocked by policy” ile reddedildi; alternatif başlatılmadı. Ollama erişimi ve RAG canlı PP tanım sorgusu exit0 ayrı kanıttır. Kaynak/hedef/test ayrımı ve açık issue'lar 09 dosyasında; hiçbir genel S kaydı kapanmadı. Eğitim notu: tekdosyaklsoru/egitim/degisiklik_notlari/20261201-DESIGN-FROZEN-R1.jsonl. Patch check/apply/reverse-check exit0; son indeks/paket kanıtı DOGRULAMA.json'dadır.
