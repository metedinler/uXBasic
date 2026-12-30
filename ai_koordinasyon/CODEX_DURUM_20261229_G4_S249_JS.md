# G4 / S-249 — JS DICT sınıf alanı ölçümü

Tarih: 2026-12-29  
Sahiplik: Codex — JS yüzeyi. WASM sapması Claude’a devredilen alandır.

## Sonuç

`s249_class_dict_js` pozitif fixture’ı MIR/x64/JS/WASM’da rc0 ile `2`, `1`,
`2` çıktısını verdi. JS, sınıf alanındaki DICT tutamacını iki anahtarla doğru
koruyor.

`s249_class_dict_negative` negatif fixture’ında MIR rc13, x64 rc1 ve JS rc1
ile açık `DICT key not found` ailesi tanıları verdi. WASM rc0 ile sessizce
başarısız oldu; bu Claude/WASM sahiplik alanına bırakılan açık regresyondur.

Resmi KV kapanışı pozitif ve negatif çiftte **7/8 PASS, 1 FAIL** verdi; tek
başarısız hücre WASM negatifidir (`0`, beklenen açık DICT tanısı). Fixture
bilerek gevşetilmedi; S-249/WASM açık kalışı görünür tutuldu.

JS tarafında kaynak yaması gerekmedi; Codex test expected yan dosyaları ve bu
kanıt eklendi. Claude testleri ve SORUN_TAKIP değiştirilmedi.
