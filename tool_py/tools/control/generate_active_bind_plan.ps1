param(
    [string]$Root = ".",
    [string]$MainFile = "src/main.bas",
    [string]$OutDir = "reports/control/current"
)

$ErrorActionPreference = "Stop"

function Resolve-IncludePath {
    param(
        [string]$BaseFile,
        [string]$IncludeRaw,
        [string]$RepoRoot
    )
    $inc = $IncludeRaw.Trim()
    if ($inc.StartsWith('"') -and $inc.EndsWith('"')) {
        $inc = $inc.Substring(1, $inc.Length - 2)
    }
    $baseDir = Split-Path -Parent $BaseFile
    $candidate = Join-Path $baseDir $inc
    $full = [System.IO.Path]::GetFullPath($candidate)
    if (Test-Path $full) { return $full }
    $fallback = Join-Path $RepoRoot $inc
    $fullFallback = [System.IO.Path]::GetFullPath($fallback)
    if (Test-Path $fullFallback) { return $fullFallback }
    return $full
}

function Get-Includes {
    param([string]$FilePath)
    if (!(Test-Path $FilePath)) { return @() }
    $lines = Get-Content $FilePath
    $incs = @()
    foreach ($line in $lines) {
        if ($line -match '^\s*#include(?:\s+once)?\s+"([^"]+)"') {
            $incs += $Matches[1]
        }
    }
    return $incs
}

function Scan-Entry {
    param(
        [string]$FilePath,
        [string]$RepoRoot
    )
    $pub = @()
    if (Test-Path $FilePath) {
        $patterns = @(
            '^\s*(?:public\s+)?(?:function|sub)\s+([A-Za-z_][A-Za-z0-9_]*)',
            '^\s*(?:public\s+)?type\s+([A-Za-z_][A-Za-z0-9_]*)',
            '^\s*(?:public\s+)?enum\s+([A-Za-z_][A-Za-z0-9_]*)'
        )
        $content = Get-Content $FilePath
        foreach ($ln in $content) {
            foreach ($p in $patterns) {
                if ($ln -imatch $p) {
                    $pub += $Matches[1]
                    break
                }
            }
        }
    }
    $rel = $FilePath
    try {
        $rel = (Resolve-Path -Relative $FilePath).Replace(".\", "")
    } catch { }
    [PSCustomObject]@{
        file = $rel.Replace("\", "/")
        exists = (Test-Path $FilePath)
        public_symbols = ($pub | Select-Object -Unique)
        public_symbol_count = (($pub | Select-Object -Unique).Count)
    }
}

$repoRoot = [System.IO.Path]::GetFullPath($Root)
$mainPath = [System.IO.Path]::GetFullPath((Join-Path $repoRoot $MainFile))
$outAbs = [System.IO.Path]::GetFullPath((Join-Path $repoRoot $OutDir))
New-Item -ItemType Directory -Path $outAbs -Force | Out-Null

if (!(Test-Path $mainPath)) {
    throw "Main file not found: $mainPath"
}

$mainIncludes = Get-Includes -FilePath $mainPath
$bundlePaths = @()
foreach ($mi in $mainIncludes) {
    if ($mi -like "build/*include_bundle.fbs") {
        $bundlePaths += (Resolve-IncludePath -BaseFile $mainPath -IncludeRaw $mi -RepoRoot $repoRoot)
    }
}
$bundlePaths = $bundlePaths | Select-Object -Unique

$entries = @()
foreach ($bp in $bundlePaths) {
    $entries += (Scan-Entry -FilePath $bp -RepoRoot $repoRoot)
    $bundleIncludes = Get-Includes -FilePath $bp
    foreach ($bi in $bundleIncludes) {
        $target = Resolve-IncludePath -BaseFile $bp -IncludeRaw $bi -RepoRoot $repoRoot
        $entries += (Scan-Entry -FilePath $target -RepoRoot $repoRoot)
    }
}
$entries = $entries | Sort-Object file -Unique

$bindJson = [PSCustomObject]@{
    generated_at = (Get-Date).ToString("s")
    root = $repoRoot
    main_file = $MainFile
    bundle_count = $bundlePaths.Count
    bound_file_count = $entries.Count
    entries = $entries
}

$jsonPath = Join-Path $outAbs "active_bind_plan.json"
$txtPath = Join-Path $outAbs "active_bind_plan.txt"

$bindJson | ConvertTo-Json -Depth 6 | Set-Content -Path $jsonPath -Encoding UTF8

$txt = @()
$txt += "# Active Bind Plan"
$txt += "generated_at: $($bindJson.generated_at)"
$txt += "main_file: $MainFile"
$txt += "bundle_count: $($bindJson.bundle_count)"
$txt += "bound_file_count: $($bindJson.bound_file_count)"
$txt += ""
foreach ($e in $entries) {
    $txt += "- file: $($e.file)"
    $txt += "  exists: $($e.exists)"
    $txt += "  public_symbol_count: $($e.public_symbol_count)"
    if ($e.public_symbols.Count -gt 0) {
        $txt += "  public_symbols: $([string]::Join(', ', $e.public_symbols))"
    } else {
        $txt += "  public_symbols: (none detected)"
    }
}
$txt | Set-Content -Path $txtPath -Encoding UTF8

Write-Host "Wrote:"
Write-Host " - $jsonPath"
Write-Host " - $txtPath"
