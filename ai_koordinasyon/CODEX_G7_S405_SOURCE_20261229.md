# Codex G7 / S-405 — GEN_BLOCK SOURCE

Tarih: 2026-12-29

## Uygulama

`%%GEN_BLOCK SOURCE [generator] ... %%GEN_END` artık yalnızca metadata/artefakt
olarak tutulmuyor. Blok gövdesi, mevcut kaynak kökeni haritasına generated span
olarak eklenip preprocessor giriş akışına geri besleniyor; böylece gövde gerçek
uXBasic kaynağı olarak lexer/parser/compiler katmanlarına ulaşıyor. SOURCE modu
`generated.txt` üretmez. İsteğe bağlı üretici adı blok metadata JSON'unda
`generatorName`, manifestte `generators.<name>.target=SOURCE` olarak görünür.

## Kanıt

Derleyici: `bin/uxb_codex_g7_s405_gen_source.exe`

- `tests/kv_codex/s405_gen_block_source.uxb`: MIR/x64/JS/WASM dört motorun
  tamamı rc=0, çıktı `405`.
- `tests/kv_codex/s405_gen_block_source_negative.uxb`: dört motorun tamamı
  rc=2; ortak hata `META_BLOCK_END_MISSING`.
- Test arayüzü raporları: `reports/test_arayuzu/20261229_114545_6b4c18be7e.json`
  ve `reports/test_arayuzu/20261229_114550_20e11c07d5.json`.

## Sınır

Bu kayıt, S-405'in SOURCE enjeksiyon dilimini kapatır. Generator registry,
çıktı hedefleri ve diğer `GEN_BLOCK` generator türleri sonraki S-405/S-406
çalışmalarında ayrıca doğrulanacaktır.
