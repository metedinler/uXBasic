Param()
$j = Get-Content -Raw patchs_recursive_scan.json | ConvertFrom-Json
$out = @()
foreach ($p in $j) {
    $total=0; $applied=0; $different=0; $missing=0
    foreach ($ms in $p.MatchSets) {
        $total += [int]$ms.Total
        $applied += [int]$ms.Applied
        $different += [int]$ms.Different
        $missing += [int]$ms.Missing
    }
    $ts = $null
    if ($p.LastWriteTime -match '/Date\((\d+)\)/') { $ts = [datetime]::UtcNow.AddMilliseconds([int64]$Matches[1] - (Get-Date '1970-01-01').ToUniversalTime().Subtract((Get-Date '1970-01-01')).TotalMilliseconds) }
    $out += [pscustomobject]@{Name=$p.Name; LastWriteTime=$p.LastWriteTime; Timestamp=$ts; Total=$total; Applied=$applied; Different=$different; Missing=$missing}
}
$out = $out | Sort-Object Timestamp
$out | Format-Table Name, @{Label='Date';Expression={$_.Timestamp}}, Total, Applied, Different, Missing -AutoSize | Out-String -Width 300 | Out-File patchs_recursive_summary.txt -Encoding utf8
Write-Output 'SUMMARY_WRITTEN'