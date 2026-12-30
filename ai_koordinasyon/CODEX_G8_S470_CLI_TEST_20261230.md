# G8 / S-470 CLI testi — 2026-12-30

Yeni `tests/cli_flags/run_s470_outroot_tests.ps1` betiği iki yönlü CLI
kanıtını sabitledi:

- Pozitif: `--out-root k1 --run-id s470_cli_positive` → rc=0; `k1` ve run
  ağacı oluştu.
- Negatif: mevcut kaynak dosyasını `--out-root` vermek → rc=15 ve
  `report write open failed` açık ret metni.

Test beklentiyi gevşetmiyor ve `src/common/report_writer.fbs` içindeki S-470
düzeltmesini doğrudan ölçüyor. `SORUN_TAKIP.md` Claude tarafından yönetildiği
için değiştirilmedi.
