[CmdletBinding()]
param([string]$Uxb = '.\bin\uxb.exe')

$ErrorActionPreference = 'Continue'
$root = (Get-Location).Path
$compiler = (Resolve-Path -LiteralPath $Uxb).Path
$passed = 0
$failed = 0

function Check([string]$name, [bool]$ok) {
    if ($ok) { $script:passed++; Write-Host ('PASS ' + $name) }
    else { $script:failed++; Write-Host ('FAIL ' + $name) }
}

$source = Join-Path $root 'tests\library_type_contract\rational_libtype_missing_provider_runtime.uxb'
$out = Join-Path ([IO.Path]::GetTempPath()) ('uxb_s501_' + [Guid]::NewGuid().ToString('N'))
$diag = Join-Path $out 'diagnostics.json'
New-Item -ItemType Directory -Force $out | Out-Null
try {
    & $compiler run $source --interpreter-backend MIR --all-diagnostics-json-out $diag --out-root $out *> $null
    $exitCode = $LASTEXITCODE
    $d = $null
    if (Test-Path -LiteralPath $diag) {
        $payload = Get-Content -LiteralPath $diag -Raw | ConvertFrom-Json
        $d = @($payload.diagnostics) | Where-Object { $_.code -eq 'UXB_LIBTYPE_PROVIDER_MISSING' } | Select-Object -First 1
    }
    $hasTurkish = $null -ne $d -and $d.message_tr -like '*Kütüphane tipi sağlayıcısı*' -and
        $d.hint_tr -like '*Bu kütüphane tipi işlemi*' -and
        $d.message_tr -notmatch 'Kutuphane|saglayicisi|islemi'
    Check 'negative diagnostic keeps rc=13 and UTF-8 Turkish fields' ($exitCode -eq 13 -and $hasTurkish)
} finally {
    if (Test-Path -LiteralPath $out) { Remove-Item -LiteralPath $out -Recurse -Force }
}

$targetSource = Join-Path $root 'tests\library_type_contract\rational_mir_ops_value.uxb'
$targetOut = Join-Path ([IO.Path]::GetTempPath()) ('uxb_s501_positive_' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force $targetOut | Out-Null
try {
    $raw = @(& $compiler run $targetSource --interpreter-backend AST --out-root $targetOut 2>&1 | ForEach-Object { "$_" })
    $actual = (($raw | Where-Object { $_ -notmatch '^INFO:' -and $_.Trim() -ne '' }) -join "`n").Trim()
    Check 'positive diagnostic fixture remains executable' ($LASTEXITCODE -eq 0 -and $actual -eq "2/1`n24/1`n3/2")
} finally {
    if (Test-Path -LiteralPath $targetOut) { Remove-Item -LiteralPath $targetOut -Recurse -Force }
}

$catalogOut = Join-Path ([IO.Path]::GetTempPath()) ('uxb_s501_catalog_' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force $catalogOut | Out-Null
$sourceText = Join-Path $catalogOut 'const.uxb'
[IO.File]::WriteAllText($sourceText, "CONST A = 3`nA = 4`nPRINT A`n", [Text.UTF8Encoding]::new($false))
$oldHome = $env:UXB_HOME
$env:UXB_HOME = Join-Path $catalogOut 'empty_home'
New-Item -ItemType Directory -Force $env:UXB_HOME | Out-Null
try {
    $raw = @(& $compiler run $sourceText --language tr --out-root $catalogOut 2>&1 | ForEach-Object { "$_" })
    $actual = ($raw -join "`n")
    Check 'embedded catalog keeps UTF-8 Turkish fallback' ($LASTEXITCODE -ne 0 -and
        $actual -match 'CONST değerine atama yapılamaz' -and $actual -notmatch 'CONST degerine atama yapilamaz')
} finally {
    $env:UXB_HOME = $oldHome
    if (Test-Path -LiteralPath $catalogOut) { Remove-Item -LiteralPath $catalogOut -Recurse -Force }
}

$matrixSource = Join-Path $root 'tests\diagnostics\const_write_direct.uxb'
$targets = @('par', 'ast', 'mir', 'x64', 'jsw', 'wat', 'run')
foreach ($target in $targets) {
    $matrixOut = Join-Path ([IO.Path]::GetTempPath()) ('uxb_s501_matrix_' + [Guid]::NewGuid().ToString('N'))
    $matrixDiag = Join-Path $matrixOut 'diagnostics.json'
    New-Item -ItemType Directory -Force $matrixOut | Out-Null
    try {
        & $compiler $target $matrixSource '--diag-format=json' '--all-diagnostics-json-out' $matrixDiag '--out-root' $matrixOut *> $null
        $exitCode = $LASTEXITCODE
        $d = $null
        if (Test-Path -LiteralPath $matrixDiag) {
            $payload = Get-Content -LiteralPath $matrixDiag -Raw | ConvertFrom-Json
            $d = @($payload.diagnostics) | Where-Object { $_.code -eq 'UXB_CONST_ASSIGNMENT' } | Select-Object -First 1
        }
        # The hint may contain English identifiers; only the canonical Turkish
        # message is required to prove the S-501 catalog path here.
        $ok = $exitCode -eq 1 -and $null -ne $d -and
            $d.message_tr -match 'CONST değerine atama yapılamaz' -and
            $d.message_tr -notmatch 'CONST degerine atama yapilamaz'
        Check ('UTF-8 Turkish catalog ' + $target) $ok
    } finally {
        if (Test-Path -LiteralPath $matrixOut) { Remove-Item -LiteralPath $matrixOut -Recurse -Force }
    }
}

Write-Output ('Toplam: ' + ($passed + $failed) + ' PASS: ' + $passed + ' FAIL: ' + $failed)
if ($failed -gt 0) { exit 1 }
exit 0
