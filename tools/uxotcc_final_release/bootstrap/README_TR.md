# UXOTCC Bootstrap

## Aktif zincir

```text
src/uxotcc.uxb                     uXBasic Stage-0
bootstrap/final/uxotcc.c           tek dosyalı UX-C2 derleyici
bootstrap/platform/uxotcc_platform.c  yalnız platform I/O köprüsü
bootstrap/scripts/bootstrap_windows.ps1  Stage-0 -> Stage-3 kapısı
```

Eski iki dosyalı `bootstrap/uxotcc.c + runtime/uxotcc_rt.c` düzeni final
bootstrap zincirinde kullanılmaz.

## Son durum

- Lexer, isim havuzu, global/local tablolar ve MIR `final/uxotcc.c` içindedir.
- Win64 NASM, host x64 ve WAT emitterları aynı dosyadadır.
- Global `int`, sabit global `int[]`, indeksli okuma/yazma ve prototipler
  self-host diline eklenmiştir.
- GCC seed ile Stage-2/Stage-3 çıktıları byte-identical doğrulanmıştır.
- Güncel `uxb.exe` ile çalıştırılması gereken son Windows kapısı
  `scripts/bootstrap_windows.ps1` dosyasındadır.

Ayrıntı:

```text
FINAL_STAGE_COMPLETE_TR.md
../COMMANDS_TR.md
```
