# uXBasic üç hat release runnerları

Bu klasörü `uxb` kökünün altına açın:

```text
uxb/tools/release_runners/
```

## Tek kaynak dosyası için

```powershell
cd C:\Users\mete\Downloads\BasicOyunSource\UXBc_Clean\UXBc\uxb

pwsh -ExecutionPolicy Bypass -File .\tools\release_runners\ps1\03_Run_Triple_Pipeline_One.ps1 `
  -Source .\xtestx\manual_threeway\hello.uxb `
  -OpenBrowser
```

## Önce örnek kaynakları oluşturmak için

```powershell
pwsh -ExecutionPolicy Bypass -File .\tools\release_runners\ps1\00_Create_Sample_Sources.ps1
```

## Toplu xtestx taraması

```powershell
pwsh -ExecutionPolicy Bypass -File .\tools\release_runners\ps1\04_Run_Triple_Pipeline_XTestX.ps1 `
  -Pattern "*.uxb" `
  -Limit 30
```

## Çıktı düzeni

```text
products/release_runner/<timestamp>/<kaynak-adı>/
  01_json_log/
  02_x64/
  03_web/
  summary.json
```

## Hatlar

1. `01_json_log`: tokens, AST, diagnostics, symbol/type JSON, runtime output.
2. `02_x64`: `program.asm`, `x64_build/program.exe`, build reportleri.
3. `03_web`: `program.js`, `program.wat`, mümkünse `program.wasm`, `index.html`, `manifest.json`.

## .uxbh notu

`.uxbh` bir header dosyasıdır. Doğrudan executable program gibi derlenmez. Script `.uxbh` verilirse geçici bir `__header_driver.uxb` üretir ve onu derler.
