param(
    [string]$RunId = "validate_all",
    [string]$BuildRoot = "",
    [string]$OutJson = "",
    [switch]$SkipBuild,
    [switch]$FailFast
)
$ErrorActionPreference = "Stop"
$toolDir = $PSScriptRoot
$srcRoot = Split-Path -Parent $toolDir
$repoRoot = Split-Path -Parent $srcRoot
if ([string]::IsNullOrWhiteSpace($BuildRoot)) { $BuildRoot = Join-Path $repoRoot "build" }
$distDir = Join-Path $repoRoot ("reports\current\validate_all_" + $RunId)
if ([string]::IsNullOrWhiteSpace($OutJson)) { $OutJson = Join-Path $distDir "validate_all_gate.json" }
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
$cliRegistryJson = Join-Path $distDir "cli_registry_check.json"
$cliRegistryCsv = Join-Path $distDir "cli_registry_check.csv"
$lexerSurfaceJson = Join-Path $distDir "frontend\lexer\lexer_surface_manifest.json"
$lexerSurfaceCsv = Join-Path $distDir "frontend\lexer\lexer_surface_manifest.csv"
$lifecycleJson = Join-Path $distDir "surface\full_surface_lifecycle_matrix.json"
$lifecycleCsv = Join-Path $distDir "surface\full_surface_lifecycle_matrix.csv"
$runtimeHandlerJson = Join-Path $distDir "runtime\runtime_handler_existence_check.json"
$runtimeHandlerCsv = Join-Path $distDir "runtime\runtime_handler_existence_check.csv"
$runtimeDummyJson = Join-Path $distDir "runtime\runtime_dummy_services_report.json"
$runtimeDummyCsv = Join-Path $distDir "runtime\runtime_dummy_services_report.csv"
$mirX64OpcodeJson = Join-Path $distDir "backend\mir_x64_required_opcode_gate.json"
$mirX64OpcodeCsv = Join-Path $distDir "backend\mir_x64_required_opcode_gate.csv"
$wasmSurfaceJson = Join-Path $distDir "backend\wasm_surface_matrix.json"
$wasmSurfaceCsv = Join-Path $distDir "backend\wasm_surface_matrix.csv"
$sourceClassificationJson = Join-Path $distDir "repo\source_classification.json"
$sourceClassificationCsv = Join-Path $distDir "repo\source_classification.csv"
$repoIncludeGraphCsv = Join-Path $distDir "repo\include_graph.csv"
$retiredCandidatesCsv = Join-Path $distDir "repo\retired_candidates.csv"
$activePublicApiCsv = Join-Path $distDir "repo\active_public_api.csv"

$ok = $true
$ok = (Run-Gate "lexer_surface_manifest" $py @((Join-Path $toolDir "lexer_surface_manifest.py"), "--src", $srcRoot, "--out-json", $lexerSurfaceJson, "--out-csv", $lexerSurfaceCsv) "UXB_LEXER_SURFACE_MANIFEST_FAIL") -and $ok
if ($ok -or -not $FailFast) { $ok = (Run-Gate "full_surface_lifecycle_matrix" $py @((Join-Path $toolDir "full_surface_lifecycle_matrix.py"), "--src", $srcRoot, "--manifest-json", $lexerSurfaceJson, "--manifest-csv", $lexerSurfaceCsv, "--out-json", $lifecycleJson, "--out-csv", $lifecycleCsv) "UXB_FULL_SURFACE_LIFECYCLE_MISSING") -and $ok }
if ($ok -or -not $FailFast) { $ok = (Run-Gate "full_surface_coverage" (Join-Path $toolDir "run_full_surface_coverage_gate.ps1") @("-Src", $srcRoot, "-OutCsv", $coverageCsv, "-OutJson", $coverageJson) "UXB_FULL_SURFACE_COVERAGE_FAIL") -and $ok }
if ($ok -or -not $FailFast) { $ok = (Run-Gate "include_graph_check" $py @((Join-Path $toolDir "include_graph_check.py"), "--src", $srcRoot, "--out-json", $includeJson, "--out-csv", $includeCsv) "UXB_INCLUDE_GRAPH_UNREACHABLE_ACTIVE") -and $ok }
if ($ok -or -not $FailFast) { $ok = (Run-Gate "no_placeholder_check" $py @((Join-Path $toolDir "no_placeholder_check.py"), "--src", $srcRoot, "--out-json", $placeholderJson, "--out-csv", $placeholderCsv) "UXB_NO_PLACEHOLDER_ACTIVE_MARKER") -and $ok }
if ($ok -or -not $FailFast) { $ok = (Run-Gate "validation_required_tests_check" $py @((Join-Path $toolDir "validation_required_tests_check.py"), "--src", $srcRoot, "--out-json", $requiredTestsJson, "--out-csv", $requiredTestsCsv) "UXB_REQUIRED_VALIDATION_TEST_MISSING") -and $ok }
if ($ok -or -not $FailFast) { $ok = (Run-Gate "artifact_schema_check" $py @((Join-Path $toolDir "artifact_schema_check.py"), "--src", $srcRoot, "--out-json", $artifactSchemaJson, "--out-csv", $artifactSchemaCsv, "--mode", "source") "UXB_ARTIFACT_SCHEMA_CHECK_FAIL") -and $ok }
if ($ok -or -not $FailFast) { $ok = (Run-Gate "cli_registry_check" $py @((Join-Path $toolDir "cli_registry_check.py"), "--src", $srcRoot, "--out-json", $cliRegistryJson, "--out-csv", $cliRegistryCsv) "UXB_CLI_REGISTRY_MISSING") -and $ok }
if ($ok -or -not $FailFast) { $ok = (Run-Gate "runtime_handler_existence_check" $py @((Join-Path $toolDir "runtime_handler_existence_check.py"), "--src", $srcRoot, "--out-json", $runtimeHandlerJson, "--out-csv", $runtimeHandlerCsv) "UXB_RUNTIME_HANDLER_MISSING") -and $ok }
if ($ok -or -not $FailFast) { $ok = (Run-Gate "runtime_dummy_services_report" $py @((Join-Path $toolDir "runtime_dummy_services_report.py"), "--src", $srcRoot, "--out-json", $runtimeDummyJson, "--out-csv", $runtimeDummyCsv) "UXB_RUNTIME_DUMMY_SERVICE_REPORT") -and $ok }
if ($ok -or -not $FailFast) { $ok = (Run-Gate "mir_x64_required_opcode_gate" $py @((Join-Path $toolDir "mir_x64_required_opcode_gate.py"), "--src", $srcRoot, "--out-json", $mirX64OpcodeJson, "--out-csv", $mirX64OpcodeCsv) "UXB_MIR_X64_OPCODE_EMITTER_MISSING") -and $ok }
if ($ok -or -not $FailFast) { $ok = (Run-Gate "wasm_surface_matrix" $py @((Join-Path $toolDir "wasm_surface_matrix.py"), "--src", $srcRoot, "--out-json", $wasmSurfaceJson, "--out-csv", $wasmSurfaceCsv) "UXB_WASM_SURFACE_MATRIX_FAIL") -and $ok }
# Report-only: source classification does not move/delete files and is not a release blocker by itself.
if ($ok -or -not $FailFast) { $ok = (Run-Gate "classify_sources" $py @((Join-Path $toolDir "classify_sources.py"), "--src", $srcRoot, "--out-json", $sourceClassificationJson, "--out-csv", $sourceClassificationCsv, "--include-graph-csv", $repoIncludeGraphCsv, "--retired-candidates-csv", $retiredCandidatesCsv, "--active-public-api-csv", $activePublicApiCsv) "UXB_SOURCE_CLASSIFICATION_REPORT") -and $ok }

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
    cli_registry_json = $cliRegistryJson
    cli_registry_csv = $cliRegistryCsv
    lexer_surface_json = $lexerSurfaceJson
    lexer_surface_csv = $lexerSurfaceCsv
    full_surface_lifecycle_json = $lifecycleJson
    full_surface_lifecycle_csv = $lifecycleCsv
    runtime_handler_existence_json = $runtimeHandlerJson
    runtime_handler_existence_csv = $runtimeHandlerCsv
    runtime_dummy_services_json = $runtimeDummyJson
    runtime_dummy_services_csv = $runtimeDummyCsv
    mir_x64_required_opcode_json = $mirX64OpcodeJson
    mir_x64_required_opcode_csv = $mirX64OpcodeCsv
    wasm_surface_matrix_json = $wasmSurfaceJson
    wasm_surface_matrix_csv = $wasmSurfaceCsv
    source_classification_json = $sourceClassificationJson
    source_classification_csv = $sourceClassificationCsv
    repo_include_graph_csv = $repoIncludeGraphCsv
    retired_candidates_csv = $retiredCandidatesCsv
    active_public_api_csv = $activePublicApiCsv
  }
}
$parent = Split-Path -Parent $OutJson
if ($parent -and -not (Test-Path $parent)) { New-Item -ItemType Directory -Force -Path $parent | Out-Null }
$outObj | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 $OutJson
if ($ok) { exit 0 } else { exit 1 }
