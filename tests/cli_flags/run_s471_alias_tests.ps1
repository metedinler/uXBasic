[CmdletBinding()]
param([string]$Uxb = (Join-Path $PSScriptRoot '..\bin\uxb.exe'))

$ErrorActionPreference = 'Continue'
$source = Join-Path $PSScriptRoot '..\kv_codex\s470_outroot_two_char.uxb'
$out = Join-Path $PSScriptRoot '..\reports\s471_alias_cli_20261230'
New-Item -ItemType Directory -Force $out | Out-Null

$args = @('run', $source, '--interpreter-backend', 'MIR', '--out-root', $out, '--run-id', 'probe',
  '--token-json-out', "$out\tokens.json", '--tokens-json-out', "$out\token-legacy.json",
  '--parser-ast-json-out', "$out\parser.json", '--ast-json-out', "$out\ast-legacy.json")
$positiveRaw = @(& $Uxb @args 2>&1)
$positiveRc = $LASTEXITCODE
$positive = @($positiveRaw | ForEach-Object { "$($_)" })
$required = @('tokens.json', 'token-legacy.json', 'parser.json', 'ast-legacy.json')
if ($positiveRc -ne 0 -or @($required | Where-Object { -not (Test-Path -LiteralPath (Join-Path $out $_)) }).Count -ne 0) {
    throw "S-471 positive failed: rc=$positiveRc`n$($positive -join "`n")"
}
$tokenHash = (Get-FileHash (Join-Path $out 'tokens.json')).Hash
$legacyTokenHash = (Get-FileHash (Join-Path $out 'token-legacy.json')).Hash
$astHash = (Get-FileHash (Join-Path $out 'parser.json')).Hash
$legacyAstHash = (Get-FileHash (Join-Path $out 'ast-legacy.json')).Hash
if ($tokenHash -eq $legacyTokenHash -or $astHash -eq $legacyAstHash) {
    throw "S-471 alias files unexpectedly identical: token=$tokenHash/$legacyTokenHash ast=$astHash/$legacyAstHash"
}

$negDir = Join-Path $PSScriptRoot '..\reports\s471_alias_cli_negative_20261230'
New-Item -ItemType Directory -Force $negDir | Out-Null
$negativeRaw = @(& $Uxb run $source --interpreter-backend MIR --out-root $negDir --run-id negative --token-json-out "$negDir\token.json" --tokens-json-out $negDir 2>&1)
$negativeRc = $LASTEXITCODE
$negative = @($negativeRaw | ForEach-Object { "$($_)" })
if ($negativeRc -ne 22 -or ($negative -join "`n") -notmatch 'tokens\.json yazilamadi') {
    throw "S-471 negative failed: rc=$negativeRc`n$($negative -join "`n")"
}

Write-Host "S-471 CLI alias positive/negative: PASS (token=$tokenHash/$legacyTokenHash ast=$astHash/$legacyAstHash)"
exit 0
