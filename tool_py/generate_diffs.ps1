Param()
$json = Get-Content compare_result.json -Raw | ConvertFrom-Json
$backupRoot = $json.backup_root
$currentRoot = $json.current_root
foreach ($f in $json.different) {
  $b = Join-Path $backupRoot $f
  $c = Join-Path $currentRoot $f
  $safeName = ($f -replace '[\\\/:]','_')
  $out = Join-Path (Get-Location) ('diff_' + $safeName + '.txt')
  $cmd = 'cmd /c fc /n "' + $b + '" "' + $c + '" > "' + $out + '"'
  Invoke-Expression $cmd
}
Write-Output "DIFFS_WRITTEN"
