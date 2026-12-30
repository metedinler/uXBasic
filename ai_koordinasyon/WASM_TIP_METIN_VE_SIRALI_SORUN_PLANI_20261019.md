# WASM metin/tip imalatı ve numaralı sorun sırası — 19 Ekim 2026

Mete'nin son talimatı: WASM metin ve ondalık sayıları gerçekten çalıştıracak;
G/S sorunları küçük numaradan ele alınacak. Önceki OOP planı korunur,
bu karar onun aktif iş sırasının önüne geçer. Sahibi Codex, ürün karar sahibi Mete.

## Sıra ve kapanış

### Mete'nin ek önceliği — 19 Ekim, NUL / M7 / PRINT

Bu talimat aşağıdaki eski sırayı günceller. Aktif imalat sırası:

1. **S-630:** iki native motorda embedded NUL kaybı. Ortak native metin
   runtime'ında gerçek byte uzunluğu; sahipli yuva, geçici sonuç, concat,
   LEN/slice/compare/PRINT ve yordam/dizi/alan aktarımı. C ABI dışından gelen
   uzunluksuz ZSTRING girdisi C-string olarak kalır; uzunluklu bellek girdisi
   gerçek byte sayısını korur. Eski derleyici ve DLL ayrı saklanır.
2. **S-629/M7:** gerçekten yürütülen DIM/REDIM şekli, dinamik sınırlar,
   çok boyutlu PRESERVE kesişimi, parametre ve yerel/özyineleme. Statik kabul
   korunur; hata beklentisi pozitif özellik kabulü diye sayılmaz.
3. **G-WASM-2/S-251:** PRINT virgül bölgeleri ve kolon sürekliliği.
   Bu iş unutulmadı; sonraki G-WASM kayıtlarından önce yapılacak. Ham stdout
   üzerinden virgül/sona virgül/noktalı virgül/boş PRINT karşılaştırılacak.
4. Bu üç öncelik sonrası açık S kayıtları sayısal sırayla sürdürülür.

Her adımda kaynak değişikliği, ayrı aday derlemesi, gerçek altı motor
çıktısı, gerileme ve V2/koordinasyon güncellemesi ayrı kanıtlanır. Başlangıç
aktif aday7 SHA256: 030532dda65f5e19d354fc2f6e7c4ea7fbfab851763231457f55275ef3bae11d.
Yeni kanıt dizini: `reports/nul_redim_print_20261019/`.

1. S kayıtları sayısal kimlikle artan sırada; aynı kimliğin ekleri birlikte,
   S-118'in iki ayrı anlamı nitelikli adlarıyla izlenir. Önceden kapalı kayıt
   otomatik yeniden açılmaz; altı motor kapsamı eksikse pozitif kabul genişletilir.
2. G kayıtlarının kategorileri farklıdır; kategori içinde sayısal sıra korunur.
   G→S eşlemesiyle aynı kök iki ayrı imalat sayılmaz. Tam başlangıç envanteri:
   `reports/wasm_types_20261019/ascending_queue.json` (606 başlık, eski durumlar).
3. İlk adım S-001: altı motorda I8 parametre daraltma. Başlangıçta JS/WASM
   yanlış 255 üretiyor; eski dört motor kabulü bütün motorların kabulü değildir.
4. S-002–S-019 numara sırasıyla eski kanıt ve yeni tip/metin kabulüyle incelenir.
   S-009 eski görev paylaşımı kararı 6 Ekim Codex sahipliğiyle uzlaştırılır.
   S-030, S-052, S-056 gibi daha erken açıklar atlanmış/kapanmış sayılmaz.
5. WASM tip/metin altyapısı, erken tip/metin kayıtlarının gerçek kabul bağımlılığıdır:
   S-150; G-WASM-7/S-344 ve G-WASM-8/S-345. Bu ortak kökü imal etmek,
   aradaki açık kayıtları kapatmak veya numara sırasını kaldırmak anlamına gelmez.

## Kaynak imalatı

- T1: S-001 JS/WASM parametre girişinde bildirilmiş türe daraltma; yan etki
  argümanı bir kez; işaretli/işaretsiz ve sınır vektörleri altı motor gerçek çıktı.
- T2: MIR tipinden WAT yerel/global/parametre/sonuç türü; F32/F64 sabit,
  atama, karışık aritmetik, karşılaştırma, dönüşüm ve doğrudan çağrı.
- T3: Metin sabitleri ayrı UTF-8 linear-memory bölgesinde; gerçek runtime
  metin tutamacı, boş metin, atama, birleştirme, karşılaştırma, PRINT ve yordamlar.
- T4: Tipli host ABI; dizi/nesne alanı/kurucu/sanal çağrıda ondalık değer
  tamsayıya kesilmeden taşınır. Üretilen WAT gerçek WASM'a çevrilip Node'da yürür.
- T5: Yeni pozitif kabul + eski WASM/OOP/model gerilemesi. Ana ikili ancak
  kanıtlı kabul sonrası, eski ikili korunarak güncellenir.
- T6: S/G kayıtları, V2 kaynak şablonları, günlükler ve canlı takip; sert kitap,
  tablo denetimi ve bağlam indeksi. Ret denetimi özellik desteği sayılmaz.

## Devreden işler

S-629 M7 REDIM/PRESERVE/runtime şekil/parametreler; kurucu hata temizliği,
aşırı yükleme, ownership/geri kazanım ve deneysel OOP hedefleri açıktır.
19 Ekim önceki 1235/1235 kabulü aday9'a aittir; yeni ikili için devralınmaz.

## Kabulde bulunan ek kökler

- S-524 / G-ISLEC-11: eski AST-x64 ondalık tekli eksi, yeni altı motor
  sınamasında ham bit yazdırdı. Float tür çıkarımı UNARY'yi kapsamıyor,
  XMM yolunda da unary kolu yok. Tip + XMM sign-bit tersleme + RAX taşıma
  yolları düzeltiliyor; değişken/dizi/ifade/ABS/çarpım/dönüş/atama kabulü eklendi.
- JS STR(F32): uzman builtin yardımcısı doğru biçimleyiciyi kullanıyor fakat
  etkin genel CALL fallback'i bu yardımcıdan geçmiyor. Etkin yola aynı tür
  seçimi eklendi; kullanıcı fonksiyonu önceliği korunuyor.
- Yerel iki x64 motorunda embedded NUL hâlâ eksik: CHR(0) birleştirmede
  kayboluyor, LEN("A"+CHR(0)+"B")=2; hedef 3. Yeni test korunacak,
  beklenti gevşetilmeyecek. WASM descriptor yolu gerçek uzunlukla 3 veriyor.
  Native için veri uzunluğunu bütün STR/LEN/concat/slice/array/field/FFI
  sınırlarında taşıyan ortak ABI imalatı gerekiyor; yalnız bu örneğe özel
  CHR(0) düzeltmesi kökü çözmez. Ayrı açık kayıt ve imalat adımıdır.

## Sayısal takip — aday7 hedef kabulü sonrası

| Sıra | Kayıt | Bu turun kanıtı / sıradaki iş |
|---|---|---|
| S-001 | Parametre daraltması | İki vektör altı motorda 12/12; JS/WASM kökleri düzeldi |
| S-002 | Sahte PASS engeli | Ortak koşucu gerçek exit/output kaydeder; boş seçimin çıkışı hata, destek sayılmaz |
| S-003–S-004 | Adlandırma ve motor politikası | Eski karar/kanıt korunur; yeni özellik kapanışı sayılmaz |
| S-005–S-006 | LONG ve parametre PRINT | İki program altı motorda 12/12 |
| S-007 | CLNG/FIX | İki program altı motorda 12/12; JS ve WASM düzeltildi |
| S-008 | Kısa tip yazımı kararı | Eski karar korunur; yeni kapanış sayılmaz |
| S-009 | Sahiplik | 6 Ekim Mete kararıyla uzlaştırıldı; Codex kaynak/kabul, Claude bağımsız işi korunur |
| S-010–S-019 | Eski karar/kapanışlar | Envanterde, yeniden bütün kapsamı kapandı denmez |
| Daha erken açıklar | S-030, S-052, S-056, ... | Sayısal kuyrukta açık; bu tur çözülmüş sayılmadı |
| Ortak tip/metin bağımlılığı | S-150/S-344/S-345 | 23 WASM programı gerçek çıktı; geniş tip/metin hedefleri kısmi |

G-WASM kategorisinde G-1/S-250 eski kanıtlı kapanış; **ilk açık G-2/S-251**
(PRINT virgül/kolon). G-3/S-252, G-4/S-253, G-5/S-254, G-6/S-255 sırasıyla
gelecek; G-7/G-8 bu tur imal edilen ortak tip/metin bağımlılığıdır ve kısmi
kalır. Tam kategori içi sayısal kuyruk `ascending_g_queue.json` içindedir.
G-2 kabulü: değişken/literal/STRING/F64, virgül/sona virgül/noktalı virgül,
çıktı kolonunu sonraki PRINT'te koruma; boş PRINT ve tek değerlendirme altı
motorda ham stdout ile aynı olmalı. Çözüm yalnız host'ta newline silmek olamaz;
ortak MIR PRINT semantiği ile emitted separator bilgisinin kökü incelenir.

Son aday7 hedef paketi **135/137**, WASM **23/23**. İki kalan S-630 native
NUL kaybıdır; eski aktif aday9 da aynı iki kontrolü kaybeder. Başarısız
beklentiler korunur. Host string_op devre dışıyken 5 program **5/5**;
bunlar hedef sayısına ikinci kez eklenmez. Geniş 780 OOP ve 11 model paketi
aynı aday7 ikilisiyle bitmeden ana ikili geçişi yapılmaz.

## Son kapılar / aktif ikili
T1–T4 listelenen temel kapsamda imal ve gerçek kabul; T3/T4 geniş yüzey ve
ownership tamamlama açık. T5 geniş gerileme 1242/1242; yeni hedef 135/137,
iki eski native S-630 açık. T6 V2 ve koordinasyon güncel, belge kapıları 0.
Ana bin/uxb.exe aday7'ye geçti, eski aday9 korunur; promotion smoke WASM 2/2.
Kaynak 593/593 build sonrası aynı. Son rapor SONUC.md / acceptance.json.
Sıra G-WASM-2/S-251 ile devam; bütün compiler veya deneysel hedefler bitmedi.

## 20 Ekim ek metin sınırı — S-030 bağlantısı

S-630 kapanışı öncesi SPAWN/JOIN sınırı da incelendi. Yeni native_nul_strings
programı AST/MIR'de doğru; aday16/runtime3 native'de 1/2/0/0/33 verdi
(hedef 3/6/66/0/90). Kaynak kopyaları std::string(p) ile ilk NUL'da bitiyor;
worker argüman deposunun byte uzunluğu ortak STRING kayıtlarına taşınmıyor.
Ortak native metin iç API'si copy_text/hold_text_span ve yalnız süreç ömrünce
sabit kalan metinler için kalıcı uzunluk kaydı eklendi; task argümanı/sonucu,
ERRORTEXT ve THROW kopyaları bu sınıra bağlandı. Ayrı runtime4 derleniyor.
FreeBASIC aday17 kaynağı değişmedi; C++ DLL ayrı kaynak snapshot'ıyla izlenir.

task_nul modeli AST/MIR/native gerçek çıktıyı; task_native modeli işçi
1/2/AUTO ve üç tekrar ile gerçek native havuz/iptal/iç içe görev/PRINT/STRING
sonucu gerilemesini çalıştırır. Bu, JS/WASM/legacy görev sağlayıcılarının
uygulanmış olduğu anlamına gelmez; S-030 kalan hedefleri açık tutulur.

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


## 20 Ekim devam — S-023, S-024, S-027

1. S-023: güncel gerçek bellek yardımcılarını FreeBASIC ile üret, WABT ile
   doğrula ve Node WASM içinde çalıştır. Tamam; 20 Ekim acceptance.json kayıtlı.
2. S-024: `mirVerifyRequested` semantik kapıyı zorunlu kılar. Aday1 pozitif/
   negatif dört CLI girişi 12/12; altı motor 18/18. Parametreli FUNCTION
   eski compiler19'da exit11, yeni adayda 42/42; G-CLI-1/S-322 aynı köke bağlı.
3. S-027: eski false varsayılanını koru; aktif düz web raporuna ayrı static/
   interpreter doğrulama alanları ekle. Aday2 derleniyor; JSON ve gerçek
   JS/WAT/WASM yürütme kabulü bekleniyor. Eski rapor PASS'i runtime kanıtı değil.
4. Tek son adayın kaynak/hash, CLI, web raporu ve seçilmiş model/OOP/metin
   gerilemelerini kaydet. Kitabı kaynak şablondan üret, tablo/eşleme denetle.
5. Kabul geçerse eski aktif compiler19'u yedekleyip son adayı yayınla; aktif
   yoldan kısa gerçek çalıştırma ve bağlam indeksiyle kapanış yap.

Yeni S-631: legacy AST-x64 VIRTUAL kurulum eksiği eski/yeni aynı 4/5 bellek
sonucuyla kaydedildi. Test beklentisi azaltılmadı; WASM S-023 sentaks kapanışını
engellemez, bütün bellek/legacy özelliği tamamlandı diye sunulmaz.
Bu dilim bitince sıradaki açık kayıt S-028, sonra S-030'un kalan kapsamlarıdır.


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


### Sonraki imalatın alt adımları — S-028

1. Eski preprocessor sabit-yol iddiasını canlı kaynağa karşı ayır: bugün
   PreprocessRun sonucu döndürür; main_output_contract_bridge gerçek yolları
   artifactRoot altında kurar. Bu kaynak gözlemidir, kapanış kanıtı değildir.
2. İki farklı çalışma dizininden taze/ayrı out-root ile AST ve MIR gerçek
   çalıştırma, native derleme/EXE ve web çıktı üretimini ölç. INCLUDE/makro
   genişletmesi ile preprocess_result ve runtime_route_matrix içeriklerini denetle.
3. Varsayılan FFI allowlist ve açık JSON/üretilen dosya yollarının sözleşmesini
   incele; sözleşme dışı CWD yazımı varsa kök yazıcıyı düzelt. Açık kullanıcı
   çıktı yolları ile varsayılan türetilmiş yollar birbirine karıştırılmayacak.
4. Paralel iki farklı run kökü birbirini değiştirmemeli. Bütün dosyalar/çıkışlar
   kaynak ve komutla kayıtlı olacak; var olan ortak build dosyaları silinmeyecek.
5. Gerekli kaynak imalatı ve kalıcı testlerden sonra kayıt/kılavuz/indeks güncelle;
   S-028'in alt kapsamlarını tek eski native-build başarısıyla kapatma.


## 20 Ekim — alınan görevler ve devam sırası

- **S-028 / yürütülüyor:** S028_CIKTI_IZOLASYONU_GOREV_PLANI_20261020.md;
  ilk aday36/52, native kilide ek iki koşulsuz build dizini yazımı bulundu;
  ikinci ayrı adayda aynı beklentilerle tekrar kabul ve gerileme yapılacak.
- **S-632 / S-028 ile bağlantılı yürütülüyor:** INCLUDE nesne-makro tablosu
  çeviri birimi başına paylaşılır, PreprocessRun başında sıfırlanır. A/B,
  parent→header/header→parent ve nested INCLUDE gerçek altı motor kabulü.
- **S-030 / sıradaki görev:** eski AST-only açıklamalarını bugün var olan
  MIR senkron opcode ve native gerçek havuz kodundan ayır. Native worker1/2/AUTO
  gerçek tekrar ölçümü, JS/WASM/legacy eksik sağlayıcı matrisi; ilk eksik yol
  yeniden üretilip uygulanacak. S-146/Model D kararları okunmadan yeni ortak
  mutable bellek veya sahte asenkron sağlayıcı eklenmeyecek. Gerçek OS
  eşzamanlılığıyla senkron referans çalışması aynı başarı diye sayılmaz.
- **S-031 / S-030'dan sonra görev:** kanonik iterator ABI canlı sembol/çağrı ve
  gerçek foreach yürütmelerini ölç; mevcutsa güncel kanıtla uzlaştır,
  eksikse lowering/runtime/emitter kökünü uygula. Ret pozitif destek sayılmaz.

Genel görev sahibi Codex. Ayrı Claude inceleme işi değiştirilmez. Her kabulde
DURUM/SORUN/karar/kılavuz/bağlam güncellenir. Aktif ikili yalnız kabulden sonra
önceki sürüm yedeklenerek değiştirilir; arşivler ve tarihsel kayıtlar korunur.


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
