param(
    [string]$OutJson = "reports\current\validate_all_gate.json",
    [switch]$SkipBuild,
    [switch]$FailFast
)
$ErrorActionPreference = "Stop"
$toolDir = $PSScriptRoot
$srcRoot = Split-Path -Parent $toolDir
$distDir = Join-Path $srcRoot "reports\current\validate_all"
New-Item -ItemType Directory -Force -Path $distDir | Out-Null

$results = @()
function Run-Gate($Name, $Command, $Arguments, $Code) {
    & $Command @Arguments
    $exitCode = $LASTEXITCODE
    $status = if ($exitCode -eq 0) { "PASS" } else { "FAIL" }
    $script:results += [ordered]@{ name=$Name; status=$status; exit_code=$exitCode; code=$Code }
    if ($exitCode -ne 0 -and $FailFast) {
        Write-Host "$Name failed with $Code"
        return $false
    }
    return $true
}

$py = "python"
& $py (Join-Path $toolDir "report_current_archive.py") --root $srcRoot --reason validate_all_gate | Out-Host
$coverageJson = Join-Path $distDir "full_surface_coverage.json"
$coverageCsv = Join-Path $distDir "full_surface_coverage.csv"
$includeJson = Join-Path $distDir "include_graph_check.json"
$includeCsv = Join-Path $distDir "include_graph_check.csv"
$placeholderJson = Join-Path $distDir "no_placeholder_check.json"
$placeholderCsv = Join-Path $distDir "no_placeholder_check.csv"
$requiredTestsJson = Join-Path $distDir "validation_required_tests_check.json"
$requiredTestsCsv = Join-Path $distDir "validation_required_tests_check.csv"
$artifactSchemaJson = Join-Path $distDir "artifact_schema_check.json"
$artifactSchemaCsv = Join-Path $distDir "artifact_schema_check.csv"

$ok = $true
$ok = (Run-Gate "full_surface_coverage" (Join-Path $toolDir "run_full_surface_coverage_gate.ps1") @("-Src", $srcRoot, "-OutCsv", $coverageCsv, "-OutJson", $coverageJson) "UXB_FULL_SURFACE_COVERAGE_FAIL") -and $ok
if ($ok -or -not $FailFast) { $ok = (Run-Gate "include_graph_check" $py @((Join-Path $toolDir "include_graph_check.py"), "--src", $srcRoot, "--out-json", $includeJson, "--out-csv", $includeCsv) "UXB_INCLUDE_GRAPH_UNREACHABLE_ACTIVE") -and $ok }
if ($ok -or -not $FailFast) { $ok = (Run-Gate "no_placeholder_check" $py @((Join-Path $toolDir "no_placeholder_check.py"), "--src", $srcRoot, "--out-json", $placeholderJson, "--out-csv", $placeholderCsv) "UXB_NO_PLACEHOLDER_ACTIVE_MARKER") -and $ok }
if ($ok -or -not $FailFast) { $ok = (Run-Gate "validation_required_tests_check" $py @((Join-Path $toolDir "validation_required_tests_check.py"), "--src", $srcRoot, "--out-json", $requiredTestsJson, "--out-csv", $requiredTestsCsv) "UXB_REQUIRED_VALIDATION_TEST_MISSING") -and $ok }
if ($ok -or -not $FailFast) { $ok = (Run-Gate "artifact_schema_check" $py @((Join-Path $toolDir "artifact_schema_check.py"), "--src", $srcRoot, "--mode", "source", "--out-json", $artifactSchemaJson, "--out-csv", $artifactSchemaCsv) "UXB_ARTIFACT_SCHEMA_CONTRACT_FAIL") -and $ok }

$status = if ($ok) { "PASS" } else { "FAIL" }
$outObj = [ordered]@{
  schema = "uxb.validate_all_gate.v2"
  status = $status
  skip_build = [bool]$SkipBuild
  gates = $results
  artifacts = [ordered]@{
    full_surface_coverage_json = $coverageJson
    full_surface_coverage_csv = $coverageCsv
    include_graph_json = $includeJson
    include_graph_csv = $includeCsv
    no_placeholder_json = $placeholderJson
    no_placeholder_csv = $placeholderCsv
    validation_required_tests_json = $requiredTestsJson
    validation_required_tests_csv = $requiredTestsCsv
    artifact_schema_json = $artifactSchemaJson
    artifact_schema_csv = $artifactSchemaCsv
  }
}
$parent = Split-Path -Parent $OutJson
if ($parent -and -not (Test-Path $parent)) { New-Item -ItemType Directory -Force -Path $parent | Out-Null }
$outObj | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 $OutJson
if ($ok) { exit 0 } else { exit 1 }
