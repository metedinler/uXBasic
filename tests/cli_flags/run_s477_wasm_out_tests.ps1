param(
    [string]$Uxb = ""
)

$ErrorActionPreference = 'Continue'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
if ($Uxb -eq '') { $Uxb = Join-Path $root 'bin\uxb.exe' }
$Uxb = (Resolve-Path $Uxb).Path
$source = (Resolve-Path (Join-Path $root 'tests\kv_codex\s477_wasm_out_required.uxb')).Path
$wat2wasm = (Resolve-Path (Join-Path $root 'tools\wabt\bin\wat2wasm.exe')).Path
$stamp = Get-Date -Format 'yyyyMMdd_HHmmss_fff'
$work = Join-Path $root ('reports\s477_wasm_out_' + $stamp)
New-Item -ItemType Directory -Force -Path $work | Out-Null

$missingRaw = @(& $Uxb wat $source --emit-wasm --out-root (Join-Path $work 'missing') 2>&1)
$missingRc = $LASTEXITCODE
$missing = @($missingRaw | ForEach-Object { "$($_)" })
$missingText = $missing -join "`n"
$positiveWasm = Join-Path $work 'positive\program.wasm'
$positiveRaw = @(& $Uxb wat $source --emit-wasm --wasm-out $positiveWasm --wat2wasm $wat2wasm --out-root (Join-Path $work 'positive') 2>&1)
$positiveRc = $LASTEXITCODE
$positive = @($positiveRaw | ForEach-Object { "$($_)" })
$runner = Join-Path (Split-Path $positiveWasm -Parent) 'run_wasm.js'

$negativePass = $missingRc -eq 20 -and $missingText -match 'CLI_WASM_OUT_REQUIRED'
$positivePass = $positiveRc -eq 0 -and (Test-Path -LiteralPath $positiveWasm) -and (Test-Path -LiteralPath $runner)
$report = [ordered]@{
    test = 'S-477 wasm-out required'
    compiler = $Uxb
    negative = [ordered]@{ pass = $negativePass; exit = $missingRc; text = $missingText }
    positive = [ordered]@{ pass = $positivePass; exit = $positiveRc; wasm = $positiveWasm; runner = $runner; text = ($positive -join "`n") }
}
$reportPath = Join-Path $work 's477_result.json'
$report | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $reportPath -Encoding utf8
if ($negativePass) { 'PASS S-477 negative: missing --wasm-out is rejected' } else { 'FAIL S-477 negative' }
if ($positivePass) { 'PASS S-477 positive: wasm and runner are materialized' } else { 'FAIL S-477 positive' }
"REPORT=$reportPath"
if (-not ($negativePass -and $positivePass)) { exit 1 }
exit 0
