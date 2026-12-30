[CmdletBinding()]
param([string]$Uxb = '..\bin\uxb.exe')

$ErrorActionPreference = 'Continue'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
if (-not [IO.Path]::IsPathRooted($Uxb)) { $Uxb = (Resolve-Path (Join-Path $repo $Uxb)).Path }
$source = Join-Path $repo 'tests\kv_kapanis\s347_wasm_import_prune.uxb'
$out = Join-Path ([IO.Path]::GetTempPath()) ('uxb_s347_' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force $out | Out-Null
$pass = 0; $fail = 0
function Check([string]$name, [bool]$ok, [string]$detail = '') {
    if ($ok) { $script:pass++; Write-Host "PASS $name" }
    else { $script:fail++; Write-Host "FAIL $name $detail" }
}
try {
    $wat = Join-Path $out 's347.wat'
    $wasm = Join-Path $out 's347.wasm'
    & $Uxb wat $source --emit-wasm --wat-out $wat --wasm-out $wasm --out-root $out --wat2wasm (Join-Path $repo 'tools\wabt\bin\wat2wasm.exe') *> $null
    $watRc = $LASTEXITCODE
    $text = if (Test-Path -LiteralPath $wat) { Get-Content -LiteralPath $wat -Raw } else { '' }
    $imports = @([regex]::Matches($text, '\(import "ux" "([^"]+)"') | ForEach-Object { $_.Groups[1].Value })
    Check 'WAT emits and compiles' ($watRc -eq 0 -and (Test-Path -LiteralPath $wasm))
    Check 'host_call4 remains required' ($imports -contains 'host_call4') (($imports -join ', '))
    Check 'dead host_call16 is pruned' (-not ($imports -contains 'host_call16')) (($imports -join ', '))
    Check 'dead string_op is pruned' (-not ($imports -contains 'string_op')) (($imports -join ', '))
    Check 'dead print imports are pruned' (-not ($imports -contains 'print_i32') -and -not ($imports -contains 'print_f64')) (($imports -join ', '))
    $runner = Join-Path $out 'run_wasm.js'
    $raw = @(& node $runner $wasm 2>&1 | ForEach-Object { "$_" })
    $actual = (($raw | Where-Object { $_.Trim() -ne '' -and $_ -notmatch '^INFO:' }) -join "`n").Trim()
    Check 'WASM positive execution' ($LASTEXITCODE -eq 0 -and $actual -eq '1') $actual

    $coreSource = Join-Path $repo 'tests\wasm_yonlendirme\s347_uxwasmrt_core.uxb'
    $coreWat = Join-Path $out 'core.wat'
    $coreWasm = Join-Path $out 'core.wasm'
    & $Uxb wat $coreSource --emit-wasm --wat-out $coreWat --wasm-out $coreWasm --out-root $out --wat2wasm (Join-Path $repo 'tools\wabt\bin\wat2wasm.exe') *> $null
    $coreRc = $LASTEXITCODE
    Check 'uxwasmrt fixture emits' ($coreRc -eq 0 -and (Test-Path -LiteralPath $coreWasm))
    if (Test-Path -LiteralPath $coreWasm) {
        $py = Join-Path $PSScriptRoot 's347_uxwasmrt_open.py'
        $rawCore = @(& python $py --root $repo --wasm $coreWasm 2>&1 | ForEach-Object { "$_" })
        $coreText = ($rawCore -join "`n")
        Check 'uxwasmrt accepts supported host_call4 module' ($LASTEXITCODE -eq 0 -and $coreText -match 'UXWASMRT_S347_PASS') $coreText
    } else {
        Check 'uxwasmrt accepts supported host_call4 module' $false 'WASM output missing'
    }

    $negativeSource = Join-Path $repo 'tests\wasm_yonlendirme\s347_uxwasmrt_negative.uxb'
    $negativeWat = Join-Path $out 'negative.wat'
    $negativeWasm = Join-Path $out 'negative.wasm'
    & $Uxb wat $negativeSource --emit-wasm --wat-out $negativeWat --wasm-out $negativeWasm --out-root $out --wat2wasm (Join-Path $repo 'tools\wabt\bin\wat2wasm.exe') *> $null
    Check 'negative unsupported-import fixture emits' ($LASTEXITCODE -eq 0 -and (Test-Path -LiteralPath $negativeWasm))
    if (Test-Path -LiteralPath $negativeWasm) {
        $rawNegative = @(& python $py --root $repo --wasm $negativeWasm --expect-unsupported 2>&1 | ForEach-Object { "$_" })
        $negativeText = ($rawNegative -join "`n")
        Check 'uxwasmrt rejects unsupported import clearly' ($LASTEXITCODE -eq 0 -and $negativeText -match 'UXWASMRT_S347_NEGATIVE_PASS') $negativeText
    } else {
        Check 'uxwasmrt rejects unsupported import clearly' $false 'WASM output missing'
    }
} finally {
    if (Test-Path -LiteralPath $out) { Remove-Item -LiteralPath $out -Recurse -Force }
}
Write-Output "Toplam: $($pass + $fail) PASS: $pass FAIL: $fail"
if ($fail -gt 0) { exit 1 }
