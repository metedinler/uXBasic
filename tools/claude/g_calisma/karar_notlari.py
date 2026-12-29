"""2026-12-29 Mete kararlarini SORUN_TAKIP kayitlarina ekler (durum + not); eski metni silmez."""
import re, sys

path = sys.argv[1]
t = open(path, encoding="utf-8").read()
K = "**KARAR (Mete 2026-12-29)"
notes = {
    "S-841": (r"`KARAR-BEKLIYOR`", "`YAPILDI` (karar 2026-12-29)",
              K + ": kod noktası.** **YAPILDI (aday `uxb_claude_a18s`, çalışma zamanı `build/runtime/claude_s849`):** `CHR(n)` U+n kod noktasının UTF-8 kodlaması (0..127 değişmedi), `ASC(s)` ilk kod noktası (geçersiz UTF-8'de ilk bayt); geçersiz kod noktası (eksi, > U+10FFFF, vekil) `UXB_CHR_RANGE` çalışma hatası (eskiden `& 255` ile sessizce kırpılıyordu). Yerler: `uxb_text_len.fbs` `UXBTextUtf8Encode` + MIR `mir_interp_builtin.fbs`; x64 `uxb_runtime_mir.cpp` `__uxb_rt_chr/asc` ve `mir_x64_builtins.fbs` sabit ASC katlaması; JS `ux_runtime_core.js` (`fromCodePoint`/`codePointAt`, boş ASC hata); WASM `ux_string_runtime.wat` 4/5 dalları kaldırıldı → host `ux_value_runtime.js`; tarayıcı `ux_runtime.js`. LEN bayt saymaya devam eder (D30-11). Testler `s841_chr_kod_noktasi`, `s841_chr_aralik_hata` (dört motor)."),
    "S-740": (r"`ONAYLI-YAPILACAK`", "`YAPILDI` (karar 2026-12-29: derleme hatası)",
              K + ": derleme hatası** (önerilen kesme seçilmedi). **YAPILDI (aday `uxb_claude_a18s`):** ondalık türlü dizi sınırı (DIM/REDIM, `lo TO hi` iki ucu) `UXB_DIM_BOUND_FLOAT` derleme hatası (`semantic_step3_gate.fbs` `Step3ValidateExpressionsCore`); tamsayıya `I32(...)`/`FIX(...)`/`CINT(...)` ile açıkça çevrilir. Etki: `DIM a(n / 2)` (`/` ondalık bölme) artık hata, `n \\ 2` yazılır. Test `s740_dim_ondalik_sinir_hata` (dört motor)."),
    "S-295": (r"`ACIK`", "`YAPILDI` (karar 2026-12-29)",
              K + ": BASIC anlamı, bitiş bir kez.** **YAPILDI (aday `uxb_claude_a18r`):** dört motor da bitişi her turda yeniden okuyordu (`FOR i = 1 TO n` gövdesi `n = 10` → 10 tur); `mir_lower_stmt.fbs` FOR indirgemesi bitiş ve artım düz değişkense döngü başında anlık kopya alır (`LOAD_VAR`). Test `s295_for_bitis_bir_kez` (3 ve 6, dört motor)."),
    "S-812": (None, None,
              K + ":** ayrı grafik penceresi / SDL3 / raylib değil; **FreeBASIC'in kendi kütüphaneleriyle, çekirdekten, metin ekranında** (terminal ya da programın çalıştığı ortam) çalışan çizim komutları. Dış kütüphane desteği ayrı yoldan zaten var. Kayıttaki yüzey önerisi bu karara göre yeniden yazılacak (karakter hücresi tabanlı DOT/LINE/CIRCLE/REC, RGB/PALETTE terminal renkleri, FONT/SPRITE metin karşılıkları). Durum ONAYLI-YAPILACAK kalır."),
    "S-809": (None, None,
              "**KARAR (Mete 2026-12-29): XNOR ve EQV ikisi de kalır.** EQV = XNOR eş adı (`parser_expr.fbs`); NXOR, EQA ve işleç IFF kaldırılmış kalır. `ak_eqv_01..03` olumluya çevrildi (eski olumsuz beklentiler `build/claude1_old_derlemeler/ak_eqv_olumsuz_beklenti_20261229`), test `s809_eqv_xnor_es_ad` (dört motor)."),
}
for sid, (old, new, note) in notes.items():
    m = re.search(r"(?ms)^## " + sid + r"\b.*?(?=^## |\Z)", t)
    if not m:
        print(sid, "YOK"); continue
    body = m.group(0).rstrip()
    if old:
        body = re.sub(r"(\*\*Durum:\*\*\s*)" + old, lambda mm: mm.group(1) + new, body, count=1)
    body = body + "\r\n" + note + "\r\n\r\n"
    t = t[:m.start()] + body + t[m.end():]
    print(sid, "ok")
open(path, "w", encoding="utf-8", newline="").write(t)
