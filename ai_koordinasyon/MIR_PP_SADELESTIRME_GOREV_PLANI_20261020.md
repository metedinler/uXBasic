# Ortak MIR ve tek önişlemci — 20 Ekim 2026

Durum: KISMEN UYGULANDI; P0/P1/M1 kabulü bitti, tam MIR sözleşmesi M2/M3 açık. Son kullanıcı kararı bu dilimi öne aldı; S-030 tamamlanmış
sayılmıyor, mevcut aday6 ve kalan sağlayıcı işleri korunuyor. S-321/G-ONISLEM-15
altındaki A/B kaldırma şimdi ele alınıyor. Dosya silme ve toplu taşıma yok.

## Kaynakta bulunan durum ve karar

İki ana MIR veri temsili var: semantic/mir_model.fbs içindeki hiyerarşik MIRModule
(x64/JS/WASM bunu tüketiyor), mir/ kayıtları içindeki düz canonical görünüm
(JSON/doğrulayıcı/yorumlayıcı bunu tüketiyor). Eski MIRRunModule değerlendiricisi
ayrıca mevcut; çağrı erişilebilirliği incelenmeden silinmez veya üçüncü aktif
arka uç ilan edilmez. Bir sarmalayıcı iki bağımsız semantik otoriteyi çözmez.

Hedef: tek yetkili MIR sözleşmesi ve modül ömrü; yorumlayıcının düz görünümü bunun
türevi olacak. Dosyaların aynı klasörde veya tek dosyada olması hedef değildir.
Tam birleşme bu ilk dilimde bitmiş sayılmaz. İşlem/opcode/tip/operand sözleşmesi
ve testleri ortaklaştırılarak aşamalı geçiş yapılır; özellik kaybı kabul edilmez.

## Adımlar ve kabul kanıtı

1. P0: GCC/DLL import-export kanıtı; güvenli yerel araç yolu; gerçek C derleme.
2. P1: Ortak PP motorunda A/B ve CLI seçimlerinin kaldırılması. Eski seçimlere
   sessiz no-op yok. Manifest/web ve ham bloklar aynı motordan; kapalı IF içinde
   blok yan etkisi yok. INCLUDE makro kapsamı korunur. Eski yardımcı klasör yalnız
   dosya yerleşimi olarak kalır, ayrı motor değildir.
3. M1: Tek çalıştırmada canonical görünüm bir kez üretilir/doğrulanır; JSON ile
   yorumlayıcı aynı örneği kullanır. Ortak public yorumlayıcı girişi; liveEcho ve
   isteğe bağlı trace davranışı korunur. Modül değişirse görünüm geçersiz olmalı;
   mevcut CLI akışında üretim sonrası değiştirme olmadığı kaynakta kontrol edilir.
4. V1: Aday6 karşılaştırması, gerçek AST/MIR/x64/AST-x64/JS/WASM yürütme; PP
   negatifleri ayrı sayılır. Dönüşüm maliyeti ile döngü yürütme maliyeti ayrı
   ölçülür; ölçülmemiş hız kazanımı veya tam MIR birleşmesi iddia edilmez.
5. D1: Sonuç raporu, sorun/karar/durum kayıtları, META planı ve V2 şablonu,
   ardından kitap kapıları ve bağlam indeksi.
6. M2 (açık): Opcode/tip/operand anlamlarının üretici ve yorumlayıcıda tek kaynağa
   taşınması; köprüde kayıp ve çıkarım envanteri; eski değerlendirici çağrı haritası.
7. M3 (açık): Ölçümle seçilen yorumlayıcı darboğazı; değişken/etiket arama ve
   değer temsili profili. Yeni cache ancak modül ömrü ve invalidation sözleşmesiyle.
8. META (tasarım): Önce mevcut PP komutlarının çalışan destek matrisi ve REM
   üzerinden aynı işleyiciye yönlendirme. Koşullar, tanılar, konfigürasyon,
   kaynak/konum, hedef ve kontrollü dosya/varlık işleri somut ihtiyaçlardır.
   AST/MIR sorgu, dönüşüm ve bootstrap ileri aşamadır; şu an çalışan özellik
   değildir. Kaynak üretimi, dosya yazımı ve ham JS/WAT kendiliğinden güvenli
   sayılmaz. Aynı komut için ikinci uygulama yapılmaz.

## Sınırlar

Metadata yürütme opcode'u değildir. Kaynak konumu, hata mesajı, test/FFI/serileştirme
gibi gerçek tüketici varsa yan veri olarak taşınması yararlıdır. Her REM satırını
MIR'e koymak veya tüm amaçlara açık kendini değiştiren derleyici yapmak gerekmez.
Ekli eleştirinin AST/MIR dönüşümleri sanayide yoktur iddiası yanlıştır (LLVM pass
altyapısı, Rust procedural macros); bu, önerilen 37 başlığın hepsinin şimdi
uygulanmasını haklı çıkarmaz. İleri tasarım silinmez, uygulama önceliği ayrılır.

Ana bin/uxb.exe ve önceki adaylar korunur. Yeni sonuçlar ayrı aday/raporda tutulur.


## 21 Ekim taze ara kabul

P0 geçti: toolchain_clock.json gerçek GCC derleme/çalıştırma ve PE kanıtı.
P1 geçti: aday3 PP sözleşmesi29/29 (17 pozitif,12 ret); genel regresyon sürüyor.
M1 geçti:6/6 boş/çıktı/hata MIR+BOTH; her koşuda tek canonical üretim olayı.
V1:18/18 doğru program çıktısı; bütün CLI medyanları genel hızlanma kanıtı değil.
10000 turda yorumlama ~9sn, canonical üretim ~20–25ms. Kısa koşudaki gecikme
ayrıca trace kapalı ve yoğun regresyon tamamlandıktan sonra sınanacak.
D1: V2 şablonları ve §7/8/26 güncellendi; sert üretim/tablo0 geçti, final
sayısal kapılar ve S-321 son durum kaydı regresyon sonunda işlenecek.
Tam MIR birleşmesi ve REM META açık. Ana binary S-028 olarak korunuyor.

S-030'a dönüşte yeni gerçek OS olaylı kabul hazırlandı: open_native/
auto_sync_call_snapshot.uxb. Hedef1/1/2; MIR-native doğru, AST-native1/1/1.
Üretilen ASM eski yolda ortak okumayı call öncesine, doğru MIR yolunda
call sonrasında SYNC_ENTER içine koyuyor. Bu açık1/2 kabul toplamına katılmaz.


## 21 Ekim son kabul

Aday3 model508/508; iki PP dosyası değişen son aday4 ilgili110/110. PP40
kontrolü17 pozitif/23 ret; her blok kapanışı ortak tablodan fail-close.
M1 ortak görünüm6/6 kanıtı aday3'te, kodu aday4'te aynıdır. Trace kapalı
12 koşuda kısa program eski2,135/yeni2,172sn; CPU1,016/1,023sn. Genel hız
kapanışı yok. final_verification.json604 kaynak kimliğini ve ayrı kapsamları
korur. S-321 özgün A/B ayrımı kapandı; ana sürüm yayımlanmadı.

Yeni tüketici kontrolü mevcut S-283/G-ONISLEM-14'ü doğruladı: browser paketi
çıkışı0 fakat BUNDLE_NAME/VERSION gerçek manifestte yok. Bu ayrı açık kabul,
P1'in bütün124 komutun gerçek etkisini tamamladığı anlamına gelmediğini gösterir.
M0 etki matrisi ve tüketiciler, REM META/AST/MIR şemasından önce doğrulanacak.

D1 son kontrol: G→S427/427, sert kitap/tablo0 ve koordinasyon envanteri geçti; final_verification.json bütün kapsam/kimlik kapılarında başarılı. Bağlam indeksi son kayıtlardan sonra yeniden kurulur.


## 2026-10-22 — T2.6.3b1.2 son kabul / assign7

22 Ekim kullanıcı talimatı: tüm önceki kararlar, V2 ve planlar geçerli;
açık S-030 tamamlanmadan S-031'e atlanmaz. Bu dilimde numeric ASSIGN/INCDEC
tek lvalue yoluna ve bileşik yazı mevcut ortak MIR CAST'a bağlandı. Yeni
MIR temsili eklenmedi; tam birleşme M2/M3 açık kalır. P1 ve M1'in önceki
kabulü korunur, PP A/B/CLI kaldırma tekrar yapılacak iş diye gösterilmez.
Yeni kaynak/gerçek yürütme kanıtı reports/s030_assign_20261022/SONUC.md.

