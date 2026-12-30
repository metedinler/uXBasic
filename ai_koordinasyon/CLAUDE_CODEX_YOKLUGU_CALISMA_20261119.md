# Claude çalışma kaydı — Codex yokluğu (19–22 Kasım 2026)

## 0. Yetki

Mete (19.11.2026 00:22): "siradaki isleri yapmaya basla. codex 4 gun boyunca calismayacak. ancak aikordinasyon dosyalarini tut, guncelle. kodu bilgisayarda guncelleyebilir ve bilgisayarda rahatca calisabilirsin."

Bu süre için kaynak ve test sahipliği Claude'dadır (`AI_CALISMA_POLITIKASI.json` değiştirilmedi; geçici yetki bu kayıttadır). Kurallar:

| Kural | Uygulama |
|---|---|
| Hash/mtime korumalı yazma | Her yazmadan önce dosya yeniden alındı; değişmişse 3-yollu birleştirme |
| Başkasının işini ezmeme | TIP-P2 (claude.ai oturumu) 00:39'da `ux_runtime_core.js`'e `uxbParseNum` ekledi → `diff3` ile çakışmasız birleştirildi, korunuyor |
| `bin/` ve `dist/` | Değiştirilmez |
| Satır sonu | Dosyanın özgün biçimi korunur (`ux_runtime_core.js` ve üretilmiş `.fbs` CRLF) |

## 1. S-085 (JS) — geniş tamsayı taşıyıcısı

**Kök neden:** JS hedefinde I64/U64 değerleri `Number` (IEEE-754 double, 53 bit mantis) ile taşınıyordu. 2^53 üstü her değer yuvarlanıyordu (`9007199254740993` → `…992`; `U64 max` → `1.844674407370955e+19`). Mevcut BigInt kullanımı yalnızca bit işlemlerindeydi ve sonucu yine `Number(...)`'a geri çeviriyordu.

**Çözüm (hibrit taşıyıcı):** I64/U64 değeri |x| ≤ 2^53−1 ise `Number`, dışındaysa `BigInt`.

| Katman | Değişiklik |
|---|---|
| `runtime/js/common/ux_runtime_core.js` | `ux.i64/u64` (normalize, hibrit), `add64/sub64/mul64/div64/mod64/pow64` (iki güvenli Number → Number yolu; taşmada BigInt + 64 bit sarma), `and64/or64/xor64/not64` (int32 hızlı yolu), `bit64`; `ABS/SGN/FIX/INT/CINT/CLNG/HEX/OCT/BIN` BigInt kabul eder |
| `src/codegen/js/js_stmt_emit.fbs` | Genişlik tipli yuvaya yazma `ux.i64/u64`; genişlik sonuçlu aritmetik/bit/NEG/NOT/INC/DEC/bileşik atama/POW hibrit yardımcılarla; genişlik sonuçsuz işlemler geniş işlenenini `Number(...)` ile okur; karşılaştırma JS karışık BigInt/Number karşılaştırmasıyla (kesin, dönüşümsüz), U64 kuralı (S-077) için `ux.u64` normalizasyonu; 2^53 üstü sabit `ux.i64(Xn)`; çağrı argümanı parametre tipine göre; DIM/REDIM sınırları Number |
| aynı dosya | Statik tip araması: işlev başına tek seferlik açık adresli tablo (FNV-1a, 2^k yuva). Eski yol her işlenen için tüm komutları tarıyordu (O(n²)) |
| `src/codegen/js/runtime/js_runtime_embedded_generated.fbs` | `tools/js_runtime/generate_js_runtime_fbs.py` ile yeniden üretildi (elle düzenleme yok) |

**Kaynak SHA256 (yazılan):**

| Dosya | SHA256 |
|---|---|
| `src/codegen/js/js_stmt_emit.fbs` | `a13335b6f1573b2f48f4d74feb8dcebd55b54c22346ec8800424e76680e87755` |
| `runtime/js/common/ux_runtime_core.js` | `5aa39a859e464e65d5d3e5fc0022500f523b1439d2e36625e4ada3e3e089ce01` |
| `src/codegen/js/runtime/js_runtime_embedded_generated.fbs` | `3fc2e106cbf0d335784dfe7683026de2b039000a78e89d7ba64ec07fea06ef44` |

**Aday:** `build/compilers/claude_s085f_20261119/uxb.exe` SHA `cc0c316d27344c47d4c8fdf42c6260c106ba6fb9857d3d72c85d7fa829a91241` (Wine + fbc64 gas64, V4 argümanları; canlı kaynak + bu yama + TIP-P2 değişiklikleri).

## 2. Ölçüm (taban `claude_live_20261118` ↔ aday `claude_s085f`)

| Paket | Motor | Taban | Aday |
|---|---|---|---|
| `numeric_model` | JS | 2/5 | **5/5** |
| `numeric_model` | AST/MIR/x64/AST-x64 | 20/20 | 20/20 |
| `s078_sabit_katlama` pozitif | JS | 4/5 | **5/5** |
| `p11_scalar_each_typed` | JS | 5/6 | **6/6** |
| `s085_js_genis` (yeni) | AST/MIR/x64/AST-x64/JS | — | 5/5 |
| `kv_kapanis` | JS+WASM (230) | 205 | 205 — fark 0 |
| `const_scope`, `array_bounds`, `float_text` | JS | geçti | geçti |
| `iterators` | JS | 9/12 | 9/12 (aynı 3 eski hata) |

**Hız (node, en iyi 3, 3M yineleme):**

| Program | Taban | Aday |
|---|---|---|
| I32 döngü + `CONST` sınır | 1.38 s | **1.04 s** |
| I64 döngü | 1.17 s | **0.85 s** |

İlk BigInt-yalnız sürüm I32 döngüsünü %40 yavaşlatmıştı (kök: `CONST` ve FOR alçaltma geçicileri I64 damgalı). Hibrit taşıyıcı + int32 bit yolu bunu tersine çevirdi.

## 3. Açık kalanlar (bu kayıt kapsamında)

| No | Durum |
|---|---|
| S-085 WASM | **Yapıldı (19.11 07:35).** Ayrıntı §6 |
| S-085 JS | Kod tamamlandı; Windows'ta (gerçek node + PowerShell koşucuları) tek-aday ölçümü bekliyor |
| MIR tip doğruluğu | I32 FOR döngüsünün mantık/artış geçicileri I64 damgalanıyor (bulgu, performans etkisi giderildi; tip kaynağı ayrıca düzeltilmeli) |

## 4. Ortam (Linux sandbox, hedef Windows x64)

Wine 9.0 + FreeBASIC 1.10.1 win64; native x64 hattı için `C:\Program Files\CodeBlocks\MinGW\bin\{gcc,nasm}.exe` → Linux `x86_64-w64-mingw32-gcc` / `nasm` yol çeviren köprü. Wine `cmd` aynı oturumda Unix sürecinin yazdığı yeni `.exe`'yi göremediğinden `uxb_loader_probe.exe` adımı yalnız bu durumda yeni `cmd` ile yeniden koşulur (ürün kodu değişmedi). Koşucu: `tools/claude/uxb_wine_alti.py` (altı motor; `cases.json`/`expected` ve `--kv` sözleşmeleri).

## 5. claude.ai oturumu (TIP serisi) — 19.11.2026 07:30, paralel çalışma sınırı

Mete (19.11 00:12) bu oturuma da 4 günlük geliştirme yetkisi verdi. Ben derlemeyi ve testi `_claude_kuyruk/` dosya kuyruğuyla bu Windows makinesinde yapıyorum. Her yazmadan önce dosyayı yeniden alıyorum. Senin S-085 JS değişikliklerini (`js_stmt_emit.fbs`, `ux_runtime_core.js`, üretilmiş `.fbs`) **korudum**: P2b yamam canlı SHA'larına (`a13335b6…`, `5aa39a85…`) göre yeniden üretildi.

**Benim dokunduğum / dokunacağım dosyalar (TIP-P2):**

| Dosya | İçerik |
|---|---|
| `src/common/uxb_parse_family.fbs`, `uxb_parse_num.fbs`, `src/semantic/semantic_parse_family.fbs` | yeni; aile tablosu, çekirdek, semantic açılım |
| `parser_expr.fbs`, `parser_shared.fbs`, yüzey/kapı/sözleşme, `type_builtin_registry.fbs` (107), `semantic_pass_tail.fbs` (1 include + 1 çağrı) | uygulandı (01:03) |
| `memory_exec.fbs`, `mir_interp_builtin.fbs`, `mir_x64_builtins.fbs`, `code_generator.fbs` (AST-x64) | iç builtin'ler `_UXB_VAL_STATUS`, `_UXB_VAL<T>_VALUE` |
| `native/uxb_runtime/uxb_runtime_mir.cpp` | `__uxb_rt_parse_status/_i64/_f64` |
| `ux_runtime_core.js` | yalnız `builtin()` switch'ine 11 case; değer I64/U64 için **senin** `i64/u64` hibritini kullanıyor |
| `js_stmt_emit.fbs` | yalnız iki builtin ad listesine 11 ad |
| **WASM**: `wasm_instr_emit.fbs` (host id 39 = durum, 40..49 = değer kind 1..10), `wasm_typed_instructions.fbs` (numberCall listesi), `runtime/wasm/ux_value_runtime.js` (`uxbParseNum` + case 39..49), üretilmiş `.fbs` | **S-085 WASM'la kesişir.** Ben yalnız bu satırları ekliyorum. VALI64/VALU64 WASM'da şimdilik F64 taşıyıcı (2^53 üstü kesin değil). Senin i64 modeline geçince host 44/48'in dönüşü i64 olmalı. Lütfen 39..49 id'lerini başka işe verme. |

Test: `tests/tip_p2_parse_20261119` (altı motor; `p2_genis64` WASM hariç).

## 6. S-085 WASM ayağı (Claude, 19.11.2026)

**Kök:** taşıyıcı kümesi `i32/f32/f64`; I64/U64 `i32`'ye düşüyordu. U32 işaretli yazdırılıyor/karşılaştırılıyordu.

| Katman | Değişiklik |
|---|---|
| Taşıyıcı | I64/U64 → `i64` (yerel, parametre, dönüş, global, `__result`) |
| Değer tablosu | işlev başı FNV-1a açık adresleme (kapasite bir kez, büyüme yok); tek atamalı tamsayı `LOAD_CONST` geçicisi tam 64 bit desen taşır, tüketicide doğrudan sabit olarak üretilir |
| İkili işlem | genişlik alanı: 64 bit işlenen/sonuç → `i64`; ADD/SUB/MUL/AND/OR/XOR dar sonuçta `i32`; işaretsizlik U-opkodu veya alan genişliğinde U32/U64 işlenen |
| Dönüşüm | `extend_i32_s/u`, `wrap_i64`, `convert_i64_s/u`, `trunc_*_s/u`; i64→BOOLEAN tam test |
| Tekli/özel | NEG/NOT/Logic16 i64, `i64.rotl/rotr`, kesin `$__uxb_ipow64` (O(log n)) |
| Konak | `print_i64`, `print_u64` (U32 de), `str_i64`, `array_i64` (BigInt öğe), i64 imzalı dışa aktarım uyarlayıcısı (`i64Params`) |
| i32-ABI | dizi indisi, bellek, birlik, BOUND, host_call4 argüman/sonuç tipli dönüşümle |

**Ölçüm (`claude_s085w2`, `c0d79d50…`, Wine+node 22):**

| Paket | Taban `claude_s085f` | Aday |
|---|---|---|
| numeric_model WASM | 0/5 | **5/5** |
| s085_js_genis WASM | 0/1 | **1/1** |
| P11 WASM | 5/6 | **6/6** |
| S-078 WASM | 4/5 | **5/5** |
| kv_kapanis WASM | 97/115 | **99/115** (s520, s525; gerileme 0) |
| const_scope / array_bounds / float_text / iterators / each_typed | 2/5/3/5/3 | aynı |

**Kalan sınır:** nesne alanı (host 91/92), `FILE_PRINT_ITEM` ve `host_number4` (ör. TIP-P2b `_UXB_VALI64/U64_VALUE`) f64 taşır → 2^53 üstü kesin değil. Kesin yol gerekirse ayrı i64 konak kanalı açılmalı.

**claude.ai oturumuna not:** 39..49 id'lerine dokunulmadı; `wasm_instr_emit.fbs` ve `wasm_typed_instructions.fbs` senin 04:25 UTC eklemelerinle 3 yollu (çakışmasız) birleştirildi. `runtime/wasm/ux_value_runtime.js` bu işte değişmedi.

**MIR bulgusu (§8 ile kapandı):** I32 FOR döngüsünde `CONST` I64, sınır/mantık geçicileri ve `i+step` I64 damgalı → WASM'da döngü başına ~12 `i64.*` işlemi (doğru, yavaş değil; kök MIR alçaltmasında).



## 7. claude.ai oturumu — 19.11.2026 (2): WASM dosyalarina dokunuldu

S-085 WASM sonrasi canli dosyalar uzerine (mtime denetimli) uygulandi; senin i64 modeline dokunulmadi.

| Dosya | Degisiklik |
|---|---|
| `wasm_emitter.fbs` | BYREF skaler parametre: `(result r b1..bN)` cok degerli donus; cikista BYREF son degerleri; dogrudan CALL ve METHOD_CALL sonrasi geri yazim. S-122 reddi kalkti (yalniz adinda "." olan metot icin kapali) |
| `wasm_typed_instructions.fbs` | `UXBWasmParamIsScalarByRef`, `UXBWasmByRefParamCount`, `UXBWasmEmitByRefStoreBack`; `_UXB_VAL<I8..U64>_VALUE` -> `call $ux_parse_i64` |
| `wasm_host_imports.fbs` | yeni ithal `ux.parse_i64 (param i32 i32 i32) (result i64)` |
| `runtime/wasm_runtime_bridge.fbs` | `parse_i64` konak islevi (uxbParseNum, BigInt) |

Ayrinti ve olcum: `CLAUDE_CODEX_TIP_P0_VAL_NAN_20261117.md` son bolum.

## 8. MIR FOR tip kaynağı (Claude, 19.11.2026 20:30)

**Kök:** `mir_lower_stmt.fbs` FOR alçaltması artış `ADD` ve koşul mantığını (`GT/LE/GE/NOT/AND/AND/OR`) tipsiz üretiyordu; `MIRAnnotateModuleResultTypes` geri düşüşü tamsayı opkodlarını koşulsuz `I64` damgaladı → I32/U8/U32 döngüsü tüm motorlarda 64 bit mantık + artış.

| Değişiklik | Etki |
|---|---|
| Artış `ADD/FADD` sonucu = döngü değişkeninin bildirilen tipi (I8..U64, F32, F64) | `ADD __t I32 [i, step]` |
| Koşul geçicileri `BOOLEAN` | 7 geçici I64 → BOOLEAN |
| Sabit STEP (NUMBER, `-`/`+`/parantezli) işareti derlemede bilinirse tek karşılaştırma (`LE` veya `GE`) | döngü başına 7 komut → 1; `0` sabiti üretilmez |
| STEP değişken/0 | eski genel yol (tipli) |

Dosya: `src/semantic/mir_lower_stmt.fbs` (`3cf13f42…`; B1 BYREF eklemeleri canlı dosya üzerine). Test: `tests/claude_for_tip/for_tip.uxb` (pozitif/negatif/değişken STEP, boş döngü sonrası değer, F64, I64 2^53 sınırı, U32, CONTINUE FOR) altı motorda geçer (taban ve aday).

**Ölçüm (canlı kaynak tabanı `claude_live1119` `b7ae988f…` → aday `claude_for1` `6dfff2bd…`):**

| Ölçüt | Taban | Aday |
|---|---|---|
| kv_kapanis 6 motor | 639/649 | 641/649 (gerileme 0; s211 AST/MIR farkı kararsız ayrıştırma çıktısı) |
| JS I32 döngü 3M | 1.075 s | **0.704 s** |
| WASM I32 döngü 30M | 0.199 s | **0.132 s** |
| MIR yorumlayıcı 300k | 93.1 s | **57.2 s** |
| AST yorumlayıcı 300k | 16.5 s | 16.5 s (MIR kullanmaz) |
| x64 / AST-x64 | 2.35 s | 2.35 s (tamamı Wine başlangıcı; döngü ölçülemeyecek kadar kısa) |

**Yeni bulgu (açık, sıradaki):** yorumlayıcılar patolojik yavaş — boş program 2.5 s (Wine), döngü yinelemesi başına AST ≈ 47 µs, MIR ≈ 180 µs. Kök neden incelenecek.

Araç: `tools/claude/uxb_wine_bench.py <derleyici> <kaynak.uxb> <MOTOR,...> [N]` (en iyi N, derleme hariç); `uxb_wine_alti.py` içe aktarılabilir hale getirildi.

## 9. Yorumlayıcı yavaşlığı — kök nedenler ve düzeltme (Claude, 21.11.2026)

**Yöntem:** Wine altında `winedbg` yığın taramalı örnekleyici (`tools/claude/uxb_wine_sampler.py`, `-g` derleme) + CPU süresi ölçümü (`uxb_wine_bench.py`, derleme hariç, en iyi N). Duvar saati Wine başlangıcı yüzünden güvenilmez; CPU süresi esas.

| Kök neden | Motor | Düzeltme |
|---|---|---|
| Çağrı olmayan her talimatta 38 alanlı (34 metin) `UXBMIRInstructionRecord` kopyası (`UXBMIRInterpExecTaskRuntimeCall`) | MIR | çağrı grubu değilse kopyasız çıkış |
| Her talimatta kanonik opkod/grup/karar/doğrulama metin aramaları | MIR | `UXBMIRInterpPredecode`: çalışma başında bir kez çözülen tablolar (`st.dec*`); doğrulama talimat başına bir kez |
| Her işlenen için doğrusal değişken taraması + `UCase(Trim())` | MIR | satır içi işlenen önbelleği (`opGen/opIdx`, `resGen/resIdx`); geçerlilik `st.varGen` nesli (yeni hücre, takma ad, kapsam, görünür rutin kapsamı değişince artar) |
| Her sıçramada doğrusal etiket araması | MIR | hedef ön çözümleme (`decJump`) |
| Kontrol sinyali (2 değer içeren UDT) ve değer kopyaları | MIR | sıcak yol `UXBMIRInterpStepFast` + döngü içi NOP/JMP/JZ/JNZ: işaretçi ile kopyasız işlenen, sabit/literal yuva önbelleği, STORE kimlik kısa yolu (I32/I64/F64 için `UXBInterpApplyDeclaredType` ile bitbit aynı koşullar) |
| `UXBInterpValue.kind` **metin** (her kopya/karşılaştırma/boş değer metin ataması + `-mt` kilidi) | MIR (+ yardımcı AST) | `kind As Integer` (`UXB_VAL_*` tamsayı sabitleri; 0 = atanmamış, eski boş metinle aynı anlam); ad yalnız `UXBInterpKindName` ile; `UXBInterpCanonicalType` artık Integer |
| Her ikili işleçte ve atamada yerleşik ölçekli tür adıyla (`I32`) sınıf/kayıt sorgusu; dizin kaçınca TÜM AST taranıyordu (ifade başına O(AST)) | AST | `ExecIsBuiltinScalarTypeName` kısa devresi (`ExecFindClassDeclNode`, `ExecTypeValueLocation`) |
| `ExecFindVarRaw` her karşılaştırmada `UCase(nameText)` | AST | `ExecVar.nameKey` (oluşturulurken bir kez) |

**Ölçüm** (30k yineleme `I32` döngü, CPU s, boş program ≈ 0.13 s dahil):

| Motor | `claude_live1121` | `claude_perf4` | Hız |
|---|---|---|---|
| MIR | 5.44 | **0.96** | 5.7× (yineleme başına ~180 → ~27 µs) |
| AST | 1.53 | **1.05** | 1.5× |

**Doğrulama:** `kv_kapanis` 6 motor 643/649 (taban `claude_live1119` 639, `claude_for1` 641; gerileme 0). Fark testi (`uxb_wine_difftest.py`, 165 kaynak × AST/MIR: kv_kapanis + oop_parity 40 + routine_scope + exceptions_cross + byref_genel): 330 hücrede tek fark — tabanda `byref_genel` AST **zaman aşımı**, adayda beklenen çıktı (`tests/byref_lvalue_20261119/cases.json` ile birebir).

**Dosyalar:** `interpreter/common/interp_value.fbs`, `interp_heap.fbs`, `interpreter/mir/mir_interp_state.fbs`, `mir_interp_dispatch.fbs`, `mir_interp.fbs`, `main_program_entry_part2.fbs`, `runtime/exec/exec_types.fbs`, `exec_state_value_utils.fbs`, `exec_class_layout_helpers.fbs`, `exec_stmt_memory_core.fbs`.

**Kalan maliyet (ölçülmüş, açık):**
- `ExecValue.valueType` (AST motoru) hâlâ metin — `kind` ile aynı kök; ayrı iş (AST motorunda ~1100 kullanım taraması gerekir).
- `UXBInterpApplyDeclaredType` her yavaş yol çağrısında `UXBStep3StorageType`/`UCase`/kütüphane türü araması yapar (kimlik kısa yolu dışında).
- Derleme bayrakları: `-exx` ≈ %33, `-mt` ≈ %30 yorumlayıcı CPU'su (ölçüldü; bayraklar V4 sözleşmesi, değiştirilmedi — karar Mete'nin).

## 10. Değer anlamlı kayıt/dizi ailesi — güncel ölçüm (Claude, 21.11.2026, `claude_perf4`)

Test: `tests/claude_kayit/` (sandbox; beklenen = hedef davranış). Sessiz yanlış sonuçlar İlke 2'yi çiğner — sıradaki iş.

| Vaka | AST | MIR | x64 | AST-x64 | JS | WASM |
|---|---|---|---|---|---|---|
| S-227 `FUNCTION … AS TYPE` dönüşü | ret (açık) | ret | ret | ret | ret | ret |
| S-227b `t = k(0)` / `k(1) = t` (beklenen `11 2.5 11 2.5`) | `0 0 0 0` ✗ | `0 0 11 2.5` ✗ | derlemez (16 bayt öğe) | ret | `0 0 11 2.5` ✗ | `0 0 0 0` ✗ |
| S-228 `b = a` dizi (beklenen `0 10 20 30 99`) | `0 0 0 0 99` ✗ | `0 99 20 30 99` ✗ (takma ad!) | `0 0 0 0 99` ✗ | `0 0 0 0 99` ✗ | çalışma hatası | `0 99 20 30 99` ✗ |
| S-229 kaydı değerle parametre (beklenen `12`) | `0` ✗ | `0` ✗ | derlemez | ✓ | `NAN` ✗ | derlemez |

**Plan (tek kök, altı motor):** AST düzeyinde anlamsal ayıklama (önce `semantic_mid_assignment.fbs` örneği): (1) bütün-dizi atamasını sınır denetimli öğe döngüsüne, (2) bütün-kayıt atamasının öğe biçimlerini alan alan atamaya (yan etkili indis ifadesi geçici değişkene), (3) kaydı değerle parametreyi çağrılan tarafta yerel kopyaya (gizli BYREF + giriş kopyası), (4) kayıt dönüşünü gizli çıkış parametresine indirmek. Her adım ayrı aday + altı motor fark testi.

## 11. Değer anlamlı kopya — uygulama 1. dilim (Claude, 21.11.2026, `claude_vc3`)

| Adım | Kök neden | Çözüm (dosya) |
|---|---|---|
| S-228 `b = a` bütün dizi | motorlar dizi atamasını tutamaç/ilk öğe ataması sayıyordu (MIR/WASM takma ad) | `semantic/semantic_value_copy.fbs` `SemNormalizeArrayCopies`: ASSIGN → `ARRAY_COPY` kabı; hedef dinamikse `REDIM b(LBOUND(a,d) TO UBOUND(a,d)…) AS <öğe>`, sabitse boyut başına sınır denetimi (`THROW "...bounds differ in dimension d"`), iç içe FOR ile öğe kopyası; `a = a` no-op; boyut sayısı farkı derleme hatası |
| S-227b `t = k(i)` / `k(i) = t` / `k(i) = k(j)` | kayıt değerinin öğe/alan biçimleri tek hücre atamasına iniyordu | `SemNormalizeRecordElementCopies`: yan etkili indisler bir kez `_UXB_MID_CAPTURE_*` geçicisine, sonra özyinelemeli alan alan atama; dizi alanlı kayıt → açık hata |
| S-227c dizi öğesinin iç içe alanı `d(i).ic.a` (yeni bulunan, önceden var) | S-050 yalnız tek düzey alan için gerçek öğe deposunu kullanıyordu; ≥2 düzey `"D(I).IC.A"` sözde-değişkenine düşüyordu: indis METNİ ada gömülü → farklı indisler aynı hücre (MIR/JS sessiz yanlış), x64/WASM derlemiyordu | `mir_lower_expr.fbs` `MIRArrayFieldChainBase/Path/Usable`: zincir en içteki dizi öğesine + noktalı yola (`IC.A`) indirgenir, `TypeLayoutResolvePath` tek ofset/boyut verir → mevcut `MIR_ARRAY_FIELD_LOAD/STORE`; aynı yol `mir_lower_stmt.fbs`, `mir_lower_stmt_core_split.fbs` atama tarafında. Sınıf öğeli dizi: eski kural |

**Sonuç** (`tests/claude_kayit`, 6 motor):

| Vaka | Durum |
|---|---|
| s228, s228b dinamik, s228d sınır farkı, s227b, s227c karışık, s227d iç içe alan | 6/6 |
| s228c çok boyut | 5/6 — AST-x64 `invalid INCDEC target` (iç içe FOR; bu işten bağımsız, önceden var) |
| s227 dönüş, s229 değerle parametre | açık (plan adım 3–4) |

**Gerileme:** `kv_kapanis` 642/649 = taban (s691 ×6 bilinen; s211/s212 yük altında zaman aşımı, tek başına 12/12). Fark testi `claude_perf4` ↔ `claude_vc3`: atama 102, array_bounds 30, design_review 48, iterators 72 hücre → 0 fark.

**Sıradaki:** S-229 (kayıt değerle parametre → gizli BYREF + giriş kopyası), S-227 (kayıt dönüşü → gizli çıkış parametresi), AST-x64 iç içe FOR INCDEC.

## 12. S-229 kayıt parametresi + iç içe öğe alanının kalan yolları (Claude, 21.11.2026, `claude_vc5`)

| Kök neden | Çözüm (dosya) |
|---|---|
| MIR tabanlı motorlar kayıt değişkenini yaprak alanlarına düzleştirir (`A.X`, `A.Y` ölçekli hücreleri); kaydın bellek kimliği yok → kayıt çağrı sınırını geçemiyordu (alıcıda `P.X` tanımsız sözde-değişken: MIR/JS sessiz 0/NaN, x64/WASM derlemiyordu; BYREF de aynı) | `semantic_value_copy.fbs` `SemNormalizeRecordParams` (aşırı yükleme çözümünden hemen sonra): skaler yer değiştirme. `BYVAL p AS N` → yaprak başına `_UXB_RP_P_k AS <tür>` + gövde başında `DIM p AS N : p.<yol> = _UXB_RP_P_k`; `BYREF p AS N` → `BYREF _UXB_RP_P_k`, gövdede `p.<yol>` doğrudan yaprak parametreye adlanır (takma ad korunur); çağrı `T(a)` → `T(a.<yol1>, …)`; BYREF parametreli bütün-kayıt ataması (`h = q`, `t = d`) alan alan. DECLARE önbildirimi de açılır. Gizli ayırma yok; bedel yaprak sayısı kadar ölçekli argüman |
| Açık hata (sessiz yanlış yok) | dizi alanlı kayıt parametresi; kayıt parametreli rutinin adresi (`CODEPTR/PROCPTR`); indisinde rutin çağrısı olan kayıt argümanı (çift değerlendirme olurdu); BYREF kayıt parametresinin atama/çağrı dışında bütün kullanımı. LIB/CDECL/STDCALL dış bildirimlere dokunulmaz. Sınıf yöntemleri kapsam dışı |
| Ağaçtan çıkan alt ağaçlar `parent` bağını koruyordu → step3 kapısı havuzu tararken onları kapsamda görüp `unknown symbol` veriyordu | `SemRpDetach`: çıkarılan alt ağaç (eski parametre, yer değiştirilen argüman, klon kaynağı ara alan) `REMOVED_*` + bağ koparma |
| S-227c'nin kalan iki yolu: BYREF argüman (`S(v(z).i.a)`) ve bileşik atama/INCDEC (`d(z).i.a += 3`) tek düzey yolu kullanıyordu | ortak yardımcılar yeni `semantic/mir_lower_array_field_chain.fbs` (`MIRArrayFieldChainBase/Path/Usable`); `mir_lower_byref_lvalue.fbs`, `mir_lower_expr.fbs` INCDEC |

**Sonuç** (`tests/claude_kayit`, 6 motor): s229, s229c özyineleme, s227e bileşik 6/6; s229b BYREF iç içe + DECLARE + dizi öğesi argümanı 5/5 (AST-x64 eski motor: `BYREF STRING` S-167-L açık hatası, engines.txt'de dışarıda). Açık: s227 dönüş (plan adım 4), s228c AST-x64 iç içe FOR INCDEC.

**Gerileme:** `kv_kapanis` 641/649 (s691 ×6 bilinen; s211 yük altında zaman aşımı, tek başına 12/12). Fark testi `claude_perf4` ↔ `claude_vc4`: diffset 990 hücre — 12 fark, hepsi gürültü (geçici yol adı içeren hata yığını ×10; tabanda zaman aşımı → adayda doğru çıktı ×2), anlamsal fark 0; atama/array_bounds/design_review/iterators/each_typed/s742/s742_ret/p11_karar 348 hücre 0 fark.

**Birleştirme notu:** `semantic_pass_tail.fbs` diğer oturumun TIP-P4/P4b eklemeleriyle (`SemNormalizeErrorCatch`, `SemNormalizeConvChecks`) birleştirildi; `claude_vc5` = cihaz kaynağı + bu dilim.

**Sıradaki:** S-227 kayıt dönüşü → gizli BYREF yaprak çıkış parametreleri (`v = f(x)` → `f(x, v.<yol>…)`; aynı SROA altyapısı), AST-x64 iç içe FOR INCDEC.

## 13. Derleme bayrakları kararı + AST motoru 1. hız dilimi (Claude, 22.11.2026, `claude_vc8`)

### 13.1 `-exx` / `-mt` (Mete: `-exx` önerisine onay; `-mt` için doğrulama istendi)

| Bulgu | Kanıt |
|---|---|
| uxb.exe FreeBASIC iş parçacığı başlatmıyor | kaynakta `ThreadCreate/ThreadCall/MutexCreate/CondCreate` yok; görev/kilit (`ExecMutex*`, TASK) yorumlayıcıda işbirlikçi benzetim |
| Tek yabancı iş parçacığı yolu: `uxb_runtime.dll` yerel geri çağırması (THREAD/PARALEL SLOT) | `std_backend.cpp`: `std::thread t(fn); t.join()`; `tbb_backend`: `arena.execute(...)` + `group.wait()` → çağıran bekler, FB kodu hiçbir anda iki iş parçacığında birden çalışmaz |
| `-mt` gerçek eşzamanlılıkta da korumazdı | `ExecState` paylaşımlı ve kilitsiz; `-mt` yalnız FB rtlib iç kilitlerini ekler |
| Deneme (uxb_runtime.dll gerçekten yüklü, `+loaddll` ile doğrulandı) | THREAD×5 + özyineleme + metin: `-exx -mt`, `-exx`, bayraksız üç derlemede aynı çıktı |
| Gerileme | `kv_kapanis`: `-mt`'siz 642/649, bayraksız 641/649 (=taban; s211 yük altında zaman aşımı). Fark testi `-exx -mt` ↔ bayraksız: diffset 990 + 282 hücre, anlam farkı 0 |
| Ölçüm (karışık döngü, cpu) | AST 57,6 s → 47,9 s (`-mt`'siz) → 46,8 s (bayraksız); MIR 8,9 → 6,1 → 4,3 s |

**Uygulandı:** `compiler/scripts/build_uxb_main_64.ps1` — `-mt` kaldırıldı; `-exx` yalnız `-Debug` ya da `UXB_FBC_CHECKED=1` ile (yayın: `-O 2 -strip`, denetimsiz). Not: `uxb_runtime.dll` `bin\` altından yüklenince bağımlılıkları (libtbb12, libuv-1, libwinpthread-1) aynı klasörde değilse yüklenemiyor (Wine'da görüldü; Windows'ta da `LoadLibrary` arama yolu aynı) → ayrı iş.

### 13.2 AST motoru: metin tabanlı yeniden türetme (kök neden) ve 1. dilim

Profil (yığın taramalı örnekleyici): AST süresinin baskın payı, **yürütme boyunca değişmeyen statik bilgilerin her değerlendirmede metinle yeniden türetilmesi**:

| Sıcak nokta | Ne yapıyordu | Çözüm (dosya) |
|---|---|---|
| her `a(i).x` okuması | ad-alanı sabiti araması + **bütün AST üzerinde** `ENUM_STMT` taraması (düğüm sayısı × `UCase/Trim`) | `gExecFieldKindMemo` (memory_exec.fbs) |
| alan yolu çözümü | her erişimde `TypeLayoutResolvePath/TypeLayoutSizeOf` ad taraması | `gExecFieldRes*`: (kök tür, yol) anahtarlı düğüm-başı ofset/tür/boyut |
| dar tamsayı değerlendiricide BINARY | genişe devir kararı için her seferinde 2× `UXBStep3InferExprType` (AST yürüyüşü) + metin tür yüklemleri | `gExecBinWideMemo` (dar/geniş, statik karar) |
| çalışma zamanı tür sorguları | `UXBStep3InferExprType`/`UXBExprIsWide64` | `ExecStaticExprType` / `ExecExprIsWide64` düğüm-başı bellek |
| sıcak yollarda `ASTNode` kopyası (9 String alan → 9 ayırma+serbest bırakma) | `ExecRunStmtCore`, `ExecEvalExpressionRaw`, `ExecEvalNode`, `ExecTryResolveArrayAccess`, `ExecBuildFieldPath`, … | `ASTNode Ptr` (`@ps.ast.nodes(i)`) |
| boru `x |> F` | her çağrıda 2 yeni AST düğümü: sınırsız havuz büyümesi + `ReDim Preserve` ile üst çerçeve işaretçilerinin geçersizleşmesi | sentetik çağrı düğümleri program başında bir kez (`ExecNodeMemoReset`); yürütmede AST havuzu sabit |

Bellekler `ExecRunMemoryProgram` başında `ps.ast.count` boyutunda bir kez ayrılır (gizli çalışma-zamanı ayırma yok). Ayrıca `gExecTaskRecvKindMemo` yalnız düğüm sayısıyla anahtarlanıyordu (aynı sayılı başka programda eski bellek) → program başında sıfırlanıyor.

**Ölçüm** (`-exx -mt` derlemesi, cpu, 120k yineleme): boş döngü 2,6 → 2,3 s; dizi öğesi 11,6 → 4,8 s; kayıt dizisi alanı 16,2 → 8,9 s; karışık 57,6 → 21,1 s. **Gerileme:** kv 641/649 (=taban), diffset AST/AST-x64 330 hücre: 2 fark, ikisi de tabanda zaman aşımı → adayda doğru çıktı (`byref_genel`).

### 13.3 Sıradaki (plan)

1. `ExecValue.valueType` String → `UXB_VAL_*` tamsayı (MIR'deki `kind` dönüşümünün AST karşılığı; 15 dosya, 265 kullanım). Kazanç: her değer kopyasında/karşılaştırmasında metin ayırma/karşılaştırma yok; yazım hatası (ör. `"I64"` / `"I64_VALUE"`) derleme hatasına dönüşür.
2. Değişken çözümü: `ExecFindVar(es, ad)` → düğüm-başı yuva önbelleği (kapsam kuşağı ile doğrulanan).
3. `ExecFieldScalarKind/ExecFieldIsString(metin)` → yerleşim tablosunda tür kimliği.
4. S-227 kayıt dönüşü (gizli BYREF yaprak çıkış parametreleri).

## 14. S-227 kayıt dönüşü + eski AST-x64 kalanları + çalışma zamanı DLL yükleme (Claude, 22.11.2026, `claude_vc9`)

| Sorun | Kök neden | Çözüm (dosya) |
|---|---|---|
| S-227 `FUNCTION F() AS <TYPE>` | kaydın MIR'de bellek kimliği yok (S-229 ile aynı kök); gate `UXB_RECORD_RETURN_UNSUPPORTED` ile reddediyordu | `semantic_value_copy.fbs` `SemNormalizeRecordReturns`: `SUB F(…, BYREF _UXB_RR_k AS <yaprak>)`; gövde başı `DIM _UXB_RV AS N`; `RETURN e` / `EXIT FUNCTION` / gövde sonu → `_UXB_RV`'den yaprak çıkış yazımı; `F = e` / `F.x = e` ad ataması → `_UXB_RV`; çağrı `v = F(a)` → `F(a, v.<yol>…)` (ara kopya yok), ifade içinde → deyimden önce `DIM _UXB_RT_n` + çağrı. Koşul/DIM ilk değeri bağlamında açık hata (değerlendirme sayısı değişirdi). DECLARE önbildirimi de dönüşür |
| S-159-L AST-x64 düz bütün-kayıt ataması `a = b` | eski yol hiç desteklemiyordu | `SemNormalizePlainRecordCopies`: kalan düz kayıt atamaları alan alan (dizi alanlı kayıtlar yerel yolda) — tüm motorlarda tek biçim |
| S-228c AST-x64 `a(i, j)` | depo çarpım boyutunda ayrılıyor ama yayıcılar TEK indis alıyordu (`invalid INCDEC target`) | `x64_codegen_const_inline.fbs` `X64FlattenMultiDimIndexes`: sabit sınırlı çok boyutlu erişim → satır-öncelikli düz indis; `LBOUND/UBOUND(a, d)` derleme zamanı sabiti |
| AST-x64 BYREF alan/öğe/STRING | eski yol BYREF'i değer-sonuç (kopyala/geri-yaz) ile uygular; dil kuralı (S-167) gerçek takma ad | yalnız derleyici üretimi saf çıkış parametreleri (`_UXB_RR_*`) için alan/öğe/STRING geri yazımı (`X64EmitByRefWriteback` phase 1/2; STRING, çağrı metinleri bırakılmadan önce). **Kullanıcı BYREF'inde açık hata korunur** — değer-sonuç ile takma ad farkı sessiz sapma olurdu (`routine_scope__byref_cases` ile doğrulandı: değer-sonuç `dis 20 1`/`ab! ab`, doğru `dis 20 20`/`ab! ab!`) |
| `bin\uxb_runtime.dll` bağımlılıkları | `LoadLibraryA` bağımlılıkları DLL dizininde aramaz → yükleme başarısız, yorumlayıcı sessizce yerel olmayan yola düşüyordu | `uxb_runtime_loader.fbs`: mutlak yol + `LoadLibraryExA(LOAD_WITH_ALTERED_SEARCH_PATH)`; hata metni bağımlılığı da söyler (Wine `+loaddll` ile `bin\libtbb12/libuv-1/libwinpthread-1` yüklendi) |

**Sonuç:** `tests/claude_kayit` 93/93 (6 motor; AST-x64 dışı bırakılanlar yalnız kullanıcı BYREF alan/öğe/STRING: s229b, s229d, s229e). `kv_kapanis` 641/649 (=taban). diffset 990 hücre: anlam farkı yalnız iyileşme (tabanda zaman aşımı → doğru çıktı).

**Kalan:** AST-x64 kullanıcı BYREF'i için gerçek takma ad (parametre yuvasında adres; eski yolun yeniden tasarımı) — MIR-x64 varsayılan yerel motor olduğundan öncelik düşük. `s211` yalnız tam kv yükünde zaman aşımı (8×paralel tek başına 48/48 geçiyor) — çalıştırıcı/ortam kaynaklı, izleniyor.

## 15. AST `ExecValue.valueType` → sayısal sabit + AST/MIR 2. hız dilimi (Claude, 22.11.2026, `claude_vt3`)

| Sorun | Kök neden | Çözüm (dosya) |
|---|---|---|
| AST değer türü metin (`"INTEGER"`, `"FLOAT"`, …) | her `ExecValue` kopyasında metin ayırma, her sınamada metin karşılaştırması; yazım hatası sessiz | `exec_types.fbs`: `valueType As Integer` + `EXEC_VT_NONE/INTEGER/I64/U64_PTR/FLOAT/STRING/EXTERNAL_BIG/ARRAY`; `ExecValueTypeName` yalnız dış gösterim (`__ERR_VALUE_TYPE`). 11 dosyada 131 kullanım dönüştürüldü (`Select Case … .valueType` dalları dahil); hiç tanımsız `"WSTRING"`/`"DOUBLE"` karşılaştırmaları kanonik değere indi. Derleyici ek bir metin bağlamı bulmadı (tür uyuşmazlığı hatası yok) |
| `kayıt.alan` (TYPE kök) | `ExecFindClassDeclNode` ad dizininde sınıf bulamayınca **bütün AST'yi** `UCase/Trim` ile tarıyordu (kayıt adları sınıf değil → her erişimde tarama) | `exec_class_layout_helpers.fbs`: 8 girişli sonuç belleği (ham ad, AST kimliği, düğüm sayısı anahtarı; olumsuz sonuç da) |
| MIR `STORE_VAR x [__t]` | talimatın olağan biçimi (hedef = `resultName`) hızlı yolda değildi → her seferinde `UXBMIRInterpAssignVar` → ada göre `FindVar` | `UXB_MIR_FAST_STORE_RES` (önçözüm + `resGen/resIdx` hücre önbelleği); `mir_interp.fbs` iki döngüde |
| MIR bildirilen tür uygulaması | her STORE'da `UXBInterpApplyDeclaredType` ByVal kopya + `UXBStep3StorageType` metin çözümü + ByVal dönüş | `UXBInterpApplyDeclaredNumericFast` (`interp_value.fbs`): kanonik sayı türleri, yüksüz kaynak, YERİNDE; ikiz alan kuralları asıl fonksiyonla bit bit aynı; kapsam dışı → asıl yol |
| MIR tamsayı ikili işlem | `UXBMIRInterpExecArith` ByVal sonuç (`UXBInterpValue`: 3 metin + yük yıkıcısı) + `SetResultAt` kopyası + sonuç türü metin sınaması | `decArith` önçözümü (ADD/SUB/MUL/LT/LE/GT/GE; U32/U64 sonuçlar hariç) ve I32/I64 işlenenlerde sonuç hücresine YERİNDE yazım (`UXBInterpValueInt/Bool` alanlarıyla aynı) |

**Ölçüm** (`-exx -mt`, cpu): basit döngü 1,2 M: MIR 30,2 → **4,4 s**, AST 24,4 → 19,3 s; karışık: AST 57,6 (vc5) → **9,1 s**, MIR 8,9 → 5,8 s; kayıt alanı 120 k: AST 6,9 → 4,3 s, MIR 0,7 s.
**Gerileme:** `claude_kayit` 93/93; `kv_kapanis` 642/649 (=taban; s691×6, s211 yük); diffset AST+MIR 330 hücre **0 fark**.

**Sıradaki AST darboğazları (profil):** `ExecFindVar` ada göre (düğüm-başı yuva önbelleği), `ExecFieldScalarKind/ExecFieldIsString` metin türü, `ExecBuildFieldPath` metin yolu (alan erişiminde her seferinde yol metni kuruluyor).

## 16. AST 3. hız dilimi (Claude, 23.11.2026, `claude_vt4`)

| Sıcak nokta | Önceki | Şimdi (dosya) |
|---|---|---|
| deyim dağıtımı | her deyim 6 alt dağıtıcının `UCase(kind)` + metin `Select` zincirinden geçiyordu | `gExecStmtRouteMemo`: işleyen dağıtıcı düğüm başına bir kez (alt dağıtıcılar -2'yi yalnız düğüm türüne göre döndürür; doğrulandı) |
| ikili işlemde işleç aşırı yükleme denetimi | her işlemde sonek metni + alıcı türü çözümü | `gExecBinNoOvlMemo`: sol işlenenin statik türü yerleşik ölçekli (VARIANT/ANY/PTR hariç) ya da işleç kuralı yoksa bir kez "olanaksız" |
| `ExecFindVarRaw` | `UCase` ayırma + `es.vars` doğrusal metin taraması | 64 girişli sonuç belleği; anahtar (ham ad, `gExecVarLayoutGen`, çağrı derinliği, çerçeve tabanları); kuşak değişken ekleme/çıkarma/geri yüklemede (`ExecEnsureVar`, `ExecRestoreVars`, yuva silme, `ExecStateInit`) artar |

Ölçüm (cpu): basit döngü AST 19,4 → 17,0 s; karışık 9,1 → 7,8 s. AST'nin kalan profili yassı (genel ExecValue/metin tür yolu); hızlı motor MIR (4,4 s).
Gerileme: `claude_kayit` 93/93; kv 641/649 (=taban; s691×6, s211×2 yük); diffset AST+MIR: 8 fark, hepsi diğer oturumun TIP-P6 dil değişikliği (`NOTHING` kaldırıldı → anlamsal hata), bu dilimle ilgisiz.

## 17. S-231 / S-305 / S-292 (Claude, 23.11.2026, `claude_vt5`)

| Sorun | Kök neden | Çözüm (dosya) |
|---|---|---|
| S-231 STATIC üye: MIR sessiz `0`, AST "field root variable missing", AST-x64 ofset hatası | MIR: üye global olarak kayıtlı ama ana kapsamda hiç kurulmuyordu → metot içindeki ilk yazım yerel hücre açıp kayboluyordu. AST: `Sinif.uye` kökü değişken aranıyordu. AST-x64: STATIC alan nesne yerleşiminde aranıyordu | `MIREmitStaticClassMemberInits` (`semantic/mir_tail.fbs`); `ExecResolveFieldAccess` sınıf-adı kökü → `gExecStaticFieldSlots` (`runtime/memory_exec.fbs`); `X64ClassStaticFieldNode/Label` → `__STATIC_<S>_<A>` global hücre, metadata ofset -1 (`x64_codegen_stmt_field_addr.fbs`, `code_generator.fbs`) |
| S-305 kanalsız `CLOSE`: MIR ret, MIR-x64 "bağlı değil", AST-x64 **sessiz no-op** | close-all sözleşmesi yalnız AST'de vardı | MIR `UXBRuntimeFileCloseAll` (`mir_interp.fbs`); MIR-x64 1..255 döngüsü mevcut `__uxb_rt_file_close` ile, yeni DLL sembolü yok (`mir_x64_runtime_emit_helpers.fbs`, `mir_x64_codegen.fbs`); AST-x64 `__uxb_file_close_all` (`x64_codegen_builtin_support_helpers.fbs`, `x64_codegen_stmt_io_console.fbs`) |
| S-292 INSTR kenar durumları 3 farklı sonuç; WASM bağlı değil | 5 kopya FreeBASIC `InStr` devri (`InStr(0,..)`=0, boş aranan=0) | tek tanım `src/common/uxb_text_instr.fbs` (`UXBTextInstr`: başlangıç<1→1; boş aranan → başlangıç, başlangıç>LEN+1 → 0); AST 4 yol + MIR bağlandı; WASM `$__uxb_str_instr` (`runtime/wasm/ux_string_runtime.wat` → üretilmiş fbs); JS boş-aranan kuralı (`ux_runtime_core.js` → gömülü fbs) |

Not: `tools/maintenance/uxb_wasm_value_runtime.py` çalıştırıldığında `wasm_value_runtime_generated.fbs`'i de yeniden yazar ve depodaki kaynaktan ESKİ içerik üretir (TIP-P2 parse çekirdeği satırları kaybolur). Bu turda yalnız `wasm_string_runtime_generated.fbs` alındı, değer dosyasına dokunulmadı — üretici/kaynak eşitsizliği diğer oturumun denetimine.

Gerileme: `claude_kayit` 123/123 (yeni: s231×2, s305b, s292b, s292c; JS dosya G/Ç'si tek tip açık ret); kv 641-642/649 (=taban); diffset vt4↔vt5 AST/MIR/x64/AST-x64 **0 fark**; WASM 11 fark = 2 düzelme (s220, s247 artık çalışıyor) + 9 yalnız wasm işlev sırası numarası (hata iletisindeki `wasm-function[N]`).

SORUN_TAKIP: S-231, S-292, S-305, S-210, S-227, S-228, S-297 → `YAPILDI-DOGRULANDI`; S-229, S-298 → `KISMEN-YAPILDI-DOGRULANDI` (kalan: eski AST-x64 BYREF yaprak açık hatası, S-167-L).
Karar bekleyen: S-290 `MID(s, 0, n)` (AST hata, MIR "", x64 "ab"). INSTR ile tutarlı seçenek: başlangıç<1 → 1 (x64 davranışı).

## 18. Mete kararları 1-A / 2 / 3 uygulaması (Claude, 23.11.2026 öğleden sonra, `claude_vt6`)

| Karar | Uygulama (dosya) | Kanıt |
|---|---|---|
| 1-A alan ilk değeri | ayrıştırıcı INIT_EXPR (`parser_stmt_decl_core.fbs`); `semantic_field_init.fbs` iki faz (statik yereller sonrası / taban kurucu çağrıları sonrası); S-742 | `s_alan_fi1..fi9`, `s_alan_ek_*` |
| 2 üretici korumaları | `tools/maintenance/uxb_embed_guard.py` (damga, elle-düzenleme ve eski-kaynak reddi, `--force` + `_work/embed_yedek` kopyası, `--check`); iki üretici buna bağlı; kurulum kapısı iletisi; S-747 | senaryo testi 8/8 (eski kaynak RET, elle düzenleme RET, force+yedek, hedef seçimi) |
| 3 metin indeks sözleşmesi | `semantic_text_args.fbs` (sabit → `UXB_ARG_RANGE` derleme hatası, değişken → `_UXB_TA_*` THROW); MIR/JS `MID(s,i,0)`; S-290, S-292 güncellemesi | `s290_ta1..ta7` |

Önceki raporda yanlış bilgi düzeltmesi: cihazda `ux_value_runtime.js` ↔ `wasm_value_runtime_generated.fbs` uyumluydu (md5 eşit); eski olan Claude'un yerel kopyasıydı.

Yan düzeltmeler (özellik testleri açığa çıkardı, hepsi önceden vardı): S-236/G-NESNE-11 (MIR sınıf içi TYPE alanı nesne deposuna), S-379/G-NESNE-17 (AST BOOLEAN alan 255), S-743 (MIR çok boyutlu kayıt dizisi alanı), S-744 (ENUM/BOOLEAN kayıt yaprağı), S-745 (eski AST-x64 REDIM'li kayıt dizisi page fault → açık ret). Yeni açık: S-746 (JS/WASM `CATCH e AS ERROR` alanları). Bilinen: S-301 (çalışma hatası TRY ile yalnız AST'de yakalanır) bu turun kapsamı dışında.

Kılavuz V2: G-METIN-1, G-NESNE-1, G-NESNE-11, G-NESNE-17 satırları kapandı; K9.1, K11.13 ve 10.2/11.2'ye alan ilk değeri notu eklendi.

Gerileme: `claude_kayit` 249/249 (+2: s236, s379); kv 643/651 (=taban); diffset vt5↔vt6 AST/MIR/x64/AST-x64 0 fark, JS 1 / WASM 8 yalnız hata iletisi satır/işlev numarası.
