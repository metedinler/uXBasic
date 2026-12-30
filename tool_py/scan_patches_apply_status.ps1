Param(
    [string]$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path,
    [string]$PatchRoot = ''
)
$srcRoot = Join-Path $Root 'src'
if ([string]::IsNullOrWhiteSpace($PatchRoot)) { $PatchRoot=Join-Path $Root 'UXB_KATMAN_BAZLI_COPILOT_BELGE_SETI\Patchs' }
$patchRoot = $PatchRoot
if (-not (Test-Path -LiteralPath $patchRoot)) { throw "Patch klasoru bulunamadi: $patchRoot" }
$patchFolders = Get-ChildItem -Directory -Path $patchRoot | Sort-Object LastWriteTime
$report = @()
foreach ($pf in $patchFolders) {
    $entry = [ordered]@{}
    $entry.Name = $pf.Name
    $entry.FullName = $pf.FullName
    $entry.LastWriteTime = $pf.LastWriteTime
    $applyScripts = Get-ChildItem -Path $pf.FullName -Recurse -Include 'apply_*.*','run_*.*' -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName -ErrorAction SilentlyContinue
    $entry.ApplyScripts = $applyScripts
    $patchSrcRoot = Join-Path $pf.FullName 'patch_files\src'
    $entry.TotalPatchFiles = 0
    $entry.Applied = 0
    $entry.Missing = 0
    $entry.Different = 0
    $entry.Files = @()
    if (Test-Path $patchSrcRoot) {
        $patchFiles = Get-ChildItem -Path $patchSrcRoot -Recurse -File -ErrorAction SilentlyContinue
        foreach ($pfFile in $patchFiles) {
            $rel = $pfFile.FullName.Substring($patchSrcRoot.Length + 1)
            $target = Join-Path $srcRoot $rel
            $fileEntry = [ordered]@{}
            $fileEntry.patchPath = $pfFile.FullName
            $fileEntry.targetPath = $target
            $entry.TotalPatchFiles += 1
            $fileEntry.status = 'missing'
            if (Test-Path $target) {
                try {
                    $h1 = Get-FileHash -Path $pfFile.FullName -Algorithm SHA256
                    $h2 = Get-FileHash -Path $target -Algorithm SHA256
                    if ($h1.Hash -eq $h2.Hash) { $fileEntry.status = 'applied'; $entry.Applied += 1 } else { $fileEntry.status = 'different'; $entry.Different += 1 }
                } catch {
                    $fileEntry.status = 'error'
                }
            } else {
                $entry.Missing += 1
            }
            $entry.Files += $fileEntry
        }
    }
    $report += $entry
}
$reportPath = Join-Path (Get-Location) 'scan_patches_report.json'
$csvPath = Join-Path (Get-Location) 'scan_patches_report_summary.csv'
$report | ConvertTo-Json -Depth 5 | Out-File -FilePath $reportPath -Encoding UTF8
# Summary CSV
$summary = $report | ForEach-Object {
    [PSCustomObject]@{
        Name = $_.Name
        LastWriteTime = $_.LastWriteTime
        TotalPatchFiles = $_.TotalPatchFiles
        Applied = $_.Applied
        Different = $_.Different
        Missing = $_.Missing
        ApplyScriptCount = ($_.ApplyScripts | Measure-Object).Count
    }
}
$summary | Export-Csv -Path $csvPath -NoTypeInformation -Encoding UTF8
Write-Output "SCAN_COMPLETE: $reportPath and $csvPath" 
