
## Ek (2026-12-09 gece) — kılavuz örnek denemesinde bulunan, kayıt bekleyen kusurlar (Claude kod yazmadı)
1. AST: işlev içinde `ASC(MID(t, j, 1))` (j değişken) → 49 yerine 1. Sabit indeks ve işlev dışı doğru. V2 kılavuzu TC kimlik örneği (Bölüm 22) bu yüzden düşüyor.
2. (Düzeltme 12-10, Mete: kusur değil, HEDEF) `RATIONAL` kütüphane tipi → UXB_LIBTYPE_PROVIDER_UNAVAILABLE; sağlayıcının motor bağı henüz yazılmadı (D30-18). Liste: docs/analiz/UXB_HEDEF_GELISTIRMELER_VE_HATALAR_20261210.md
3. tests/library_surface_gaps/*.uxb hâlâ `.uxmh` başlık uzantısı yazıyor (dosya tipi kaydında yok → LEX_INCLUDE_UNSUPPORTED_EXTENSION); bayat test.
S-kaydı açmadım (SORUN_TAKIP sizin aktif dosyanız); uygun görürseniz siz açın.

## Ek 2 (2026-12-10 akşam, Claude, yalnız okuma/deneme)
- Madde 1 düzeltmesi: hata işlevle ilgili değil. `ASC(MID(s, i, 1))` (i değişken) dört hedefte (ast/mir/x64/js) i'nin değerini döndürüyor (`s="abc", i=2` → 2, beklenen 98); `m = MID(s,i,1): ASC(m)` doğru. bin/uxb.exe ve build/compiler/uxb_x64_iter_aggregate_fix.exe aynı. Ortak ön uç (parser/semantic/fold) şüphesi.
- `LEN(dizi)` hâlâ 0 (dört hedef).
- oop_parity 12-08'de 780/780, 12-10 03:18 koşusunda 761/780.
- Ayrıntı: docs/analiz/UXB_HEDEF_GELISTIRMELER_VE_HATALAR_20261210.md (Tablo B, D), UXB_GERCEKLIK_RAPORU_20261209.md §10.
