# UXOTCC Komutları — Son uXBasic Aşaması

## 1. Ortam

```powershell
$ROOT = "C:\Users\mete\Downloads\uxotcc_dual_target"
$UXB = "C:\Users\mete\Downloads\BasicOyunSource\UXBc_Clean\UXBc\uxb\bin\uxb.exe"
$GCC = "C:\msys64\ucrt64\bin\gcc.exe"
$NASM = "C:\Program Files\NASM\nasm.exe"
$WAT2WASM = "C:\msys64\ucrt64\bin\wat2wasm.exe"

Set-Location $ROOT
$env:UXB_GCC = $GCC
```

## 2. Önce Stage-0 kaynak kapıları

```powershell
& $UXB par .\src\contract_probe.uxb
& $UXB par .\src\uxotcc.uxb

& $UXB sem .\src\uxotcc.uxb `
  --semantic-json-out .\reports\uxotcc.sem.json

& $UXB mir .\src\uxotcc.uxb `
  --mir-full-json-out .\reports\uxotcc.mir.json `
  --mir-verify-json-out .\reports\uxotcc.verify.json
```

Bu dört komut PASS olmadan bootstrap işlemine geçmeyin.

## 3. uXBasic Stage-0 ile tek dosyalı UXOTCC Stage-1 üretimi

Tüm zinciri tek komutla:

```powershell
.\bootstrap\scripts\bootstrap_windows.ps1 `
  -Uxb $UXB `
  -Gcc $GCC `
  -Nasm $NASM
```

Beklenen son satırlar:

```text
WIN64 IDENTICAL ...
HOST_X64 IDENTICAL ...
WAT IDENTICAL ...
UXOTCC_FINAL_SELF_HOST_PASS
Final compiler: build\uxotcc.exe
```

Bu betik şunları yapar:

```text
src\uxotcc.uxb
  -> uXBasic Stage-0 EXE
  -> bootstrap\final\uxotcc.c
  -> Stage-1 Win64 NASM
  -> Stage-1 EXE + uxotcc_platform.c
  -> Stage-2
  -> Stage-3
  -> SHA-256 eşitliği
```

## 4. Yalnız Stage-0 hostunu üretmek

```powershell
.\scripts\build.ps1 `
  -Uxb $UXB `
  -Source ".\bootstrap\final\uxotcc.c" `
  -BootstrapMode `
  -SkipNative `
  -SkipWasm
```

Üretilenler:

```text
build\uxotcc.exe
build\program.asm
build\program.wat
```

`build\program.asm`, tek dosyalı UXOTCC Stage-1'in Win64 NASM kaynağıdır.

## 5. UXOTCC ile bir C programını derlemek

Örnek: Fibonacci

```powershell
.\bootstrap\scripts\compile_c.ps1 `
  -Compiler ".\build\uxotcc.exe" `
  -Source ".\examples\fib.c" `
  -OutBase ".\build\fib" `
  -Nasm $NASM `
  -Gcc $GCC `
  -Wat2Wasm $WAT2WASM
```

Üretilen dosyalar:

```text
build\fib.win64.asm
build\fib.host.s
build\fib.wat
build\fib.obj
build\fib.exe
build\fib.wasm
```

Native sonucu:

```powershell
.\build\fib.exe
$LASTEXITCODE
```

Beklenen:

```text
55
```

## 6. Global dizi yolunu sınamak

```powershell
.\bootstrap\scripts\compile_c.ps1 `
  -Compiler ".\build\uxotcc.exe" `
  -Source ".\examples\globals_arrays.c" `
  -OutBase ".\build\globals_arrays" `
  -Nasm $NASM `
  -Gcc $GCC `
  -Wat2Wasm $WAT2WASM

.\build\globals_arrays.exe
$LASTEXITCODE
```

Beklenen:

```text
42
```

## 7. UXOTCC'yi betiksiz çalıştırmak

```powershell
$env:UXOTCC_SOURCE = (Resolve-Path ".\examples\sum4.c").Path
$env:UXOTCC_WIN64_ASM = "$PWD\build\sum4.win64.asm"
$env:UXOTCC_HOST_ASM = "$PWD\build\sum4.host.s"
$env:UXOTCC_WAT = "$PWD\build\sum4.wat"

.\build\uxotcc.exe
```

Ardından:

```powershell
& $NASM -f win64 .\build\sum4.win64.asm -o .\build\sum4.obj
& $GCC .\build\sum4.obj -o .\build\sum4.exe

.\build\sum4.exe
$LASTEXITCODE
```

Beklenen sonuç `42`dir.

## 8. Bu noktada proje sınırı

`src\uxotcc.uxb`, yalnız bootstrap Stage-0 olarak korunacaktır. Bundan sonraki
özellikler `bootstrap\final\uxotcc.c` ve UXOTCC backendlerine eklenecektir;
uXBasic Stage-0 dil yüzeyi daha fazla büyütülmeyecektir.
