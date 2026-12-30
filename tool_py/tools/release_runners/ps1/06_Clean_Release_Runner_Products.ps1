param(
    [string]$Root = "",
    [switch]$Force
)
. (Join-Path (Split-Path -Parent $PSCommandPath) "UXB-Common.ps1")
$rootPath = Get-UxbRunnerRoot $Root
$target = Join-Path $rootPath "products\release_runner"
if (-not (Test-Path $target)) { Write-Host "Temizlenecek klasor yok: $target"; exit 0 }
if (-not $Force) { throw "Silmek icin -Force kullan: $target" }
Remove-Item $target -Recurse -Force
Write-Host "Silindi: $target"
