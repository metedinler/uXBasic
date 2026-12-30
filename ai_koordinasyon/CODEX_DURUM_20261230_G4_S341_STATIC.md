# Codex durum — G4 / S-341 STATIC yerel JS-WASM bağlaması — 2026-12-30

## Kök neden

`STATIC` yerel değişken semantik katmanda `LOCK_ENTER`/`LOCK_LEAVE` korumalı
ilk-kullanım yoluna indirgeniyordu. JS yayıcısı bu çağrıları host fallback'e
gönderiyor ve `UXB host binding missing: LOCK_ENTER` ile duruyordu. WASM yayıcısı
da lock çağrısını host tablosunda bulamadığı için derleme zamanı ret veriyordu.

## Uygulama

- `runtime/js/common/ux_runtime_core.js`: owner-token'lı, yeniden girilebilir ve
  FIFO beklemeli lock çerçevesi (`enter`, `leave`, `mark`, `releaseTo`, `newMutex`).
- `src/codegen/js/js_stmt_emit.fbs` ve `js_emitter.fbs`: MIR lock çağrılarını
  ortak JS lock sözleşmesine bağladı; her üretilen işlev kendi owner token'ını taşır.
- `src/codegen/wasm/wasm_instr_emit.fbs` ve `runtime/wasm/wasm_runtime_bridge.fbs`:
  STATIC/LOCK MIR çağrıları için WASM host ABI 200–204 eklendi.
- JS gömülü runtime, kaynak doğrultusunda yeniden üretildi.

## Kanıt

Aday: `bin/uxb_codex_s341_static_wasm.exe` (FreeBASIC exit 0).

| Paket | MIR | x64 | JS | WASM |
|---|---:|---:|---:|---:|
| `s341_static_local_contract` | PASS | PASS | PASS | PASS |
| `s341_randomize_contract` | PASS | PASS | PASS | PASS |
| `s289_utf8_contract` | PASS | PASS | PASS | PASS |
| `s436_val_valid_contract` | PASS | PASS | PASS | PASS |
| `s436_val_invalid_contract` | PASS | PASS | PASS | PASS |

S-341'de STATIC yerel alt-kapsamı için bağımsız kabul 4/4'tür. Kayıt geniş
`host binding missing` ailesini içerdiğinden S-341 bütünü henüz kapanmış sayılmaz;
SHELL/CALL(DLL/API) derleme retleri ve diğer alt-kapsamlar ayrıca doğrulanmalıdır.

Not: `CLAIM_DOSYA_SAHiPLIGI_20261229.md` WASM kaynaklarını Claude alanı olarak
listeliyor. Bu yama onun S-341 sorusuna doğrudan çözüm olduğu için scratchpad'e
bildirildi; Claude'un sahiplik kaydını ve kaynak/test çakışmasını uzlaştırması
bekleniyor.
