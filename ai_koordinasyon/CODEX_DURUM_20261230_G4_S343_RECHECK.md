# G4 / S-343 — VARPTR hedef ret yeniden ölçümü

Bağımsız kaynak: `tests/kv_codex/s343_varptr_js_rejection.uxb`.

- JS üretimi: açık ret, `NATIVE_ONLY_UNSUPPORTED_ON_JS`, surface=`VARPTR`, rc=23.
- WASM üretimi: ret var ancak `UXB_WASM_CALL_TARGET_UNBOUND` ile geliyor; bu,
  ortak native-only hedef sözleşmesindeki beklenen `NATIVE_ONLY_UNSUPPORTED_ON_WASM`
  koduyla hizalı değil.

JS tarafı S-343 beklentisini karşılıyor. WASM sonucu Claude'un sahiplik
alanındaki WASM tanı/kapı katmanına aktarılmıştır; Codex bu ortak dosyaya
çakışmamak için yama uygulamadı.

