# Codex G7 — S-320 canlı ölçüm (2026-12-30)

S-320 sözleşmesi R2 ile karşılaştırıldı: `%%CONFIG_FILE` ve `%%EMBEDTEXT`
göreli yolları derleyicinin çalışma klasöründen; normal `%%INCLUDE` ise kaynak
dosyasının klasöründen çözer. Yeni testler yalnız `tests/kv_codex/` altında
tutuldu; Claude testlerine dokunulmadı.

## Dört motor kanıtı

Kaynak: `tests/kv_codex/s320_compiler_cwd_paths.uxb`.

- MIR: rc=0, `s320-embed-ok`
- x64: rc=0, `s320-embed-ok`
- JS: rc=0, `s320-embed-ok`
- WASM: rc=0, `s320-embed-ok`

Normal INCLUDE için `tests/kv_codex/s320_source_relative_include.uxb` aynı
dört motorda rc=0 ve `s320-include-relative-ok` üretti.

## Olumsuz kanıt

`s320_missing_compiler_cwd_file.uxb` dört motorda rc=2 ile aynı fail-closed
tanıyı verdi: `EMBEDTEXT source could not be read`.

Sonuç: mevcut adayda S-320 davranışı tasarımla uyumlu; kaynak yaması gerekmedi.
