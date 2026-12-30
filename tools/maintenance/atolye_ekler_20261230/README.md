# Atölye Python ekleri

Bu klasör `C:\Users\mete\Downloads\pythontooladd.zip` içindeki doğrulanabilir
araçların çakışmasız kopyasıdır. Mevcut `tools/maintenance` araçlarının üzerine
yazılmadı. ZIP'teki `patch_xtestx_runner_prefer_bin.py` eski ve sözdizimi hatalı
bir kopya, `uxb_egitim_bulut.py` ise Python değil Colab hücre metni olduğu için
kurulmadı; çalışan `*_FIXED.py` ve Atölye notebook'u korunur.

- `install_*`: beklenen yüzey ve proje paketlerini, yalnız gerekli kaynak paketleri
  bulunduğunda kurar.
- `patch_*`: xtestx koşucusunun derleyici seçimini düzeltir; önce `--dry-run` ile
  denetlenmelidir.
- `prepare_uxb_xtestx.py` ve `run_xtestx_project_packs.py`: temiz xtestx hazırlama
  ve proje paketi koşusu içindir.
- `uxb_egitim_bulut.py`: referans/eğitim paketleme yardımcısıdır; GPU eğitimi
  kendiliğinden başlatmaz.

Atölye Araçlar ekranında `uxb/tools/maintenance/atolye_ekler_20261230/...`
yoluyla görünür. Bu eklerin hiçbiri otomatik olarak test ağacını silmez veya
aktif derleyiciyi değiştirmez; kurulum araçları ayrıca açıkça çalıştırılmalıdır.
