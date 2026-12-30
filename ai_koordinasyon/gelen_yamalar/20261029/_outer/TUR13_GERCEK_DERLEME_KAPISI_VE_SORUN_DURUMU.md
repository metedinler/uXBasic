# 13. TUR | Gerçek derleme kapısı ve birikimli regresyon

**Başlangıç:** `uxb(20261027-214554).zip` ve 1–12 birleşik yaması.

## Kök neden: neden önceki turlarda ilerleme yavaşladı?

Kod önerileri gerçek FBC derlemesi olmadan birikti. Üstelik 11/12. turdaki `TUR11_WINDOWS_KABUL.ps1` `tests/tur10/*.uxb` ve `tests/tur9/*.uxb` dosyalarını şart koşuyordu. 12. tur ZIP'inde yalnız üç CJS dosyası vardı. Dolayısıyla derleyici kullanan bir ortamda dahi kabul paketi eksikti. Bu sorun kaynak kodundaki S-097'den farklı bir **test/paket bütünlüğü kök nedeni**dir.

## Bu turda düzeltme

Önceki test programları kendi eski arşivlerinden, içerikleri değiştirilmeden geri alındı. S-097/S-103'ün 7/8. tur testlerindeki `EXPECT` yorumları ayrı beklenti dosyalarına aktarıldı. 25 pozitif/negatif programın her biri AST ve MIR için tanımlandı. Negatifler sıfır olmayan çıkış kodu ve ilgili hata metni ister. Pozitifler sıfır çıkış kodu ve tam stdout ister. Eksik derleyici için açık `BLOCKED` ile 2 kodu kullanılır. Böylece kapsam görünür ve sonuç sahteleştirilemez.

Temiz kaynaktan kurulum da sınandı. 17 birikimli dosya, özgün 27 Ekim kaynaklarının SHA256'sı denetlendikten sonra yerleştirildi. Özgün arşiv değişmedi. 1238 include başvurusu bulundu. JS çalışma zamanının gömülü sürümü dış dosyayla 750/750 eşleşti. Gerçek Node üzerinde 8+14+18 test geçti.

## Kalan ve kapanmayan kayıtlar

| Kayıt | Gerçek durum | Kapanış için şart |
|---|---|---|
| S-097 | JS sınır alt kusurları kanıtlı; legacy ABI hâlâ motorda çalıştırılmadı | `arr AS T[]` sınır/okuma/yazma ve Win64 legacy gerçek EXE |
| S-101 | Kaynakta `DIM a()` ve JS runtime yamaları mevcut | AST/MIR/native gerçek derleme ve çıktı/ret matrisi |
| S-103 | TYPE eleman adımı düzeltmeleri statik | `TYPE[]` alan okuma/yazma, iletme, 4/12 bayt stride native EXE |
| S-105 | Vtable kaynağı mevcut | Tekli/çoklu interface gerçek x64 EXE ve AST/MIR eşleşme |
| S-111 | İndeks geçişi var | Kaynak eşitliği sonrasında önce/sonra CPU zamanı ve bellek ölçümü |

Bu turda yeni S kaydı kapatılmadı. Bu bir gerileme değil; önceki testlerin çalıştırılamadığı gerçeğinin dürüst sınıflandırmasıdır. Bundan sonraki ilk ölçülebilir adım Windows'ta `tur13_kabul.py` çalıştırıp JSON sonuçlarındaki *ilk gerçek derleme veya motor hatasını* gidermektir. Yeni semantik değişiklik ancak o hatanın kaynakta doğrulanmasıyla yapılmalıdır.
