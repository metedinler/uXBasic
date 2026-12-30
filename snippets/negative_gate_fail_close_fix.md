# ADIM40 negative gate fail-close

Kapanacak problem:
Bazı negatif testler actual_exit=0 dönüyor.

Kural:
- Runner `expected_exit != 0` ise actual_exit=0 durumunu FAIL sayacak.
- Compiler meta-policy hatalarında nonzero exit dönecek.
- Bu testler fail-close olmalı:
  - ALIAS_CYCLE
  - ASSERT_META fail
  - RAW_JS_WITHOUT_GATE
  - BAD_PATH_ASSET_ESCAPE
  - WAT_IMPORT_MISSING_BINDING
  - PRINT_FILE_WITHOUT_OPEN
  - POKE_BAD_ADDR
  - UNKNOWN_EVENT_TRIGGER

Compiler sessiz uyarı verip 0 dönmemeli.
