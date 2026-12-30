# Codex G8 S-465 — `--emit-nasm` sessiz tüketim kusuru

Tarih: 2026-12-29

`--emit-nasm` CLI kayıt tablosunda bayrak olmasına rağmen R2 argüman katmanı
sonraki token'ı değer sanıyordu. R2 değer listesinden çıkarıldı; ana girişte
ambiguous legacy spelling açıkça reddediliyor:

`CLI_OPTION_REMOVED: --emit-nasm yerine --emit-x64-nasm veya
--emit-x64-nasm-out <dosya.asm> kullanin`, `RC=30`.

Kanıt:

- Aday: `bin/uxb_codex_g8_s465_emitnasm.exe` (bilinen self-copy warning).
- Negatif: `x64 ... --emit-nasm --out-root ...` → `RC=30`; `--out-root`
  artık NASM yolu olarak tüketilmiyor.
- Pozitif: normal `jsw` → `RC=0`.
- Dört motor: `reports/test_arayuzu/20261229_153705_522489e2d6.json`,
  MIR/x64/JS/WASM 4/4, çıktı `470`.
