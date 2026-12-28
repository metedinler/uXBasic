[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Source,
    [string]$Compiler = ".\build\uxotcc.exe",
    [string]$OutBase = ".\build\program",
    [string]$Nasm = "nasm",
    [string]$Gcc = "gcc",
    [string]$Wat2Wasm = "wat2wasm",
    [switch]$SkipNative,
    [switch]$SkipWasm
)
$ErrorActionPreference = "Stop"
$Root=(Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $Root
$Source=(Resolve-Path $Source).Path
$Compiler=(Resolve-Path $Compiler).Path
$base=[System.IO.Path]::GetFullPath($OutBase)
New-Item -ItemType Directory -Force -Path ([System.IO.Path]::GetDirectoryName($base)) | Out-Null
$env:UXOTCC_SOURCE=$Source
$env:UXOTCC_WIN64_ASM="$base.win64.asm"
$env:UXOTCC_HOST_ASM="$base.host.s"
$env:UXOTCC_WAT="$base.wat"
& $Compiler
if ($LASTEXITCODE -ne 0) { throw "UXOTCC compile failed: exit=$LASTEXITCODE" }
if (-not $SkipNative) {
    & $Nasm -f win64 "$base.win64.asm" -o "$base.obj"
    if ($LASTEXITCODE -ne 0) { throw "NASM failed" }
    & $Gcc "$base.obj" -o "$base.exe"
    if ($LASTEXITCODE -ne 0) { throw "GCC link failed" }
}
if (-not $SkipWasm) {
    & $Wat2Wasm "$base.wat" -o "$base.wasm"
    if ($LASTEXITCODE -ne 0) { throw "wat2wasm failed" }
}
Write-Host "UXOTCC_COMPILE_PASS"
Write-Host "Win64 ASM: $base.win64.asm"
Write-Host "WAT:       $base.wat"
if (-not $SkipNative) { Write-Host "EXE:       $base.exe" }
if (-not $SkipWasm) { Write-Host "WASM:      $base.wasm" }
