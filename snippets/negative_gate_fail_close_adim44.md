# ADIM44 snippet: negative gate fail-close

Hedef dosya:

```text
tools/control/uxb_adim36_full_surface_runner.py
```

Kural:

```python
expected_exit = int(row.get("expected_exit", "0"))
actual_exit = run_result.exit_code

if expected_exit != 0:
    if actual_exit == 0:
        status = "FAIL"
        note = "negative test unexpectedly passed"
    else:
        status = "PASS"
else:
    if actual_exit == 0:
        status = "PASS"
    else:
        status = "FAIL"
```

Ek olarak:

- `polarity == "negative"` ise default `expected_exit = 1` kabul edilebilir.
- `NEG_PREPROCESSOR`, `NEG_SEM`, `NEG_PARSER`, `NEG_LEXER` zincirleri actual 0 ile geçerse FAIL olmalıdır.
- Native-only JS/WASM negatiflerinde diagnostic aranmalı; sessiz 0 geçiş PASS sayılmamalı.
