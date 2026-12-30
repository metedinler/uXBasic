# uXBasic 12. Tur (28.10.2026)

## Özet

**Gerçek düzeltme:** S-101 JS dizi oluşturma, REDIM ve LBOUND/UBOUND alt/üst sınır metaverisinin doğrulanması. 11. turdaki dizi indeks koruması korunuyor. Yeni Node regresyonları önce 5/18, sonra 18/18; gömülü runtime da 18/18.

## Paket

- `degistirilmis_kaynaklar/`: 27 Ekim kaynaklarına 1–12. turlar uygulanmış **17 değişen dosya**. Tam kaynak ağacı değildir.
- `kod_onerileri/TUR12_JS_ARRAY_SHAPE_GUARD.patch`: İlk 11 tur uygulanmış kaynağa yalnız yeni tur yaması.
- `kod_onerileri/TUR1_TUR12_BIRLESIK_20261028.patch`: Temiz 27 Ekim kaynağına **tek** birleşik yama.
- `tests/`: JS Node regresyonları.
- `logs/`: önce/sonra ve eski testlerin koşu kayıtları.
- `ai_koordinasyon/`: kök neden, kanıt ve açık alt işler.
- `tools/TUR11_WINDOWS_KABUL.ps1`: Eski turdan Win64 gerçek derleme/test denemesi, bu ortamda çalıştırılmadı.

## Uygulama

Önceki **on bir tur zaten uygulanmışsa** kaynak kökünde:

```sh
git apply --check /yol/TUR12_JS_ARRAY_SHAPE_GUARD.patch
git apply /yol/TUR12_JS_ARRAY_SHAPE_GUARD.patch
```

Hiçbiri uygulanmamış **temiz 27 Ekim kaynağına** tek başına `TUR1_TUR12_BIRLESIK_20261028.patch` uygulanır. Her iki yamayı birlikte **uygulamayın**. Alternatif olarak `degistirilmis_kaynaklar` altındaki 17 dosya kendi göreli yollarıyla yerine konabilir.

Yeni JS testleri:

```sh
node tests/tur12_js_bounds.test.cjs runtime/js/common/ux_runtime_core.js
```

Önceki tur regresyonları aynı şekilde `tests/tur11_js_bounds.test.cjs` ve `tests/tur10_js_empty_array_contract.cjs` ile çalıştırılabilir.

**Durum:** JS alt kusuru için çalıştırılmış testler başarılı. FreeBASIC/Win64/AST/MIR/JS codegen/WASM uçtan uca kabul yapılmadı; S-101 ve bağlı kayıtlar açık.
