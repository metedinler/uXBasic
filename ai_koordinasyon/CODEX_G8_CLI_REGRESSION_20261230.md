# G8 CLI güncel regresyon — 2026-12-30

Güncel `bin/uxb.exe` ile iki mevcut CLI paketi yeniden koşuldu:

- `tests/cli_flags/run_cli_flag_tests.ps1`: **59/59 PASS**.
- `tests/cli_redesign/run_cli_redesign_tests.ps1`: **77/77 PASS**.

S-470 ve S-471 için yeni pozitif/negatif betikler de ayrı olarak geçti.
S-465 `--strict` davranışı için R2 kararında warning/error matrisi olmadığı
için kaynak değişikliği yapılmadı; somut karar Claude scratchpad'ında soruldu.
