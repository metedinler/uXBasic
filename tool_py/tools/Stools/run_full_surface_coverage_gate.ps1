param(
    [string]$Src = "src",
    [string]$OutCsv = "dist\full_surface_coverage.csv",
    [string]$OutJson = "dist\full_surface_coverage.json"
)
$ErrorActionPreference = "Stop"
python "$PSScriptRoot\uxb_full_surface_coverage_gate.py" --src $Src --out-csv $OutCsv --out-json $OutJson
exit $LASTEXITCODE
