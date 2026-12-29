import sys
p = sys.argv[1]
t = open(p, encoding="utf-8").read()
o = 'XNOR→EQV ad değişikliği S-809 kararıyla çeliştiği için Mete\'ye sorulacak. ZERO/ONE eşlemesi değiştirilmedi (belge "katma" diyor).'
add = o + """
**Ek (2026-12-28, aday `uxb_claude_a18d`, çalışma zamanı `claude_s841`):** metin `ROL`/`ROR`/`SHL`/`SHR` (v5 §4) YAPILDI. Grafem birimli (`"mete" ROR 1` = `emet`, `ROL 2` = `teme`, `SHL 1` = `"ete "`); kaydırmada boşluk (U+0020) dolgusu; negatif miktar yönü çevirir; miktar ≥ uzunluk = tümü boşluk; ondalık miktar `UXB_TEXT_SHIFT_COUNT` derleme hatası. Kod: `type_infer_expr.fbs` (STRING op tamsayı → STRING), `mir_lower_expr.fbs` (TEXTROL/TEXTROR/TEXTSHL/TEXTSHR çağrısı), ortak çekirdek `uxb_text_len.fbs` `UXBTextGraphemeSplit`/`UXBTextShiftGrapheme` (grafem sayacı da artık bu sınır bulucuyu kullanır), C++ `__uxb_rt_text_shift` + `grapheme_split`, JS/WASM `Intl.Segmenter` (sağlayıcı yoksa `UXB_GRAPHEME_PROVIDER_MISSING`). Testler `tests/kv_kapanis/r2v5_metin_dondur_kaydir`, `r2v5_metin_kaydir_ondalik_hata` (4 motor). LIST için ROL/ROR/SHL/SHR hâlâ açık."""
s841 = """

## S-841 — JS `CHR(n)` 128…255 için UTF-8 baytı değil UTF-16 karakteri üretir; bayt birleştirmesi diğer motorlardan ayrışır
**Bulundu:** 2026-12-28 (Claude, metin ROL sınamasında) · **Durum:** `KARAR-BEKLIYOR`
`DIM e AS STRING = "a" + CHR(204) + CHR(129) + "bc" : PRINT LEN(GRAPHEME, e)` → MIR/x64/WASM `4` (CC 81 baytları birlikte U+0301 birleşen vurgu olarak okunur), JS `5` (`String.fromCharCode(204)` = `Ì`, 129 ayrı bir denetim karakteri). Yerel motorlarda metin UTF-8 bayt dizisi, JS'de UTF-16 dizisi olduğu için `CHR` 128…255 farklı anlam taşır.
**Kök neden:** `ux_runtime_core.js` `CHR` kod birimi üretir; JS metin modeli R2 D-056 (metin UTF-8) ile uzlaştırılmamış.
**Karar gerekiyor:** `CHR(n)` 128…255 (a) tek bayt mı, (b) U+0080…U+00FF kod noktası mı? Öneri: R2 metni UTF-8 sayar, bu yüzden (b) taşınabilir anlamdır; bayt üretmek BUFFER/BYTEARRAY işidir.
"""
assert t.count(o) == 1
t = t.replace(o, add)
i = t.index("## S-840")
j = t.find("\n## ", i + 5)
if j < 0:
    j = len(t)
t = t[:j] + s841 + t[j:]
open(p, "w", encoding="utf-8", newline="").write(t)
print("yazildi")
