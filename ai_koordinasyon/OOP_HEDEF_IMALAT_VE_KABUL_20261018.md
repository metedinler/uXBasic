# OOP hedefleri: gerçek kalan işler ve imalat kabulü

18 Ekim 2026 · Codex · Mete'nin son talimatı önceki erteleme önerilerini geçersiz kılar.

Tasarım ve deneysel önerilerin tümü uygulanacak hedeftir. Aşağıdaki ayrıntılar,
belgelerde açık bırakılmış davranışlar için sunulan uygulama önerisidir; henüz
derleyicide varmış gibi kullanılamaz. Kaynakların güncel haritası
`tekdosyaklsoru/kod_analiz/`, semboller `rutinler.tsv` içindedir. Üretilmiş amaç
metinleri taslaktır; değişiklikten önce canlı kaynak doğrulanır.

## Bugünkü çalışan temel ve sıra

S-578 eski AST-x64 arayüz dağıtımı, S-585 kök USING çağrısı ve yeni S-627
arayüz sonuç türü ayrı ikilide düzeltildi. 9 program × 6 motor = 54 hedef kontrol:
45 gerçek çıktı, 9 beklenen hata. S-336 MIR kalıtımı ve WASM F64 açık kalır.
Geniş OOP/derleyici paketleri ayrıca `reports/knowledge_20261018/regression/`
altında izlenir. Önceki planın P0.1/P0.2 satırlarındaki “YAPILDI” ifadesi bütün
paketin bittiği anlamına gelmez.

| Sıra | İmalat | Kapanış için gerekli gerçek kanıt |
|---|---|---|
| 1 | S-336: MIR arayüz çağrısında kalıtımlı gerçek yöntem sahibi | Üç seviyeli kalıtım, override ve iki arayüz; bütün motorlarda aynı sonuç, türemiş adla uydurma etiket yok |
| 2 | S-617: sınıf dizisi, dizi elemanını DELETE; P0.1 bellek geri kazanımı | Eleman başvurusu/takma ad aynı nesne; DELETE bir kez; yeniden ayırmada nesil değişimi, bayat başvuru tanısı; canlı nesne sayısı dengeli |
| 3 | P0.2: kurucu hata temizliği | Taban/alan/son sınıfın her kurulum adımında THROW; yalnız tamamlanmış alt nesneler ters sırayla bir kez yıkılır; kaçak ve çift yıkım yok |
| 4 | S-382/S-560: yöntem ve kurucu aşırı yükleme | Bildirim sırasından bağımsız tam imza kimliği; en iyi aday tek değilse tanı; BYREF, sayısal dönüşüm, STATIC ve kalıtım testleri |
| 5 | IS/AS, desen ve kaynak USING; jenerik/VALUE/yansıma | Ortak tür ve nesne kimliği; başarısız dönüşüm/istisna/erken RETURN temizliği, gerçek pozitif ve negatif testler |
| 6 | S-555 M0–M3 çoklu kalıtım, MIXIN, çakışma sözcükleri | Onaylı B tasarımı; elmas, SUPER[Taban], alan ofseti, kimlik ve yıkım sırası; belirsiz üye asla sessiz birleşmez |
| 7 | Aşağıdaki dört deneysel hedef, trait/dekoratör ve araç entegrasyonu | Ortak anlamsal plan → MIR → altı motor; araç üstverisi gerçek dil davranışının yerine geçmez |

Bu sıra bağımlılıkları belirtir; yeni bir sessiz yanlış sonuç bulunursa önce
onun kökü düzeltilir. Kaynak yaşam döngüsünün sağlamlaşması aktör, SoA ve
sahiplik için ön koşuldur. Her tur S-kaydı, kaynak, ikili SHA256, ham komut,
çıkış kodu, gerçek çıktı ve kalan motor farkı birlikte kaydedilir.

## Yapısal arayüz — S-590

Hedef belgede yazıldığı gibi, `IMPLEMENTS` olmadan da uyumlu yöntemleri olan
sınıf arayüze atanabilir. Denetim yalnız yöntem adına bakmaz: PUBLIC örnek
yöntemi, parametre sayısı/tipi, BYREF ve dönüş tipi aynı sözleşmeyi sağlamalıdır;
kalıtımlı yöntemler gerçek sahipleriyle çözülür. STATIC veya erişilemez yöntem
sözleşmeyi karşılamaz. İlk uygulamada imzalar tam eşleşir; kovaryans ve dönüşüm
ile belirsizlik ayrı açık tasarıma alınır. Bildirim sırası davranışı değiştirmez.

Ortak anlamsal çözümleme her sınıf/arayüz çifti için gerçek yöntem sahiplerini
taşıyan eşleme üretir. Motorlar aynı eşlemeyi tüketir; adapter nesnesiyle nesne
kimliği değiştirilmez. Mevcut S-577 nominal ret testi yeni özellik uygulanınca
gerçek pozitif yapısal örneğe dönüşür; eksik/yanlış imzalar negatif test olarak
korunur. Salt ret kapısını kaldırmak uygulama değildir.

Kabul: değiştirilemeyen kütüphane sınıfı, iki arayüzde aynı ad/farklı imza,
kalıtım, özel yöntem, NULL ve `DELETE` takma adı altı motorda sınanır.

## OWNED/BORROWED — S-593

Önerilen ilk sözleşme: `BORROWED n AS Nokta` çağrı süresince ödünç başvurudur;
callee onu DELETE edemez, sahipliğe devredemez veya global/nesne alanına kaçırıp
yaşam süresini uzatamaz. Okuma ve nesnenin alanını değiştirme mevcut başvuru
anlamını korur. `OWNED` aktarımı tek sahiplik devridir; eski sahip devrin ardından
kullanılamaz. Birden çok ada sınırsız sahiplik kopyası yapılmaz. Dönüşte ve
istisnada taşınmamış sahip nesne bir kez temizlenir.

Parser parametre niteliğini korur; ortak tür/akış analizi sahiplik, taşınma ve
kaçışı denetler; MIR açık taşıma/temizleme sorumluluğunu taşır. JS GC'si mantıksal
yıkım sözleşmesini atlamaz. DLL sınırında kimin serbest bıraktığı bildirilmeden
örtük sahiplik çıkarılmaz. “Sıfır maliyet” iddiası kod/ölçüm gelmeden yapılmaz.

Kabul: erken RETURN, THROW, alias, iç içe çağrı, move sonrası okuma, çift DELETE,
borrow kaçışı ve FFI devri; derleme tanıları ile gerçek yıkıcı sayısı birlikte.

## DATA_PARALLEL — S-592

Hedef söz dizimi `CLASS DATA_PARALLEL Parcacik` korunur. Sınıf dizisi alan başına
ayrı tamponlarla SoA olarak yerleşir. Nesne/eleman görünümü tampon sahibini,
indisi ve nesli taşır; normal alan okuma/yazma aynı sonucu verir. REDIM taşınması,
sınır denetimi ve `MemoryRef` bayat başvuru denetimi birlikte tasarlanır.

İlk dikey dilimde düz sayısal alanlar gerçek SoA yerleşiminde uygulanır; referans,
metin, kalıtım, sanal yöntem ve FFI yerleşimi sonraki açık alt işlerde izlenir.
Bu ara sınırlar bütün özelliğin tamamlandığı anlamına gelmez. FFI'ye AoS isteyen
bir tampon verilecekse açık kopyalama/geri yazma sözleşmesi gerekir.

Önce bütün motorlarda doğru skaler SoA; sonra kanıtlanmış bağımlılıksız döngülerde
x64/WASM SIMD. CPU özelliği yoksa doğru skaler sürüm çalışır. 4–8 kat hızlanma
varsayılmaz; aynı iş/veri/çıktı üzerinde süre ve bellek ölçülür.

Kabul: sınır, REDIM, iki alan güncellemesinin sırası, eleman alias'ı, DELETE,
taşma ve kayan nokta kuralları; yerleşimin gerçekten alan tamponları olduğuna
dair üretilen kod/veri kanıtı.

## ACTOR CLASS — S-591

Her aktör gerçek posta kutusu ve tek tüketici görevi taşır. Dışarıdan örnek
durumuna doğrudan alan erişimi reddedilir. Dış yöntem çağrısı mesaj olur;
nesnenin içinde sıradan doğrudan çağrı reentrant kuyruk beklemesine dönüşmez.
İlk öneri, mevcut eşzamanlı yöntem sonuçlarını korumak için dış çağrının yanıtı
beklemesidir; gönderen başına FIFO korunur, farklı gönderenlerin sırası garanti
edilmez. Ayrı asenkron mesaj söz dizimi tasarımda ayrıca belirtilmelidir.

Mesaj argümanlarında değiştirilebilir borçlu başvuru aktör sınırını aşamaz:
değer kopyası veya açık sahiplik devri gerekir. Kuyruk sınırlıdır; dolunca
tanımlı bekleme/iptal davranışı vardır, mesaj sessiz düşmez. Yöntem THROW ederse
yanıt çağırana hata taşır; tamamlanmamış mesajlar stop/DELETE sırasında açık
iptal sonucu alır. Döngüsel eşzamanlı aktör bekleyişi tanılanır; kilitlenme
gizlenmez. DELETE kuyruğu kapatır, sürmekte olan işin politikasını uygular ve
yıkıcıyı bir kez çalıştırır.

AST/MIR/native ortak görev yaşam döngüsünü, JS/WASM hedefleri uygun worker/host
sözleşmesini gerçek uygular; düz CLASS'a indirgeyip aktör desteği yazılmaz.
UXClazz üretimi ancak parser, mesaj lowering ve çalışma zamanı aynı sözleşmeyi
taşıyınca ACTOR üretir. Altı motorda destek gelene kadar paket açık kalır.

Kabul: çok gönderenle kesin sayaç sonucu, gönderen FIFO'su, gerçek görev kimliği,
yarışta kayıp güncelleme olmaması, kuyruk dolması, iptal/THROW, döngüsel çağrı ve
DELETE sırasında bekleyen yanıtlar. Tek iş parçacığında sıradan yöntem çağırmak
aktör eşzamanlılığı kanıtı değildir.

## Belge ve yayın kapısı

Her kapatılan bulgu `SORUN_TAKIP.md`, `DURUM.md`, karar/görev defteri, ilgili
V2 şablonu ve sınırlar kataloğuna işlenir. Eski ölçüm ikilisiyle tablolar tarihli
kalır; yeni ölçüm açık ikili hash'iyle eklenir. Sonra V2 üretilir, tablo denetimi
ve bağlam indeksi yenilenir. RAG/eğitim verisinin hangi kaynak hash'inden geldiği
ayrıca doğrulanır. Ret testinin geçmesi, gerçek desteği veya bütün sistemin
bittiğini kanıtlamaz.
