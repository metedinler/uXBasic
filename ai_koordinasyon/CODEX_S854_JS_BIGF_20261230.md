# S-854 — Codex JS BIGF taşıyıcı düzeltmesi (2026-12-30)

## Kapsam

Bu not yalnız Codex'in sahip olduğu JavaScript codegen/runtime alanını kapsar.
WASM ve x64/yerel BIGD-BALL kapanışı bu notla yapılmış sayılmaz. Claude'un
testleri veya `SORUN_TAKIP.md` değiştirilmedi.

## Yapılan kaynak değişiklikleri

- `runtime/js/common/ux_runtime_core.js` içindeki BIGF taşıyıcısı, yerel
  sözleşmedeki 256-bit binary significand + binary exponent modeline geçirildi.
- BIGF sabitleri JS `Number` üzerinden geçirilmedi; codegen kaynak literalini
  metin olarak `ux.extBig`'e taşıyor. Böylece literal duyarlığı kaybolmuyor.
- BIGF ADD/SUB/MUL/DIV/NEG ve karşılaştırma yolu aynı binary taşıyıcıyı kullanıyor.
- Native tanı çıktısındaki 79 ondalık basamak sınırı yuvarlama ile uygulandı.
- Gömülü runtime, `python tools/js_runtime/generate_js_runtime_fbs.py` ile
  yeniden üretildi.

## Derleme

Komut: `pwsh -NoProfile -ExecutionPolicy Bypass -File build_64.ps1 -Force`

Sonuç: FreeBASIC `exit=0`, x64 compiler üretildi.

Compiler SHA-256 (ölçüm raporundaki build):
`694EB0EE56E32BF26D4A3E559460BA4A6BD12EC8E6FBC6814D73463EDA7BB1BF`

## Ölçüm

Komut:

```powershell
$env:UXB_NATIVE_RUNTIME_DIR=(Resolve-Path 'native/uxb_runtime/build').Path
python tools/test_arayuzu/uxb_test_arayuzu.py --uxb (Resolve-Path 'bin/uxb.exe').Path --runtime $env:UXB_NATIVE_RUNTIME_DIR program tests/kv_codex/s854_big_precision.uxb --motorlar MIR,x64,JS,WASM
```

Rapor: `reports/test_arayuzu/20261230_013054_70b64a1e36.json`

- MIR BIGF `0.1+0.2` ve `1/3`: yerel referans çıktısıyla eşleşti.
- x64 BIGF iki çıktı yerel referansla eşleşti; program daha sonra mevcut
  `BALL operation failed: FDIV` nedeniyle `rc=1` ile sonlandı.
- JS BIGF iki çıktı MIR/x64 ile karakter karakter eşleşti; JS programı `rc=0`.
- WASM hâlâ `0.3` ve 80-basamaklı F64/ondalık davranışını veriyor; BIGF/BALL
  eşitliği açık.

## Durum

S-854 kapanmadı. Bu çalışma JS BIGF alt-kapsamını ilerletti; dört motor
matrisi tamamlanmadan kayıt kapatılmayacak. WASM tarafı Claude'un G3 alanında,
x64 BALL FDIV ise ortak/yerel runtime incelemesi gerektiriyor.

## Seçilmiş regresyon

S-854 sonrası G4 seçkisinde 40 motor kontrolü çalıştı: 32 PASS, 8 FAIL.
FAIL'lerin tamamı S-289 UTF-8 beklentilerinde (`s289_utf8_instr_right`,
`s289_utf8_string_parity`); BIGF yolu ile ilgisiz. Test dosyaları değiştirilmedi.
