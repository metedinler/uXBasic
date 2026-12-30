param([string]$StepName = "run")
$ErrorActionPreference = "Stop"
function Find-UxbRoot {
  $p = (Get-Location).Path
  if ([string]::IsNullOrWhiteSpace($p)) { throw "current path is empty" }
  while ($true) {
    if ((Test-Path (Join-Path $p "src\main.bas")) -and (Test-Path (Join-Path $p "reports"))) { return $p }
    $parent = Split-Path $p -Parent
    if ([string]::IsNullOrWhiteSpace($parent) -or $parent -eq $p) { throw "uXBasic root not found" }
    $p = $parent
  }
}
$root = Find-UxbRoot
$current = Join-Path $root "reports\control\current"
$history = Join-Path $root "reports\control\history"
New-Item -ItemType Directory -Force -Path $history | Out-Null
if (Test-Path $current) {
  $files = Get-ChildItem $current -Recurse -File -ErrorAction SilentlyContinue
  if ($files.Count -gt 0) {
    $stamp = Get-Date -Format "yyyyMMdd_HHmmss"
    $safeStep = $StepName -replace '[^A-Za-z0-9_\-]','_'
    $dest = Join-Path $history ("${stamp}_${safeStep}")
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    $items = Get-ChildItem $current -Force -ErrorAction SilentlyContinue
    foreach ($it in $items) {
      $moved = $false
      for ($try = 0; $try -lt 3 -and -not $moved; $try++) {
        try {
          Move-Item -LiteralPath $it.FullName -Destination $dest -Force -ErrorAction Stop
          $moved = $true
        } catch {
          Start-Sleep -Milliseconds 250
        }
      }

      if (-not $moved) {
        try {
          $dst = Join-Path $dest $it.Name
          Copy-Item -LiteralPath $it.FullName -Destination $dst -Recurse -Force -ErrorAction Stop
        } catch {
          # Keep gate runners alive even if one report file is locked.
        }
      }
    }

    # Always keep a zip copy of the archived run in history.
    try {
      $zipPath = "${dest}.zip"
      if (Test-Path $zipPath) {
        Remove-Item -LiteralPath $zipPath -Force -ErrorAction SilentlyContinue
      }
      Compress-Archive -Path (Join-Path $dest "*") -DestinationPath $zipPath -CompressionLevel Optimal -Force
    } catch {
      # Non-fatal: preserve move/copy behavior even if zip fails.
    }
  }
}
New-Item -ItemType Directory -Force -Path $current | Out-Null
