Param(
    [string]$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path,
    [string]$PatchRoot = ''
)
$srcRoot = Join-Path $Root 'src'
if ([string]::IsNullOrWhiteSpace($PatchRoot)) { $PatchRoot=Join-Path $Root 'UXB_KATMAN_BAZLI_COPILOT_BELGE_SETI\Patchs' }
$patchRoot = $PatchRoot
if (-not (Test-Path -LiteralPath $patchRoot)) { throw "Patch klasoru bulunamadi: $patchRoot" }
$out = @()
$folders = Get-ChildItem -Directory -Path $patchRoot | Sort-Object LastWriteTime
foreach ($pf in $folders) {
    $entry = [ordered]@{}
    $entry.Name = $pf.Name
    $entry.LastWriteTime = $pf.LastWriteTime
    $entry.MatchSets = @()
    $patchFilesDirs = Get-ChildItem -Path $pf.FullName -Directory -Recurse -Filter 'patch_files' -ErrorAction SilentlyContinue
    if ($patchFilesDirs.Count -eq 0) { $patchFilesDirs = @() }
    foreach ($pfd in $patchFilesDirs) {
        $patchSrc = Join-Path $pfd.FullName 'src'
        if (-not (Test-Path $patchSrc)) { continue }
        $files = @()
        $patchFiles = Get-ChildItem -Path $patchSrc -Recurse -File -ErrorAction SilentlyContinue
        foreach ($pfFile in $patchFiles) {
            $rel = $pfFile.FullName.Substring($patchSrc.Length + 1)
            $target = Join-Path $srcRoot $rel
            $status = 'missing'
            if (Test-Path $target) {
                try {
                    $h1 = Get-FileHash -Path $pfFile.FullName -Algorithm SHA256 -ErrorAction Stop
                    $h2 = Get-FileHash -Path $target -Algorithm SHA256 -ErrorAction Stop
                    if ($h1.Hash -eq $h2.Hash) { $status = 'applied' } else { $status = 'different' }
                } catch {
                    $status = 'error'
                }
            }
            $files += [pscustomobject]@{ patchPath = $pfFile.FullName; targetPath = $target; relPath = $rel; status = $status }
        }
        $entry.MatchSets += [pscustomobject]@{ patchFilesRoot = $patchSrc; Total = $files.Count; Applied = ($files|Where-Object{$_.status -eq 'applied'}|Measure-Object).Count; Different = ($files|Where-Object{$_.status -eq 'different'}|Measure-Object).Count; Missing = ($files|Where-Object{$_.status -eq 'missing'}|Measure-Object).Count; Files = $files }
    }
    $out += $entry
}
$out | ConvertTo-Json -Depth 6 | Out-File -FilePath 'patchs_recursive_scan.json' -Encoding utf8
Write-Output 'RECURSIVE_SCAN_WRITTEN'