param(
    [string]$Root = ".",
    [switch]$NoRepair
)
$ErrorActionPreference = "Stop"
Set-Location $Root
New-Item -ItemType Directory -Force "reports/current" | Out-Null
& $py "tools/report_current_archive.py" --root . --reason adim20_layer_output_contract_gate | Out-Host

$py = if (Test-Path "..\.venv\Scripts\python.exe") { "..\.venv\Scripts\python.exe" } else { "python" }
& $py "tools/control/uxb_layer_output_contract_gate.py" --root . --strict
exit $LASTEXITCODE
