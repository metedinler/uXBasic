# uXBasic Sorun Çözüm 10. Tur (28.10.2026)

Kaynak: `uxb(20261027-214554).zip`. İlk 9 turun kod yamaları çalışma kopyasına uygulanmış, bu kopya üzerinde S-101 `DIM a()` onarımı geliştirilmiştir.

## Dizinler

- `degistirilmis_kaynaklar/src/...`: 1–10 tur boyunca düzenlenmiş tam `.fbs` kaynak dosyaları (yalnız değişen dosyalar).
- `kod_onerileri/TUR10_S101_BOS_DINAMIK_DIZI.patch`: yalnızca 10. tur, **9. turun uygulandığı** kaynakta kullanılmalı.
- `kod_onerileri/TUR1_TUR10_BIRLESIK_20261028.patch`: özgün 27 Ekim kaynakları için birleşik yama.
- `tests/tur10/*.uxb`: kaynak programları; `.expected.txt` ve `.expected_error.txt` hedef çıktılar, henüz compiler kabul testi değildir.
- `tests/tur10/js_empty_array_contract.cjs`: özgün JS runtime'ı yükleyerek çalışan 8 kontrol.
- `tests/tur10/wasm_bridge_contract.cjs`: mevcut WASM bridge'in 80–85 case gövdelerinden çıkarılan 6 kontrol; WAT modülü koşmaz.
- `runtime/js/common/ux_runtime_core.js`: özgün JS runtime dosyası (test bağımlılığı, kaynak değişikliği değil).
- `ai_koordinasyon/TUR10_S101_KOK_NEDEN_COZUM_KABUL_TR.md`: kanıt, mimari karar, açık riskler, kabul ölçütleri.

## Uygulama (Git)

Özgün 27 Ekim kaynak ağacının kökünde:

```bash
git apply --check TUR1_TUR10_BIRLESIK_20261028.patch
git apply TUR1_TUR10_BIRLESIK_20261028.patch
```

9. tur uygulanmış ağaçta **yalnızca** `TUR10_S101_BOS_DINAMIK_DIZI.patch` kullanılmalıdır. İkisini birlikte uygulamayın. Windows projeye uygulanmadan önce sürüm kontrolünde değişikliklerin gözden geçirilmesi önerilir.

## Çalıştırılmış testler

```bash
node tests/tur10/js_empty_array_contract.cjs
node tests/tur10/wasm_bridge_contract.cjs
```

JS: **8/8 PASS**; WASM bridge: **6/6 PASS**. Gerçek FreeBASIC/uXBasic derleme ve altı motor regresyonu bu ortamda çalıştırılmamıştır. S-101 kapalı sayılmaz.
