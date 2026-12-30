# Çok boyutlu sınıf dizisi imalatı — S-629

Mete'nin 18 Ekim devam talimatı: V2 hedeflerini geriye düşürmeden uygula;
çok boyutlu sınıf dizisini gerçek motorlarla ölç; plan ve takip görünür olsun.

| Alt adım | İş ve kabul | Durum |
|---|---|---|
| M1 | Eski oop6 ile 2D/3D sınıf başvurusu, alias/DELETE ve eksen taşması; 6 motor | 2/18 geçti; 16 hata, ham baseline korunur |
| M2 | Kaynak şekli metadatasını koruyup ortak row-major düz başvuru dizisine indir; her indeks bir kez ve sırayla | Aday9 statik kabulü geçti |
| M3 | Her ekseni kendi alt/üst sınırıyla denetle; yanlış ekseni geçerli başka hücreye çevirmeden hata ver | Aday9 statik kabulü geçti |
| M4 | Yerel/küresel 2D/3D, negatif alt sınır, NULL, alias, sanal yöntem, DELETE ve LBOUND/UBOUND/SIZEOF | 13 kaynak, 78/78; 53 pozitif / 24 sözleşme hatası / 1 S-150 kapısı |
| M5 | Önceki 780 OOP, 72+72 hedef ve ilgili modelleri yeni ikiliyle tekrar ölç; aktif ikiliyi yalnız geçince güncelle | Tamam: 1235/1235, aynı ikili |
| M6 | V2 11/21, SORUN_TAKIP, DURUM, karar/görev ve güncel takip sayfasını kanıtla bağla; indeks yenile | Sert/tablo 0; günlükler ve V2 güncel; son indeks kanıtı context_index.log |

İlk kaynak kökü: MIR alan yolu ve dizi alan indirgemesi yalnız tek indeks
bekliyor. Eksenler ayrı doğrulanmadan düz toplam hesaplanıyor. Ortak ön uç
şekil indirgemesi, bütün motorların aynı gerçek kontrol yolunu kullanmasını
sağlayacak. Büyük geçici derleme çıktıları sistem Temp alanında çalıştırılır;
kalıcı raporda komut/çıkış/çıktı, kaynak/ikili ve çalıştırılan eser hash'i tutulur.
Çalışma alanı dosyaları silinmez. Eski ana ikili ve ölçümler korunur.

REDIM, karmaşık alan bileşimleri ve diğer OOP hedefleri önceki açık kapsamdır;
mevcut AST davranışını koruma ayrıca karşılaştırılır. Bu kayıt onların bittiği
anlamına gelmez. Genel imalat sırası OOP_UYGULAMA_PLANI_20261018_DEVAM.md;
üst tasarım ve deneysel sözleşmeler OOP_HEDEF_IMALAT_VE_KABUL_20261018.md içindedir.

## Ara adaylar ve devam alt adımları

* Aday1: negatif alt sınır değerlendirmesi ve yardımcı yordam sibling döngüsü
  bulundu; 0/18, başarısız kayıt korunur.
* Aday3: AST/MIR 14/20; yerel PRINT ifadesinin parent kenarı ve parser SIZEOF
  geçidi ayrıştırıldı. Aday5 bu üç vakanın AST/MIR kabulünü 6/6 geçti.
* Aday4: seçili sekiz vaka/altı motor 44/48. Legacy değer koruması ve JS
  sınır denetimi eksikleri sonraki kaynakta düzeltildi. Beklentiler gevşetilmedi.
* Aday6: genişletilmiş 12 vaka/72 kontrolün yürütmesi sürüyor. Son aday7 aynı
  düzeltmelere AST compile-time şekil sözleşmesini ekler; kabul ona bağlanacak.

M7 — kalan çalışma anı şekli (açık, statik kabul bunu kapatmaz):

1. Çok boyutlu REDIM ve runtime-bound DIM için rank, alt/üst sınır, extent ve
   stride bilgilerinin ömrünü ortak dizi sözleşmesinde tanımla. Mevcut 1D
   dizi parametresi/MemoryRef ABI'sini bozma; kaynak şekli ilk DIM'e sabitleme.
2. DIM/REDIM işlemleri bu bilgileri gerçek yürütmede güncellesin. PRESERVE
   için korunacak hücre eşlemesini tanımla ve birim alt adımda uygula.
3. Eksen denetimi ve LBOUND/UBOUND/SIZEOF canlı şekilden beslensin; MIR ve
   doğrulayıcı, AST, iki native yol, JS ve WASM aynı sözleşmeyi kullansın.
4. Çok boyutlu CLASS dizi parametresi şekil/tür aktarımını çağrı zincirinde
   korusun. Kalıtımlı alıcı, alias ve DELETE/NULL yaşam döngüsünü tekrar ölç.
5. Eski başarılı örnekleri ve mevcut eksikliği gösteren pozitif REDIM
   programını beklentisi 5 olacak biçimde altı motorda çalıştır. Şimdiki
   compatibility paketinin beklenen hatası REDIM desteği sayılmaz.
6. Karmaşık lvalue zinciri ve ++/-- bileşimlerini ayrı kaynaklarla ölç;
   sıradaki kurucu hata temizliği/aşırı yükleme işini genel OOP planında koru.

### Aday6 — 68/72; kaynak ayrıştırması

JS/WASM ve MIR-x64 yerel A dizisini global A deposuyla karıştırdı. Yerel
çok boyutlu CLASS dizisine ortak ön uçta benzersiz depo kimliği verildi;
metot çağrısının alıcı adı da aynı kimliğe taşındı (aday8). AST/MIR/legacy
aynı gölgeleme örneğinde zaten doğruydu; pozitif beklenti korunur.

F64 vakası beş motorda doğru; WASM'da genel S-150 geçidi F64 capture yerelini
reddetti. İlk pozitif WASM beklentisi mevcut motor sözleşmesine uymuyordu.
Son manifest bu eski kapıyı açıkça ayrı beklenen ret olarak denetler: toplam
72 = 47 pozitif + 24 sözleşme hatası + 1 eksik destek kapısı. Bu son ret
özelliğin çalışması sayılmaz; WASM F64 hedefi S-150 kapsamında açıktır.
REDIM ve runtime şekil compatibility retleri de özellik kabulüne eklenmez.

### Aday8 — 75/78; özyineleme gerçek kökü

Gölgeleme altı motorda düzeldi. Yeni özyineleme örneği Topla(3) -> 60,
JS/WASM/MIR-x64'te 0 verdi; beklenti korunur. MIR array-global kaydı element
türü için kullanılıyor ama yerel diziyi function.locals listesine eklemiyordu.
Aday9 normalize yerel CLASS dizisini ARRAY yerel bağı olarak kaydeder. JS/WASM
mevcut yerel bağ yolunu kullanır; native x64 her çağrının çerçevesinde üç qword
pointer/alt/üst descriptor tutar, kendi calloc hücre bloğunu bu descriptora
bağlar. Parametre descriptor ABI'si değişmez. Metadata global kaydı saklanır,
çağrılar arası paylaşılan depo olarak kullanılmaz. Dizi/nesne gerçek geri
kazanımı, bu turdan önceki S-134/P0.1/P0.5 açık kapsamını korur.

## 19 Ekim hedef kabulü
Aday9 78/78; özyineleme/gölgeleme 12/12. M2–M4 statik kapsam tamamlandı; M5 geniş gerileme sürüyor, M6 belge kapıları hazırlanıyor, M7 açık. Son ikili SHA256: 10962ba92909fd977a06fd71224c5e5dad6e90c4fb9697455f91b5c3e0acbad8.

## M7 için canlı kaynak kökleri — 19 Ekim incelemesi

### 19 Ekim yeni M7 imalatı — kabul henüz sürüyor

Mete, S-630 ve M7 açıklarını kapatmayı; ardından G-WASM-2/S-251'i
unutmadan ilerlemeyi istedi. Güncel üst sıra
`WASM_TIP_METIN_VE_SIRALI_SORUN_PLANI_20261019.md` içindedir.

- M7.1: `semantic_class_array_dynamic.fbs` kaynak imalatı: aynı bağlı diziye
  ait ayrı I32 şekil dizisi (rank/toplam/her eksenin alt ve üstü), gerçek
  DIM/REDIM yürütmesinde güncelleme, yerel/parametre için ayrı bağ.
- M7.2: ortak üretilmiş dil yordamlarıyla eksen doğrulama, tek değerlendirme,
  boyut/byte taşma denetimi; PRESERVE eski mantıksal indeksleri yeni stride'a
  taşır, yeni hücreler NULL kalır. Kaldırılan hücre alias nesnesini silmez.
- M7.3: native ortak `__uxb_rt_array_resize`, üç qword descriptor ABI'sini
  korur. MIR-x64 canlı descriptor sınırlarından okur; eski x64 normalize
  CLASS dizileri için gerçek heap descriptor kullanır. Ayrı DLL `runtime2`.
- M7.4: WASM dinamik DIM/REDIM ve JS descriptor kimliği korunur. Şekil
  parametreye ayrı dizi olarak geçirilir; böylece yeniden ayırmada kopmaz.
- M7.5: `tests/oop_redim/` altındaki 2D, 3D, negatif alt sınır, kesişim,
  global SUB, özyineleme ve parametre örnekleri altı motorda ölçülecek.
  Ardından statik 78 kabulü, dizi parametresi ve geniş OOP gerilemesi.

Bu bölüm imalat kaydıdır, geçiş/kapanış iddiası değildir. Aday6 derlemesi
sürüyor; S-629 henüz KISMEN, M7 açık. Kanıt dizini:
`reports/nul_redim_print_20261019/`. Eski aktif aday7 değiştirilmedi.

Bu bölüm kaynak incelemesidir; yeni REDIM başarı iddiası değildir.

* `src/runtime/exec/exec_array_dim.fbs::ExecArrayDeclBoundsNode`, aynı adlı
  DIM/REDIM düğümlerinin sonuncusunu kaynak sırasıyla seçer; çalışan çağrının
  canlı şekil durumunu ve yerel kapsamını kullanmaz. `ExecResolveFlatArrayIndex`
  bu şekilden hesaplar. Runtime-bound çok boyutta NUMBER dışını reddeder.
* `src/semantic/mir_lower_array_dim.fbs::MIRArrayDeclBoundsNode` aynı kaynak
  son-DIM/REDIM yaklaşımındadır. `mir_lower_stmt_core_split.fbs` çok boyutlu
  REDIM'i dört operandlı düz alt/üst/preserve işlemine indirir; kaynak rank ve
  her eksen bilgisi kaybolur. PRESERVE çok boyutta açıkça reddedilir.
* Native 1D ABI, descriptorun ilk üç qword'unda veri işaretçisi/alt/üst tutar.
  Bu ABI ve mevcut dizi parametresi çağrıları değiştirilmeden genişletilmeli.
  Bu tur yerel CLASS descriptoru çağrı frame'indedir; metadata ömrü buna uymalı.

Somut uygulama sözleşmesi:

1. Canlı şeklin anahtarı backing-store adresi değil, sabit dizi kimliği /
   descriptor kimliği olsun. REDIM backing store'u değiştirirken şekli aynı
   dizi kimliğine atomik güncellesin. Rank/lo/hi/stride ek metadatası mevcut
   üç-qword 1D ABI'sini bozmayan yan kayıtla taşınsın; yerel frame tekrarında
   eski şekil kalmasın. Boyut/çarpım/byte overflow ayırmadan önce denetlensin.
2. DIM ve REDIM gerçekten yürütülünce güncelle; ilerideki REDIM satırını
   önceki erişime uygulama. Dizinin açık adı değil bağlı sembol/dizi kimliği
   kullanılmalı. Parametre aynı canlı şekli taşımalı.
3. PRESERVE için önerilen kural: rank aynı kalsın; her eksendeki indeks
   aralıklarının kesişimindeki hücreler, yeni stride'a göre aynı mantıksal
   indekse kopyalansın. Yeni hücreler NULL başvuru olsun. Mevcut explicit
   DELETE sözleşmesinde kaldırılan bir hücre başka alias'ın nesnesini
   kendiliğinden yıkmasın; OWNED/BORROWED hedefinin sahiplik kuralı ayrıca
   bağlansın. Bu kural V2'ye imalat/kabul kanıtıyla yazılacak.
4. Pozitif kabul kaynakları: ilk DIM öncesi/sonrası farklı erişimler; 2D/3D
   büyütme/küçültme ve negatif alt sınır; kesişim PRESERVE; SUB içinden global
   REDIM; aynı adlı yerel şekil; parametreden canlı LBOUND/UBOUND/SIZEOF;
   alias/NULL/DELETE. Kaynakların tamamı altı motorda doğru çıktı vermeli.
5. Mevcut compatibility REDIM kaynağının hedefi 5'tir. Bugün beklenen hata
   yalnız eksikliğin kaydıdır; M7 çalışınca pozitif beklentiye taşınmalı.
   Eski hata kanıtı korunur; 1D array_params ve statik CLASS kabulü tekrar geçer.

## M5 son kabulü — 19 Ekim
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

## Ana ikili geçişi
19 Ekim kabul edilen aday9 ana `bin/uxb.exe` oldu; SHA256
`10962ba92909fd977a06fd71224c5e5dad6e90c4fb9697455f91b5c3e0acbad8`. Eski oop6 `build/codex_multidim_20261018/baseline_uxb_before_promotion.exe` altında,
SHA256 `8825a08250a678f6a504c33b9f36cb28c527f91751d463b844d0ff429fa2172b` ile korundu. Terfi sonrası aktif yoldan AST ve MIR
özyineleme 60 çıktısı verdi (2/2); bunlar 1235 toplama yeniden eklenmedi.
Belge sert üretimi EXIT=0, tablo sorunu 0; 426/426 eşleme. Kaynakta sonradan
değişiklik yok. Son bağlam indeksi kaydı `context_index.log`, terfi kanıtı
`promotion.json`. S-629 KISMEN ve M7 açık; bütün OOP/derleyici bitti denmez.

## 19 Ekim WASM tip/metin aday7 — aynı çok boyut paketi yeni kabul
Aday7 SHA256 030532dda65f5e19d354fc2f6e7c4ea7fbfab851763231457f55275ef3bae11d.
OOP 780/780; oop_remaining 72/72, class_arrays 72/72 ve multidim 78/78.
Eski aday9'un F64/WASM reddi artık pozitif çalışmadır: float_field 1.5/3.75
altı motorda. Multidim 54 gerçek çıktı + 24 tanı, F64 ret vektörü yok.
Yeni tip/metin paketinin 135/137 sonucundaki 2 kalan, native NUL ABI S-630'dur;
M7 REDIM/PRESERVE/runtime şekil/parametreler ve diğer OOP hedefleri hâlâ açık.
Ham kayıtlar reports/wasm_types_20261019/ ve model_regression7.md.progress.json;
bu alt paketler yeni toplamda ikinci kez sayılmaz. Son aktif ikili ve bütün
model kapıları SONUC.md/promotion.json ile kapanışta kaydedilir.

## M7 son kaynak adayı16 — kabul kapısı

- M7.1 canlı rank/total/eksen yan dizisi ve tek değerlendirme: imal edildi.
- M7.2 gerçek DIM/REDIM ve mantıksal koordinat kesişimi PRESERVE: imal edildi.
- M7.3 CLASS[] parametre/DECLARE/CALL ile aynı descriptor ve şeklin taşınması: imal edildi.
- M7.4 yerel/özyineleme/gölgeleme ve global SUB: imal edildi; aday14 global SUB eski x64 kapsam hatası aday16'da düzeltildi, son ölçüm bekleniyor.
- M7.5 pozitif/negatif kabul: 19 kaynak (13 çıktı + 6 hata) × 6 motor = 114 kontrol son adayda koşulacak. Yeni global_reset, PRESERVE olmadan sıfırlamayı ve kaybolan hücrenin nesne alias'ını korumayı denetler.
- M7.6 aynı son ikiliyle statik OOP/model/string yaşam süresi gerilemesi, V2 sözleşme ve koordinasyon kayıtları, yedekli terfi.

Aday14 107/108 yalnız ara ölçümdür; S-629 henüz kapanmadı. Kaynak testleri
`tests/oop_redim`, ham kayıtlar `reports/nul_redim_print_20261019/`.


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
