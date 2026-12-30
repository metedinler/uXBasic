param(
    [Parameter(Mandatory=$true)][string]$Source,
    [string]$Root = "",
    [string]$UxbExe = "",
    [string]$OutRoot = "",
    [string]$Wat2Wasm = "",
    [switch]$RequireWasm,
    [switch]$OpenBrowser,
    [int]$Port = 8765
)
. (Join-Path (Split-Path -Parent $PSCommandPath) "UXB-Common.ps1")

$rootPath = Get-UxbRunnerRoot $Root
$uxb = Get-UxbExePath $rootPath $UxbExe
$runId = New-UxbRunId
$name = New-UxbSafeName $Source
if ([string]::IsNullOrWhiteSpace($OutRoot)) { $OutRoot = Join-Path $rootPath "products\release_runner\$runId\$name\03_web" }
$out = Ensure-Dir $OutRoot
$work = Ensure-Dir (Join-Path $out "work")
$sourcePath = New-HeaderDriverIfNeeded $Source $work
$web = Ensure-Dir (Join-Path $out "browser")
$js = Join-Path $web "program.js"
$runtime = Join-Path $web "uxb_runtime.js"
$wat = Join-Path $web "program.wat"
$wasm = Join-Path $web "program.wasm"
$html = Join-Path $web "index.html"
$manifest = Join-Path $web "manifest.json"
$report = Join-Path $out "web_backend_report.json"
$watTool = Find-Wat2Wasm $rootPath $Wat2Wasm

$args = @(
    $sourcePath,
    "--emit-browser",
    "--emit-js",
    "--emit-wat",
    "--js-out", $js,
    "--js-runtime-out", $runtime,
    "--wat-out", $wat,
    "--html-out", $html,
    "--manifest-out", $manifest,
    "--backend-report-json-out", $report,
    "--out-root", $out,
    "--run-id", "web_$runId"
)
if (-not [string]::IsNullOrWhiteSpace($watTool)) {
    $args += @("--emit-wasm", "--wasm-out", $wasm, "--wat2wasm", $watTool)
} elseif ($RequireWasm) {
    throw "wat2wasm bulunamadi; -RequireWasm kullanildi. WABT wat2wasm.exe kur veya -Wat2Wasm ver."
}
$result = Invoke-UxbLogged -Exe $uxb -Arguments $args -WorkDir $rootPath -LogDir $out -Name "web_build"
Copy-BrowserFallbackIfNeeded -Root $rootPath -WebDir $web -HtmlPath $html

$serverInfo = $null
if ($OpenBrowser) {
    $url = "http://localhost:$Port/index.html"
    $serverLog = Join-Path $out "http_server.log"
    $py = Get-Command python -ErrorAction SilentlyContinue
    if ($py) {
        Start-Process -FilePath $py.Source -ArgumentList @("-m", "http.server", "$Port") -WorkingDirectory $web -RedirectStandardOutput $serverLog -RedirectStandardError $serverLog -WindowStyle Minimized | Out-Null
        Start-Sleep -Milliseconds 800
        Start-Process $url | Out-Null
        $serverInfo = [ordered]@{ url = $url; web_dir = $web; log = $serverLog; note = "Sunucuyu kapatmak icin python http.server surecini kapat." }
    } else {
        Start-Process $html | Out-Null
        $serverInfo = [ordered]@{ file = $html; note = "Python yok; file:// ile acildi. WASM fetch icin http server gerekebilir." }
    }
}
$summary = [ordered]@{
    schema = "uxb-web-one-summary-1"
    source = $sourcePath
    original_source = (Resolve-Path $Source).Path
    root = $rootPath
    uxb = $uxb
    status = $(if ($result.rc -eq 0) { "PASS" } else { "FAIL" })
    rc = $result.rc
    wat2wasm = $watTool
    js = $js
    runtime_js = $runtime
    wat = $wat
    wasm = $wasm
    wasm_exists = (Test-Path $wasm)
    html = $html
    manifest = $manifest
    web_dir = $web
    open_browser = $serverInfo
    out_dir = $out
}
$summary | ConvertTo-Json -Depth 10 | Set-Content -Encoding UTF8 -Path (Join-Path $out "summary.json")
$summary | ConvertTo-Json -Depth 10
exit $result.rc
