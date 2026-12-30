# Claude sonrası Codex devralma ve ilk uygulama teslimi

Tarih: 2026-10-17, Türkiye saati. Talimat: Mete'nin Claude haftalık sınırına
ulaştıktan sonra geliştirmeyi Codex'in sürdürmesi ve tasarım/kılavuz
hedeflerine kalan yerden ilerlemesi.

## İnceleme ve kanıt sınırı

Son DURUM, SORULAR_CEVAPLAR, SORUN_TAKIP, karar defteri, OOP düzeltme planı,
16 Ekim OOP denetimi, çoklu kalıtım B tasarımı, DATA/veri sabitleri sözleşmesi,
hedeflenen sistem kılavuzu ve kitap şablonları konu bazında incelendi.
Canlı kaynakta son Türkçe ad kodlaması, tanı çözümü ve WASM çağrı dağıtımı
doğrudan okundu. Bütün kaynak dosyalarının veya eski raporlardaki tüm
iddiaların yeniden denetlendiği söylenmiyor.

| Alan | Claude'un kaydı | Bu devralmadaki değerlendirme |
|---|---|---|
| OOP yaşam döngüsü, NULL/NOTHING, SUPER kurucusu | S-564/S-574/S-485/S-487 vb. kaynakta düzeltildi; oop1055 tam koşusu 2258/2261 | Önceki kayıt kanıtı; bu teslimde bütün OOP paketi yeniden koşulmadı. Kısmi kurulum temizliği ve nesne dizisi açık |
| Sıkı DECLARE | S-544; oop1061 180/180 | Yeni ayrı adayla aynı paket **180/180** |
| FREEFILE/FILE_HANDLE | S-548/S-549; oop1065 86/86 | Önceki kayıt kanıtı; yeni adayda dosya paketi yeniden koşulmadı. Kanal aralığı ve TIMER açık |
| Tam model paketi oop1065 | Son DURUM'da hâlâ sürüyor; ek konuşmada arka plan başarısız görünüyor | Diskteki rapor 22:03'te **48/48 paketi tamamlamış**, 2524/2527; üç bilinen AST hatası kalmış |
| Türkçe tanımlayıcı | oop1068; son konuşma tr11/tr13 yazım farkında kesiliyor | Kod ve fixture'lar incelendi; S-579 tamamlandı. Ek sessiz ad çakışması bulundu ve S-626 ile düzeltildi |
| WASM tanımsız çağrı | S-545; bilinmeyen hedef 1000/PRINTLN oluyordu | Eski ikiliyle sessiz çıktı doğrulandı; kaynak düzeltildi, olumsuz testler ve **57/57** mevcut WASM kontrolü geçti |

Önceki tam koşu: `test_results/model_suite_oop1065_20261017.md` ve yanındaki
progress JSON: 48 istenen/48 biten paket. Kalan üç kontrol S-540
`stable_cells_byref_pointer`, S-535 `ffi_empty_string_is_real`, S-539
`namespace_shared_vars` AST kusurlarıdır. Bu rapor yeni adayın tam paket
sonucu olarak kullanılmaz.

## Tamamlanan kaynak düzeltmeleri

### S-579 ve S-626: Türkçe adlar, kodlama çakışması ve tanılar

Claude'un harf varsayılanı korundu: ASCII büyük/küçük harfler, ç/Ç, ğ/Ğ,
ö/Ö, ş/Ş, ü/Ü eşleşir; I/İ/i aynı, noktasız ı ayrı. Bu yerel ayardan
bağımsız ad eşlemesidir; Türkçe büyük harfe dönüştürme algoritması değildir.
`kisa` ile `kısa` ayrımını sessizce kaldıran bir değişiklik yapılmadı.
`Artır` için `ARTıR` kullanılabilir; `ARTIR` farklı addır. Bu uygulama
varsayılanı Mete'nin özel bir harf kararı varmış gibi sunulmaz.

`tr11_dizi` ve `tr13_byref` olumlu fixture'ları bu kurala uyarlandı.
Eski yanlış `SAYILAR` çağrısı ayrı olumsuz fixture'da korundu; yanlış
yazımın sessizce çalışması başarı sayılmadı.

Asıl yeni kusur kodlama çakışmasıydı: `bşa` ve ASCII `bu015fxa` adları
üç kod üretim hedefinde aynı sembole dönüşüyordu. Eski oop1068 ikilisiyle
aynı kaynak AST/MIR'de 1234, x64/JS/WASM'da 2234 verdi. Düzeltme, kaynak
addaki literal `uXXXXx` önekinin u harfini önce `u0075x` ile kaçırır;
kaçışın kendisi de aynı kurala bağlıdır. Türkçe ad daha sonra kodlanır.
Böylece ASCII adlar yasaklanmadan kayıpsız ve ayrı kalır.

Tanı çözümleyicisi büyük harfli backend gösterimini de tanır ve kaçışı
bir kez çözer. `kişi_yok` insanın okuyacağı adla, ASCII `bu015fx_yok`
ise ASCII olarak görünür. Desteklenmeyen é için karakter, U+00E9 ve konum
bildirilir. Genel Unicode/NFC desteği iddia edilmez.

### S-545: WASM bilinmeyen çağrıyı PRINTLN yapamaz

`UXBWasmHostCallId` bilinmeyen ad için artık -1 döndürür; 1000 kimliği
yalnız açık PRINTLN adına bağlıdır. `UXBWasmEmitHostCall4` kayıtlı hedef
bulamazsa `UXB_WASM_CALL_TARGET_UNBOUND` derleme tanısını verir. CALL,
HOST_IMPORT ve genel opcode yolu bu denetimi kullanır. Desteklenmeyen bir
işlem de satır sonu yazan sahte çağrıya dönüşmez.

Bu, WASM sessiz başarı kusurunun kapanışıdır. Altı motor için tek ön uçta
tanımsız çağrı kapısı S-329 hâlâ açıktır; AST/MIR/JS runtime hataları aynı
derleme tanısına dönüştürülmüş sayılmaz.

## Değişen uygulama dosyaları ve yeni testler

- `src/parser/lexer/lexer_keyword_table.fbs`: literal kod öneki kaçışı;
  ASCII küçük harf eşlemesi açık ve yerel ayardan bağımsız.
- `src/common/ident_names.fbs`: tek geçişli, büyük/küçük iç gösterimi
  tanıyan ad çözümü.
- `src/codegen/wasm/wasm_instr_emit.fbs` ve `wasm_emitter.fbs`: kayıtlı
  PRINTLN ve bilinmeyen hedefin açık tanısı; tüm çağrı noktaları güncel.
- `tests/turkce_ad/`: Claude'un 21 mevcut programı korundu; dört yeni
  program, açık beklenti manifesti, gerçek altı motor koşucusu ve README.
- `tests/run_all_model_tests.ps1`: Türkçe ad paketi eklendi; paket sayısı
  48'den 49'a çıktı.
- Koordinasyon kayıtları, kitap şablonları/katalog/eşleme, üretilen kılavuz
  ve belge indeksi bu teslimin durumuna uyarlandı.

## Doğrulama

Ayrı derleyici: `bin/uxb_codex_20261017_tr1.exe`.
SHA256: `078039E08EC7CBCEF3AE98E338E02974F7D17047F040E70CAD37D23080D005A7`.
Derleme scratch'i `build/codex_takeover_20261017/`; canonical wrapper'ın
aynı hook/main include'ları ve x64 FreeBASIC üretim seçenekleri kullanıldı.
Native runtime araması bin konumuna bağlı olduğundan aday, ana ikiliyi
değiştirmeyen ayrı adla bin'e kopyalandı. İlk scratch-konumlu denemeler
`candidate/` ve `regression.log` altında saklandı; kabul kanıtına alınmadı.

| Kontrol | Sonuç | Kanıt |
|---|---:|---|
| Türkçe adlar, 25 program | **140/140** | `reports/codex_takeover_20261017/verification.json` |
| Gerçek çıktı karşılaştırmaları | **111/111** | Aynı JSON: komut, stdout/stderr, çıkış kodları |
| Beklenen hata kontrolleri | **29/29** | Desteklenmeyen karakter, yanlış/eksik ad, WASM bağsız çağrı; üç mevcut STRING/BYREF reddi dahil |
| Mevcut sıkı DECLARE paketi | **180/180** | `reports/codex_takeover_20261017/regression_bin.md` |
| Mevcut WASM modeli | **57/57** | Aynı rapor; gerçek Node/WASM yürütmesi |
| Toplam bu teslim | **377/377** | Üç paketin toplamı; tüm derleyiciye eşlik iddiası değil |

Türkçe pakette AST/MIR/x64/eski AST-x64/JS başına 23, WASM'da 25 kontrol
vardır. WASM'da STRING ve BYREF; eski AST-x64'te BYREF reddi çalışır
özellik sayılmaz ve kayıtlarda açık kalır. Türkçe adın motor tarafından
tanınması, programın kullandığı her özelliğin o motorda tamamlandığını
göstermez.

Ham denemeler `candidate_bin/` ve `supplement/` içinde; güncel manifestteki
her program/motor çifti tam bir kez sayılarak 140 kontrol birleştirildi.
Eski/yeni ad çakışması kanıtı `baseline/` ve `fix_probe/` içinde. Çıktılar
silinmedi. `bin/uxb.exe`, `bin/uxb_oop1068.exe` ve
`bin/uxb_kilavuz_20261014_0253.exe` başlangıç/son SHA256 karşılaştırmasında
aynı. Hiçbir çalışma dosyası silinmedi veya başka AI ortamı başlatılmadı.

Kitap üretimi, tablo kontrolü ve indeks sonucu aşağıdaki kapanış kaydındadır. Kılavuzun 197 örneği bu yeni ikiliyle topluca yeniden ölçülmüş
değildir; eski örnek ölçüm tablosu korunup kaynak düzeltmeleri ayrıca yazıldı.

## Kalan uygulama sırası

1. OOP planının gerçek kalanları: nesne dizisi S-617; eski AST-x64 arayüz
   parametresi S-578 ve NAMESPACE/USING S-585; türemiş arayüz MIR S-336;
   yöntem/kurucu aşırı yükleme P0.4; kurucuda hata sonrası ters temizlik.
2. Güncel kılavuz ölçümü (plan K), tek kalıtım M0 kabulü; ardından Mete'nin
   B kararıyla ayrık çoklu kalıtım M1, elmas M2, çoklu MIXIN M3. Eski C
   önerisi veya motor dondurma planı yeniden uygulanmaz.
3. Onaylı veri sabitleri S-551 ve etiketli DATA/READ/RESTORE S-550:
   S-326 CONST dizi sınırı ve S-568 skaler dizi başlangıcı ön koşulları;
   hedef tipe göre ön uç indirgemesi ve gerçek altı motor programları.
4. Ana tasarım kuyruğu korunur: IS/AS, desen eşleme, USING kaynak kapsamı;
   ortak tanı, STRING/WASM bellek sözleşmesi, provider sürüm/bağımlılık
   çözümü ve gerçek native/JS/WASM library-type çalıştırması. Bunlar bu
   teslimin koduyla tamamlanmış değildir.

**2026-10-18 Mete kararıyla güncellendi:** ACTOR CLASS, DATA_PARALLEL ve
OWNED/BORROWED dahil kılavuzdaki tasarım önerilerinin tümü uygulama hedefidir.
Bunlar planlanıp gerçek kaynak kodu ve altı motor kanıtıyla uygulanacaktır;
eski ayrı karar bekleme notu uygulamayı ertelemez. Yeni açık karar veya genel yayın/birleştirme işlemi bu
devir tesliminin kapanışı için gerekli değildir.

## Kapanış: 2026-10-17 23:23 +03:00

Kitap `uret.py --sert` çıkış 0: 26 bölüm, 16 781 satır, 197/197 beklenen
örnek kaydı; bunlar mevcut referans ölçümünün üretim kontrolüdür.
`tablo_denetle.py`: 0 sorunlu satır. Sorun dizini 423 katalog kaydı /
423 eşleme, 0 yeni eşlemesiz kayıt. S-579, S-545 ve yeni S-626
`YAPILDI-DOGRULANDI`. Kaynak kodu ve test kanıtı yerel çalışma ağacındadır;
Git indeksine/HEAD'e yayın işlemi yapılmadı. Belge indeksi kapanış kayıtlarıyla yenilendi: 1 258 dosya, 701 tekil
içerik, 23 712 parça. İndeksleme semantik kapsam denetimi değildir.
