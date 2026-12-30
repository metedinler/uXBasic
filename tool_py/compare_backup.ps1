Param()
$uxb = Get-Location
$zips = Get-ChildItem -Path $uxb -Filter 'src(*).zip' -File | Sort-Object LastWriteTime -Descending
if ($zips.Count -eq 0) { Write-Output 'NO_ZIP_FOUND'; exit 2 }
$zip = $zips[0]
$destName = 'src_backup_compare_' + ($zip.BaseName -replace '[^0-9A-Za-z]','_')
$dest = Join-Path $uxb $destName
if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
Expand-Archive -Path $zip.FullName -DestinationPath $dest -Force

# If the extracted zip contains a top-level src folder, use it as backup root
if (Test-Path (Join-Path $dest 'src')) { $backupRoot = (Resolve-Path (Join-Path $dest 'src')).Path } else { $backupRoot = (Resolve-Path $dest).Path }
$currentRoot = (Resolve-Path 'src').Path

$backupFiles = Get-ChildItem -Recurse $backupRoot -File | ForEach-Object { $_.FullName.Substring($backupRoot.Length + 1).TrimStart('\') } | Sort-Object
$currentFiles = Get-ChildItem -Recurse $currentRoot -File | ForEach-Object { $_.FullName.Substring($currentRoot.Length + 1).TrimStart('\') } | Sort-Object

$onlyInBackup = $backupFiles | Where-Object { $_ -notin $currentFiles }
$onlyInCurrent = $currentFiles | Where-Object { $_ -notin $backupFiles }
$common = $backupFiles | Where-Object { $_ -in $currentFiles }

$different = New-Object System.Collections.Generic.List[string]
foreach ($f in $common) {
  $b = Join-Path $backupRoot $f
  $c = Join-Path $currentRoot $f
  $hb = (Get-FileHash $b -Algorithm SHA256).Hash
  $hc = (Get-FileHash $c -Algorithm SHA256).Hash
  if ($hb -ne $hc) { $different.Add($f) }
}

$report = @{
  backup = $zip.Name
  backup_root = $backupRoot
  current_root = $currentRoot
  counts = @{
    backup_total = $backupFiles.Count
    current_total = $currentFiles.Count
    onlyInBackup = $onlyInBackup.Count
    onlyInCurrent = $onlyInCurrent.Count
    different = $different.Count
    common = $common.Count
  }
  onlyInBackup = $onlyInBackup
  onlyInCurrent = $onlyInCurrent
  different = $different
}

$report | ConvertTo-Json -Depth 5 | Out-File compare_result.json -Encoding utf8

$reportText = "Backup: " + $zip.Name + "`nCounts:`n"
$reportText += (" backup_total: " + $report.counts.backup_total + "`n")
$reportText += (" current_total: " + $report.counts.current_total + "`n")
$reportText += (" onlyInBackup: " + $report.counts.onlyInBackup + "`n")
$reportText += (" onlyInCurrent: " + $report.counts.onlyInCurrent + "`n")
$reportText += (" different: " + $report.counts.different + "`n")
$reportText += (" common: " + $report.counts.common + "`n`n")
$reportText += "Different files (first 200):`n"
$reportText += ($different | Select-Object -First 200 | Out-String)
$reportText | Out-File compare_report.txt -Encoding utf8

Write-Output "COMPARE_DONE"
