# uXBasic | Tur 9 | 28 Ekim 2026

**Girdi:** `uxb(20261027-214554).zip` + 1–8. turların kaynaklara uygulandığı çalışma kopyası. **Bu turdaki gerçek düzenleme:** `src/semantic/semantic_pass_tail.fbs` (`SemValidateArrayBoundsCalls`).

## Uygulama

- 1–8. turlar sizde zaten uygulanmışsa: `kod_onerileri/TUR9_S111_UBOUND_DIM_INDEX.patch` kullanın.
- Temiz 27 Ekim arşivinde: `kod_onerileri/TUR1_TUR9_BIRLESIK_20261028.patch` kullanın.
- `degistirilmis_kaynaklar/src/` dizini: bütün turların uygulanmış kaynak dosyaları. **Patch ile beraber üzerine yazmayın.**
- Uygulama: kaynak kökünde `git apply --check PATCH; git apply PATCH`.
- Değişiklikleri uygulayıp denetlediğim kaynak çalışma kopyası: `uxb_tur9_work` (modelin ortamında). Kullanıcının yerel proje klasörüne erişilmedi.

## Yeni düzeltme: S-111 (ve S-101 boyut denetimi)

`LBOUND/UBOUND` ikinci argümanı için bildirilen gerçek boyut sayısını hesaplarken her çağrıda `ps.ast.count` kadar tarama yapılıyordu. 4. turda gelen `UXBAstNameIndexEnsure` zaten aynı adın `DIM_DECL`, `REDIM_DECL` ve `PARAM_DECL` kayıtlarını AST sırasıyla biliyor. Boyut kontrolünde de bu indeks kullanılıyor. İndeks kullanılamıyorsa eski tam taramaya dönülüyor. **Boyut sözleşmesi ve hata metni değiştirilmedi.** İndeksin bildirilen ad kapsamındaki eski yanılmaları bu turda değişmedi.

## Doğrulama sınırı

- Yama uygulanabilirliği ve geri alınması, içerik karşılaştırması: PASS.
- 2000 rastgele AST modeli × 7 ad = 14000 karşılaştırma: PASS; gerçek FreeBASIC testinin yerine geçmez.
- Önceki descriptor assembly yardımcısı GCC/Linux üzerinde yeniden derlenerek 18/18 PASS; uXBasic motor kabulü değildir. Kaynaklar `tests/tur9/descriptor_addr_asm.*` içindedir.
- Gerçek Win64 `uxb.exe`, FreeBASIC compiler, NASM, WASM ve JS end-to-end: **BU ORTAMDA ÇALIŞTIRILMADI**.
- S-097, S-101, S-103, S-105, S-111 **kapanmadı**.
- `DECLARE`: tercih edilir; zorunlu değil. `OF SHADOW`: ertelenmiş tasarım kararı.

## İçerik

`ai_koordinasyon/TUR9_S097_S111_KOK_NEDEN_VE_KABUL.md` kapsam, kök neden, karar ve kabul testlerini içerir. `tests/tur9/` içine 7 uXBasic kaynak/test taslağı ve beklenen çıkışlar eklendi. `tools/tur9_verify.py` indeks performansı için sentetik model doğrulamasıdır; compiler test koşucusu değildir.
