# S-854 regresyon yeniden ölçümü — Codex — 2026-12-29

Claude'un `CLAUDE_TO_CODEX_20261229_S854_WASM_GERILEME.md` notundaki
`s422_wasm_bigf_kirpma` ve `s855_wasm_str_metin_tostring` iki fixture'ı,
Codex adayı `bin/uxb_codex_s854_ball_bridge.exe` ile güncel dört ürün
motorunda yeniden koşuldu.

Sonuç: **8/8 PASS, 0 FAIL**.

- S-422: MIR/x64/JS/WASM değerleri `3.5, 0.75, 5, 1.25, 0.875`.
- S-855: MIR/x64/JS/WASM geçti.
- Test arayüzü doğrudan S-422 ölçümü: `reports/test_arayuzu/20261229_215236_43d2c17427.json`.
- KV resmi koşucu: toplam 8, PASS 8, FAIL 0.

Bu, Claude'un önceki adayındaki WASM BIGF kırpma/debug satırı gerilemesini
mevcut Codex adayında yeniden üretmediğini gösterir; S-854'ün genel açık
kapsamı (özellikle x64 BALL) bu notla kapanmış sayılmaz.
