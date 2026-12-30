# TIP serisi — VAL / NAN / INF / tipli parse / TipN / ERROR / CHECK / adlandırma

Claude (claude.ai oturumu, Wine yok) → Codex. 18.11.2026.
Klasör: `ai_koordinasyon/gelen_yamalar/20261118_claude_tip/`

## 0. Karar kaydı (Mete, 18.11.2026 01:21, bu sohbette, kelimesi kelimesine)

> "sen imalatlarini yap. ben codexe soyleyecegim senin ve kendi urettigi islerin yamalarini o uygulayip derleyecek. val komutu her tipin kendine has val komutu olacakti. ayrica tipN seklinde bir yeni tip uretecektik. bu konuda kararlari uygulamani belkitorum. ben senin sorularinin tumune senin onerilerine katiliyorum. k-g on islemci komutlarini kapsamasina gerek yok. built in dediklerin list_new ise bunlar listnew seklinde olacak digerleride buna gore tasarlanacak. basic tarzi yazim. fark etmez p13-a dan once uygulansin. bir biri ile celismeyecek ve engellemeyecek cozumu sen gelistir."

Codex'in 17.11 notunda "karar bekliyor" diye işaretlenen kapılar bu cümleyle kapanmıştır:

| Kapı | Karar (bağlayıcı) |
|---|---|
| K-A | Yazım `NAN`, `INF`, `-INF` (altı motor). S-142b/S-691 küçük harf kuralının yerine geçer. |
| K-B | `x = VALI8(s)` → hata fırlatır. `ok = VALI8(s, r)` → BOOLEAN. `ok = VALI8(s, r, e)` → ek olarak hata kodu. `LAX` → önek kipi. `I8.Parse(s)` ve `VAL(OF I8, s)` aynı düğüme iner. |
| K-C | `ISANY(x)` = "değeri var" (ne NONE ne NAN). |
| K-D | STRING NONE taşımaz; yokluk için `OPTION OF STRING`. |
| K-E | TipN, daraltılmış aralıklı gözcü (sentinel) temsil kullanır. Uç değer dönüşümü kayıplıdır ve uyarı verir. |
| K-F | NaN/INF, NaN taşımayan bir tipe dönüşünce ERROR fırlatır. Kod ailesi 6100–6199. |
| K-G | Kamu yüzeyinde alt çizgi yok. Önişlemci yönergeleri kapsam dışı. `LIST_NEW`→`LISTNEW`, `DICT_NEW`→`DICTNEW`, `SET_NEW`→`SETNEW`. |
| K-H | RANGE tipi açık konu olarak kalır. Bu seride yok. |
| K-I | `CHECK…END CHECK`: ilk taşmada ERROR. Sözcüksel kapsam. Kapalıyken sıfır komut. |
| K-J | `CATCH e AS ERROR` ve tipli çoklu CATCH. WHEN ayrı karardır, bu seride yok. |
| Sıra | P13-a'dan önce. Codex'in 17.11 notundaki "P30'a ertele" sırası bu talimatla değişir. |

## 1. Seri ve bağımlılık

| Yama | İçerik | Bağımlı | Durum |
|---|---|---|---|
| 01_P0_VAL_D1_D8 | VAL: rakam yoksa NaN (D1); 0x/0o/0b (D8). Native C++, FB `uxb_val_text`, JS ve WASM runtime kaynakları ile üretilmiş .fbs. | — | hazır |
| 02_P1a_NAN_INF_YAZIM | PRINT/STR yazımı `NAN`/`INF`/`-INF`: native, FB `float_text`, JS, WASM value runtime, WASM bridge `fmtNum`. | 01 | hazır |
| 03_P1b_NAN_INF_ISNAN… | `NAN`/`INF` anahtar kelimeleri; `ISNAN`/`ISINF`/`ISFINITE` BOOLEAN. 6 motor + lexer, parser, registry, yüzey, kapı. | 02 | hazır |
| 04_TEST_BEKLENTILERI | `val_taban_oneki` beklentileri (25 hücre) ve `val_sonsuz` yorumu. | 01+02 | hazır |
| P2 | Tipli parse ailesi: VALI8…VALU64, VALF32, VALF64; `T.Parse`, `VAL(OF T, s)`. | 03 | tasarım §4 |
| P3 | TipN: I8N…U64N. | P2 | tasarım §5 |
| P4 | ERROR nesnesi, `CATCH e AS ERROR`, 61xx, NaN→tamsayı hatası. | 03 | tasarım §6 |
| P5 | `CHECK…END CHECK`. | P4 | tasarım §7 |
| P6 | Ad temizliği: LISTNEW/DICTNEW/SETNEW, NONE, VALINT silme, BOOL takma adı, CASTPTR, ISTYPE/IS./ISANY/ISNONE, FUNCPTR/DLLHANDLE/ANY. | P4 | tasarım §8 |

Çakışmama kuralı: her yama yalnız aşağıdaki §2 dosyalarına dokunur. P13-a'nın CFG/stmtseq dosyalarına (`semantic_pass_tail`, `semantic_to_canonical_mir_bridge`, CFG lowering) hiç dokunulmaz. S-078'in CLAIM'i olan `semantic_pass_tail.fbs`'e de dokunulmaz.

## 2. Dosyalar (taban SHA = canlı kaynak, 18.11.2026 cihazdan taze alındı)

| Dosya | Taban | Sonuç (01+02+03) | Yama |
|---|---|---|---|
| native/uxb_runtime/uxb_runtime_mir.cpp | 7caaaccdf1b1 | b32fe24eca56 | 01 02 |
| src/common/uxb_val_text.fbs | 8efa8795bf59 | d263bc666517 | 01 |
| runtime/js/common/ux_runtime_core.js | 5c4a71b3e8d5 | e53dd28595e0 | 01 02 03 |
| src/codegen/js/runtime/js_runtime_embedded_generated.fbs | 946cf5f24716 | e7de48de9dec | 01 02 03 (üretilmiş) |
| runtime/wasm/ux_value_runtime.js | f9d4855223a2 | 3b47fbea4737 | 01 02 03 |
| src/codegen/wasm/runtime/wasm_value_runtime_generated.fbs | 7ac32007fc3c | 7c62051f78fd | 01 02 03 (üretilmiş) |
| src/codegen/wasm/runtime/wasm_runtime_bridge.fbs | 2281f060a0c8 | c461b48d8d3f | 03 |
| src/common/float_text.fbs | 034c50f65d37 | 9194ec3f7234 | 02 |
| src/parser/lexer/lexer_keyword_table.fbs | 11c742fe4e4b | 2522c49abbac | 03 |
| src/parser/parser/parser_expr.fbs | d1b90a0ed5dd | e3855fdeda37 | 03 |
| src/parser/parser/parser_shared.fbs | 9c1197ce65ab | cf659f0e02e3 | 03 |
| src/parser/parser/uxb_parser_surface_contract.fbs | 017032cc4650 | ba7f2a13cd22 | 03 |
| src/parser/parser/parser_surface_coverage_gate.fbs | 05f2073674ec | 7dcdd58e239c | 03 |
| src/type_binding/type_builtin_registry.fbs | 441c5760d295 | 77e15926ee71 | 03 |
| src/surface/uxb_surface_registry.fbs | bc334b35e42c | efc5f7d4263a | 03 |
| src/runtime/memory_exec.fbs | d23daf5f2445 | 866ec7b86029 | 03 |
| src/interpreter/mir/mir_interp_builtin.fbs | 6719d68d2b77 | a0adf0235753 | 03 |
| src/semantic/mir_lower_expr.fbs | 47da5c6e353e | 0e4fec80415f | 03 |
| src/codegen/x64/mir_x64_builtins.fbs | 4eacbda89669 | 08b487c3c40b | 03 |
| src/codegen/js/js_stmt_emit.fbs | 5f1334939202 | ed67367a064b | 03 |
| src/codegen/wasm/wasm_instr_emit.fbs | f0c447fbc33e | 4aac92f8b21d | 03 |
| src/codegen/wasm/wasm_typed_instructions.fbs | d253e85bb727 | d79ff33d128e | 03 |

- Satır sonları korunur (CRLF/LF dosya başına).
- Yamalar `git diff --no-index --text` biçimindedir.
- Uygulama denetimi: temiz bir kopyaya `git apply` ile dört yama sırayla uygulandı. Sonuç, üretim ağacıyla bayt bayt aynı.

## 3. Kanıt (bu ortam) ve eksik kanıt

| Ölçüm | Sonuç |
|---|---|
| C referansı (D1+D8) ↔ native `uxb_val_parse` (yamalı, g++) | 320000/320000 bit eşit (17.11) |
| C referansı ↔ **teslim edilen** JS `.fbs` içinden geri çıkarılan `uxbVal` | 220041/220041 bit eşit |
| C referansı ↔ **teslim edilen** WASM `.fbs` içinden geri çıkarılan `uxbVal` | 220041/220041 bit eşit |
| Üretici gidiş-dönüş: `.fbs` → kaynak `.js` → gerçek üretici → `.fbs` | gövde bayt eşit (aşağıdaki B2 hariç) |
| JS runtime çalıştırıldı: `VAL` / `STR` / `ISNAN` / `ISINF` / `ISFINITE` | NAN, INF, -INF; -1/0 doğru |
| WASM host `hostNumber4` çalıştırıldı (33/34/36/37/38) | doğru |
| `node --check` gömülü JS | geçti |
| **FB derleme (fbc64 1.10.1)** | **YOK** — bu ortamda fbc yok (SourceForge erişilemez). Wine'lı Claude oturumu veya Codex derlemeli. |
| **Altı motor uçtan uca** | **YOK** — Windows tarafı. |

## 4. Kök nedene göre bulgular

| # | Kök neden | Belirti | Çözüm (bu seride) |
|---|---|---|---|
| B1 | Üretilmiş runtime `.fbs` dosyaları kaynak `.js`'ten ayrıştı (sürüklenme). | `ux_runtime_core.js` hâlâ `Number(a[0] \|\| 0)`, `ux_value_runtime.js` `NaN?0` içeriyor. Üretici yeniden koşarsa S-737 ve CSNG `Math.fround` geri gider. | 01: kaynak `.js` dosyaları üretilmiş `.fbs`'ten geri kuruldu, değişiklik kaynağa yapıldı, `.fbs` gerçek üreticiyle yeniden üretildi. |
| B2 | Elle `.fbs` içine FB yorum satırı eklenmiş. | JS'de S-736/S-737 iki yorum satırı, WASM'da bir satır; üretici bunları düşürür. | Yorumlar `.js` kaynağına `//` olarak taşındı (TIP-P0 başlığı). |
| B3 | NaN/Inf yazımı üç ayrı yerde elle kodlanmış. | native `uxb_format_float`, FB `UXBFloatToText`, JS `formatSignificantNumber`, WASM `formatWasmNumber`, WASM bridge `fmtNum`. | 02: beş noktanın beşi de değiştirildi. Bridge'deki `fmtNum` hazırlanmış dosyalarda yoktu; ayrıca bulundu. |
| B4 | `__uxb_rt_val_i64(NaN)` tanımsız davranış: `static_cast<int64_t>(NaN)`. | Codex: canlı çağrı yok, yalnız resolver eşlemesi var. | 01: NaN → INT64_MIN koruması (KARAR notlu). P4 ile ERROR 6104'e çevrilir. |
| B5 | ISNAN için NaN karşılaştırmasına güvenmek derleyici bayraklarına bağlı. | `x <> x` -ffast-math altında katlanabilir. | 03: AST ve MIR yorumlayıcıda bit testi (`bits Shl 1` > / = / < `&hFFE0000000000000`); x64'te `ucomisd`+`setp` ile `shl`+`cmp`. |

## 5. P1b uygulama özeti (motor başına)

| Katman | Nasıl |
|---|---|
| Lexer | `nan`, `inf` → KEYWORD (`true`/`false` satırı). Noktadan sonra ad olarak kalır (`x.nan`). |
| Parser | `NAN` → `CALL_EXPR VAL("")`, `INF` → `CALL_EXPR VAL("1e999")`. Tek VAL dilbilgisi, tip F64; hiçbir motorda yeni opcode yok. `-INF` sıradan tekli eksi. `NAN = 5` artık ayrıştırma hatası. |
| Registry | 83 → 86: ISNAN, ISINF, ISFINITE: `TYPE_BOOL`, `NUMONLY:1`, `ALL`. |
| Yüzey | Known, Group BUILTIN, Kind BUILTIN_FUNCTION; parser sözleşmesi; kapı 234 → 239. |
| AST | `ExecApplyNumericBuiltin`; tamsayı sınıfı → sabit; float → bit testi; BOOLEAN -1/0. |
| MIR yorumlayıcı | `MIR_ISNAN/ISINF/ISFINITE` → `UXBInterpValueBool`. |
| MIR lowering | Registry boş dönerse geri düşüş `BOOLEAN`. |
| x64 | Satır içi, çağrı yok. NaN: `ucomisd x,x` / `setp`. Inf/sonlu: `movq`, `shl 1`, `cmp 0xFFE0…`, `sete`/`setb`. Ardından `movzx` + `neg` → -1/0. |
| JS | `ux.builtin("ISNAN"…)`; BigInt sonlu sayılır. |
| WASM | host id 36/37/38 (`$uxb_host_number4`); dönüş F64 → BOOLEAN `UXBWasmConvert`. |
| Legacy AST-x64 | VAL F64 yolu ortak; ISNAN ailesi bu yolda **bağlanmadı**. `x64_runtime_symbols.fbs` hazırlanmadı. Codex: AST-x64 gerekiyorsa aynı satır içi bloğu ekleyin ya da fail-closed bırakın. |

## 6. P2 — tipli parse ailesi (tasarım, uygulanacak)

**Çekirdek (tek kural kaynağı).**
`uxb_parse_num(const char* s, size_t n, int kind, int flags, uint64_t* bits) -> int` (native). FB ve JS aynasında aynı imza ve aynı durumlar.

| Girdi | Değerler |
|---|---|
| kind | 1=I8 2=U8 3=I16 4=U16 5=I32 6=U32 7=I64 8=U64 9=F32 10=F64; +16 = N varyantı (P3) |
| flags | bit0 = LAX (önek kipi; VAL ile aynı okuma) |

| Dönüş | Anlam |
|---|---|
| 0 | OK |
| 6101 | PARSE_EMPTY |
| 6102 | SYNTAX (katı kipte artık karakter; sondaki boşluk serbest) |
| 6103 | RANGE |

- Tamsayı hedefler F64'e uğramaz: ondalık rakamlar `u64` taşma denetimiyle toplanır. Radix yolu `UXBValTextEx`'in `bitsOut`'unu kullanır. Bu sayede `VALI64("9007199254740993")` tam değeri verir.
- Float hedef: VAL dilbilgisi + strtod.
- F32: `(float)` ile tek yuvarlama. Çift yuvarlamayı önlemek için ölçüm `tests/claude_val_ref`'te yapılmalı.

**Yüzey adları (alt çizgi yok):**
- `VALI8 VALU8 VALI16 VALU16 VALI32 VALU32 VALI64 VALU64 VALF32 VALF64`
- P3 ile ayrıca: `VALI8N` … `VALU64N`

**Çağrı biçimleri (K-B):**

| Biçim | Sonuç | Hata |
|---|---|---|
| `x = VALI32(s)` | I32 | P4 öncesi mevcut THROW yolu (`__ERR_*`), kod 61xx; P4 sonrası ERROR nesnesi |
| `ok = VALI32(s, r)` | BOOLEAN; `r` ByRef I32 | fırlatmaz |
| `ok = VALI32(s, r, e)` | BOOLEAN; `e` ByRef I32 = 0/61xx | fırlatmaz |
| `… , LAX)` son argüman | önek kipi | — |

**Desugar (parser):**
- `I32.Parse(s …)` → `CALL_EXPR VALI32(s …)`. Kural `TYPENAME.MEMBER`; lexer noktadan sonrasını zaten ad sayıyor.
- `VAL(OF I32, s …)` → aynı düğüm.

**Registry:**
- Dönüş tipi kind'a göre.
- argPolicy `STRING:1[,BYREF][,BYREF:I32][,LAX]`. Yeni politika sözcükleri `type_builtin_registry`'de doğrulanır.

**Motorlar:**

| Motor | Uygulama |
|---|---|
| x64 | `__uxb_rt_parse_num` çağrısı |
| AST / MIR | FB çekirdeği |
| JS | `uxbParseNum` |
| WASM | host id 39 (number4: handle, kind, flags, 0) |

- 2/3-arg biçimde ByRef dönüş, CPLEN iki-arg desenini izler. Sonuç bitleri ayrı bir dönüş yuvasına yazılır; S-227 hidden-slot kararı burada kullanılmaz.

**Test:**
- `tests/tip_p2_parse/`
- Her kind için sınır vektörleri: min, max, min-1, max+1, boş, "+", "-0", "0x", radix taşma, LAX.
- C referansı `uxb_val_ref.c`'ye kind kipi eklenir.

## 7. P3 — TipN (tasarım)

**Temsil (K-E, sentinel):**

| Tip | NaN | +INF | -INF |
|---|---|---|---|
| I*N | MIN | MAX | MIN+1 |
| U*N | MAX | MAX-1 | yok |

- Normal aralık bunların dışında kalan değerlerdir.
- Bellek, normal tiple aynı genişlikte. Gizli tahsis yok.

**Aritmetik (her işlem):**
1. Giriş sentinel ise sonuç IEEE kuralıyla seçilir.
2. Değilse geniş aritmetik yapılır; taşmada ±INF.
3. Bölmede: `0\0` → NaN, `x\0` → ±INF.

Ölçülen maliyet: I32N toplama ≈14 komut, I32 toplama 1 komut.

**Dönüşüm kuralları:**

| Yön | Kural |
|---|---|
| T + TN | → TN |
| TN → T | yalnız açık dönüşüm; sentinel → ERROR 6104 (K-F) |
| TN → F64 | örtük |
| T → TN | uç değer (sentinel aralığı) → uyarı + doygunluk |

**Uygulama sırası:**
1. `type_kinds` / `type_rules` (TYPE_I32N …)
2. lexer tip adları (`i8n` …)
3. semantic yükseltme tablosu
4. MIR: op metadata'sında N bayrağı
5. x64: satır içi denetim
6. JS / WASM: Number üzerinde aynı sentinel tablosu
7. AST / MIR yorumlayıcı

FFI kapısı: FFI'ye TN geçerken tek karşılaştırma; sentinel → ERROR.

## 8. P4 / P5 / P6 (tasarım başlıkları)

**P4 — ERROR**
- Mevcut 11 `__ERR_*` gizli değişkeni ERROR nesnesinin alanlarına eşlenir: `Code`, `Message`, `Line`, `Col`, `File`, `Source`, `Engine`, …
- `CATCH e AS ERROR` alanlara okuma erişimi verir.
- Tipli çoklu CATCH, kod aralığına göre seçer.
- WHEN yok (K-J).
- 61xx tablosu `src/common/uxb_error_codes.fbs` (yeni) içinde.

**P5 — CHECK**
- `CHECK … END CHECK` sözcüksel kapsamdır.
- Blok içindeki tamsayı aritmetiği taşma denetimli opcode'a iner (x64: `jo` → ERROR 6105).
- Blok dışında üretilen kod bugünküyle aynıdır (sıfır komut).

**P6 — adlandırma**
- `LISTNEW`, `DICTNEW`, `SETNEW` kanonik ad olur.
- Eski `LIST_NEW`, `DICT_NEW`, `SET_NEW`: bir sürüm uyarılı takma ad, sonra `IsDisabledUnderscoreCommand` ile ret. Bunlar `memory_exec` 2631, `semantic_undefined_call` 135 ve `parser_shared` 77'de geçiyor.
- `VALINT` silinir (registry Case 2, `parser_shared`, `semantic_undefined_call`).
- `BOOL` takma adı silinir; yalnız BOOLEAN kalır.
- `CASTPTR` bağlanır.
- `NONE` girer; NULL/NOTHING/NIL silinir.
- `ISNONE`, `ISANY`, `ISTYPE(x, T)`, `IS.T(x)` eklenir.
- FUNCPTR, DLLHANDLE ve ANY yüzeye çıkar; VARIANT, ANY'ye birleşir.
- SON_DİL §7 çelişkisi düzeltilir.

## 9. Codex için uygulama

```
cd <uxb kökü>
git apply --check ai_koordinasyon/gelen_yamalar/20261118_claude_tip/patches/01_P0_VAL_D1_D8.patch
git apply        ai_koordinasyon/gelen_yamalar/20261118_claude_tip/patches/01_P0_VAL_D1_D8.patch
(02, 03, 04 aynı biçimde, sırayla)
python tools/maintenance/uxb_wasm_value_runtime.py --check      # üretilmiş WASM = kaynak
python tools/js_runtime/generate_js_runtime_fbs.py --root .      # yeniden üret; git diff boş olmalı
```

Ardından:
- fbc64 1.10.1 tam derleme.
- `tests/val_taban_oneki`, `tests/tip_p1_nan_inf`, `tests/float_text`, `tests/numeric_model` testleri ve full72; altı motor.

`git apply --check` taban SHA uyuşmazlığında reddeder. Bu durumda dosya üzerine yazılmaz; 3 yollu birleştirme yapılır.
