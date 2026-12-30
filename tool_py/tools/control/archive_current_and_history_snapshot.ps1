param(
  [string]$StepName = "manual_snapshot"
)

$ErrorActionPreference = "Stop"

function Find-UxbRoot {
  $p = (Get-Location).Path
  while ($true) {
    if ((Test-Path (Join-Path $p "src\\main.bas")) -and (Test-Path (Join-Path $p "reports\\control"))) { return $p }
    $parent = Split-Path $p -Parent
    if ([string]::IsNullOrWhiteSpace($parent) -or $parent -eq $p) { throw "uXBasic root not found" }
    $p = $parent
  }
}

$root = Find-UxbRoot
$current = Join-Path $root "reports\\control\\current"
$history = Join-Path $root "reports\\control\\history"
New-Item -ItemType Directory -Force -Path $history | Out-Null

$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$safeStep = $StepName -replace '[^A-Za-z0-9_\\-]','_'
$dest = Join-Path $history ("${stamp}_${safeStep}")
New-Item -ItemType Directory -Force -Path $dest | Out-Null

if (Test-Path $current) {
  Copy-Item -Path (Join-Path $current "*") -Destination $dest -Recurse -Force -ErrorAction SilentlyContinue
}

$runZip = "${dest}.zip"
if (Test-Path $runZip) { Remove-Item -LiteralPath $runZip -Force -ErrorAction SilentlyContinue }
Compress-Archive -Path (Join-Path $dest "*") -DestinationPath $runZip -CompressionLevel Optimal -Force

$historySnapDir = Join-Path $history ("${stamp}_${safeStep}_history_index")
New-Item -ItemType Directory -Force -Path $historySnapDir | Out-Null
Get-ChildItem $history -Directory | Sort-Object LastWriteTime -Descending | Select-Object Name,LastWriteTime | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 (Join-Path $historySnapDir "history_index.json")
Get-ChildItem $history -File -Filter *.zip | Sort-Object LastWriteTime -Descending | Select-Object Name,Length,LastWriteTime | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 (Join-Path $historySnapDir "history_zip_index.json")

$historyZip = Join-Path $history ("${stamp}_${safeStep}_history_index.zip")
if (Test-Path $historyZip) { Remove-Item -LiteralPath $historyZip -Force -ErrorAction SilentlyContinue }
Compress-Archive -Path (Join-Path $historySnapDir "*") -DestinationPath $historyZip -CompressionLevel Optimal -Force

Write-Output $dest
Write-Output $runZip
Write-Output $historyZip
