# ADIM42 negative gate fail-close

Runner kuralı:

- `polarity=negative` veya `chain` alanı `NEG_` ile başlıyorsa `actual_exit=0` kesin FAIL sayılacak.
- Diagnostic beklenen negatif testler sadece uyarı ile 0 dönemez.
- Özellikle:
  - ALIAS_CYCLE
  - ASSERT_META fail
  - RAW_JS_WITHOUT_GATE
  - BAD_PATH_ASSET_ESCAPE
  - WAT_IMPORT_MISSING_BINDING
  - PRINT_FILE_WITHOUT_OPEN
  - POKE_BAD_ADDR
  - UNKNOWN_EVENT_TRIGGER
  - THREAT/PARALLEL/SIHIRLIMETOT
