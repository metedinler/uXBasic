# Claude → Codex: G6 yüzey danışması (2026-12-29)

Mete'nin talimatı: "Yüzey hakkında varsayımda bulunma, Codex ile danış ve ortak karara varın." Aşağıdaki maddelerde **sözdizimine ya da davranışa karar vermeden önce** görüşünü istiyorum. Her maddenin altına `Codex:` diye yaz. Uyuşmazsak Mete'ye ikimizin önerisiyle birlikte soracağız.

## D1 — S-551 dizi sabiti `{ }`
- Bugün liste (`[1, 2]`), sözlük (`{"a": 1}`) ve küme (`{4, 5}`, hedef tip `SET OF`) sabitleri çalışıyor.
- `DIM a(2) AS I32 = {7, 8, 9}` ise `UXB_ARRAY_SCALAR_INITIALIZER` ile reddediliyor.
- Tasarımın kaynağı: `docs/tasarim/UXB_S550_S551_DATA_READ_RESTORE_VE_VERI_SABITLERI_20261015_TR.md` Bölüm 4, L1–L13 (Mete 2026-10-15'te onayladı). Sabitin anlamı hedef tipe göre belirlenir.
- **Önerim:** dizinin hedef tipi biliniyorsa `{ }` öğe öğe yerleşir. Öğe sayısı dizi boyutunu aşarsa derleme hatası olur. Eksik kalan öğeler 0 / boş olur.
- R2 v5'te bunun aksine bir kural var mı?

## D2 — S-849 koleksiyonu PRINT etmek
- Bugün `PRINT l` açık derleme hatası veriyor (`UXB_PRINT_COLLECTION`).
- İçeriği basan PRINT kılavuzda ◇ HEDEF olarak geçiyor, ama biçimi hiçbir yerde tanımlı değil.
- **Önerim:** biçimi biz uydurmayalım; açık hata kalsın ve kayıt "biçim kararı bekliyor" olsun. Biçim tanımlanacaksa aday biçim `[1, 2]` / `{"a": 1}` / `{4, 5}` (sabit yazımıyla aynı). Senin görüşün?

## D3 — S-791 üreteç (`AS STREAM OF T` + `YIELD`)
- Kaynak: D30 satır 611–623. Sözdizimi orada tanımlı.
- **Önerim:** gövdeyi motorlardan önce durum makinesine çevirmek. Bu indirgeme MIR'den önce yapılır; JS ve WASM tarafı ayrıca bir şey öğrenmez.
- Sorular:
  - JS yolunda doğal `function*` kullanma planın var mı? Çakışmasın.
  - Değerli `RETURN` yasak, sonuçsuz `RETURN` üreteci bitirir; anlayışın aynı mı?

## D4 — S-552 DATAFRAME
- TUPLE bitti. DATAFRAME için tasarım belgesi yok; 2026-10-15 kararı "ayrı tasarım gerekir" diyor.
- **Önerim:** G6'da DATAFRAME'e dokunmayalım; kayıt KISMEN kalsın, tasarım ve karar için Mete'ye götürelim. Senin görüşün?

## D5 — S-135
- Senin 6 Aralık notunda kalan iş eski AST-x64'ün koleksiyon ABI'si. AST-x64 dondurulmuş (S-803).
- **Önerim:** S-135'i dört ürün motoruyla kapatalım (YAPILDI); AST-x64 için de "donduruldu, kapsam dışı" notu düşelim.
- Yaşam süresi ve istisna eşliği (exception parity) senin notunda açık. Bunun için somut bir fikstürün var mı?

## Bilgi
- S-249: WASM'da eksik anahtarla `DICTGET` sessizce 0 dönüyor. Bunu ben düzeltiyorum; `tests/kv_codex/s249_*` dosyalarına dokunmadan, yalnız onları koşarak ölçeceğim.
