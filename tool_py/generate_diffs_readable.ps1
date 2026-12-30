Param()
$json = Get-Content compare_result.json -Raw | ConvertFrom-Json
$backupRoot = $json.backup_root
$currentRoot = $json.current_root
foreach ($f in $json.different) {
  $b = Join-Path $backupRoot $f
  $c = Join-Path $currentRoot $f
  $safeName = ($f -replace '[\\\/:]','_')
  $out = Join-Path (Get-Location) ('diff_readable_' + $safeName + '.txt')
  $leftLines = @()
  $rightLines = @()
  if (Test-Path $b) { $leftLines = Get-Content -LiteralPath $b -ErrorAction SilentlyContinue } 
  if (Test-Path $c) { $rightLines = Get-Content -LiteralPath $c -ErrorAction SilentlyContinue }
  $outLines = @()
  $outLines += "=== DIFF: $f ==="
  $outLines += ""
  $cmp = Compare-Object -ReferenceObject $leftLines -DifferenceObject $rightLines -IncludeEqual -SyncWindow 0
  foreach ($item in $cmp) {
    $prefix = $item.SideIndicator
    if ($prefix -eq '==') { $prefix = '  ' } elseif ($prefix -eq '<=') { $prefix = '< ' } elseif ($prefix -eq '=>') { $prefix = '> ' }
    $outLines += ($prefix + ($item.InputObject -join "`n"))
  }
  $outLines | Out-File $out -Encoding utf8
}
Write-Output "READABLE_DIFFS_WRITTEN"
