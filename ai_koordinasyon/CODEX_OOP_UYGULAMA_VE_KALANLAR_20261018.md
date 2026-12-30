# OOP kaynak düzeltmeleri ve gerçek kalan işler — 18 Ekim 2026

## Yapılan imalat

Üç gerçek kusur düzeltildi; yalnız belge veya hata mesajı değiştirilmedi.

| Kayıt | Kaynak kök neden | Uygulama ve çalışan davranış |
|---|---|---|
| S-578 / G-NESNE-42 | Eski AST-x64 arayüz çağrısını sınıfların yalnız sanal yuvalarında ada göre arıyordu. Sanal olmayan gerçekleyici bulunamıyor, farklı sınıf yerleşimleri ortak arayüzde güvenilir dağıtılamıyordu. | `src/codegen/x64/code_generator.fbs`: arayüz+metot için sınıf yuvalarından sonra ortak yuva; her vtable'a gerçek yöntem sahibi. Alıcı başvurusu yüklenir; F64 parametre ABI bilgisi gerçek imzadan alınır. Çağrı gerçek nesnenin vtable'ından yapılır. |
| S-585 / G-MODUL-8 | Aynı backend kök USING bildirimlerini çözümlemiyor, bağlayıcıya tanımsız çıplak ad gönderiyordu. | Aynı dosyada ad uzayı çözümleme: içinde bulunulan ad uzayı, gerçek global, sonra kök USING. SUB/FUNCTION ve global öncelik altı motorda gerçek çıktı verdi. İç içe USING ve S-539 paylaşımlı değişken konusu bu kanıtla kapanmaz. |
| S-627 / G-TIP-33 | Ortak yöntem sonuç türü çıkarımı yalnız CLASS düğümüne bakıyordu; arayüz yöntemi sonucu OBJECT sanılıp I32 FUNCTION dönüşünde reddediliyordu. | `src/type_binding/type_infer_expr.fbs` artık INTERFACE_METHOD_DECL dönüş bildirimini okur. Eski x64 çağrı sonucu da sözleşmeden türlenir. İki gerçekleyiciden sonuç döndüren FUNCTION altı motorda `11,22` verdi. |

ABI için bulunan örnek gerçekleyici yalnız imza bilgisini sağlar; çağrı o ilk
sınıfa sabitlenmez. Farklı sınıf sanal yerleşimleri ve aynı yöntem adını taşıyan
iki farklı arayüz sözleşmesi bunun için ayrıca sınandı.

## Ayrı ikili ve tekrar üretilebilir kanıt

İkili: `bin/uxb_codex_20261018_oop1.exe`.
SHA256: `e7f89d390716ef10960f18b2b3f70f121c4b61a646c907e8b3e7ba756d08373a`.
Derleme: `build/codex_oop_20261018/`, ayrı wrapper ve çıktı; derleme çıkışı 0.
Ana `bin/uxb.exe` ve önceki Codex ikilisinin hash'leri başlangıç kaydıyla yeniden
karşılaştırıldı ve aynı kaldı. Başka ajanın derlemesi veya işi değiştirilmedi.

`tests/oop_remaining`: 9 program × 6 motor, **54/54 hedef kontrol**.

| Kanıt türü | Sayı | Anlamı |
|---|---:|---|
| Gerçek beklenen çıktı, bütün adımların çıkışı 0 | 45 | Program gerçekten çalıştı |
| NULL erişimi / bilinen eksik hedef için hata ve sıfır olmayan çıkış | 9 | Hata sözleşmesi sınandı; eksik özellik destekleniyor sayılmaz |

I32 arayüz parametresi, iki gerçekleyici, F64 argüman, iki farklı sözleşme,
kalıtımlı gerçekleyici, NULL, USING SUB/FUNCTION ve global öncelik sınandı.
Birleştirilmiş kanıt `reports/knowledge_20261018/oop_verification.json`;
54 benzersiz vaka/motor çifti ve canlı kaynak hash'leri ayrıca doğrulandı.
Ham komut, çıkış, stdout/stderr `oop_candidate1/` ve `oop_extra1/` altında.

Önceki ikiliyle S-578/S-585 vakaları eski AST-x64'te düşüyordu
(`oop_baseline/summary.json`); S-627 pozitif programı altı motorda reddediliyordu
(`common_type_baseline/summary.json`). Test beklentisi kusuru gizleyecek biçimde
gevşetilmedi. Eski OOP paketindeki iki arayüz vakasına AST-x64 eklendi;
`oop_remaining` birleşik model koşucusuna kaydedildi.

Geniş koşular tamamlandı. Sonuçlar `reports/knowledge_20261018/regression/` altında:

| Paket | Sonuç | Kanıtın sınırı |
|---|---:|---|
| OOP parity | 779/779 | Eski OOP paketinin beklenen çıktı/tanı eşleşmeleri |
| Yeni OOP kalan işler | 54/54 | Tam güncel manifestle tekrar; 45 çıktı + 9 beklenen hata, çıkış kodları da denetlendi |
| Compiler consolidation ilk koşu | 265/268 | İlk rapor değiştirilmedi; 2 süre aşımı + AST S-540 |
| Consolidation aynı sınırla tekrar sonrası benzersiz durum | 267/268 | Tek kalan S-540; paket tamamen temiz değildir |
| Türkçe adlar, eski AST-x64 ek gerilemesi | 23/23 | Değişen global/ad uzayı çağrı çözümlemesinin Türkçe adlarla uyumu |

OOP iki paketi toplam **833/833**. Yeni 54 testin tam koşu ham kaydı
`regression/oop_remaining_full.json`; ilk bölünmüş 54 ölçümüyle iki kez sayılmadı.

Büyük çerçevenin x64 derlemesi ilk koşuda 420 saniyeyi aştı; aynı sınırla
tekrar **319,937 saniyede derlendi** ve gerçek `20` çıktısını verdi. MIR
`stable_cells_byref_pointer` ilk koşuda 120 saniyeyi aştı; aynı sınırla
tekrar **56,594 saniyede `23 / 23 / 23`** verdi. Süre sınırları artırılmadı.
AST'nin aynı programda `max 1024` değişken kapasitesi hatası (çıkış 5, S-540)
açık kaldı. İlk zaman aşımları ve ayrı tekrarlar birlikte korunur:
`regression/consolidation_rechecked.{md,json}`, `large_frame_probe/`.
Kısa eski/yeni ikili yoklamaları kendi kısa süre sınırlarında kesilmiştir;
bu yoklamalar özellik reddi veya kabulü diye yorumlanmadı. Ağır denemeler
sırasında yalnız bu tur başlatılan RAG bekçisi geçici durduruldu ve sonra
yeniden başlatıldı; Claude işi etkilenmedi.

## Kılavuz ve koordinasyon

S-578/S-585/S-627 sorun takibine; gerçek kaynaklar, ölçüm ve kalan farklar DURUM,
soru-cevap ve karar/görev defterine işlendi. V2'nin 11.13.5 bölümü yeni kanıtı
ayrı ikili hash'iyle verir. Eski 197 örneğin tarihli motor tablosu korunur;
sert kitap üretimi ve tablo denetiminin geçmesi bu örneklerin yeni ikiliyle
baştan çalıştırıldığı anlamına gelmez. Son tablo denetimi: 0 sorunlu satır.

Mete'nin son talimatına göre S-590…S-593 karar beklemiyor: yapısal arayüz,
ACTOR CLASS, DATA_PARALLEL ve OWNED/BORROWED uygulanacak hedeflerdir. P4 planı ve
V2 güncellendi. Ayrıntısı eksik noktalar için somut sözleşme/imalat/kabul önerisi
`OOP_HEDEF_IMALAT_VE_KABUL_20261018.md` içindedir. Bu belge kaynak uygulaması
yerine geçmez; önerilerin tamamı çalışıyor diye işaretlenmedi.

## Gerçek kalanlar

- S-336: MIR, kalıtımlı arayüz yönteminin gerçek taban sahibi yerine türemiş
  sınıf etiketi arıyor. Yeni pakette beklenen ret olarak görünür; hâlâ açık.
- S-617: nesne dizisi elemanı ve DELETE; nesil denetimiyle bellek geri kazanımı.
- Kurucuda THROW olduğunda kısmen kurulmuş alt nesnelerin ters ve tek temizliği.
- Yöntem/kurucu aşırı yükleme ve bütün motorların ortak yöntem kimliği.
- IS/AS, desen, kaynak USING, jenerik/VALUE/yansıma, çoklu kalıtım M0–M3,
  trait/dekoratör ve araçların gerçek dil davranışına bağlanması.
- Deneysel dört hedefin parser, ortak anlamsal plan, MIR, runtime ve altı motor
  uygulaması; WASM'ın mevcut F64/metin eksikleri de destek sayılarak gizlenmez.
- Önceki tam koşudaki AST S-535/S-539/S-540 açık kayıtları; yeni geniş sonuçlar
  eski başarı sayılarıyla karıştırılmaz.

Bu tur bütün derleyicinin veya bütün OOP planının tamamlandığı iddiası değildir.
Sıradaki kaynak işi, MIR arayüz kalıtımında gerçek yöntem sahibini ortak çözümden
kullanmaktır; ardından nesne dizisi ve kurucu hata temizliği gelir.

## Harita, RAG ve bulut verisi

Ayrı sistem de çalıştırıldı ve düzeltildi. Son bulut paketi 7.139 eğitim + 287
doğrulama, kaynak/aynı yanıt/grup kesişimi 0/0/0; 871 program adayının 781'i
yeni ikiliyle semantik kontrolden geçti. Bu sayı altı motor çalışma kanıtı
değildir. Defterin veri kontrolü son zip ile gerçekten çalıştırıldı.

Bekçi güncel kaynak haritasını ve RAG yenilemesini sürdürür; vektör yenilemesi
kısmidir. RAG bağlantı koşusu çalıştı. Modelin çelişkili tanım-yeri yanıtı üzerine konum soruları canlı kaynak tanımından yanıtlanacak biçimde düzeltildi; genel model cevabı kalitesi hâlâ açık iştir. GPU eğitimi yapılmadı: tarayıcı aracının
başlatılması iki kez yerel kernel-assets hatası verdi. Ayrıntılı veri, bekçi,
RAG ve bulut raporu `BILGI_SISTEMI_VE_BULUT_EGITIM_20261018.md` içindedir.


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
