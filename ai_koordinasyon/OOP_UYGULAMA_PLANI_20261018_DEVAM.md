# OOP uygulama planı — 18 Ekim devamı

**19 Ekim yeni aktif sıra:** [WASM metin/tip ve numaralı sorun planı](WASM_TIP_METIN_VE_SIRALI_SORUN_PLANI_20261019.md).
S-001'den başlayan altı motor kapsam denetimi, WASM gerçek metin/ondalık imalatı.
Aşağıdaki önceki OOP sırası tarihçe ve devreden kapsamdır; M7 açık kalır.


Mete: geliştirmeye ve sorun çözümüne odaklan; OOP'den başla, planı yaz ve uygula.
V2 tasarım/kullanım kılavuzu ve son kararlar bağlayıcıdır. Deneysel öneriler de
uygulama hedefidir; çalışan özellik ile planlanan özellik ayrı kaydedilir.

## Mevcut ölçülmüş başlangıç

Son ayrı ikili `bin/uxb_codex_20261018_oop1.exe`, SHA256
`e7f89d390716ef10960f18b2b3f70f121c4b61a646c907e8b3e7ba756d08373a`.
OOP 779 + 54 = 833 kontrol geçti; 54 kontrolün 45'i gerçek çıktı, 9'u
beklenen hataydı. MIR kalıtımlı arayüz hatası bu 9'un içindeydi ve destek
sayılmadı. Consolidation tekrarlarla 267/268; AST S-540 açık.
Bu turda eski ikililer ve mevcut değişiklikler korunur; yeni derleme/çıktı ayrıdır.

## İmalat sırası ve kabul

| Adım | Kaynak işi | Kabul ve kayıt |
|---|---|---|
| 1 — S-336 | MIR sanal/arayüz çağrısında gerçek yöntem sahibini nesnenin sınıfından taban zincirine yürüyerek bul. THIS/SUPER doğrudan çağrısını değiştirme. | Eski ikiliyle hata kanıtı; üç seviye, orta override, iki arayüz, yan etki ve THIS/ME ayrımı altı motorda gerçek çıktı. Eski MIR hariç tutma kaldırılır. |
| 2 — S-617 | Sınıf dizisinin elemanını nesne başvurusu olarak tut; başlangıç NOTHING. Eleman okuma/yazma, alan, yöntem, alias ve DELETE aynı kimliğe bağlansın. | NEW öncesi null hatası, NEW sonrası alan/yöntem, alias yazımı, tek yıkım, DELETE sonrası null ve bayat alias; altı motor. Eleman genişliği/yerleşimi ve ortak indirgeme kökü incelenir. |
| 3 — Kurucu hata temizliği | Tamamlanan taban/alan kurulumlarını izle; THROW'da tamamlananları ters sırayla tek temizle. | Her kurulum noktasına hata enjeksiyonu; yıkıcı sırası/sayısı ve canlı kaynak dengesi altı motorda. Sadece son sınıf yıkıcısını çağırmak yeterli değildir. |
| 4 — Aşırı yükleme | Ortak tam yöntem/kurucu imza kimliği, aday seçimi ve belirsizlik tanısı. | Bildirim sırasından bağımsız aynı hedef; BYREF/tür/STATIC/kalıtım ve yanlış çağrı testleri. |
| 5 — Diğer V2 OOP hedefleri | IS/AS, desen, kaynak USING, jenerik/VALUE/yansıma; onaylı B çoklu kalıtım M0–M3, MIXIN/trait/dekoratör. | Her özelliğin mevcut sözleşmesinden pozitif/negatif ve ömür testleri; eksik ayrıntı somut öneriyle yazılır. |
| 6 — Deneysel hedefler | Yapısal arayüz, OWNED/BORROWED, DATA_PARALLEL, ACTOR CLASS. | `OOP_HEDEF_IMALAT_VE_KABUL_20261018.md` sözleşme/bağımlılıkları; üstveri veya sıradan CLASS üretimi destek sayılmaz. |

Bir yeni sessiz yanlış sonuç bulunursa önce kökü giderilir. Her imalat için
vaka/motor başına komut, çıkış kodu, gerçek çıktı, kaynak ve ikili hash'i tutulur.
Beklenen ret, özelliğin çalışması yerine geçmez. Geniş OOP ve ilgili model
paketleri değişiklikten sonra koşulur; ilk başarısız koşu silinmez veya gizlenmez.

## Bu turun kayıt düzeni

Kanıt: `reports/oop_dev_20261018/`. Güncel sonuçlar bu planın altına ve
`DURUM.md`, `SORUN_TAKIP.md`, `SORULAR_CEVAPLAR.md`, karar/görev defterine işlenir.
V2'nin ilgili şablonu, sınırlar kataloğu ve üretilmiş kitabı güncellenir;
sonra bağlam indeksi yenilenir. Harita bekçisi kaynak değişimini takip eder.
Bulut eğitim paketi yeni kaynaklarla bayatlaşırsa bu açıkça gösterilir;
compiler geliştirme sırasında eğitim veya model tamamlanmış ilan edilmez.

## Uygulama günlüğü

Başlangıç: S-336 canlı kaynakta doğrulandı. `MIR_VIRTUAL_CALL`, gerçek sınıf
adı + yöntem adı üretip yalnız o etiketi arıyor; ctx içindeki mevcut taban
metadatasını kullanmıyor. Kök düzeltme bu çağrı yolunda yapılacak.

### S-336 imalatı — ilk kabul

Eski ikiliyle üç yeni hedef vakanın 18 kontrolünde 5 hata yeniden üretildi:
MIR'de üç yöntem etiketi bulunamıyor; AST iki vakada orta OVERRIDE'ı atlıyor.
AST kökü: `ExecClassBaseName`, gerçek `CLASS_BASE_REF` yerine kullanılmayan
`CLASS_EXTENDS` arıyordu; sanal tablo taban zincirini kaybediyordu.
MIR kökü: sanal hedef için yalnız dinamik sınıfın kendi etiketine bakılıyordu.
Mevcut sınıf/taban metadatasıyla en yakın gerçek yöntem gövdesi aranıyor.
Doğrudan THIS/SUPER çağrıları aynı kalır. Alt çizgili sınıf adları testte vardır.

`bin/uxb_codex_20261018_oop2.exe`: `s336_candidate/summary.json` 66/66;
58 gerçek çıktı + 8 beklenen hata. `interface_arg_derived` için MIR hariç
bırakması kaldırıldı. Geniş gerileme ve sonraki ikili ölçümü henüz bekliyor.
S-617 başlangıcı `s617_baseline/summary.json`: 1/18; 17 başarısızlık
saklandı. Bu alt sistem, bu ölçümle tamamlanmış sayılmaz.

### S-617 imalatı — hedef paket kabulü

Sınıf dizileri için ortak eleman adımı 8 bayt başvuru oldu; nesne SIZEOF/NEW
boyutu aynı tam yerleşimdir. MIR alan erişimi sınıf elemanını önce yükler ve
normal nesne alan işlemini kullanır; TYPE dizisinin satır içi davranışı korunur.
AST alan yolu dizinin ham depolamasına değil elemanda tutulan nesneye gider;
eski x64 de aynı başvuruyu yükler ve NULL denetler. `arr(i).m()` için eski
x64 sonuç/alıcı türü ve AST'nin sanal olmayan statik alıcı tipi düzeltildi.

`DELETE arr(i)` indeksi önce bir kez yakalanır; gerçek tür yıkıcı zinciri
çalıştırılır, aynı eleman NOTHING yapılır. Boş/ikinci DELETE etkisiz, ölü alias
alan erişimi hata verir. Birleşik alan ataması, RHS'yi sonra indeksi bir kez
yakalayan ortak dönüşüm kullanır; canonical MIR'in RHS-önce sırası korunur.
AST'nin TYPE-kopyası ve alan-yolu yoklamaları artık normal alan erişimini
fazladan yürütmez. WASM doğrudan yöntem çağrısında da canlı alıcı denetlenir;
alan okumayan sabit sonuçlu yöntem NULL nesnede çalışamaz.

`bin/uxb_codex_20261018_oop5.exe`: `s617_candidate5/summary.json` **66/66**,
42 gerçek çıktı + 24 beklenen NULL/ölü alias hatası. Önceki 1/18, 28/30,
62/66 koşular saklandı. Son eklenen compound_order vakası ve son unsigned
MIR değişikliği yeni ikiliyle tekrar ölçülecek; geniş kabul henüz sürüyor.
Tek boyutlu sabit/yerel/alt sınırı sıfır olmayan sınıf dizisi, başvuru paylaşımı,
orta/sanal ve statik yöntem, dinamik indeks, yaşam döngüsü ve eleman genişliği
bu paketin kapsamıdır. Çok boyut/REDIM, karmaşık zincirler ve ++/-- bileşimi
bu sayıdan destek kanıtı çıkarılacak alanlar değildir; sonraki kapsam taramasında
ayrı pozitif vakalar gerektirir.

S-628 yeni kayıt: WASM karşılaştırma maskesi/NOT ve iki işaretsiz işlenende
MIR işaretlilik seçimi. 5. ikilide maskeler/NOT düzeldi, U32 karşılaştırması
henüz ters: eski başarısız kanıt `s628_baseline`, `s628_candidate5` korundu.
6. ikili bu son kök düzeltmeyi içerir; başarı ölçümden sonra yazılacak.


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

Adım 1 kabulü tamamlandı. Adım 2 temel başvuru/yaşam döngüsü kabulü tamamlandı; listelenen bileşim taraması devam işidir. Adım 3–6 açık. Son test sayıları acceptance.json ile aynı ikiliye bağlıdır.

### Belge kapıları
V2 sert üretim ve tablo denetimi EXIT=0; 425/425 sorun eşlemesi. Kitap 26 bölüm,
16858 satır; 197 eski örnek verisi bu tur yeniden yürütülmüş değildir. Son rapor
SONUC.md içinde. Harita kaynağı canlı parmak iziyle eşit, bekçi/RAG aktif.

## Güncel takip girişi — 18 Ekim devamı
Güncel kapsam/öncelik ve kayıt zinciri CANLI_TAKIP.md içinde birleştirildi.
S-629 alt adımları OOP_COK_BOYUTLU_IMALAT_20261018.md içinde. Tarihçe başlıkları
korunur; bu planın eski “S-336 açık” satırları yeni 1115/1115 kabulünün önüne
geçmez. S-118 kimlik çakışması ve ek/kapanış başlıkları
SORUN_KIMLIK_UZLASTIRMA_20261018.md içinde ayrıştırıldı; bunlar ayrı kapanış
sayısı olarak toplanmaz.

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
