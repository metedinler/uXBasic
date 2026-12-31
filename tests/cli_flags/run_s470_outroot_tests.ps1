[CmdletBinding()]
param([string]$Uxb = (Join-Path $PSScriptRoot '..\bin\uxb.exe'))

$ErrorActionPreference = 'Continue'
$source = Join-Path $PSScriptRoot '..\kv_codex\s470_outroot_two_char.uxb'
$root = 'k1'

$positiveRaw = @(& $Uxb run $source --interpreter-backend MIR --out-root $root --run-id s470_cli_positive 2>&1)
$positiveRc = $LASTEXITCODE
$positive = @($positiveRaw | ForEach-Object { "$($_)" })
if ($positiveRc -ne 0 -or -not (Test-Path -LiteralPath $root) -or -not (Test-Path -LiteralPath "$root\s470_cli_positive")) {
    throw "S-470 positive failed: rc=$positiveRc root=$((Test-Path -LiteralPath $root)) run=$((Test-Path -LiteralPath "$root\s470_cli_positive"))`n$($positive -join "`n")"
}

$negativeRaw = @(& $Uxb run $source --interpreter-backend MIR --out-root $source --run-id s470_cli_negative 2>&1)
$negativeRc = $LASTEXITCODE
$negative = @($negativeRaw | ForEach-Object { "$($_)" })
$negativeText = $negative -join "`n"
if ($negativeRc -ne 15 -or $negativeText -notmatch 'report write open failed') {
    throw "S-470 negative failed: rc=$negativeRc`n$negativeText"
}

Write-Host 'S-470 CLI out-root positive/negative: PASS'
exit 0
