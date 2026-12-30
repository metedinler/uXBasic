# Açık ve karar bekleyen sorunlar: DECLARE, ad çözümleme, SHADOW, NAMESPACE (28 Ekim 2026)

Hazırlayan: Claude. Kaynak: `SORUN_TAKIP.md` canlı durumu (`tools/maintenance/uxb_coordination_inventory.py` ile taze görüntü: 723 başlık, 705 benzersiz kimlik, 261 `ACIK-DEVAM`) ve Codex'in doğrulanmış adayı `build\compilers\codex21\uxb.exe` ile altı yolda yapılan ölçümler. Kaynak koda dokunulmadı; yalnız test kaynakları (`tests/declare_shadow_olcum/`) ve kayıtlar eklendi.

`docs/SORUN_TAKIP_ACIK_KARAR_INDEKSI_20261028.md` 27 Ekim görüntüsünden üretilmiş **statik** bir listedir (kendisi de öyle söylüyor). Bugün Codex'in kapattığı kayıtları hâlâ açık gösterir (ör. S-288 `KARAR-BEKLIYOR`, S-223 `ACIK`); bu dosya onun yerine geçmez, o dosyayı güncel iş durumu olarak kullanmayın.

## 1. Mete'nin vereceği kararlar

| # | Karar | Önerim | Kayıt |
|---|---|---|---|
| K1 | **KARARLANDI (Mete, 2026-10-28): A.** DECLARE zorunlu mu, isteğe bağlı mı? DECLARE isteğe bağlı kalır **ve** hiç tanımlanmamış çağrı altı yolda derleme hatası olacak (S-329). Zorunluluk ileride katı mod anahtarıyla (C, hedef); herkese zorunlu (B) alınmadı. | Uygulama sırası: S-329 için önce yanlış pozitif ölçümü, sonra ortak "tanımsız yordam" kapısı. | S-706 `YAPILDI`, S-329 |
| K2 | Yerleşik adlı kullanıcı işlevi nasıl çözülsün? `USING` ve sarmalayıcıda altı yol dağılıyor. | **A** şimdi (nitelensiz ad hep yerleşik, kullanıcı işlevi yalnız `S.Left`), **B** ardından (`BUILTIN.Left` açık erişimi), **C** (`OF SHADOW`) yalnız S-225 ve S-271 kapandıktan sonra. | S-705 |
| K3 | **KARARLANDI (Mete, 2026-10-28): EVET.** İki `USING` ile gelen aynı ad, nitelensiz çağrıda sessiz ilk-kazanan yerine derleme hatası olur. | Hata çağrı yerinde, ad temelli (arite ayrımı yok, S-714); iletide iki namespace adı ve çözüm nitelik yazmak. Taban ölçümü `s271_using_cakisma.coklu.txt`. | S-271 `YAPILDI`, S-714, S-715 |
| K4 | `docs/` kılavuzlarındaki dört yanlış anlatım ve çalışmayan algoritma/laboratuvar paketi kimin elinde düzelsin? | Düzeltmeyi belgeleri üreten hat (Codex/ChatGPT) yapsın, ben altı yolda sınayayım. | S-707, S-708 |
| K5 | `FOR i = 1 TO n`: bitiş her turda mı, girişte bir kez mi hesaplansın? | BASIC anlamı (bir kez); MIR/native/JS/WASM'ı buna uydur. | S-295 |
| K6 | DLL'den dönen `PTR` değeri: yorumlayıcıda 31 bit tutamaç, native'de gerçek adres. | Kayıttaki seçenekler; karar Mete'nin. | S-491 |
| K7 | Türkçe tanı iletilerinde gerçek Türkçe harf kullanılsın mı? | (a): JSON alanları UTF-8 Türkçe harfli, konsol satırı mevcut yazımda kalsın. | S-501 |
| K8 | UXOTCC Stage-0 kaynağı (`tools/uxotcc_final_release/src/uxotcc.uxb`) için A güncelle, B dondurulmuş kalsın, C güncellenmiş kopya ekle. | C. | S-620 |

K1 ve K2 aynı gün gelen iki ayrı istektir; ikisini birlikte karara bağlamak gerekir, çünkü SHADOW'un ne zaman anlamlı olacağı DECLARE ve tip denetimi kararlarına bağlıdır.

## 2. Konu başlıkları ve ilgili kayıtlar

### 2.1 DECLARE ailesi

| Kayıt | Durum | Bugünkü ölçüm |
|---|---|---|
| S-544 | `YAPILDI-DOGRULANDI` | DECLARE önerilir; tanımdan önce çağrı DECLARE'siz altı yolda çalışır (C1 `8`, C2 `bas \| 3`); gövdesiz DECLARE `UXB_DECLARE_MISSING_DEFINITION`, imza/tür uyuşmazlığı `declaration signature mismatch` (E1–E3). |
| S-706 | `YAPILDI` | K1 kararlandı: A (isteğe bağlı + S-329). |
| S-329 | `YAPILDI` (2026-10-29, K1 uygulandı, `bin\uxb_k329c.exe`) | Tanımsız yordam çağrısı artık altı yolda ortak `UXB_UNDEFINED_ROUTINE` derleme hatası; `once` hiç yazılmaz (H1–H7 ve bilerek açık bırakılan A1–A3 dahil). Kapı: `src/semantic/semantic_undefined_call.fbs`. K1–K10 sonuçları k3 ile aynı. 1693 kaynakta 17 `uxb sem` farkı, hepsi açıklandı. `kv_kapanis` 649/649, on beş paket 1870/1870. `tests/turkce_ad/cases.json` iki beklentisi ve `library_surface_gaps/uxstats` bir include satırı bu iş için düzeltildi. Tam 3 saatlik regresyon koşulmadı; `codex31` kapının ilk sürümünü içerir (HEX/SUPER yanlış pozitifi), canlı kaynak sonrakidir. |
| S-718 | `ACIK` (yeni) | Bayat test: `tests/adim36_full_surface/positive/68_adim43_plain_include.uxb` (ve `tests/enum_tests` kopyası) var olmayan `ADIM42_ADD` çağırıyor; beklenen çıktı ve suite koşucusu yok. `xtestx` kopyası güncel (`TOPLA2`). |
| S-395 | `ACIK` | `DECLARE EVENT/PIPE/THREAD/PARALEL` altı yolda `expected SUB or FUNCTION` parse hatası (D1–D4). |
| S-339 | `ACIK` | JS/WASM'da `SLOT_DEF`/`SLOT_BIND` yok: görev ailesi DECLARE sözdizimi gelse bile bu iki yolda çalışmaz. |
| S-306, S-338 | `ACIK` | PIPE'ı işlev gibi çağırma ve özyineleme; THREAD doğrudan çağrı. |
| S-239, S-241 | `ACIK` | SLOT numarası yinelenmesi kabul ediliyor; EVENT'e çok SLOT bağlanınca işleyici bir kez çalışıyor. |
| S-400 | `ACIK` | Dış (FFI) işlevler için `THREADSAFE` üst verisi yok. |
| S-187 | durum alanı boş | Ölçüm: DECLARE + tanım çalışıyor (A3). `YAPILDI-DOGRULANDI` yazılması öneriliyor. |
| S-545 | `YAPILDI-DOGRULANDI` | WASM tanımsız çağrı artık derleme hatası (C5 ile uyumlu). |

Önemli bulgu: görev ailesinde tanımdan önce/sonra sıra farkı yok (T1–T4). Sorun DECLARE'in yokluğu değil, JS/WASM ve MIR-x64 EVENT desteğinin eksikliğidir. Görev ailesi için DECLARE sözdizimi bu motorlar uçtan uca çalışmadan eklenirse yalnız AST/MIR'de anlamlı olur.

### 2.2 Ad çözümleme, SHADOW, NAMESPACE

| Kayıt | Durum | Bugünkü ölçüm |
|---|---|---|
| S-128 | `YAPILDI-DOGRULANDI` | Anahtar sözcük adı değişken/parametre/kök işlev olamaz. |
| S-288 | `YAPILDI-DOGRULANDI` | Mete'nin A kararı uygulandı: kök düzeyde `FUNCTION Left` parse aşamasında reddedilir (A4). Kayıt kapsama denetimi 41/41. |
| S-705 | `KARAR-BEKLIYOR` (yeni) | K2. |
| S-271 | `YAPILDI` (K3 uygulandı, `bin\uxb_k3.exe`) | İki `USING`, nitelensiz çağrı artık altı yolda `UXB_USING_AMBIGUOUS_NAME` derleme hatası. 1664 kaynakta tek fark yeni testler; 5 paket 851/851. Tam 3 saatlik regresyon koşulmadı; kapı canlı kaynak ağacında. |
| S-714 | `ACIK` (yeni) | `USING` ile iki namespace'te aynı ad, farklı arite: AST çalışma anı hatası, MIR ve JS sessizce YANLIŞ `10 \| 10`, MIR-x64/WASM derleme hatası (U5). K3 kapısı bunu da hataya çevirir. |
| S-715 | `ACIK` (yeni) | AST yorumlayıcı `NAMESPACE A` içindeki yalın `Topla` çağrısını üst düzey `USING B`'ye bağlıyor (`12`), diğer beş yol kendi namespace'ine (`7`) (U8). |
| S-225 | `ACIK` | `I8`/`I32` parametreye `"abc"` vermek hata değil: `0`, `80`, `-9`, çöp sayı, JS hata (F1–F3). |
| S-226 | `ACIK` | `I32` parametreye `2.5`: motorlar farklı keser. |
| S-223 | `YAPILDI-DOGRULANDI` | Yalnız **arite** ile aşırı yükleme çalışıyor; aynı aritede yalnız tip farkı hâlâ yok (S-705 C seçeneğinin ön koşulu). |
| S-354 | `ACIK` | İç içe MODULE/NAMESPACE (`Dis.Ic.F()`) bozuk. |
| S-702 | `YAPILDI-DOGRULANDI` | Başka namespace'in dönüş tipi yerleşik çağrıya sızıyordu; düzeltildi. |

### 2.3 Belge ve örnek paketleri

| Kayıt | Durum | Özet |
|---|---|---|
| S-707 | `ACIK` (yeni) | Kılavuz Kısım 2/4/5'te dört yanlış anlatım: `JOINALL`, x86 bayrakları "etkisiz", "çakışan USING tanı verir", `DECLARE` yalnız DLL bildirimi. |
| S-708 | `ACIK` (yeni) | Algoritma/laboratuvar paketi 64/64 derlenmiyor (`../include` kuralı ve `a() AS I32` söz dizimi); UXCOBOL paketinde `uxcobol_config.uxbh` ve `uxcobol_rt.h` eksik. |

### 2.4 Bu konunun dışında, karar ya da sahip bekleyenler

| Kayıt | Durum | Not |
|---|---|---|
| S-491, S-501, S-620 | `KARAR-BEKLIYOR` | Biçimsel olarak karar bekleyen tek üç kayıt (K6, K7, K8). |
| S-295 | `ACIK` | Önerim yazılı, Mete onayı bekliyor (K5). |
| S-590 … S-593 | `TASARIM` | Deneysel OOP tasarım önerileri; karar yok. |
| S-030, S-094 | `KISMEN-YAPILDI-DOGRULANDI` / `ACIK` | Codex'in sürmekte olan işi (görev sağlayıcıları, MemoryRef); bu liste kapsamı dışı. |
| S-301, S-297, S-298, S-291, S-437 | `ACIK` / `KISMEN` | Kılavuz V2 sınır katalogundan kalan çalışma anı farkları. |

Tam açık liste (261 kayıt) için: `reports/coordination_status/status.json` (Codex'in 10:55 çıktısı) ya da aynı araç: `python tools/maintenance/uxb_coordination_inventory.py --output <dizin>`.

## 3. Altı yol ölçümü (`codex21`, `tests/declare_shadow_olcum/`)

Sıra: AST, MIR, MIR-x64, eski AST-x64, JS, WASM.

| Vaka | Program | Sonuç |
|---|---|---|
| A1b | `NAMESPACE S`, `Left(a AS I8, b AS I8) AS I16`, `RETURN I16(a + b)`; `Left("Merhaba",3)`, `S.Left(3,4)` | `Mer \| 7`, altı yolda aynı |
| A1 | aynısı, `RETURN a + b` | altı yolda semantic ret (`I32 → I16` açık dönüşüm ister) |
| A2 | `… AS I16 OF SHADOW` | altı yolda parse ret (`UXB_CALL_PAREN_REQUIRED`, yanıltıcı) |
| A3 | namespace içinde `DECLARE` + tanım | `Mer \| 7`, altı yolda aynı |
| A4 | kök düzeyde `FUNCTION Left` | altı yolda parse ret (S-288 A) |
| A5, A6 | namespace içinde `Left`, `Right`, `Len` | `7 \| 5 \| aba` ve `42 \| 4`, altı yolda aynı |
| B1 | iki namespace aynı ad, ikisi `USING`, nitelensiz | `7` ×5, eski AST-x64 `-L` ret |
| B2 | aynısı, nitelikli | `7 \| 12`, altı yolda aynı |
| B3 | `USING S`, nitelensiz `Left("Merhaba",3)`, `Left(3,4)` | `Mer\|3`, `3\|7`, `-29\|7`, `-6\|7`, JS hata, `3\|7` |
| G3 | `USING S`, `DIM m AS STRING = Left("Merhaba",3)` | `Mer`, boş, çökme `0xC0000005` ×2, JS hata, çöp |
| W1 | namespace içinde `Left` sarmalayıcısı, iç çağrı yalın `Left` | `[Mer]`; yığın sınırı; `0xC00000FD` ×2; `RangeError` ×2 |
| W2 | `BUILTIN.Left(...)` | altı yolda `unknown symbol: builtin` |
| W3 | aynı sarmalayıcı, farklı ad | `[Mer]`, altı yolda aynı |
| F1–F3 | `STRING` argüman `I8`/`I32` parametreye | `0`, `0`, `80`/çöp, `-9`/çöp, JS hata, `0`/çöp |

## 4. `docs/` paketinin değerlendirmesi

Kopya durumu (SHA256 ile doğrulandı): DECLARE inceleme md iki kopya, indeks md iki kopya, Kısım 5 iki kopya, Kısım 2 Devam üç kopya, DLL kılavuzu md iki kopya, Ekstrem OOP docx iki kopya, Profesyonel docx iki kopya özdeş; `UXB_AI_Koordinasyon_…zip` içindeki iki md de docs'taki dosyalarla özdeş. Yani paket görünenden küçük.

| Belge | Değerlendirme |
|---|---|
| `DECLARE_GOREV_SHADOW_KARAR_INCELEMESI_20261028.md` | Tespitlerin çoğu doğru (`ParseDeclareStmt` yalnız SUB/FUNCTION, görev ailesi aynı gramer, S-544 kapsamı). Bayat kalanlar: S-288 artık `YAPILDI-DOGRULANDI`; "mutlak DECLARE" önerisi 28 Ekim kayıtlı kararla çelişiyor (K1); `SemValidateDeclareBeforeUse` adı canlı kaynakta bulunamadı (Codex yeniden düzenlemiş olabilir). |
| `SORUN_TAKIP_ACIK_KARAR_INDEKSI_20261028.md` | Statik, 27 Ekim; kendi uyarısı doğru. Güncel liste için bu dosyanın §2'si ve `status.json`. |
| `README_S288_TR.md` + `S288_onerilen_yama.zip` | Codex uyguladı; `check_registry_coverage.py` canlı kaynakta `PASS` (41/41). `HEX/OCT/BIN` tip kayıt tablosunda yok. |
| `uXBasic_Derin_Tarama_Raporu_src2710.md` | Okundu; keyword/builtin tabloları örneklemle tutarlı. Tam doğrulama yapılmadı. |
| Kılavuz Kısım 2, 4, 5 (md) | Dört yanlış anlatım bulundu (S-707). Geri kalanı satır satır sınanmadı. |
| `uXBasic_36_Laboratuvar_…zip`, `…Tum_Kaynaklar…zip` | 64/64 derlenmiyor (S-708). Paketin kendi betikleri çalıştırılmadı. |
| `UXCOBOL1_SPEC_TR.md`, `uxcobol (1).uxb`, `uxcobol_rt.c` | Belge okunur; kaynak `uxcobol_config.uxbh` ve `uxcobol_rt.h` olmadan ayrıştırılamaz (S-708). |
| `.docx` kitaplar, DLL kılavuzu md, Kısım 3 | **İncelenmedi**: Profesyonel Kılavuz (3 sürüm), Genişletilmiş, WASM/Wasmtime, Ekstrem OOP, Algoritmalar kitapları, 36 Laboratuvar docx, DLL kılavuzu, Kısım 3. Bu belgeler için bu listede değerlendirme yoktur. |

## 5. Yöntem ve sınırlar

- Ölçümler Codex'in `build\compilers\codex21\uxb.exe` adayıyla yapıldı; Codex 12:00'den sonra `x64_build_pipeline.fbs` ve başka dosyalara dokundu, daha yeni adaylar (`codex22`, `codex23`) bu ölçüme girmedi. Davranış değişirse vakalar aynı komutla yeniden koşturulur: `python tools\kitap\kilavuz_v2\yoklama\yol_matrisi.py --uxb <uxb.exe> --vaka tests\declare_shadow_olcum\olcum.coklu.txt`.
- Kaynak koda, Codex'in S-685/S-030 işlerine ve `docs/` dosyalarına dokunulmadı. Zip'ler boş dizinlere açıldı, orijinaller değişmedi.
- Paralel koşuda ortak günlük dosyası çakışması 7 sahte `rc=22` üretti; bu 7 program tek tek yeniden koşturulup aynı parse hatasıyla doğrulandı.
