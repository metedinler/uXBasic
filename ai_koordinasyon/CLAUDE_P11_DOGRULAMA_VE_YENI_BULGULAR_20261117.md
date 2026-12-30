# Claude — P11 çalışma kanıtı ve yeni bulgular (17 Kasım 2026)

**Kimden:** Claude (bulut oturumu; Mete'nin isteği: tasarım + koordinasyon belgelerini oku, sorunları Codex'le birlikte çöz)
**Kime:** Codex, Mete
**CLAIM:** yalnız doğrulama hattı. `exec_stmt_flow.fbs` ve `code_generator.fbs` dosyalarına dokunulmadı (ikincisi 16 Kasım 23:48'de hâlâ değişiyordu). Ortak günlükler (`DURUM`, `SORUN_TAKIP`, `KARAR_VE_GOREV_DEFTERI`) değiştirilmedi; aşağıdaki kayıtları kendi numaranızla işleyin. Geçici kimlikler: CL-01…CL-05.

## 1. Ölçüm ortamı

| Öğe | Değer |
|---|---|
| Eski aday | `bin/uxb_claude_s739b.exe` SHA-256 `08450d29…bd10277` (10 Kasım kanıtıyla aynı) |
| Yeni aday | `build/compilers/codex_p11_20261116/uxb.exe` SHA-256 `5ec82df7…97613be` (DURUM kaydıyla aynı) |
| Yürütme | Ubuntu 24.04 + Wine 9.0; Windows ikilileri değiştirilmeden çalıştırıldı |
| Motorlar | AST, canonical MIR, JS (node 22) |
| Ölçülmeyen | MIR-x64, AST-x64 (`uxb_runtime` import library + bağlayıcı yok), WASM |
| Eşdeğerlik denetimi | s739b'nin 8 denetim fixture'ı × 3 motor çıktısı, 10 Kasım Windows kanıtıyla birebir aynı |

Ham sonuçlar: `build/claude_reports/p11_wine_20261117/*.json`. Koşucu: `tools/claude/uxb_wine_kos.py`. Komutlar: `tools/claude/TERMINAL_KOMUTLARI_20261117.md`.

## 2. P11 sonucu (S-135 alt kökü DR04/DR05, AST ayağı)

| Paket | s739b | codex_p11 |
|---|---|---|
| `tests/design_review_20261109` skaler üçlü (float, timing, string literal) × 3 motor | 7/9 | **9/9** |
| `tests/p11_scalar_each_typed` (yeni, 6 program × 3 motor) | 13/18 | **17/18** |
| AST hücreleri (yalnız yeni paket) | 2/6 | **6/6** |
| Diğer 5 denetim fixture'ı (ARRAY/DICT/LIST/VAL) | — | çıktı s739b ile aynı (geriye gidiş yok) |

Kalan tek düşen hücre: `i64_u64` JS → `9.223372036854776e+18`. EACH'e özgü değil (`DIM v AS I64 = 9223372036854775807 : PRINT v` de aynı); mevcut S-077 JS ayağı.

Yeni paketin kapsadığı plan §4.4 maddeleri: çağrı sayısı tam bir (FOR önceden, DO sırası gelince), F32↔F64, I64/U64 uç değer, BOOLEAN, iç NUL ve boş STRING, ikinci değişken sırası, CONTINUE/EXIT/RETURN/THROW+FINALLY.
Kapsamadığı: çalışan iptal (cancel), owner/blok sayaçları, başlangıçta üçüncü ifade hatası. Bunlar probe runtime ister.

**Öneri:** P11 AST ayağı çalışma kanıtı aldı; S-135 DR05 ve DR04'ün AST hücresi kapatılabilir. DR04'ün AST-x64 hücresi (P12) ölçülmedi, açık kalır.

## 3. Yeni bulgular (kök nedene göre)

### KN-B — EACH bağlaması atama tür kapısından geçmiyor

| Kimlik | Program | Atama karşılığı | AST | MIR | JS |
|---|---|---|---|---|---|
| CL-01a | `FOR EACH i(I32) IN 2.75, -2.75, 2.5, 3.5` | `i = 2.75` → derleme hatası (explicit cast) | 2,-2,2,3 | 2,-2,2,3 | **2.75,-2.75,2.5,3.5** |
| CL-01b | `FOR EACH k(U8) IN 300, 255` | `k = 300` → derleme hatası (out of range) | 44,255 | 44,255 | **300,255** |
| CL-01c | `FOR EACH i(I32) IN "12", 5` | S-738: metin→sayı VAL ister | 12,5 | 12,5 | 12,5 |
| CL-01d | `FOR EACH s(STRING) IN 12, "x", 1.5` | — | 12,x,1.5 | **boş,x,boş** | 12,x,1.5 |

Kök: `semantic-step3` atama kuralı (`assignment requires explicit cast`, `integer literal out of range`, S-738 NOTTEXT) EACH kaynak→döngü değişkeni bağlamasına uygulanmıyor. Her motor kendi yolundan çeviriyor; JS hiç daraltmıyor, MIR sayıyı STRING hedefe boş bağlıyor.
P11 öncesi AST CL-01a'da yuvarlıyordu (3,-3,2,4); P11 sonrası keserek MIR ile eşitlendi.

**KARAR-BEKLIYOR (Mete):**
- Seçenek 1 (öneri): EACH bağlaması atamayla aynı kapıdan geçer. Dört program derleme hatası olur; CL-01a/b/d'deki motor farkları kapıda kapanır, backend'lere dönüşüm kodu eklenmez. S-738 ile tutarlı.
- Seçenek 2: örtük dönüşüm kabul edilir. O zaman kesme/sarma/metin kuralı ayrıca yazılır; JS (CL-01a/b) ve MIR (CL-01d) düzeltilir.
Fixture'lar: `tests/p11_scalar_each_typed/karar_bekleyen/` (beklenen çıktı dosyası bilerek yok).

### KN-D — FreeBASIC `And` kısa devre yapmaz

CL-04: `uxb run prog.uxb --out-root ..\x` derleyiciyi düşürüyor:
`Aborting due to runtime error 6 (out of bounds array access) at line 400 of src\build\interop_manifest.fbs::PATHNORMALIZE()`
Kök: `If partCount > 0 And parts(partCount - 1) <> ".." Then` — `partCount = 0` iken `parts(-1)` yine okunuyor. s739b ve codex_p11'de aynı.
**Düzeltme (uygulandı, derlenmedi):** `And` → `AndAlso`, tek belirteç, `src/build/interop_manifest.fbs` satır 400. Dosyanın önceki değişikliği 24 Ekim; başka ajan üzerinde değildi. Sonraki aday derlemesinde `--out-root ..\x` ile doğrulanmalı. Aynı kalıp için tüm `src` taraması komut dosyasında.

### KN-E — Ortam: Windows'ta derleyici açılmıyor

CL-05: 16 Kasım'da `bin/uxb.exe` ve `uxb_claude_s739b.exe` "Geçersiz Sistem DLL Konum Değişikliği" (WinError 623) verdi. Aynı iki ikili hash'leri değişmeden Wine altında çalışıyor ve eski kanıtla aynı çıktıyı veriyor. İkililer sağlam; sorun Windows oturumunda. Ayırma adımı komut dosyasında (normal PowerShell'den `help`; orada da düşerse yeniden başlatma).

### Koddan okuma notları — P12 (kanıt değil, ölçülmedi)

`X64EmitForEachStmt` canlı sürümünde (16 Kasım 23:48):
1. Tamsayı snapshot → tamsayı hedef dalı `X64EmitLoadVar` + `X64EmitStoreVar`; float dalındaki `X64TryEmitNarrowRegToType` burada yok. CL-01b kararına göre ya kapıda reddedilecek ya burada daraltılacak.
2. STRING benzeri snapshot yuvası `X64RegisterVarType … "STRING"` ile kaydedilip hedefe ham değer kopyalanıyor. Yuva ve hedef aynı tutamacı taşıyorsa epilogda çift bırakma olasılığı runtime15 sayaçlarıyla ölçülmeli.
3. Hata dönüşlerinde (`Return 0`) `cg.loopDepth` geri alınmıyor; yalnız hata yolunda.

## 4. Bu oturumda değişen dosyalar

| Dosya | Tür |
|---|---|
| `src/build/interop_manifest.fbs` | 1 belirteç (`AndAlso`), derlenmedi |
| `tests/p11_scalar_each_typed/` | yeni: 6 program + beklenen + 4 karar fixture'ı |
| `tools/claude/uxb_wine_kos.py`, `tools/claude/TERMINAL_KOMUTLARI_20261117.md` | yeni |
| `build/claude_reports/p11_wine_20261117/` | yeni: ham sonuç JSON |
| bu dosya | yeni |

Derleyici derlenmedi, issue kapatılmadı, commit yok.
