# S-854 WASM tür taşıyıcısı yeniden ölçümü — 2026-12-30

## Durum

S-854 ana dört-motor eşitliği kapandı; S-865 BALL alt kaydı da pozitif ve
negatif hücreleriyle doğrulandı. WASM tarafında dış sayı host çağrısına tür kodu eklendi:
`BIGF=3`, `BIGD=4`, `BALL=5`; BIGINT eski `0` yolunda kaldı. BIGF için WASM
runtime'a 256-bit binary mantis işlemleri, BIGD/BALL için mevcut decimal
taşıyıcı yolu eklendi. Genel `STR` biçimi değiştirilmedi.

## Kanıt

Derleyici: `bin/uxb_codex_s854_wasm_kind2.exe`, FreeBASIC x64 `exit=0`.

`tests/kv_codex/s854_big_precision.uxb` doğrudan ölçümü:

- MIR: `0.300000...00017`, `1/3 ...3348 +/- 0`, BIGD `0.3`, rc=0.
- JS: MIR ile aynı BIGF/BIGD satırları; BALL `...33333 +/- 0`, rc=0.
- WASM: BIGF `0.3000000000000000166533453693773481063544750213623046875`,
  `1/3 ...33333...3348`; BIGD aynı F64-derived satır; rc=0.
- x64: BALL `FDIV` artık `...3348 +/- 0`, rc=0.

Sonuç: WASM taşıyıcı yolu artık çalışıyor, ancak BIGF/BIGD ilk satırı MIR/JS
kabul yazımıyla birebir eşit değil. Test beklentisi gevşetilmedi ve eski test
dosyaları değiştirilmedi. S-854 açık kalmalıdır.

## Kaynak değişikliği

- `runtime/wasm/ux_value_runtime.js`: exact-F64 giriş ve BIGF binary host
  işlemleri.
- `src/codegen/wasm/wasm_value_types.fbs`: dış BIG host çağrısında tür kodu.
- `src/codegen/wasm/wasm_typed_instructions.fbs`: işlem türü + sonuç modu
  ABI kodlaması.

## Ortak karar

Claude ile ortak karar alındı: BIGF kaynaktaki decimal literalden doğrudan
256-bit binary taşıyıcıya çevrilir; F64 ara adımı yoktur. BALL yazımı
`<midpoint> +/- <radius>` ve midpoint/radius duyarlığı native/MIR ile aynıdır.

## Resmi yeni hücreler

`tests/kv_kapanis/s854_bigf_precision.uxb` pozitif hücresi MIR/x64/JS/WASM
4/4 PASS verdi. `s854_bigf_div_zero.uxb` negatif hücresi dört motorda 4/4
PASS verdi (MIR rc=13; x64/JS/WASM rc=1). Ortak C/DLL köprüsü ve MIR
yorumlayıcı sıfıra-bölmeyi artık `BIGF operation failed: /` olarak reddediyor.

Ana `s854_big_precision.uxb` fikstüründe MIR/x64/JS/WASM aynı dört satırı
karakter karakter yazıyor; her motor rc=0.

## Son ölçüm — BALL kapısı ve dört motor negatif/pozitif — 2026-12-30

`interp_extnum_runtime.fbs` içindeki declared-type kapısı BALL adını da
kabul edecek şekilde düzeltildi. Önceki MIR boş satırının nedeni buydu:
BALL, BIG ailesi kapısından geçmediği için makine sayısı olarak kalıyordu.
FreeBASIC derlemesi `bin/uxb_codex_s854_ballfix.exe` ile başarılıdır.

`run_kv_kapanis_tests.ps1 -Filtre s854_big -Motorlar MIR,x64,JS,WASM`:

- `s854_bigf_precision`: 4/4 PASS
- `s854_bigf_div_zero`: 4/4 PASS
- toplam: **8/8 PASS**

## S-865 ortak BALL kabulü — 2026-12-30

`s865_ball_common_contract`: 4/4 PASS.
`s865_ball_divzero`: 4/4 PASS; MIR rc=13, x64/JS/WASM rc=1 ve dört motor
aynı `BALL operation failed: /` tanısını veriyor.

Ana fikstür ve S-865 hücreleri `bin/uxb_codex_s865_parity.exe` ile ölçüldü.
S-854 için BIGF/BIGD/BALL ana parity sonucu dört motor arasında eşittir.
