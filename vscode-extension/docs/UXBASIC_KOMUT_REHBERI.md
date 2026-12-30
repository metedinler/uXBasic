# uXBasic VSCode Komut Rehberi (Copilot/Codex için)

English name: `uXBasic VSCode Command Guide`  
Amaç: VSCode eklentisindeki uXBasic komutlarının anlamını ve beklenen çıktıları tek yerden anlatmak.

## Komut Merkezi
- `uxbasic.openCommandCenter`
  - Sağ panelde Komuta Merkezi açar.
  - AST interpreter, MIR interpreter, x64 emit, JS/WAT/WASM derleme adımlarını tetikler.
  - Çıktıları panel içinde canlı gösterir.

## Çalıştırma Komutları
- `uxbasic.runCurrentAst`
  - Aktif dosyayı AST interpreter ile çalıştırır.
- `uxbasic.runCurrentMir`
  - Aktif dosyayı MIR interpreter ile çalıştırır.

## Katman JSON Komutları
- `uxbasic.exportLayerJson`
  - AST/HIR/MIR JSON çıktıları üretir.
  - Varsayılan çıktı kökü: `uxb/dist/vscode_json`.
- `uxbasic.openLayerDashboard`
  - Üretilen JSON dosyalarını sekmeli dashboard’da gösterir.

## İzleme ve Rapor Komutları
- `uxbasic.runTraceSession`
  - Trace/debug log + artifact report üretir.
- `uxbasic.openRuntimeValuesPanel`
- `uxbasic.openEventTimelinePanel`
- `uxbasic.openThreadPipePanel`
  - `session.live.json` içinden canlı görünüm sunar.

## Build Komutları
- `uxbasic.buildCompiler`
  - `uxb/compiler/scripts/build_uxb_main_64.bat` çalıştırır.
- `uxbasic.buildFpRuntime`
  - `uxb/runtime_ext/build_fp_runtime_all.bat` çalıştırır.

## Copilot/Codex Prompt Örnekleri
- "Aktif `.uxb` dosyası için AST ve MIR çıktısını karşılaştır."
- "Komuta merkezinden önce AST sonra MIR çalıştır, farkı raporla."
- "WAT ve WASM çıktı yollarını kontrol et, oluşmayan dosyayı diagnostik et."
- "x64 emit sonrası report JSON içindeki hata kodunu özetle."

## Çıktı Klasörleri
- VSCode JSON: `uxb/dist/vscode_json`
- Trace raporları: `uxb/dist/vscode_trace`
- Compiler genel çıktıları: `uxb/dist/*`

