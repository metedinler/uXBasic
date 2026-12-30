param(
    [string]$WorkspaceRoot = "",
    [int]$MinAgeMinutes = 15,
    [string[]]$PreserveRelativeDirs = @(
        "dist\config",
        "dist\locks",
        "dist\interop",
        "artifacts"
    ),
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "workspace_root_helpers.ps1")

if ([string]::IsNullOrWhiteSpace($WorkspaceRoot)) {
    $WorkspaceRoot = Resolve-UxbWorkspaceRoot
} else {
    $WorkspaceRoot = Resolve-UxbWorkspaceRoot -HintPath $WorkspaceRoot
}

$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$cutoff = (Get-Date).AddMinutes(-1 * [Math]::Max($MinAgeMinutes, 0))

$artifactRoot = Join-Path $WorkspaceRoot "artifacts"
$archiveRoot = Join-Path $artifactRoot "archive\$stamp"
$logArchiveRoot = Join-Path $archiveRoot "root_logs"

New-Item -ItemType Directory -Path $artifactRoot -Force | Out-Null
New-Item -ItemType Directory -Path $archiveRoot -Force | Out-Null
New-Item -ItemType Directory -Path $logArchiveRoot -Force | Out-Null

$movedCount = 0
$movedBytes = [int64]0
$plannedCount = 0
$plannedBytes = [int64]0
$skippedProtectedCount = 0
$skippedRecentCount = 0
$moveRecords = New-Object System.Collections.Generic.List[object]

function Resolve-NormalizedPath {
    param([Parameter(Mandatory = $true)][string]$PathValue)
    return [System.IO.Path]::GetFullPath($PathValue).TrimEnd('\')
}

$normalizedWorkspaceRoot = Resolve-NormalizedPath -PathValue $WorkspaceRoot
$preserveAbsoluteDirs = @()
foreach ($rel in $PreserveRelativeDirs) {
    if ([string]::IsNullOrWhiteSpace($rel)) { continue }
    $candidate = Join-Path $WorkspaceRoot $rel
    $preserveAbsoluteDirs += (Resolve-NormalizedPath -PathValue $candidate)
}

function Test-IsProtectedPath {
    param([Parameter(Mandatory = $true)][string]$PathValue)
    $normalized = Resolve-NormalizedPath -PathValue $PathValue
    foreach ($protectedRoot in $script:preserveAbsoluteDirs) {
        if ($normalized.Equals($protectedRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
            return $true
        }
        if ($normalized.StartsWith($protectedRoot + "\", [System.StringComparison]::OrdinalIgnoreCase)) {
            return $true
        }
    }
    return $false
}

function Move-SafeFile {
    param(
        [Parameter(Mandatory = $true)][string]$SourcePath,
        [Parameter(Mandatory = $true)][string]$DestinationPath,
        [Parameter(Mandatory = $false)][bool]$DryRunMode = $false
    )

    if (-not (Test-Path $SourcePath -PathType Leaf)) { return }
    if (Test-IsProtectedPath -PathValue $SourcePath) {
        $script:skippedProtectedCount += 1
        return
    }

    $destDir = Split-Path -Parent $DestinationPath
    if (-not [string]::IsNullOrWhiteSpace($destDir)) {
        New-Item -ItemType Directory -Path $destDir -Force | Out-Null
    }

    $finalDest = $DestinationPath
    if (Test-Path $finalDest) {
        $name = [System.IO.Path]::GetFileNameWithoutExtension($finalDest)
        $ext = [System.IO.Path]::GetExtension($finalDest)
        $parent = Split-Path -Parent $finalDest
        $finalDest = Join-Path $parent ($name + "." + (Get-Date -Format "HHmmssfff") + $ext)
    }

    $fileInfo = Get-Item -LiteralPath $SourcePath
    $script:plannedCount += 1
    $script:plannedBytes += [int64]$fileInfo.Length

    if ($DryRunMode) {
        Write-Host "[DRY-RUN] MOVE `"$SourcePath`" -> `"$finalDest`""
        $script:moveRecords.Add([PSCustomObject]@{
                mode = "DRYRUN"
                source = $SourcePath
                destination = $finalDest
                bytes = [int64]$fileInfo.Length
                last_write = $fileInfo.LastWriteTime.ToString("o")
            }) | Out-Null
        return
    }

    Move-Item -LiteralPath $SourcePath -Destination $finalDest

    $script:movedCount += 1
    $script:movedBytes += [int64]$fileInfo.Length
    $script:moveRecords.Add([PSCustomObject]@{
            mode = "MOVED"
            source = $SourcePath
            destination = $finalDest
            bytes = [int64]$fileInfo.Length
            last_write = $fileInfo.LastWriteTime.ToString("o")
        }) | Out-Null
}

function Move-TreeFiles {
    param(
        [Parameter(Mandatory = $true)][string]$SourceDir,
        [Parameter(Mandatory = $true)][string]$TargetDirName
    )

    $absSource = Join-Path $WorkspaceRoot $SourceDir
    if (-not (Test-Path $absSource -PathType Container)) { return }

    $targetRoot = Join-Path $archiveRoot $TargetDirName
    New-Item -ItemType Directory -Path $targetRoot -Force | Out-Null

    $sourcePrefix = $absSource.TrimEnd('\') + '\'
    Get-ChildItem -Path $absSource -Recurse -File | ForEach-Object {
        if ($_.LastWriteTime -ge $cutoff) {
            $script:skippedRecentCount += 1
            return
        }
        $relative = $_.FullName.Substring($sourcePrefix.Length)
        $dest = Join-Path $targetRoot $relative
        Move-SafeFile -SourcePath $_.FullName -DestinationPath $dest -DryRunMode ([bool]$DryRun)
    }
}

# 10.2: source trees -> artifacts/archive/<stamp>/...
Move-TreeFiles -SourceDir "dist" -TargetDirName "dist"
Move-TreeFiles -SourceDir "tmp" -TargetDirName "tmp"
Move-TreeFiles -SourceDir "logs" -TargetDirName "logs"
Move-TreeFiles -SourceDir "build" -TargetDirName "build"
Move-TreeFiles -SourceDir "release" -TargetDirName "release"

# Root-level noise files (non-destructive relocation only)
$rootNoisePatterns = @(
    "*.log",
    "*.tmp",
    "*_out.txt",
    "*_err.txt",
    "run_*.txt",
    "ast_run.txt",
    "build_log.txt",
    "build_output.txt",
    "temp_ux*.txt"
)

foreach ($pattern in $rootNoisePatterns) {
    Get-ChildItem -Path $WorkspaceRoot -Filter $pattern -File | Where-Object { $_.LastWriteTime -lt $cutoff } | ForEach-Object {
        $dest = Join-Path $logArchiveRoot $_.Name
        Move-SafeFile -SourcePath $_.FullName -DestinationPath $dest -DryRunMode ([bool]$DryRun)
    }
}

$opsReportRoot = Join-Path $WorkspaceRoot "reports\operations"
New-Item -ItemType Directory -Path $opsReportRoot -Force | Out-Null
$opsSummaryPath = Join-Path $opsReportRoot "organize_artifacts_last_run.json"
$opsMovesPath = Join-Path $opsReportRoot "organize_artifacts_last_moves.csv"

$summary = [ordered]@{
    workspace = $WorkspaceRoot
    archive = $archiveRoot
    dry_run = [bool]$DryRun
    min_age_minutes = [Math]::Max($MinAgeMinutes, 0)
    preserve_relative_dirs = $PreserveRelativeDirs
    protected_dirs = $preserveAbsoluteDirs
    planned_files = $plannedCount
    planned_bytes = $plannedBytes
    moved_files = $movedCount
    moved_bytes = $movedBytes
    skipped_recent_files = $skippedRecentCount
    skipped_protected_files = $skippedProtectedCount
    operations_summary = $opsSummaryPath
    operations_moves = $opsMovesPath
}

$summaryJsonPath = Join-Path $archiveRoot "organize_summary.json"
($summary | ConvertTo-Json -Depth 4) | Set-Content -Path $summaryJsonPath
($summary | ConvertTo-Json -Depth 4) | Set-Content -Path $opsSummaryPath
$moveRecords | Export-Csv -Path $opsMovesPath -NoTypeInformation -Encoding UTF8

Write-Host "artifact organize complete"
Write-Host ("archive=" + $archiveRoot)
Write-Host ("planned_files=" + $plannedCount)
Write-Host ("planned_bytes=" + $plannedBytes)
Write-Host ("moved_files=" + $movedCount)
Write-Host ("moved_bytes=" + $movedBytes)
Write-Host ("skipped_recent_files=" + $skippedRecentCount)
Write-Host ("skipped_protected_files=" + $skippedProtectedCount)
Write-Host ("summary=" + $summaryJsonPath)
Write-Host ("ops_summary=" + $opsSummaryPath)
Write-Host ("ops_moves=" + $opsMovesPath)
