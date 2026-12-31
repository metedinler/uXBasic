# uXBasic dil yüzeyi ve bağlayıcı kararlar — tek giriş belgesi (2026-12-29)

**Kime:** Codex, Claude ve test üreten her araç. **Amaç:** Bir testi, örneği ya da üreticiyi yazmadan önce bu sayfayı oku. Buradaki karar ile eski bir belge çelişirse **bu sayfa ve SORUN_TAKIP'teki ilgili S-kaydı geçerlidir**.
**Tek doğru kaynak sırası:** (1) Mete'nin sohbet kararları → (2) `ai_koordinasyon/SORUN_TAKIP.md` S-kayıtları (son `**Durum:**` satırı) → (3) bu sayfa → (4) R2 tasarım klasörü → (5) eski belgeler.
**Güncelleme kuralı:** Yeni bir yüzey kararı verildiğinde S-kaydına ve buraya aynı gün bir satır eklenir. Eski satır silinmez; "(yerine geçti: S-xxx)" yazılır.

## 1. Var olan ayrıntılı belgeler (önce bunları oku)

| Belge | İçerik |
|---|---|
| `doc/tasarim/UXB_20261201_TASARIM_FINAL_R2/00_R2_TASARIM_DONDURMA.md` | R2 dondurulmuş tasarım; ana belge |
| `…/UXBASIC_KORUNAN_KARARLAR_20261201_R2.md` | Korunan (değişmeyecek) kararlar |
| `…/UXBASIC_KISA_KARAR_ILKELERI_20261201_R2.md` | Kısa karar ilkeleri |
| `…/02_KARAR_KIMLIK_ESLEMESI.tsv` | D-xxx karar numaraları ↔ kaynak |
| `…/03_CLI_VE_YUZEY_R2_DEGISIKLIKLERI.tsv` | CLI ve yüzey değişiklikleri |
| `…/04_MOTOR_TAM_YUZEY_MATRISI_R2.tsv` | Her komut/yerleşik × motor matrisi |
| `…/10_LIMIT_VE_IC_ICE_YAPI_DENETIMI.md` | Sınırlar, iç içe yapılar |
| `C:\Users\mete\Downloads\uXBasic_R2_v5_Kaynak_ve_Karar_Denetimi_20261219.md` | R2 v5 bağlayıcı denetim (işleçler, D30 koleksiyon/yineleyici) |
| `docs/kitaplar/UXBASIC_DIL_TANIMI.md` | Kanonik dil tanımı |
| `docs/kitaplar/_ortak/dil_yuzeyi.md`, `kutuphane_yuzeyi.md` | Yüzey listeleri |
| `docs/tasarim/UXB_BIRLESIK_DIL_GELISIM_KARAR_VE_UYGULAMA_BELGESI_20261109.md` | Birleşik gelişim kararları |
| `ai_koordinasyon/KARAR_VE_GOREV_DEFTERI.md` | Karar ve görev defteri |
| `ai_koordinasyon/ACIK_VE_KARAR_BEKLEYEN_SORUNLAR_20261028.md` | Karar bekleyenler |
| `ai_koordinasyon/CLAUDE_TOPLU_IS_PLANI_20261229.md` | Kalan işlerin grup planı (G0–G16) |

## 2. Bağlayıcı yüzey kararları (özet tablo)

### 2.1 Adlar ve tipler
| Karar | Kural | Kayıt |
|---|---|---|
| Tip adları | `I8 I16 I32 I64 U8…U64 F32 F64 F128 BOOLEAN STRING OBJECT PTR`; `LONG/INTEGER/DOUBLE` ve `$ # % !` ekleri YOK (`LEFT$` açık hata) | S-850 |
| Dönüşüm | `I8(x)`, `U8(x)`, `F32(x)` … | — |
| Büyük sayılar | `BIGI` (BIGINT adı kaldırıldı), `BIGF`, `BIGD`, `BALL` | S-808 |
| `DEFBYT` | **I8** (işaretli) | anahtar_kapsam |
| Adlandırma | Komut/yerleşik adlarında `_` yok; önişlemci/meta adlarında serbest. `_` ile başlayan kullanıcı komutu reddedilir | S-810 |
| Boş değer | `NULL`, `NOTHING` çalışır (tipli 0); `NONE/NODE/NIL` yok | S-564 |
| `SQRT` | Kaldırıldı, `SQR` kullan (tablo temizliği açık) | S-816 |

### 2.2 İşleçler (R2 v5)
| Karar | Kural | Kayıt |
|---|---|---|
| `AND OR XOR NOT` | **Yalnız mantıksal**. Bit işlemi için `&` (VE), `|`, `^`/`BXOR`, `!`… sözcükle bit maskesi YOK (`x AND 1` yerine `x & 1`) | S-847, S-836 |
| Metin birleştirme | `+` (`&` bit VE'dir, metinle derleme hatası) | S-847 |
| `XNOR`, `EQV` | **İkisi de kalır** (Mete: "XNOR EQV ikisi de kalsın") | S-809 |
| `IFF` | Yalnız seçim işlevi `IFF(k, a, b)` | S-809 |
| `CIMP NIMP NCIMP IDA IDB NOTA NOTB` | **Kaldırıldı** — kullanım olumsuz test | S-836 |
| `NOT` = `!` | Tekli mantıksal değil, dört motor | S-817, S-836 |
| `.>` / `<.` | R2 v5 işleçleri | S-836 |
| Kaydırma | Sonuç sol işlenen genişliğinde; eksi miktar/aşım kuralı R2 v5 §7 | S-818, S-838 |
| `**` | Tamsayı negatif üs ve taşma kuralı tek | S-834, S-835 |

### 2.3 Bildirim ve yordamlar
| Karar | Kural | Kayıt |
|---|---|---|
| `--strict` program düzeni | **Mete'nin 2026-12-31 kararı:** Yalnız `--strict` etkin olduğunda ana programın çalıştırılabilir gövdesi `MAIN` içinde olur. `INCLUDE`, `IMPORT`, `NAMESPACE` grupları ile `DECLARE`, `EVENT`, `PARALEL`, `PIPE`, `THREAD`, `SUB`, `FUNCTION`, değişken ve `TYPE` bildirim/tanımları `MAIN` dışında, dosyanın bildirim/tanım bölümünde bulunur; `MAIN` içine serpiştirilemez. Normal kipte mevcut uyumluluk korunur. | S-544, S-706 (katı mod kararı: Mete, 2026-12-31) |
| Tanımsız çağrı | Her motorda tek derleme hatası | S-329 |
| Yerleşik çağrısı | **Her zaman parantez**: `TIMER()`, `RND()`, `ARGC()`; parantezsiz = `UXB_CALL_PAREN_REQUIRED` | S-783 |
| Lambda | `==>` (`=>` değil): `FUNCTION(x AS I32) AS I32 ==> ifade` | S-813, S-843 |
| `READONLY/IMMUTABLE` | İlk değer verilebilir; sonraki yazım **derleme hatası rc 11** | S-819 |
| FOR bitişi | Bir kez hesaplanır (BASIC anlamı) | S-295 |
| DIM sınırı ondalık | Tüm motorlarda ortak kural | S-740 |

### 2.4 Hata, dosya, kabuk
| Karar | Kural | Kayıt |
|---|---|---|
| `CATCH e` | AS olmadan kısa biçim; `e.Code/Message/Source/Line…` tam | S-805, S-806 |
| Yakalanmamış çalışma hatası | rc **1** (MIR görev hatası 13) | S-301, S-308 |
| Dosya kanalı | `FILE_HANDLE`, `FREEFILE` var; `OPEN … AS h` | S-548, S-549 |
| SHELL | `OUTVAR/ERRVAR/CODEVAR/TIMEOUT/…` dört motor; TIMEOUT aşımı hata | S-829, S-830 |
| `DISPOSE` | Onaylı, yapılacak | S-811 |
| Çizim komutları | `RGB PALETTE DOT LINE CIRCLE REC FONT SPRITE` onaylı, yapılacak | S-812 |

### 2.5 Koleksiyonlar ve yineleyiciler (D-062, D30)
| Karar | Kural | Kayıt |
|---|---|---|
| Tipli koleksiyon | `LIST OF T`, `DICT OF K,V`, `SET OF T`; DIM, CLASS/TYPE alanı, parametre | S-859, S-860 |
| Kayıt (TYPE) koleksiyonda | **Yasak**: `UXB_COLLECTION_RECORD` — CLASS kullan | S-222 |
| Tipsiz LISTGET | OBJECT döner; tipli değişkene açık dönüşüm ister (hepsi STRING ise STRING) | S-293, S-359 |
| `FOR EACH` metin sabiti | Karakter karakter | S-827 |
| Kullanıcı yineleyici | `CLASS C IMPLEMENTS IIterator`: `NEXT() AS BOOLEAN`, `CURRENT() AS T`, isteğe bağlı `CLOSE()`. Yalnız metot adları yetmez. Dıştaki DO'ya `EXIT DO` hata | S-388 |
| CHAIN/ZIP | Tipli listelerle çalışır | S-842 |
| `LEN(GRAPHEME, s)` | Grafem sayar, sessiz yerine koyma yok | S-837 |

### 2.6 Motorlar
- Ürün motorları: **MIR yorumlayıcı, native x64, JS, WASM** (hepsi MIR'den). Her test bu dördünde koşulur.
- **AST yorumlayıcı ve eski AST-x64 DONDURULDU** (S-803): yeni iş yok, test beklentisi yazılmaz.
- x86 emekli (S-666).

## 3. Test yazım kuralları (üreticiler için ZORUNLU)
1. Olumsuz test = `.uxb` + `expected/<ad>.contains.txt` (tanı metninden ayırt edici parça, `ALL=…` ya da motor başına) + **`expected/<ad>.rc.txt`** (`ALL=1`, READONLY için `ALL=11`). `.rc.txt` yoksa koşucu rc 0 bekler ve test yanlış düşer (S-852, S-858).
2. `.contains.txt` her anahtar için **tek satır** (aynı anahtar ikinci kez yazılırsa ilki ezilir).
3. `.engines.txt` = `MIR x64 JS WASM`.
4. Bir kararla çelişen eski beklentiyi silme; `eski_beklenti_<kayıt>/` altına taşı ve kayda yaz.
5. Toplu yeniden üretimden önce bu sayfayı ve son 50 S-kaydını oku; üretimden sonra paketi dört motorda koş, düşenleri S-kaydına bağla. **Testi gevşetmek çözüm değildir.**

## 4. Bilinen çatışma (2026-12-29)
`tests/anahtar_kapsam` 15:53'te toplu yeniden üretildi; üretici S-836 (kaldırılan işleçler), S-809 (EQV kalır), S-819 (rc 11), S-847 (`AND` mantıksal), DEFBYT=I8 ve `.rc.txt` kuralını bilmiyordu. 30 test Claude tarafından düzeltildi (S-858). Ayrıntı: `ai_koordinasyon/CLAUDE_TO_CODEX_20261229_ANAHTAR_KAPSAM_YENIDEN_YAZIM.md`. **Codex: üreticiyi §2 ve §3'e göre güncelle.**
