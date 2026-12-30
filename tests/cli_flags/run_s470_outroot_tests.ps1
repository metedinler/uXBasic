[CmdletBinding()]
param([string]$Uxb = (Join-Path $PSScriptRoot '..\bin\uxb.exe'))

$ErrorActionPreference = 'Stop'
$source = Join-Path $PSScriptRoot '..\kv_codex\s470_outroot_two_char.uxb'
$root = 'k1'

$positive = @(& $Uxb run $source --interpreter-backend MIR --out-root $root --run-id s470_cli_positive 2>&1 | ForEach-Object { "$($_)" })
$positiveRc = $LASTEXITCODE
if ($positiveRc -ne 0 -or -not (Test-Path -LiteralPath $root) -or -not (Test-Path -LiteralPath "$root\s470_cli_positive")) {
    throw "S-470 positive failed: rc=$positiveRc root=$((Test-Path -LiteralPath $root)) run=$((Test-Path -LiteralPath "$root\s470_cli_positive"))`n$($positive -join "`n")"
}

$negative = @(& $Uxb run $source --interpreter-backend MIR --out-root $source --run-id s470_cli_negative 2>&1 | ForEach-Object { "$($_)" })
$negativeRc = $LASTEXITCODE
$negativeText = $negative -join "`n"
if ($negativeRc -ne 15 -or $negativeText -notmatch 'report write open failed') {
    throw "S-470 negative failed: rc=$negativeRc`n$negativeText"
}

Write-Host 'S-470 CLI out-root positive/negative: PASS'
exit 0
