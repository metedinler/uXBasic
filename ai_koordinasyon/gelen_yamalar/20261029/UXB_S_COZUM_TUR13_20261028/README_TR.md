# uXBasic 13. tur — birikimli kaynak ve gerçek kabul kapısı

## Kapsam

27.10.2026 kaynak snapshot'ı + 1–12. tur birikimli 17 değişmiş kaynak. Bu turda derleyici kaynaklarına yeni, derlenmeden doğrulanamayan bir yama **eklenmedi**. Asıl engel kabul altyapısının eksik olmasıydı: 12. turdaki Windows test koşucusu `tests/tur9` / `tests/tur10` bekliyordu fakat 12. tur ZIP'i bu dosyaları taşımıyordu. Bu pakette eksik testler önceki doğrulanabilir çalışma paketlerinden çıkarıldı; S-097/S-103 için önceki testlerin EXPECT yorumları ayrıca makine tarafından okunabilir beklenti dosyalarına dönüştürüldü. Test programlarının içeriği değiştirilmedi.

## Gözlenen kanıt

- Temiz kaynak ZIP'inden **17** dosyanın birikimli sürümü SHA-256 tabanlı kontrolün ardından yerleştirildi.
- Kaynak ağacındaki **1.238** `#include` göndermesinin hepsi dosyaya çözümlendi.
- Gömülü JS çalışma zamanı: FreeBASIC içindeki **750 satır** ile gerçek JS dosyası birebir eşleşti.
- Gerçek Node.js ile 10/11/12. tur JS test dosyalarının üçü de **PASS**: toplam **40 doğrulama** (8 + 14 + 18).
- Gerçek AST/MIR: **25 test programı × 2 motor = 50 kontrol BLOCKED**, çünkü FBC/Win64 derleyicisi bu ortamda yok. Bunlar **PASS olarak sayılmadı**.
- Koşucu yanlış bir yürütülebilir (Linux `/bin/true`) ile denendi ve **FAIL** üretti; “her şey geçti” diyen sahte yeşil rapora izin vermiyor.

## Windows'ta çalıştırma

Python 3, Node.js, FreeBASIC `fbc64.exe` ve güncel 27 Ekim kaynak ZIP'i gerekir. Çalışma dizini boş ve yeni olmalıdır. PowerShell:

```powershell
$Pack = 'C:\UXB_TUR13_PAKET'   # Bu ZIP'in çıkarıldığı klasör
$SourceZip = 'C:\UXB\uxb(20261027-214554).zip'
$Work = 'C:\UXB_TUR13_KAYNAK'
py -3 "$Pack\tools\tur13_hazirla.py" --source-zip "$SourceZip" --dest "$Work"
py -3 "$Pack\tools\tur13_kabul.py" --root "$Work" --fbc 'C:\FreeBASIC\fbc64.exe' --report "$Pack\reports\WIN64_KABUL.json"
```

Son komut `--fbc` derleyicisi gerçek yoluyla verilmelidir. Derleme ve test raporu JSON'da stdout, stderr, exit code ve timeout ile tutulur. Çıktı tam olarak beklenenle karşılaştırılır; test gövdesi veya beklenti kolay geçsin diye değiştirilmez.

İstersen aynı koşucu `tools/TUR13_WINDOWS_KABUL.ps1 -Root $Work -Fbc 'C:\...\fbc64.exe'` ile başlatılır.

**Çıkış kodları:** `0=PASS` (bütün seçili denetimler), `1=FAIL` (gerçek hata/uyuşmazlık), `2=BLOCKED` (gerçek derleyici veya EXE yok). Bir raporda `BLOCKED` varken hiçbir S kaydı kapanmış sayılmaz.

## Dosyalar

- `degistirilmis_kaynaklar/`: 1–12 turların birikimli kaynak dosyaları (17 adet).
- `kod_onerileri/TUR1_TUR12_BIRLESIK_20261028.patch`: Önceki turların birleşik yaması. **Hazırlayıcı bu dosyayı tekrar uygulamaz**, güncel 17 dosyayı tek seferde yerleştirir.
- `tests/manifest.json`: 25 kaynak programı, beklenen stdout veya beklenen hata metni.
- `tests/tur7` / `tests/tur8` / `tests/tur9` / `tests/tur10`: Testler ve beklenti dosyaları.
- `tests/tur10_js_empty_array_contract.cjs`, `tests/tur11_js_bounds.test.cjs`, `tests/tur12_js_bounds.test.cjs`: Gerçek Node testleri.
- `tools/tur13_hazirla.py`: Temiz sürümü güvenli bir çalışma dizinine çıkartır; özgün kaynak dosyalarının SHA256'sını kontrol eder.
- `tools/tur13_kabul.py`: Statik kaynak, JS ve gerçek motor kabul denetimlerini çalıştırır; raporu üretir.
- `reports/GERCEK_ORTAM_KOSUSU.json`, `reports/TEMIZ_KAYNAKTAN_KOSU.json`: Bu turda gerçekten yapılan denetimler.
- `ai_koordinasyon/TUR13_GERCEK_DERLEME_KAPISI_VE_SORUN_DURUMU.md`: Kök neden, çözüm, açık riskler ve sonraki sıralı işler.

## Açık sorun politikası

S-097/S-101/S-103: Alt düzeltmeler ve testler bulunuyor ama Win64 / AST / MIR tam kabul yok. S-105: Arayüz çağrılarının gerçek EXE testi gerekiyor. S-111: Gerçek `-time-passes` öncesi/sonrası ölçüm gerekiyor. `DECLARE` isteğe bağlı ve tercih edilir; `OF SHADOW` henüz tasarım kararıdır. Test sonucu yerine varsayım kullanılmayacak.
