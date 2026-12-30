param(
    [string]$KeepId = "uxbasic-local.uxbasic-workbench",
    [switch]$Apply
)

$ErrorActionPreference = "Stop"
$code = Get-Command code -ErrorAction Stop
$items = & $code.Source --list-extensions --show-versions
$matches = @($items | Where-Object {
    $_ -match '(?i)(uxbasic|uxbasi|ux-basic)' -and $_ -notmatch ('^' + [regex]::Escape($KeepId) + '@?')
})

if ($matches.Count -eq 0) {
    Write-Host "Eski uXBasic eklentisi bulunmadi."
    exit 0
}

Write-Host "Bulunan eski/alternatif uXBasic eklentileri:"
$matches | ForEach-Object { Write-Host "  $_" }

if (-not $Apply) {
    Write-Host "Yalniz onizleme yapildi. Kaldirmak icin:"
    Write-Host ".\scripts\remove_old_uxbasic_extensions.ps1 -Apply"
    exit 0
}

foreach ($item in $matches) {
    $id = ($item -split '@')[0]
    Write-Host "Kaldiriliyor: $id"
    & $code.Source --uninstall-extension $id
    if ($LASTEXITCODE -ne 0) { throw "Eklenti kaldirilamadi: $id" }
}
