param(
    [switch]$RemoveOld,
    [switch]$Force
)

$ErrorActionPreference = "Stop"
$extensionRoot = Split-Path -Parent $PSScriptRoot
$package = Get-Content (Join-Path $extensionRoot "package.json") -Raw | ConvertFrom-Json
$targetName = "$($package.publisher).$($package.name)-$($package.version)"
$extensionsRoot = Join-Path $env:USERPROFILE ".vscode\extensions"
$target = Join-Path $extensionsRoot $targetName

if ($RemoveOld) {
    & (Join-Path $PSScriptRoot "remove_old_uxbasic_extensions.ps1") -Apply
}

if ((Test-Path $target) -and -not $Force) {
    throw "Hedef zaten var: $target. Uzerine yazmak icin -Force kullanin."
}

New-Item -ItemType Directory -Force $extensionsRoot | Out-Null
Remove-Item -Recurse -Force $target -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $target | Out-Null

$exclude = @("node_modules", ".git", "*.vsix")
Copy-Item -Path (Join-Path $extensionRoot "*") -Destination $target -Recurse -Force -Exclude $exclude

Write-Host "uXBasic Workbench kuruldu: $target"
Write-Host "VS Code'u tamamen kapatip yeniden acin veya Developer: Reload Window calistirin."
