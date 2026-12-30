
# ADIM37 negative gates

Şu negatif testler actual_exit=0 ile geçerse hata sayılacak:

- UNKNOWN_EVENT_TRIGGER
- ALIAS_CYCLE
- PREPROCESSOR_ASSERT_FAIL
- RAW_JS_WITHOUT_GATE
- BAD_PATH_ASSET_ESCAPE
- WAT_IMPORT_MISSING_BINDING
- PRINT_FILE_WITHOUT_OPEN
- POKE_BAD_ADDR

Runner expected_exit sütununu kesin uygulamalı. Compiler tarafında ilgili gate eksikse compiler fail-close düzeltmesi yapılmalı.
