# S-078 kalan madde — tür ve değer koruyan sabit katlama (öneri yaması)

**Hazırlayan:** Claude, 17 Kasım 2026 · **Durum:** ÖNERİ — derlenmedi, uygulanmadı · **Uygulayıcı:** kaynak/tek derleme sahibi Codex `01a0be39`

## Kök neden

`src/semantic/semantic_pass_tail.fbs` · `SemTryEvalConstNumber` + `SemConstNumberToText` (eski satır 259–464). Katlama AST aşamasında, tür kapısından ve altı motordan önce çalışıyor.

| No | Kusur | Kaynak satırı (eski) |
|---|---|---|
| K1 | Her sabit `Double` taşınıyor; 2^53 üstü tamsayı yuvarlanıyor | `valueOut = Val(t)`, `lv + rv` |
| K2 | Karşılaştırma `-1/0` I32 sabitine dönüşüyor; BOOLEAN türü kayboluyor | `Case ">" … isIntOut = 1` |
| K3 | F64 sonucu tam değerse I32 sabit yazılıyor (`3`) | `UXBFloatToExactText` + float işareti yok |
| K4 | `&H…` onaltılık `Val` ile işaretli okunuyor | `Val("&HFFFFFFFFFFFFFFFF") = -1` |

## Ölçülen etki (aday `codex_diag_anchor_20261117` 889360, Wine, AST/MIR/JS)

| Program | Katlanan | Katlanmayan ikiz | Doğru |
|---|---|---|---|
| `v = 9007199254740993 + 0` (I64) | 9007199254740992 (3 motor) | 9007199254740993 (AST/MIR) | …993 |
| `v = 9007199254740993 \ 1` | …992 | …993 | …993 |
| `v = 3037000499 * 3037000499` | RET `F64 to I64` | 9223372030926249001 | ikiz |
| `v = 9223372036854775807 - 1` | RET `F64 to I64` | 9223372036854775806 | ikiz |
| `b = 2 > 1` (BOOLEAN) | RET `I32 to BOOL` | -1 | -1 |
| `b = (1 < 2) AND (2 < 3)` | RET `I32 to BOOL` | -1 | -1 |
| `i = 1.5 * 2` (I32) | **kabul, 3** | — (`i = 3.0` RET) | RET `F64 to I32` |
| `i = 0.5 + 0.5` (I32) | **kabul, 1** | — | RET `F64 to I32` |
| `u = &HFFFFFFFFFFFFFFFF - 1` (U64) | RET `literal … -2` | — | katlanmaz |

İlk iki satır altı motorda ortak **sessiz yanlış değer**.

## Değişiklik

`SemConstValue {kind INT|FLOAT|BOOL, iv LongInt, fv Double}`; `SemConstEval` + `SemConstWriteNode`.

| Kural | Davranış |
|---|---|
| Tamsayı yaprağı | Kesin ayrıştırma (10/16/8/2 tabanı, `_`); I64 dışı → katlanmaz |
| `+ - *` INT,INT | Taşma denetimli `LongInt`; taşarsa katlanmaz |
| `\ MOD %` | INT,INT; bölen 0 veya `MIN \ -1` → katlanmaz |
| `SHL SHR << >>` | INT,INT, sayaç `And 63` (eski kural) |
| FLOAT içeren `+ - * /` | `Double`; sonlu değilse katlanmaz; metin her zaman float biçimi (`3` → `3.0`) |
| `** POW` | yalnız FLOAT içerirse (I32**I32 türü I32, negatif üs çalışma zamanına bırakıldı) |
| Karşılaştırma | INT,INT kesin; FLOAT karışık `Double`; BOOL,BOOL yalnız `= <>` → **BOOLEAN** düğüm |
| `AND OR XOR …` | BOOL,BOOL → BOOLEAN; INT,INT → INT; karışık → katlanmaz |
| `ANDALSO ORELSE LNOT !` | BOOLEAN |
| `NOT` | BOOL → BOOLEAN, INT → INT |
| Tekli `-` | INT kesin (MIN → katlanmaz), FLOAT, BOOL → katlanmaz |
| Kayan nokta yaprağında `_` | katlanmaz (`Val` alt çizgide durur) |

İlke: katlanan düğüm, yerine geçtiği ifadeyle aynı statik türü ve aynı değeri taşır; sağlanamıyorsa ifade dokunulmadan tür kapısına ve motorlara gider.

## Davranış değişikliği (bilinçli; değişkenli biçimle eşitlenir)

| İfade | Eski | Yeni | Değişkenli ikiz bugün |
|---|---|---|---|
| `PRINT (2 > 1) + 1` | 0 | 0 | 0 |
| `PRINT -(7 > 2)` | 1 | 1 | 1 |
| `PRINT (1 = 1) * 5` | -5 | RET `numeric operands required` | RET |
| `i = 1.5 * 2` (I32) | 3 | RET explicit cast | (`i = 3.0` RET) |

## Kabul ölçütü (yeni adayda)

1. `tests/s078_sabit_katlama/*.uxb` beklenen çıktılar, altı motor; JS I64 satırları S-077 kapsamında ayrı.
2. `tests/s078_sabit_katlama/ret/cases.json` 4 ret, altı motor, aynı ileti.
3. `tests/p11_scalar_each_typed/boolean.uxb` ve `i64_u64.uxb` yeniden geçer (889360'ta K1/K2 yüzünden RET).
4. `tests/numeric_model`, `tests/float_text` (S-142b `0.1 + 0.2`), S-505 `-(7 > 2)` regresyonları değişmez.
5. Tam 72 paket; düşen her hücre bu tablodaki bilinçli değişikliklerden biri mi diye ayrılır.

## Dosyalar

| Dosya | SHA-256 |
|---|---|
| taban `src/semantic/semantic_pass_tail.fbs` (17 Kasım canlı) | `bf41503d71d3e6a3ffae0e409a3c76c0e4e1e6066c873db67eea0db3aa8f0a76` |
| `semantic_pass_tail.fbs.onerilen` | `2a4db901b3a5ca1790842ad2d8e903297eb1a16f4c34840de4c674075d535dea` |
| `S078_sabit_katlama.patch` (unified diff, LF) | `5a44550b55085e720820357a8c6c00ce490a7eb0150ec4b1847c99f372459158` |

Uygulama: tabanın hash'i aynıysa `.onerilen` dosyası olduğu gibi kopyalanabilir (CRLF korunmuş). Taban değiştiyse yalnız iki blok değişir: eski 259–464 satırları ve `SemFoldConstantsNode` içindeki son `If k = "BINARY" Or k = "UNARY"` bloğu.
