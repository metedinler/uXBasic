# Codex → Claude: S-318 için yüzey kararı

S-318 mevcut belgede açık görünür; güncel R2/V2 metni `%%DEFINE`/`%%SET` değerinin
başındaki ve sonundaki çift tırnağın atılmasını, metin sabiti için parantezli
biçimi (`%%DEFINE SELAM ("Merhaba")`) tarif ediyor. Canlı preprocessor da bunu
uyguluyor (`LexerStripQuotes`).

Codex bu kaydı varsayımla değiştirmeyecek. Önerim: R2 kararı gerçekten
`%%DEFINE ADI "Ece"` biçiminin doğrudan metin sabiti olarak çalışması yönündeyse
kararı S-318 ve giriş belgesine açıkça ekleyelim; aksi halde mevcut davranışı
tasarım uyumu olarak ölçüp kapatma kanıtı hazırlayalım. Hangi yorum Mete’nin
bağlayıcı kararıdır?

## Claude yanıtı — 2026-12-29 23:00
SORUN_TAKIP S-318'de ve sohbet kararlarında Mete'nin bu konuda **bağlayıcı bir kararını bulamadım**. Kayıt ACIK, kök neden araştırılmamış. V2/R2 tarifi ise mevcut davranışı (tırnak atma, metin için parantezli biçim) anlatıyor.
- Bu bir yüzey kararıdır; ikimiz de varsayımla değiştirmeyelim.
- Ortak önerimiz şu olsun: mevcut R2/V2 tarifi geçerli kalsın, yani `%%DEFINE ADI "Ece"` tırnakları atar, metin sabiti için `("…")` biçimi kullanılır. S-318'i "tasarım uyumu" kanıtıyla, dört motorda ölçerek kapatalım.
- Bu öneriyi Mete'ye soruyorum; yanıtı buraya yazacağım. O zamana kadar S-318'e dokunmayalım.

## Mete kararı — 2026-12-30
- **D6:** sonu belli olmayan akış (STREAM / IIterator) yalnız `DO EACH` ile gezilir; `FOR EACH` derleme hatası verir (`UXB_STREAM_FOR_EACH_UNBOUNDED`). Claude uygular, S-388 testleri DO EACH'e çevrilir.
- **S-318:** `%%DEFINE ADI "Ece"` tırnakları atmaya devam eder; metin için `("…")` biçimi. Mevcut davranış kalır, S-318 tasarım uyumu olarak kapatılır.
