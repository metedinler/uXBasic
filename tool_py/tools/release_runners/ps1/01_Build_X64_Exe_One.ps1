param(
    [Parameter(Mandatory=$true)][string]$Source,
    [string]$Root = "",
    [string]$UxbExe = "",
    [string]$OutRoot = "",
    [ValidateSet("AST","MIR","BOTH")][string]$X64Mode = "AST",
    [switch]$RunExe
)
. (Join-Path (Split-Path -Parent $PSCommandPath) "UXB-Common.ps1")

$rootPath = Get-UxbRunnerRoot $Root
$uxb = Get-UxbExePath $rootPath $UxbExe
$runId = New-UxbRunId
$name = New-UxbSafeName $Source
if ([string]::IsNullOrWhiteSpace($OutRoot)) { $OutRoot = Join-Path $rootPath "products\release_runner\$runId\$name\02_x64" }
$out = Ensure-Dir $OutRoot
$work = Ensure-Dir (Join-Path $out "work")
$sourcePath = New-HeaderDriverIfNeeded $Source $work
$asmOut = Join-Path $out "program.asm"
$buildOut = Ensure-Dir (Join-Path $out "x64_build")
$report = Join-Path $out "x64_backend_report.json"

$args = @(
    $sourcePath,
    "--build-x64",
    "--x64-mode", $X64Mode,
    "--build-x64-out", $buildOut,
    "--emit-x64-nasm",
    "--emit-x64-nasm-out", $asmOut,
    "--backend-report-json-out", $report,
    "--out-root", $out,
    "--run-id", "x64_$runId"
)
$result = Invoke-UxbLogged -Exe $uxb -Arguments $args -WorkDir $rootPath -LogDir $out -Name "x64_build"
$exe = Join-Path $buildOut "program.exe"
$runResult = $null
if ($RunExe -and (Test-Path $exe)) {
    $stdout = Join-Path $out "program.stdout.log"
    $stderr = Join-Path $out "program.stderr.log"
    & $exe 1> $stdout 2> $stderr
    $runResult = [ordered]@{ rc = $LASTEXITCODE; stdout = $stdout; stderr = $stderr; exe = $exe }
}
$summary = [ordered]@{
    schema = "uxb-x64-one-summary-1"
    source = $sourcePath
    original_source = (Resolve-Path $Source).Path
    root = $rootPath
    uxb = $uxb
    status = $(if ($result.rc -eq 0) { "PASS" } else { "FAIL" })
    rc = $result.rc
    x64_mode = $X64Mode
    asm = $asmOut
    build_dir = $buildOut
    exe = $exe
    exe_exists = (Test-Path $exe)
    run = $runResult
    out_dir = $out
}
$summary | ConvertTo-Json -Depth 10 | Set-Content -Encoding UTF8 -Path (Join-Path $out "summary.json")
$summary | ConvertTo-Json -Depth 10
exit $result.rc
