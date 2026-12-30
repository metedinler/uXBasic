param(
    [Parameter(Mandatory=$true)][string]$Source,
    [string]$Root = "",
    [string]$UxbExe = "",
    [string]$OutRoot = "",
    [string]$Wat2Wasm = "",
    [ValidateSet("AST","MIR","BOTH")][string]$X64Mode = "AST",
    [switch]$RunExe,
    [switch]$OpenBrowser,
    [int]$Port = 8765
)
. (Join-Path (Split-Path -Parent $PSCommandPath) "UXB-Common.ps1")
$rootPath = Get-UxbRunnerRoot $Root
$uxb = Get-UxbExePath $rootPath $UxbExe
$runId = New-UxbRunId
$name = New-UxbSafeName $Source
if ([string]::IsNullOrWhiteSpace($OutRoot)) { $OutRoot = Join-Path $rootPath "products\release_runner\$runId\$name" }
$out = Ensure-Dir $OutRoot
$work = Ensure-Dir (Join-Path $out "work")
$sourcePath = New-HeaderDriverIfNeeded $Source $work

# 1) JSON / log / interpreter hattı
$jsonDir = Ensure-Dir (Join-Path $out "01_json_log")
$jsonArgs = @(
    $sourcePath,
    "--execmem",
    "--interpreter-backend", "AST",
    "--console-mode", "CAPTURE",
    "--tokens-json-out", (Join-Path $jsonDir "tokens.json"),
    "--preprocessed-out", (Join-Path $jsonDir "preprocessed.uxb"),
    "--parser-ast-json-out", (Join-Path $jsonDir "ast.json"),
    "--parser-diagnostics-json-out", (Join-Path $jsonDir "parser_diagnostics.json"),
    "--semantic-diagnostics-json-out", (Join-Path $jsonDir "semantic_diagnostics.json"),
    "--symbol-table-json-out", (Join-Path $jsonDir "symbols.json"),
    "--semantic-types-json-out", (Join-Path $jsonDir "types.json"),
    "--canonical-mir-json-out", (Join-Path $jsonDir "canonical_mir.json"),
    "--program-output-out", (Join-Path $jsonDir "program_output.txt"),
    "--program-output-json-out", (Join-Path $jsonDir "program_output.json"),
    "--run-report-json-out", (Join-Path $jsonDir "run_report.json"),
    "--runtime-trace-json-out", (Join-Path $jsonDir "runtime_trace.json"),
    "--out-root", $jsonDir,
    "--run-id", "json_$runId"
)
$jsonResult = Invoke-UxbLogged -Exe $uxb -Arguments $jsonArgs -WorkDir $rootPath -LogDir $jsonDir -Name "json_log"

# 2) x64 hattı
$x64Script = Join-Path (Split-Path -Parent $PSCommandPath) "01_Build_X64_Exe_One.ps1"
$x64Dir = Join-Path $out "02_x64"
$x64Args = @("-Source", $sourcePath, "-Root", $rootPath, "-UxbExe", $uxb, "-OutRoot", $x64Dir, "-X64Mode", $X64Mode)
if ($RunExe) { $x64Args += "-RunExe" }
& pwsh -ExecutionPolicy Bypass -File $x64Script @x64Args 1> (Join-Path $x64Dir "outer.stdout.log") 2> (Join-Path $x64Dir "outer.stderr.log")
$x64Rc = $LASTEXITCODE

# 3) web hattı
$webScript = Join-Path (Split-Path -Parent $PSCommandPath) "02_Build_Web_WAT_WASM_JS_One.ps1"
$webDir = Join-Path $out "03_web"
$webArgs = @("-Source", $sourcePath, "-Root", $rootPath, "-UxbExe", $uxb, "-OutRoot", $webDir, "-Port", $Port)
if (-not [string]::IsNullOrWhiteSpace($Wat2Wasm)) { $webArgs += @("-Wat2Wasm", $Wat2Wasm) }
if ($OpenBrowser) { $webArgs += "-OpenBrowser" }
& pwsh -ExecutionPolicy Bypass -File $webScript @webArgs 1> (Join-Path $webDir "outer.stdout.log") 2> (Join-Path $webDir "outer.stderr.log")
$webRc = $LASTEXITCODE

$overall = if (($jsonResult.rc -eq 0) -and ($x64Rc -eq 0) -and ($webRc -eq 0)) { "PASS" } else { "FAIL" }
$summary = [ordered]@{
    schema = "uxb-triple-pipeline-one-summary-1"
    status = $overall
    source = $sourcePath
    original_source = (Resolve-Path $Source).Path
    root = $rootPath
    uxb = $uxb
    run_id = $runId
    json_log = [ordered]@{ rc = $jsonResult.rc; dir = $jsonDir }
    x64 = [ordered]@{ rc = $x64Rc; dir = $x64Dir; exe = (Join-Path $x64Dir "x64_build\program.exe") }
    web = [ordered]@{ rc = $webRc; dir = $webDir; html = (Join-Path $webDir "browser\index.html") }
    out_dir = $out
}
$summary | ConvertTo-Json -Depth 10 | Set-Content -Encoding UTF8 -Path (Join-Path $out "summary.json")
$summary | ConvertTo-Json -Depth 10
if ($overall -eq "PASS") { exit 0 } else { exit 1 }
