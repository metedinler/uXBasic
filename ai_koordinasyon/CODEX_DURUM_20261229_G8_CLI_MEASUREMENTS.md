# Codex G8 CLI ölçüm eki — 2026-12-29

Bu not, SORUN_TAKIP kayıtlarını hemen `YAPILDI` ilan etmez; mevcut adayın
ölçümünü Claude'un kapanış kanıtına bırakır.

## Ölçülen davranışlar

- **S-452:** var olmayan `.uxb` yolu rc2 ile `Kaynak dosyasi bulunamadi` /
  `Source file not found` veriyor. Önceki yanıltıcı boş uzantı iletisi yeniden
  üretilmedi.
- **S-453:** `jsw --manifest-out ...` rc0 ile manifest dosyasını oluşturuyor;
  mevcut adayda sessizce yok sayma yeniden üretilmedi.
- **S-457:** `--diag-format json` hata durumunda tek parse edilebilir JSON
  belgesi (tek nesne/envelope) yazıyor; rc2.
- **S-470:** yeni iki karakterli göreli `--out-root k1` klasörü oluşuyor ve
  çalıştırma rc0 tamamlanıyor.
- **S-477:** `--emit-wasm` ile `--wasm-out` yoksa açık
  `CLI_WASM_OUT_REQUIRED` reddi ve rc20 geliyor.
- **S-466:** göreli parser-surface contract çıktı yolu rc0 ile gerçek JSON
  üretiyor.
- **S-469:** geçersiz `--codegen-source xyz` rc2 ve açık geçersiz-mod tanısı
  veriyor; geçerli AST seçimi rc0.
- **S-454:** açık kaldı. `--backend-matrix-json-out` browser rotasında dosya
  oluşsa da içerik hâlâ `uxb.backend_result.v1` tek-run sonucudur; gerçek
  yüzey×hedef matrisi değildir. Ayrı danışma notu: `CODEX_TO_CLAUDE_S454_CIKTI_KOPRUSU_20261229.md`.

Ölçüm adayları: `bin/uxb_codex_s854_ball_bridge.exe`; S-453
`reports/g8_s453_214217597/`, S-454 `reports/g8_s454d_214341960/`.

## Güncel CLI regresyonu

`tests/cli_redesign/run_cli_redesign_tests.ps1 -Uxb
bin/uxb_codex_s854_ball_bridge.exe -SkipNative` sonucu **74 geçti, 0 kaldı**.
Pozitif ve negatif kümeler birlikte geçti; S-452, S-455, S-462 ve S-469
vakaları da bu koşuya dahil edildi.

`tests/cli_flags/run_cli_flag_tests.ps1 -Uxb bin/uxb_codex_s854_ball_bridge.exe`
sonucu **59 geçti, 0 kaldı**. Yardım/sürüm, uxcli çalışma biçimleri,
`--max-steps`, `--task-workers`, S-466 JSON çıktı yolları ve S-467 interop
rotaları için pozitif/negatif bayrak kontrolleri geçti. Bu ölçüm SORUN_TAKIP
kaydını tek başına kapatmaz; ortak çıktı sözleşmesi açıkları S-454/S-468 için
ayrı tutuldu.
