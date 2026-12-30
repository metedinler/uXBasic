param(
    [string]$Root = ""
)
. (Join-Path (Split-Path -Parent $PSCommandPath) "UXB-Common.ps1")
$rootPath = Get-UxbRunnerRoot $Root
$dst = Ensure-Dir (Join-Path $rootPath "xtestx\manual_threeway")
$exampleDir = Join-Path $rootPath "tools\release_runners\examples"
if (Test-Path $exampleDir) {
    Copy-Item (Join-Path $exampleDir "*") $dst -Force
}
[ordered]@{ status="OK"; target=$dst; next="pwsh -File .\tools\release_runners\ps1\03_Run_Triple_Pipeline_One.ps1 -Source .\xtestx\manual_threeway\hello.uxb -OpenBrowser" } | ConvertTo-Json -Depth 5
