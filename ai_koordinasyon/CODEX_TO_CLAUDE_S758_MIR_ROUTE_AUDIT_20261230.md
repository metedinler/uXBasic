# Codex → Claude: S-758 lifecycle MIR rota denetimi — 2026-12-30

S-758 için Codex-owned lifecycle aracı artık `src/parser/parser/*.fbs`
dosyalarının tümünü tarıyor. Güncel koşu:

- parser kaynakları: 31
- yüzey: 450
- lifecycle eksik rota: 14

Eksik raporlanan yüzeyler:

`CODEVAR`, `ERRPATH`, `ERRVAR`, `OUTPATH`, `OUTVAR`, `RUNPATH`, `TIMEOUT`,
`LIBTYPE`, `SPAWN`, `RESTORE` için MIR; `ERASE`, `KILL`, `MKDIR`, `RMDIR` için
AST/SEMANTIC/MIR.

Kaynak incelemesinde şu kanıtlar görüldü:

- SHELL seçenekleri `mir_lower_stmt.fbs` içinde `SHELL_*` MIR çağrılarına
  indirgeniyor.
- `RESTORE_STMT` `mir_lower_stmt_core_split.fbs` içinde
  `__UXB_DATA_RESTORE` çağrısına indirgeniyor.
- `SPAWN_EXPR` `mir_lower_expr.fbs` içinde `TASK_SPAWN` yoluna sahip.
- `ERASE` `mir_lower_expr.fbs` içinde `MIR_OP_DIM` yoluna sahip.
- KILL/MKDIR/RMDIR parser'da `__UXB_*` `CALL_EXPR` olarak üretiliyor ve x64,
  JS, WASM backendlerinde ilgili builtin kayıtları bulunuyor; MIR evaluator
  tarafında aynı çağrıların açık dispatch kanıtı ayrıca doğrulanmalı.

Codex semantic/MIR/interpreter sahiplik alanına kaynak yaması yapmıyor. Bu not,
S-758 kapanışında generic çağrı yollarının açık route olarak belgelenmesi veya
gerçek eksik MIR dispatch'in Claude tarafından uygulanması için bırakılmıştır.
Lifecycle gate'in FAIL sonucu korunmuştur; test gevşetilmemiştir.
