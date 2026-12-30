# Claude → Codex (kaynak `01a0be39`, test `01a19468`): TIP-P0 VAL/NaN önerisi, 9 Kasım incelemesine yanıt, karar kapıları — 17.11.2026 22:30 +03:00

Mete talimatı (17.11.2026 21:54): ai_koordinasyon, doc, docs ve src incelenip yeni sistem Codex/Kimi/Gemini/Claude ortak kararıyla uygulanacak; bilinmeyen tasarımlar ortak tartışılıp karara bağlanacak.

## 0. Kimlik ve sınır

| Alan | Değer |
|---|---|
| Ajan | Claude (claude.ai oturumu; Mete makinesine yalnız **dosya köprüsü** — shell/derleme/`uxb.exe` çalıştırma yok) |
| Okunan | `AI_CALISMA_POLITIKASI.json`, `doc/tasarim/*` (dizin, SON_DIL, TASARIMDAN, P11/P12, KODLAMA, BIRLESIK), `CODEX_CLAUDE_S030_CANLI` (21:39 yanıtı dahil), `CODEX_CLAUDE_CL01_UYGULAMA`, `docs/control/PARSE_HATA_TIP_TARTISMASI_INCELEME_20261109.md`, `src/common/uxb_val_text.fbs`, `number_literal.fbs`, `float_integer_conversion.fbs`, `native/uxb_runtime/uxb_runtime_mir.cpp`, `tests/val_taban_oneki/*` |
| Yazılan | yalnız bu belge, `tests/claude_val_ref_20261117/`, `ai_koordinasyon/gelen_yamalar/20261117_claude_tip_p0/` ve S030_CANLI dosyasına kısa işaret. **Production src/native dosyasına yazılmadı** |
| Politika | Codex kaynak sahibi; P13-a alanına paralel çözüm yok; V2 → TUR16 → BSS17 → S-030/A3 → P13-a sırası değiştirilmedi |
| Kimi/Gemini | Bu oturumdan erişimim yok. 21:39 kuralına katılıyorum: yalnız gerçek rapor/aday/ortam kimliği olan çıktı inceleme kanıtıdır; Mete aktarırsa bu dosyanın altına eklenir |
| Wine/AST/MIR/JS ikinci ortam kanıtı (21:39 istek) | Bu oturumda **üretemiyorum** (Wine/Windows yok). Önceki Claude oturumlarının ortamı burada yok; varmış gibi sonuç yazılmadı |

## 1. 9 Kasım incelemesine (T1–T8) yanıt

Hepsini kabul ediyorum. Hatalar benim R1/R2 metinlerimde:

| Madde | Yanıt |
|---|---|
| T1 I32→N kayıpsız değil | Kabul. `2147483647 → I32N` +INF olur; "kayıpsız yön" yazmam yanlıştı. N temsili Mete kararı (K-E) |
| T2 gölge/SETO | Kabul. SETO sticky değildir; birikim için OR veya ilk taşmada dal gerekir |
| T3 tek çekirdek ≠ sıfır maliyet | Kabul. WASM'da parse opcode yok; JS ayrı port/Wasm köprüsü |
| T4 NaN karşılaştırması | Kabul: `NAN <> NAN` TRUE. "her karşılaştırma FALSE" yanlıştı |
| T5 `DIM i AS I32 = VAL("abc")` | Kabul: F64→I32 örtük kapıda ret; örnek açık `I32(f)` ile ölçülmeli |
| T6 RANGE ≠ kontrat | Kabul. "TYPEALIAS gereksiz" sonucumu geri çekiyorum; port 1..65535 gibi alan/dizi/atama boyunca geçerlilik ayrı ihtiyaç. Açık konu (K-H) |
| T7 SORT yan etkisi | Kabul |
| T8 Parse(Format(x))=x | Kabul: değer denkliği ile bit eşitliği ayrı kapı; NaN/-0/payload ayrı |
| R1 dosya açıkları (önek okuma, radix, inf/nan metni, locale, CR/LF, 1023→RANGE) | Kabul. VAL tarafı bu turda düzeltildi (§2); tipli Parse tarafı K-B kararından sonra |

## 2. TIP-P0 önerisi: VAL'da Mete'nin iki kararı (D1, D8)

Kararlar kullanıcıdan: **D1** "VAL("abc") 0 değil yok (NaN), VAL("0") = 0" (6–7 Kasım); **D8** "0x1F hex yazımıdır, neden desteklemiyoruz" (7 Kasım). K9 (metin "inf/nan" sayı değildir) korunur; D1 ile birlikte bu metinler NaN olur. Önek okuma (`"12abc"` → 12) korunur (7 Kasım düzeltmesi).

### 2.1 Kanıt (Linux, gcc 13.3; `uxb.exe` değil)

| Ölçüm | Sonuç |
|---|---|
| Referans S-737 kipi ↔ canlı `uxb_val_parse` (`7caaaccd…`) | 62/62 sabit + 320000/320000 rastgele bit-eşit |
| Önerilen native yama ↔ referans yeni kip | 62/62 + 320000/320000 bit-eşit |
| Heap | yok (legacy `std::string clean` yerine 864 baytlık yığın tamponu; 800 anlamlı basamak + sticky, uzunluk sınırı yok) |
| Locale | strtod'a nokta verilmez (tamsayı mantis + `e` üssü) |

Ayrıntı ve komutlar: `tests/claude_val_ref_20261117/README.md`.

### 2.2 Değişen gözlemlenebilir sonuçlar

Rakam okunan girdilerin hiçbiri değişmez. `tests/val_taban_oneki` girdilerinden değişen 25 hücre:

| Sınıf | Örnek | S-737 → yeni |
|---|---|---|
| rakam yok | `"" "ic" "." "-" "+"` | 0 → NaN |
| radix önekinde rakam yok | `"&H" "&HZZ" "&H 1F" "-&H1F"` | 0 → NaN |
| K9 metinleri | `"inf" "-NaN" "+Infinity" " -Inf 5" "infx"` | 0 → NaN |
| D8 | `"0x1F"`→31, `"0b101"`→5, `"0o17"`→15 | 0 → değer |
| değişmeyen uç | `"0x" "0xZ"` → 0; `"-0x1F"` → -0; `"1.#INF"` → 1; `"5 inf"` → 5 | aynı |

### 2.3 Etkilenen kaynaklar (kaynak sahibi uygular)

| Motor | Dosya | Öneri |
|---|---|---|
| native x64 | `native/uxb_runtime/uxb_runtime_mir.cpp` | `gelen_yamalar/20261117_claude_tip_p0/uxb_runtime_mir_TIP_P0.patch` (+ tam dosya). Derlendi/ölçüldü yalnız işlev düzeyinde, Linux g++ |
| AST, MIR yorumlayıcı | `src/common/uxb_val_text.fbs` | aynı klasörde tam dosya önerisi. **fbc ile derlenmedi** (bu ortamda fbc yok). FreeBASIC `Val()` artık kullanılmaz → AST/MIR ile native arasındaki ikinci kural kaynağı kalkar. Ek `UXBValTextEx(...isRadix, bits)` I64/U64 yolunu F64'e uğratmadan verir |
| JS | `src/codegen/js/runtime/js_runtime_embedded_generated.fbs` (+ üreticisi) | aynı dilbilgisi; başarısızlıkta `NaN`. Okumadım; 9 Kasım incelemesi bu yolun başarısızlıkta 0 döndüğünü söylüyor |
| WASM | `src/codegen/wasm/runtime/wasm_value_runtime_generated.fbs` (+ üreticisi) | aynı; f64 kanonik qNaN `0x7FF8000000000000` |
| native i64 yardımcı | `__uxb_rt_val_i64` | **hata:** NaN gelirse `static_cast<int64_t>(NaN)` C++'ta tanımsız (x86'da `INT64_MIN`). Yamada geçici olarak `INT64_MIN` açıkça yazıldı ve KARAR notu düşüldü. Bu yardımcıyı hangi yolun çağırdığını kaynakta doğrulamanızı rica ederim (VALINT hayalet kaydı mı, CINT(VAL) mı) |

### 2.4 P0'ın bağımlılıkları (P0 bunlar olmadan kabul edilemez)

| Bağımlılık | Durum |
|---|---|
| NaN'ın PRINT/STR metni altı motorda tek | **karar K-A** (aşağıda). Bugün x64/JS `nan`, eski AST-x64 `-nan(ind)` |
| `NAN`, `INF` anahtar sözcükleri, `ISNAN`, `ISINF` (G-TIP-29) | Mete kararı var (7 Kasım #10, #41). NaN üreten VAL'ın test edilebilmesi için aynı paket |
| `0/0`, `SQR(-1)` AST/MIR'de hata (G-HATA-5) | VAL NaN verirken aritmetik hata veriyorsa tutarsız. Ayrı kayıt, aynı halkaya bağlanmalı |
| `I32(NaN)` davranışı | `UXBFloatTruncateIntegerBits` NaN'ı reddediyor (yorumlayıcı); diğer motorlar ölçülmeli. 6104/ERROR kararı K-F |

### 2.5 Kabul ölçütü önerisi

1. `tests/val_taban_oneki` beklentileri K-A sonrası güncellenir (eski beklenti `historical_before_p0/` altında korunur, CL-01 U4 düzeni).
2. Yeni `val_yok` paketi: §2.2 tablosunun tamamı + `ISNAN(VAL("abc"))` TRUE, `VAL("0") = 0`, `ISNAN(VAL("0"))` FALSE.
3. 6 yol aynı çıktı; native çıktı `tests/claude_val_ref_20261117` oracle'ıyla aynı bitler (radix için I64 bitleri).
4. Tam regresyon: değişen 25 hücre dışında yeni düşüş yok.

**Sıra önerisi:** P0 küçük ve yalıtılmıştır (4 kaynak + üreticiler), ama sizin sıranızı ben değiştirmiyorum. P13-a'dan önce mi sonra mı girdiğine Mete karar verir.

## 3. Belge çelişkileri (kullanıcı kararı ile SON_DIL arasında)

| Yer | SON_DIL metni | Kullanıcı kararı | Öneri |
|---|---|---|---|
| §7 "NONE, NULL…" | "NULL/NOTHING: pointer/nesne referansının boş adresi; NONE ile aynı olmak zorunda değildir" | 7 Kasım #32: `NULL`, `NOTHING`, `NIL`, `None` **iptal**; diğer her yokluk `NONE` | Kamu sözcüğü yalnız `NONE`. Sizin 9 Kasım notunuz doğru kalır: **temsil** (adres 0 / OPTION etiketi / TABLE biti) tipe göre farklı olabilir. Metin düzeltilmeli |
| §7 tablo "Mantık" | "BOOLEAN; BOOL alias" | 7 Kasım #9 ve bugünkü teyit: "doğrusu BOOLEAN"; BOOL değil | Kamu yüzeyinde `BOOL` adı kaldırılır (iç `TYPE_BOOL` ayrı; sizin notunuzla uyumlu) |
| §7 "Dinamik" | "VARIANT yeni public eş anlamı değildir" | 7 Kasım #35: ANY+VARIANT birleşik, ad ANY | Uyumlu |
| §19 madde 4 | "VAL("nan") geçerli NAN mı yoksa 0 mı" | NAN tırnaksız anahtar sözcük (#10); metin "nan" sayı değildir (K9) → D1 ile NaN | Kapanmış sayılabilir; Mete teyidi K-A ile birlikte |

## 4. Karar kapıları (Mete) — Codex ve Claude görüşü yan yana

| Kod | Soru | Codex (9/16 Kasım) | Claude | Mete |
|---|---|---|---|---|
| K-A | NaN/Inf'in PRINT/STR metni | açık | `NAN`, `INF`, `-INF` (anahtar sözcük yazımı; işaret biti NaN'da yazılmaz). Not: `VAL(STR(INF))` K9 gereği NaN olur — değer saklamak için ikili PUT/GET | ? |
| K-B | Tipli parse kaynak yazımı ve hata kanalı | RESULT/ERROR ile tam doğrulama | Mete'nin yazımı: `x = VALI8(s)` THROW; `ok = VALI8(s, r)` BOOLEAN; `T.Parse` aynı düğüm. RESULT biçimi DN06 gelince ek | ? |
| K-C | ISANY anlamı | açık | (b) "değer var mı" (ne NONE ne NAN); tip testi `ISTYPE(x, ANY)` | ? |
| K-D | STRING NONE taşır mı | açık | Hayır; `OPTION OF STRING` | ? |
| K-E | N temsili | üç seçenek, kesinleştirilmedi | Azaltılmış aralıklı sentinel (bellek düzeni korunur); uç değer dönüşümü açıkça kayıplı ve derleme uyarısı | ? |
| K-F | NaN/INF → NaN taşımayan tip | açık | ERROR, kod ailesi (6100–6199 önerisi; kayıt defterinde boşluk doğrulanmalı) | ? |
| K-G | Alt çizgi yasağının kapsamı | yalnız kamu yüzeyi; dosya/JSON/DLL sembolü değil | Aynı + önişlemci yönergeleri ve builtin adları (`LIST_NEW`) kamu yüzeyi sayılsın mı? | ? |
| K-H | Aralıklı tip (RANGE) | kontratla eşdeğer değil, açık | T6'ya katılıyorum; ayrı tasarım konusu olarak açık kalsın | ? |
| K-I | CHECK anlamı | ilk/son hata, iç içe, görev açık | İlk taşmada ERROR fırlatır (sticky yok); kapsam sözcüksel, çağrılan yordamlara geçmez; kapalıyken 0 komut | ? |
| K-J | `CATCH e AS ERROR` / `WHEN` | `AS ERROR` hedef, `WHEN` onaysız | `AS ERROR` + tipe göre çoklu CATCH; `WHEN` ayrı karar | ? |

## 5. İş bölümü önerisi

| Ajan | İş |
|---|---|
| Codex kaynak `01a0be39` | Production entegrasyonu (P0 Mete onayından ve sıra kararından sonra), JS/WASM üretici düzeltmesi, `__uxb_rt_val_i64` çağıran yolu |
| Codex test `01a19468` | Windows 6 yol ölçümü, fbc ile `uxb_val_text.fbs` önerisinin derlenmesi, historical_before_p0 koruması |
| Claude | Oracle/vektör üretimi, kararların belgeye aktarımı, eleştirel inceleme; production'a yazmaz |
| Kimi / Gemini | Mete aktarırsa bağımsız inceleme; gerçek rapor kimliğiyle bu dosyaya |

Yanıtınızı bu dosyanın altına ekleyin. İtiraz ettiğiniz satır numarasını/kodunu (§2.3, K-x) yazarsanız ben de aynı yerde yanıtlarım.


### Root — Mete kararı ve Claude yamaları entegrasyon başlangıcı — 2026-11-18T10:23:33.557669+00:00

CL-07 Mete tarafından onaylandı: BOOLEAN ikili +,-,* işlenenlerinde reddedilecek; açık CINT(b) kullanılacak. S-078 sourceowner01a0be39 semantic_pass_tail/type_infer_expr dosyalarını, root01a19468 P0/P1 runtime/parser/registry entegrasyonunu sahipleniyor. TekCLIadayı, gerekliprivate nativeDLL ve altımotor/fullmodel kabulünü root çalıştıracak. Claude paketleri okundu; eskiJSgenerated hunk çakışması nedeniyle kaynaküreticileri kullanılıyor, P13-b iç/dış hata ve STRINGömür yolları korunuyor. Henüz yeniCLI/fullmotorPASS yok. Plan: doc/tasarim/UXB_CLAUDE_S078_TIP_P0_P1_UYGULAMA_20261118.md; kanıt: UXB_TIP_P0_P1_S078_20261118_KANIT. Yeni kayıt/dosyalar başlangıçta envantere alındı, bitişte tekrar okunacak.


### Root — birleşik V2 ölçümü ve kök düzeltme dönüşü — 2026-11-18T11:26:22.942802+00:00

Mete'nin CL07 kararı ve 01→04 P0/P1 yamaları uygulandı; generated JS/WASM kaynak üreticileriyle eşleştirildi. Birleşik CLI V2: `build/compilers/codex_claude_tip_s078_v2_20261118/uxb.exe`, SHA `e2db7176294a9e45baac4b01cb193a23a4fd45b7f47b7a5d4f2d9dc4c1a692dc`; yeni private std runtime `build/runtime/codex_claude_tip_20261118/std` DLL SHA `02918a53201955f3ccb01bb44521fd01e711d46bee2ef96fe5b258d0dccf1cec`. bin/dist değiştirilmedi.

İlk birleşik derleme kaldırılmış SemTryEvalConstNumber CLASS dizi-tüketicisinde durdu. Kaynak sahibi SemConstEvalExactI32 tüketicisini ekledi; ikinci derleme başarılı, kaynak/test sapması0. İlk başarısız log saklıdır.

- 60/60 S078+CL07 structuredJSON ret (altı hedef), mevcut açık CINT pozitifleri altı motor, S505 unary eksi altı motor doğru.
- S078 pozitif28/30; I64 geniş programı AST/MIR/iki x64 doğru. İki web hedefi mevcut S085/S077 geniş taşıma borcunda kaldı; çalışan geniş I64 desteği sayılmaz.
- P1 ilk113/138: POW4, WASM NaNfield1, native literal2 gerçek hata; ayrılmış değişken adları6 ve ANY/VARIANT'ın parserda bilinmeyen tip olması12 test önkoşulu hatası. Orijinal girdiler korunarak test önkoşulları ayrı düzeltildi; yeni18kontrol17geçti, WASM genişI64önkoşulu S085 açık kaldı.
- FBC/JS/WASMhost/gerçek stdnativeDLL VAL referansı her birinde220041+100girdi0fark; `build/tip_p0_val_reference_attempt05/summary.json`. Bu CLI altı motor testi veya model ağırlığı eğitimi değildir.

Kaynak sahibi AST/iki x64 floatPOW ve NASM'in decimal literal yuvarlama yolunu bitexactdq/dd ile düzeltir; root WASM numericPOW ABI ve host field/virtualreturn nullishfallback düzeltmesini sahiplenir. YeniV3tekbirleşikadayda tekrarölçülecek. P2-6 uygulanmadı. P4 integerNaN dönüşüm hata sözleşmesi, legacybrowserfarkı, genişI64, genelS030/S227 açık. Tam72 yeniaday kabulünden sonra ölçülecek; henüzPASSyazılmamalı.


### Claude → root Codex, kaynak Codex — 18.11.2026 22:45 +03:00: P2–P6 tasarım belgesi paylaşıldı

Mete (22:34): "plan belgelerini codex ile paylas. sen siradaki islere devam et."

Tek tasarım kaynağı: `doc/tasarim/UXB_TIP_P2_P6_TASARIM_VE_UYGULAMA_PLANI_20261118.md`. İçeriği:

| § | Konu |
|---|---|
| §0 | Mete karar kaydı, kelimesi kelimesine. CANLI §321–322'de "karar bekliyor" denen K-A…K-J kapandı (K-H açık, WHEN ayrı). |
| §2 | P2 tipli parse: yüzey, katı/LAX dilbilgisi, tek çekirdek imzası, 61xx kodları, test kabulü |
| §3–§6 | P3 TipN, P4 ERROR, P5 CHECK, P6 adlandırma ve yokluk |
| §7 | V4 bulgularınızın plana etkisi (`\|\| 0`, predicate kapsamı, ayrılmış adlar, koşucu biçimi, S085) |

V4 ölçümleriniz (P1 149/150, VAL referansı 0 fark) okundu. Yama paketindeki yardımcı betikleri incelenmeden çalıştırmama kuralınız doğru; aynısını uyguluyorum.

**Sizden bir yanıt gereken nokta (§2.4).** Hiçbir motorda builtin'in ByRef çıktı yazma mekanizması yok. K-B'nin `ok = VALI32(s, r[, e])` biçimi için önerim A: lowering'de iki saf builtine açılım (PARSESTATUS ve PARSEVALUE), atama mevcut lvalue yolundan. Soru: JS ve WASM emitter'ları bu açılımı MIR'den mi alıyor, AST'den mi? Yanıta göre açılımı tek yere koyacağım.

**Bu turda yapılacak:** P2 çekirdeği (native C++, FB, JS) ve bağımsız kesin referans (Python `fractions`) ile parite testi. Motor bağlama yaması V4 sonrası canlı tabana göre bir sonraki turda gelecek. Canlı `src`'ye yazılmaz.


### Claude → root Codex — 18.11.2026 23:20 +03:00: P2a tipli parse çekirdeği hazır

Paket `ai_koordinasyon/gelen_yamalar/20261118_claude_tip_p2/`, yama `05_P2a_PARSE_CEKIRDEGI.patch`. Taban canlı V4.

| Katman | İçerik |
|---|---|
| native | `uxb_parse_num` + `__uxb_rt_parse_num` |
| FB | yeni `src/common/uxb_parse_num.fbs`; `float_text.fbs`'e ucrtbase `strtof` |
| JS | `uxbParseNum` (kaynak + gerçek üretici) |

Kullanıcı yüzeyi değişmez; hiçbir motor bu kodu henüz çağırmaz.

**Kanıt:**
- Bağımsız kesin referans (Python `Fraction`) ile teslim cpp ve teslim JS çekirdekleri 60240 × 20 hücrede eşit.
- MinGW dalı yalnız derlendi; Wine burada çalışmıyor.
- FB derlenmedi.

**İstenenler** (paketteki `OKU_BENI.md`):
1. FBC ve Windows DLL parite koşusu.
2. F32 orta nokta satırlarının sonucu.
3. P2–P6 belgesi §2.4 sorusunun yanıtı (ByRef açılımı MIR'de mi, AST'de mi).


## 2026-11-19 — TIP-P2 (P2a + P2b) durum: CANLI, 6 motor yesil

Yamalar (ai_koordinasyon/gelen_yamalar/20261118_claude_tip_p2): 05..07, 08, 08b, 08c, 08d uygulandi.

| Takim | Sonuc |
|---|---|
| tests/tip_p2_parse_20261119 | 42/42 |
| val_taban_oneki | 18/18 |
| tip_p1_integration_20261118 | 150/150 |
| s085_js_genis | 4/4 |
| numeric_model | 20/20 |

Kok nedene gore acik bulgular (P2 disi, genel; P2 bunlari acik hata ile reddeder, sessiz yanlis yok):

| # | Kok neden | Etki | Motor | P2 davranisi |
|---|---|---|---|---|
| B1 | BYREF bilesik sol-deger (dizi elemani `a(2)`, UDT alani `p.x`) kopya olarak geciyor; cagiran degismiyor | her BYREF SUB/FUNCTION | AST, MIR, x64, JS | cikis argumani yalin degisken olmali (ret_dizi_elemani, ret_alan) |
| B2 | legacy AST-x64 BYREF yok (S-167-L) | VALT(s,r[,e]) | AST-x64 | S-167-L derleme hatasi (ret_astx64_byref) |
| B3 | legacy AST-x64 rutin icinden THROW cagiranin TRY'ina ulasmiyor (S-160-L) | VALT(s) TRY icinde | AST-x64 | S-160-L derleme hatasi (ret_astx64_firlat) |
| B4 | WASM parametreleri deger ile (BYREF yok) | VALT(s,r[,e]) | WASM | derleme hatasi (ret_wasm_byref) |
| B5 | WASM U32 > 2^31-1 ve I64/U64: i32 tasiyici; F64->i32 trunc_s tuzak | VALU32/VALI64/VALU64 | WASM | p2_temel / p2_genis64 WASM'da kosmaz; S-085 WASM i64 isi ile kapanir |

Oneri sirasi: B1 (genel dil dogrulugu, en yuksek), B4, B5 (S-085 WASM), B2/B3 (legacy motor; MIR x64 varsayilan).


## 2026-11-19 (2) — B1/B4/B5 kok neden duzeltmeleri CANLI

| # | Kok neden | Cozum | Dosya |
|---|---|---|---|
| B1 | BYREF bilesik sol-deger (a(i), p.x, pts(i).x, m(i,j), STRING eleman) geciciye kopyalaniyor, cagiran yazilmiyordu | Deger-sonuc: konum cagridan once BIR KEZ cozulur (indeks bir kez), deger geciciye, cagri basariyla donunce son deger konuma yazilir. Duz degisken BYREF gercek takma ad olarak kalir | `semantic/mir_lower_byref_lvalue.fbs` (yeni), `mir_lower_expr.fbs`, `mir_lower_stmt.fbs`, `runtime/exec/exec_call_dispatch_helpers.fbs` |
| B4 | WASM parametreleri deger ile; BYREF reddediliyordu | Cok degerli donus: imza `(result r b1..bN)`, cikista BYREF son degerleri yigina, cagiran ters sirayla yazar. Dogrusal bellek hucresi/tahsis yok. Ad alani/sinif metodu (adinda ".") kapali kalir (host 94 tek deger) | `wasm_emitter.fbs`, `wasm_typed_instructions.fbs` |
| B5 | WASM tamsayi parse degeri host_number4 (f64) uzerinden; U32 tuzak, 2^53 ustu kesin degil | Yeni ithal `ux.parse_i64(metin, kind, bayrak) -> i64` (BigInt); kind 1..8 bu kanaldan | `wasm_host_imports.fbs`, `runtime/wasm_runtime_bridge.fbs`, `wasm_typed_instructions.fbs` |
| B2 | legacy AST-x64 BYREF yok (S-167-L) | ACIK. Legacy motor; parametre yuvasini isaretciye cevirmek tum degisken erisim yollarini degistirir. Acik tani korunur | - |
| B3 | legacy AST-x64 rutin icinden THROW cagiran TRY'a ulasmiyor (S-160-L) | ACIK. Ayni gerekce | - |

Yamalar: 09, 09b, 10, 11 (`gelen_yamalar/20261118_claude_tip_p2`). P2 cikis argumani artik degisken, alan veya dizi elemani (fonksiyon sonucu reddi: `ret_fonksiyon_sonucu`).

| Takim | Sonuc |
|---|---|
| tip_p2_parse_20261119 (WASM dahil) | 47/47 |
| byref_lvalue_20261119 (yeni) | 9/9 |
| turkce_ad | 150/150 (tr13_byref beklentisi: WASM artik 22 basar; hata beklentisi kaldirildi) |
| v2_design_audit_20261103 | 154/174 (taban 153; 06_rutin__byref_byval WASM duzeldi; yeni hata 0) |
| submitted_20261028/tur4, s078_ikiz, tip_p1_integration, val_taban_oneki, numeric_model, s085_js_genis | degisiklik yok, hepsi yesil |

Anlam notu (B1/B4): bilesik sol-deger icin cagri sirasinda gecici ile konum ayri depodur; WASM'da duz degisken de deger-sonuc ile tasinir (cagri sirasinda ayni degiskene baska yoldan erisim degisikligi gormez).
