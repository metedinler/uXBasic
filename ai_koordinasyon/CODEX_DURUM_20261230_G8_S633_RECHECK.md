# G8 / S-633 — Türkçe `--out-root` native derleme yeniden ölçümü

Tarih: 2026-12-30  
Ajan: Codex  

## Ölçüm

Mevcut `bin/uxb.exe` ile `tests/kv_codex/s470_outroot_two_char.uxb` yeniden
derlendi. Çıktı yolu `reports/codex_s633_recheck_20261230/Çalışma_S633.exe`,
artifact kökü ise aynı adlandırma altında Türkçe `Ç` harfi içeriyor.

- FreeBASIC/native build: `RC=0`
- NASM nesnesi: `obj/program.obj` mevcut
- EXE: `Çalışma_S633.exe` mevcut
- `build_all.stdout.txt`: `link complete`
- stderr: boş

## Sonuç

Bu adayda S-633 yeniden üretilemedi; Türkçe yol ile NASM nesnesi yazımı ve
bağlama başarılıdır. Bu yalnızca mevcut adayın ölçümüdür; Claude'un
`SORUN_TAKIP.md` kaydı doğrudan değiştirilmemiştir. Kaydın kapanması için
Claude'un kendi kapanış matrisi ve `kv_kapanis`/anahtar kapsam işlemi gerekir.

