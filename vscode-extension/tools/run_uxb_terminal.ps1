param(
    [Parameter(Mandatory = $true)][string]$Compiler,
    [Parameter(Mandatory = $true)][string]$Source,
    [Parameter(Mandatory = $true)][ValidateSet("AST", "MIR")][string]$Backend,
    [Parameter(Mandatory = $true)][string]$OutputFile,
    [Parameter(Mandatory = $true)][string]$ReportFile,
    [Parameter(Mandatory = $true)][string]$ResultFile
)

$ErrorActionPreference = "Stop"
$startedAt = [DateTime]::UtcNow.ToString("o")
$exitCode = 0
$failureMessage = ""
$resolvedCompiler = ""
$runReportStatus = ""

foreach ($file in @($OutputFile, $ReportFile, $ResultFile)) {
    $parent = Split-Path -Parent $file
    if (-not (Test-Path -LiteralPath $parent -PathType Container)) {
        New-Item -ItemType Directory -Force -Path $parent | Out-Null
    }
    if (Test-Path -LiteralPath $file) {
        Remove-Item -LiteralPath $file -Force
    }
}

if (Test-Path -LiteralPath $Compiler -PathType Leaf) {
    $resolvedCompiler = (Resolve-Path -LiteralPath $Compiler).Path
} else {
    $compilerCommand = Get-Command -Name $Compiler -CommandType Application -ErrorAction SilentlyContinue
    if ($compilerCommand) {
        $resolvedCompiler = $compilerCommand.Source
    }
}

if (-not $resolvedCompiler) {
    $failureMessage = "HATA: uXBasic derleyicisi bulunamadı: $Compiler"
    [System.IO.File]::WriteAllText($OutputFile, $failureMessage, (New-Object System.Text.UTF8Encoding($false)))
    [Console]::Error.WriteLine($failureMessage)
    $exitCode = 127
} elseif (-not (Test-Path -LiteralPath $Source -PathType Leaf)) {
    $failureMessage = "HATA: uXBasic kaynak dosyası bulunamadı: $Source"
    [System.IO.File]::WriteAllText($OutputFile, $failureMessage, (New-Object System.Text.UTF8Encoding($false)))
    [Console]::Error.WriteLine($failureMessage)
    $exitCode = 2
} else {
    $compilerArgs = @(
        "int", $Source,
        "--execmem",
        "--interpreter-backend", $Backend,
        "--console-mode", "direct",
        "--run-report-json-out", $ReportFile
    )
    try {
        & $resolvedCompiler @compilerArgs 2>&1 | Tee-Object -FilePath $OutputFile
        $exitCode = $LASTEXITCODE
        if ($null -eq $exitCode) {
            $failureMessage = "HATA: uXBasic derleyicisinden çıkış kodu alınamadı."
            [Console]::Error.WriteLine($failureMessage)
            $exitCode = 1
        }
    } catch {
        $failureMessage = "HATA: uXBasic derleyicisi çalıştırılamadı: $($_.Exception.Message)"
        [Console]::Error.WriteLine($failureMessage)
        $exitCode = 1
    }
}

$terminalOutput = ""
if (Test-Path -LiteralPath $OutputFile -PathType Leaf) {
    $terminalOutput = Get-Content -LiteralPath $OutputFile -Raw
}

if (Test-Path -LiteralPath $ReportFile -PathType Leaf) {
    try {
        $runReportStatus = [string]((Get-Content -LiteralPath $ReportFile -Raw | ConvertFrom-Json -ErrorAction Stop).status)
    } catch {
        $failureMessage = "HATA: Çalışma raporu JSON olarak okunamadı: $ReportFile"
        [Console]::Error.WriteLine($failureMessage)
        $exitCode = 1
    }
}

if ($exitCode -eq 0 -and $runReportStatus -ne "PASS") {
    $failureMessage = "HATA: Derleyici başarılı bir çalışma raporu üretmedi: $ReportFile"
    [Console]::Error.WriteLine($failureMessage)
    $exitCode = 1
}

$result = [ordered]@{
    schema = "uxbasic.vscode_run_result.v1"
    status = if ($exitCode -eq 0) { "PASS" } else { "FAIL" }
    compiler = $resolvedCompiler
    source = $Source
    backend = $Backend
    exitCode = $exitCode
    startedAt = $startedAt
    completedAt = [DateTime]::UtcNow.ToString("o")
    terminalOutput = $terminalOutput
    failureMessage = $failureMessage
    runReport = $ReportFile
    runReportStatus = $runReportStatus
    files = [ordered]@{
        terminalOutput = $OutputFile
        runReport = $ReportFile
        result = $ResultFile
    }
}
$json = ConvertTo-Json -InputObject $result -Depth 4
[System.IO.File]::WriteAllText($ResultFile, $json + [Environment]::NewLine, (New-Object System.Text.UTF8Encoding($false)))

Write-Host ""
Write-Host "Çıkış kodu: $exitCode"
Write-Host "Terminal çıktısı: $OutputFile"
Write-Host "Çalışma raporu JSON: $ReportFile"
Write-Host "Sonuç JSON: $ResultFile"
exit $exitCode
