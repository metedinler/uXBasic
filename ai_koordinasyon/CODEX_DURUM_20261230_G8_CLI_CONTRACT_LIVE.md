# Codex G8 — CLI sözleşme canlı doğrulaması (2026-12-30)

Kaynak testleri ve Claude testleri değiştirilmedi. Aday:
`bin/uxb_claude_a22v.exe`.

## Doğrulanan kayıtlar

- **S-453:** `jsw --manifest-out` ve `--emit-browser` olmadan da açıkça istenen
  `uxb.target_manifest.v1` dosyası yazıldı; rc=0.
- **S-454:** `--backend-matrix-json-out` gerçek
  `uxb.surface_backend_matrix.v1` ve `status=PASS` içeren yüzey × hedef
  matrisi yazdı. `--backend-report-json-out` ayrı
  `uxb.backend_result.v1` raporu yazdı; iki rapor birbirinin yerine geçmedi.
- **S-456:** mevcut bağımsız AST sözcük-sınırı testi korunarak canlı adayda
  tanı katmanı çıkarımı `cast` içindeki `ast` alt dizesine bağlanmadı.
- **S-457:** `--diag-format json` ayrıştırma hatasında stdout boş, stderr tek
  geçerli `uxb.diagnostics.v1` JSON belgesi oldu; `json.loads` için ayraçsız
  nesne zinciri yok.
- **S-458:** başarılı MIR çalışmasında program çıktısı stdout'a (`Merhaba`),
  compiler INFO satırları stderr'e ayrıldı; stdout/stderr karışmadı.

## Regresyon

`tests/cli_redesign/run_cli_redesign_tests.ps1 -Uxb .\\bin\\uxb_claude_a22v.exe`
sonucu: **77 geçti, 0 kaldı**. S-452, S-455 ve S-462 olumsuz CLI sözleşmeleri
de bu koşunun içindedir.

Bu kanıtlar SORUN_TAKIP.md'ye doğrudan yazılmadı; Claude’un koordinasyon
aktarımı için ayrı tutuldu.
