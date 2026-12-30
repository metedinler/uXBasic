param(
    [string]$Root = "",
    [string]$UxbExe = "",
    [string]$TestsRoot = "xtestx",
    [string]$Pattern = "*.uxb",
    [int]$Limit = 0,
    [string]$OutRoot = "",
    [string]$Wat2Wasm = "",
    [ValidateSet("AST","MIR","BOTH")][string]$X64Mode = "AST",
    [switch]$RunExe,
    [switch]$OpenFirstBrowserOnly
)
. (Join-Path (Split-Path -Parent $PSCommandPath) "UXB-Common.ps1")
$rootPath = Get-UxbRunnerRoot $Root
$uxb = Get-UxbExePath $rootPath $UxbExe
$runId = New-UxbRunId
if ([string]::IsNullOrWhiteSpace($OutRoot)) { $OutRoot = Join-Path $rootPath "products\release_runner\$runId\xtestx_triple" }
$out = Ensure-Dir $OutRoot
$testsPath = Join-Path $rootPath $TestsRoot
if (-not (Test-Path $testsPath)) { throw "Test klasoru yok: $testsPath" }
$sources = Get-ChildItem -Path $testsPath -Recurse -File -Include $Pattern | Where-Object { $_.FullName -notmatch '\\_expected\\' }
$sources = @($sources | Sort-Object FullName)
if ($Limit -gt 0) { $sources = @($sources | Select-Object -First $Limit) }
$triple = Join-Path (Split-Path -Parent $PSCommandPath) "03_Run_Triple_Pipeline_One.ps1"
$rows = @()
$i = 0
foreach ($s in $sources) {
    $i++
    $safe = ("{0:D3}_" -f $i) + (New-UxbSafeName $s.FullName)
    $caseOut = Join-Path $out $safe
    $args = @("-Source", $s.FullName, "-Root", $rootPath, "-UxbExe", $uxb, "-OutRoot", $caseOut, "-X64Mode", $X64Mode)
    if (-not [string]::IsNullOrWhiteSpace($Wat2Wasm)) { $args += @("-Wat2Wasm", $Wat2Wasm) }
    if ($RunExe) { $args += "-RunExe" }
    if ($OpenFirstBrowserOnly -and $i -eq 1) { $args += "-OpenBrowser" }
    & pwsh -ExecutionPolicy Bypass -File $triple @args 1> (Join-Path $caseOut "triple.stdout.log") 2> (Join-Path $caseOut "triple.stderr.log")
    $rc = $LASTEXITCODE
    $rows += [ordered]@{ index=$i; source=$s.FullName; rc=$rc; status=$(if($rc -eq 0){"PASS"}else{"FAIL"}); out_dir=$caseOut }
}
$pass = @($rows | Where-Object { $_.rc -eq 0 }).Count
$fail = @($rows | Where-Object { $_.rc -ne 0 }).Count
$summary = [ordered]@{
    schema = "uxb-triple-pipeline-xtestx-summary-1"
    status = $(if($fail -eq 0){"PASS"}else{"FAIL"})
    total = $rows.Count
    pass = $pass
    fail = $fail
    root = $rootPath
    tests_root = $testsPath
    pattern = $Pattern
    out_dir = $out
    rows = $rows
}
$summary | ConvertTo-Json -Depth 12 | Set-Content -Encoding UTF8 -Path (Join-Path $out "triple_xtestx_summary.json")
$csv = Join-Path $out "triple_xtestx_results.csv"
$rows | Export-Csv -NoTypeInformation -Encoding UTF8 -Path $csv
$summary | ConvertTo-Json -Depth 8
if ($fail -eq 0) { exit 0 } else { exit 1 }
