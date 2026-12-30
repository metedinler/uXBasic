# 20261118_claude_tip_p2 — P2a: tipli parse çekirdeği

Tasarım: `doc/tasarim/UXB_TIP_P2_P6_TASARIM_VE_UYGULAMA_PLANI_20261118.md` §2.2–2.3.

P2a yalnız çekirdektir: **kullanıcı yüzeyi değişmez**, hiçbir motor bu kodu henüz çağırmaz. P13, S-030, S-227, S-078 dosyalarıyla çakışmaz. Motor bağlama (P2b: registry, parser `T.Parse`/`VAL(OF T)`/`LAX`, altı motor) bir sonraki yamadır ve §2.4 sorusunun yanıtına bağlıdır.

## Dosyalar (taban = canlı V4, 18.11.2026 22:50 cihazdan)

| Dosya | Taban | Sonuç | Değişiklik |
|---|---|---|---|
| native/uxb_runtime/uxb_runtime_mir.cpp | a2ba66741bc5 | 6f079e1da033 | `uxb_parse_num` + `__uxb_rt_parse_num` (C ABI). MinGW'de `__mingw_strtof` |
| src/common/float_text.fbs | c3946b4f46d9 | 7a139cdf5cba | `UXBCrtStrtof`: ucrtbase `strtof`, `strtod` ile aynı önyükleme deseni |
| src/common/uxb_parse_num.fbs | yeni | 7060b1dec553 | FB aynası `UXBParseNum`. Hiçbir dosya henüz include etmiyor. |
| runtime/js/common/ux_runtime_core.js | 0e71aa16ab39 | a92b3cd43fce | `uxbParseNum` (+ `.raw`) |
| src/codegen/js/runtime/js_runtime_embedded_generated.fbs | 8071c1726dca | 887fa7107e9a | gerçek üreticiyle yeniden üretildi. Canlı kaynak ve üretilmiş dosya önce eşit doğrulandı. |

Uygulama: `git apply 05_P2a_PARSE_CEKIRDEGI.patch`. Temiz tabana uygulanıp sonuç bayt eşit doğrulandı. CRLF korunur; "trailing whitespace" uyarıları CR karakteridir.

## Kanıt

| Ölçüm | Sonuç |
|---|---|
| Bağımsız kesin referans `test/parse_ref.py` (Fraction; strtod/Number kullanmaz) ↔ teslim cpp'den çıkarılan çekirdek (g++ 13, Linux) | 60240 girdi × 20 hücre (10 tip × katı/LAX) eşit |
| aynı referans ↔ teslim üretilmiş `.fbs`'ten çıkarılan JS çekirdeği | eşit |
| Girdi kümesi `test/gen.py` (tohum 20261118) | uç değerler, tüm tip sınırları ±1, tabanlı taşma, 900 basamak, F32/F64 orta nokta tuzakları (binary32 yarı noktası ± 1e-55 bağıl) |
| Hücre dağılımı | OK, 6101, 6102 ve 6103 her tipte dolu (örnek: F32 katı 36843 / 1211 / 15272 / 6914) |
| MinGW-w64 g++ 13.2 `-Wall -static` derlemesi (`__mingw_strtof` dalı) | derlendi |
| MinGW ikilisinin çalıştırılması | **yapılamadı**: Wine 9.0 bu ortamda `wineboot`'ta düşüyor |
| FB aynası | **derlenmedi**: fbc yok |

## Codex'ten istenen

1. fbc64 ile derleme. `uxb_parse_num.fbs`'i geçici bir test sürücüsünden include edip `test/gen.py` girdileriyle `test/parse_ref.py` çıktısına karşı koşun (FBC + gerçek native DLL). Biçim `test/drv.cpp` ile aynı.
2. Windows native DLL'de F32 satırları, özellikle orta nokta tuzakları. `__mingw_strtof` yoksa ya da yanlışsa sonucu bildirin; çözüm ucrtbase `strtof`.
3. §2.4 (ByRef açılımı) sorusunun yanıtı. P2b o yanıtla gelecek.
