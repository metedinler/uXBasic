import sys
p = sys.argv[1]
t = open(p, encoding="utf-8").read()
o = "LIST için ROL/ROR/SHL/SHR hâlâ açık."
add = """LIST ROL/ROR/SHL/SHR de YAPILDI (2026-12-28, aday `uxb_claude_a18g`): `a ROL 2` yeni ve bağımsız bir LIST üretir (`[1,2,3,4,5]` → `3 4 5 1 2`), kaynak değişmez; `b ROL= 1` aynı sahibi paylaşan `a`'yı değiştirmez (v5 örnek tablosu); kaydırmada boşalan yer eleman türünün varsayılanı (sayı 0, metin `""`; D-045, NA dolgusu yok); negatif miktar yön çevirir; ondalık miktar `UXB_LIST_SHIFT_COUNT`. Uygulama tek yerde: `mir_lower_expr.fbs`, mevcut LISTLEN/LISTGET/LISTADD ABI'siyle MIR döngüsü (CHAIN kalıbı); dört motor ayrı çalışma zamanı kodu istemez. TUZAK: WASM LISTGET indeksi I64 etiketliyse metin listesini sayı yolundan okur (`uxb_host_number4`); döngü indeksleri I32. Testler `tests/kv_kapanis/r2v5_liste_dondur_kaydir`, `r2v5_liste_bilesik_rol_bagimsiz`, `r2v5_liste_kaydir_ondalik_hata`."""
s842 = """

## S-842 — `CHAIN` tipli listeleri (`LIST OF STRING`, `LIST OF I32`) reddediyor
**Bulundu:** 2026-12-28 (Claude, LIST ROL sınamasında) · **Durum:** `ACIK`
`DIM s AS LIST OF STRING = ["x","y"] : DIM t AS LIST OF STRING = CHAIN(s)` → dört motorda `mir: CHAIN currently requires LIST sources; got LIST OF STRING`.
**Kök neden:** `iterator_lowering.fbs` `MIRLowerChainExpr` kaynak türünü tam olarak `LIST` ile karşılaştırıyor; `LIST OF <tür>` reddediliyor. Ayrıca okunan elemana tür etiketi verilmediği için düzeltme sonrası WASM metin listesini sayı yolundan okuyabilir (S-836 liste ekindeki TUZAK).
**Düzeltme önerisi:** `Left(sourceType, 4) = "LIST"` kabulü + LISTGET sonucuna eleman türü etiketi + I32 indeks; dört motor testi.
"""
assert t.count(o) == 1
t = t.replace(o, add)
i = t.index("## S-841")
j = t.find("\n## ", i + 5)
if j < 0:
    j = len(t)
t = t[:j] + s842 + t[j:]
open(p, "w", encoding="utf-8", newline="").write(t)
print("yazildi")
