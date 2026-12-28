[CmdletBinding()]
param(
    [string]$Uxb = $env:UXB_EXE,
    [string]$Gcc = $env:UXB_GCC,
    [string]$Nasm = "nasm"
)

$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $Root
New-Item -ItemType Directory -Force -Path bootstrap\stages,reports,build | Out-Null

function Resolve-Exe([string]$Candidate, [string[]]$Fallbacks, [string]$Label) {
    $items = @($Candidate) + $Fallbacks
    foreach ($item in $items) {
        if (-not $item) { continue }
        if (Test-Path -LiteralPath $item) { return (Resolve-Path $item).Path }
        $cmd = Get-Command $item -ErrorAction SilentlyContinue
        if ($cmd) { return $cmd.Source }
    }
    throw "$Label bulunamadi. Parametre veya ortam degiskeni verin."
}

function Invoke-Checked([string]$Label, [scriptblock]$Action) {
    Write-Host "`n== $Label =="
    & $Action
    if ($LASTEXITCODE -ne 0) { throw "$Label basarisiz. exit=$LASTEXITCODE" }
}

function Assert-SameFile([string]$A, [string]$B, [string]$Label) {
    $ha = (Get-FileHash -Algorithm SHA256 -LiteralPath $A).Hash
    $hb = (Get-FileHash -Algorithm SHA256 -LiteralPath $B).Hash
    if ($ha -ne $hb) { throw "$Label farkli: $ha != $hb" }
    Write-Host "$Label IDENTICAL $ha"
}

$Uxb = Resolve-Exe $Uxb @(".\bin\uxb.exe", "..\bin\uxb.exe", "..\..\bin\uxb.exe") "uXBasic compiler"
$Gcc = Resolve-Exe $Gcc @("gcc") "MinGW-w64 GCC"
$Nasm = Resolve-Exe $Nasm @("nasm") "NASM"

$FinalSource = (Resolve-Path "bootstrap\final\uxotcc.c").Path
$PlatformSource = (Resolve-Path "bootstrap\platform\uxotcc_platform.c").Path

# Stage-0: uXBasic ile yazılmış UXOTCC, tek dosyalı UX-C2 kaynağını derler.
Invoke-Checked "uXBasic Stage-0 -> final UX-C2 Stage-1" {
    & .\scripts\build.ps1 `
      -Uxb $Uxb `
      -Source "bootstrap\final\uxotcc.c" `
      -BootstrapMode `
      -SkipNative `
      -SkipWasm
}
Copy-Item build\uxotcc.exe bootstrap\stages\uxotcc_stage0.exe -Force
Copy-Item build\program.asm bootstrap\stages\final_stage1_win64.asm -Force
Copy-Item build\program.wat bootstrap\stages\final_stage1.wat -Force

Invoke-Checked "Assemble final Stage-1" {
    & $Nasm -f win64 bootstrap\stages\final_stage1_win64.asm `
      -o bootstrap\stages\final_stage1.obj
}
Invoke-Checked "Link final Stage-1 with platform bridge" {
    & $Gcc bootstrap\stages\final_stage1.obj `
      $PlatformSource `
      -std=c89 -O2 -o bootstrap\stages\uxotcc_stage1.exe
}

# Stage-1 aynı tek dosyalı kaynaktan Stage-2 üretir.
$env:UXOTCC_SOURCE = $FinalSource
$env:UXOTCC_WIN64_ASM = (Join-Path $Root "bootstrap\stages\final_stage2_win64.asm")
$env:UXOTCC_HOST_ASM = (Join-Path $Root "bootstrap\stages\final_stage2_host.s")
$env:UXOTCC_WAT = (Join-Path $Root "bootstrap\stages\final_stage2.wat")
Invoke-Checked "Final Stage-1 self compile" { & .\bootstrap\stages\uxotcc_stage1.exe }

Invoke-Checked "Assemble final Stage-2" {
    & $Nasm -f win64 bootstrap\stages\final_stage2_win64.asm `
      -o bootstrap\stages\final_stage2.obj
}
Invoke-Checked "Link final Stage-2" {
    & $Gcc bootstrap\stages\final_stage2.obj `
      $PlatformSource `
      -std=c89 -O2 -o bootstrap\stages\uxotcc_stage2.exe
}

# Stage-2 aynı kaynağı tekrar derler. Stage-2/Stage-3 çıktıları bit-bit aynı olmalıdır.
$env:UXOTCC_WIN64_ASM = (Join-Path $Root "bootstrap\stages\final_stage3_win64.asm")
$env:UXOTCC_HOST_ASM = (Join-Path $Root "bootstrap\stages\final_stage3_host.s")
$env:UXOTCC_WAT = (Join-Path $Root "bootstrap\stages\final_stage3.wat")
Invoke-Checked "Final Stage-2 deterministic self compile" { & .\bootstrap\stages\uxotcc_stage2.exe }

Assert-SameFile bootstrap\stages\final_stage2_win64.asm bootstrap\stages\final_stage3_win64.asm "WIN64"
Assert-SameFile bootstrap\stages\final_stage2_host.s bootstrap\stages\final_stage3_host.s "HOST_X64"
Assert-SameFile bootstrap\stages\final_stage2.wat bootstrap\stages\final_stage3.wat "WAT"

Copy-Item bootstrap\stages\uxotcc_stage2.exe build\uxotcc.exe -Force
Write-Host "`nUXOTCC_FINAL_SELF_HOST_PASS"
Write-Host "Final compiler: build\uxotcc.exe"
