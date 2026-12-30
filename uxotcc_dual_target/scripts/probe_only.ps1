[CmdletBinding()]
param([string]$Uxb = $env:UXB_EXE)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
if (-not $Uxb) { $Uxb = ".\bin\uxb.exe" }
& $Uxb par src\contract_probe.uxb
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $Uxb sem src\contract_probe.uxb --semantic-json-out reports\contract_probe.sem.json
exit $LASTEXITCODE
