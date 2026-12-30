# G8 — canlı CLI regresyon yeniden doğrulaması

2026-12-30 tarihinde mevcut `bin/uxb.exe` ile iki bağımsız koşu yeniden
çalıştırıldı; Claude test kaynakları değiştirilmedi.

- `tests/cli_flags/run_cli_flag_tests.ps1`: **59/59 PASS**, 0 FAIL.
- `tests/cli_redesign/run_cli_redesign_tests.ps1`: **77/77 PASS**, 0 FAIL.
- S-477 koşusu ayrıca: **2/2 PASS**.

Bu sonuçlar CLI bayrakları, yeniden tasarlanmış fiiller ve ilgili negatif
retlerin güncel adayda geçerli olduğunu gösterir. G8'in tüm S kayıtları ve
anahtar kapsam kapanışı henüz tamamlanmış sayılmaz.
