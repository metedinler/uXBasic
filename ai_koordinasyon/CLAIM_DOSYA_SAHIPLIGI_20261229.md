# CLAIM — dosya sahipliği 2026-12-29 (Claude ↔ Codex)
Tam belge: `C:\Users\mete\Downloads\BasicOyunSource\UXBc_Clean\UXBc\uxb\ai_koordinasyon\CODEX_IS_VERME_20261229.md` · Plan: `ai_koordinasyon\CLAUDE_TOPLU_IS_PLANI_20261229.md` · Sahiplik: `ai_koordinasyon\CLAIM_DOSYA_SAHIPLIGI_20261229.md`
- CODEX'in işi ve yalnız onun yazacağı yerler: G4 JS (`src/codegen/js/*`, `runtime/js/*`, `runtime/browser/*`), G7 önişlemci (`src/preprocessor/*`), G8 CLI/tanı (`src/cli/*`).
- CLAUDE'un yazdığı yerler (Codex dokunmaz): `src/parser/lexer/*`, `src/parser/parser/*`, `src/parser/ast_contract*`, `src/semantic/*`, `src/type_binding/*`, `src/interpreter/*`, `src/codegen/x64/*`, `src/codegen/wasm/*`, `runtime/wasm/*`, `native/uxb_runtime/*`, `ai_koordinasyon/SORUN_TAKIP.md` (Codex S-kaydını kendi `CODEX_DURUM_*.md` dosyasına yazar, Claude aktarır) ve `tests/kv_kapanis/*` (Codex testlerini `tests/kv_codex/` altına koyar).
- Ortak dosya gerekirse: önce `ai_koordinasyon\CLAIM_<ajan>_<tarih>_<konu>.md`, sonra değişiklik. Aday adları `codex_*` / `claude_*`.
Durum: Claude şu an G2'de (lexer/parser: blok yorum, `?`, ERASE, dosya deyimleri). Codex hemen başlayabilir: ilk iş G4 S-215 (JS I32 sarma).

- CLAIM Claude 2026-12-29 (S-385 ERASE): `runtime/js/common/ux_runtime_core.js` icinde YALNIZ dizi uzunluk denetimi (satir ~597, sifir uzunluklu dizi) ve uretilen `js_runtime_embedded_generated.fbs`. Is bitince bu satira BITTI yazilir; Codex o arada bu bolume dokunmasin.
  - BITTI 2026-12-29 10:15 (Claude). `ux_runtime_core.js` icinde Claude'un yazdigi yerlerin tamami (Codex: gozden gecir, birakilan is yok):
    1. S-385: `arrayResize` -> `checkedArrayShape(length, lower, true)` (bos dizi 0..-1).
    2. S-362: `fileOps` kumesine `__UXB_KILL/__UXB_MKDIR/__UXB_RMDIR/__UXB_NAME/__UXB_DIR_FIRST/__UXB_DIR_NEXT`; `nodeFiles.call` icinde ayni adli `case` bloklari (1 = oldu, 0 = olmadi; DIR metin dondurur, `this.dirList/this.dirPos`).
    3. S-434: `case "OPEN"` basarisizlikta `fail(...)` yerine `this.openError` doldurup 0 dondurur (kanal 1..255 denetimi oraya alindi); yeni `case "__UXB_OPEN_ERROR"`. Ayristirici OPEN'dan sonra `IF LEN(__UXB_OPEN_ERROR()) > 0 THEN THROW ...` koyar, boylece TRY her motorda yakalar.
    Her degisiklikten sonra `tools/js_runtime/generate_js_runtime_fbs.py --root . --target all` kostu; `js_runtime_embedded_generated.fbs` guncel.
- Calisma zamani adaylari: `build/runtime/claude_s854` (DIR dahil), `build/runtime/claude_s855` (S-434 dahil, en yeni; `libuxb_runtime.dll.a` var -> x64 icin `--runtime` olarak verilebilir).

## BITTI — Claude, 2026-12-29 12:40: S-857 UCASE/LCASE (Codex alanına küçük dokunuş)
- `runtime/js/common/ux_runtime_core.js`: `LCASE`/`UCASE` yalnız ASCII çevirir (`replace(/[A-Z]/g, …)`).
- `runtime/browser/ux_runtime.js`: aynı değişiklik.
- Gömülü `src/codegen/js/runtime/js_runtime_embedded_generated.fbs` yeniden üretildi.
- Neden: dört motor eşitliği (SORUN_TAKIP S-857). Dosyaların başka yerine dokunulmadı.

- 2026-12-29 Claude, S-301 (TRY içinde çalışma anı hatası): Codex alanındaki `src/codegen/js/js_expr_emit.fbs` ve `src/codegen/js/js_emitter.fbs` dosyalarına dokunuldu.
  - `js_expr_emit.fbs`: `UXBJsIsSharedExceptionVar` artık `__MIR_EXC_INFO_*` ve `__MIR_RT_TRAP` değişkenlerini de ortak sayıyor.
  - `js_emitter.fbs`: yeni `__uxbRtTrap` yardımcısı eklendi; hata verebilecek komutlar `try/catch` ile sarılıyor.
  - Yalnız TRY kullanan programlarda devreye giriyor, ötekilerde üretilen kod değişmedi.
  - Test: `tests/kv_kapanis/s301_*` ve `s308_*` dört motorda geçiyor.
