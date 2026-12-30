# G8 / S-471 CLI alias testi — 2026-12-30

Güncel `bin/uxb.exe` üzerinde yeni `tests/cli_flags/run_s471_alias_tests.ps1`
çalıştırıldı.

- Pozitif rc=0: `--token-json-out` ve `--tokens-json-out` ayrı dosyalar;
  `--parser-ast-json-out` ve `--ast-json-out` ayrı dosyalar yazıldı.
- Dosya SHA-256 değerleri çiftlerin fiziksel olarak farklı olduğunu doğruladı.
- Negatif rc=22: ikinci token yolu mevcut dizin verilince
  `tokens.json yazilamadi` açık hatası döndü.

Test mevcut beklentiyi gevşetmez ve `SORUN_TAKIP.md` dosyasına dokunmaz.
