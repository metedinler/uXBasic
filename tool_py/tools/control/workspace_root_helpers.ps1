Set-StrictMode -Version 2

function Test-UxbRepoRoot {
    param([string]$PathCandidate)
    if ([string]::IsNullOrWhiteSpace($PathCandidate)) { return $false }
    return (Test-Path (Join-Path $PathCandidate "uxb\src\main.bas") -PathType Leaf) -and `
           (Test-Path (Join-Path $PathCandidate "uxb\compiler\scripts") -PathType Container)
}

function Test-UxbSubRoot {
    param([string]$PathCandidate)
    if ([string]::IsNullOrWhiteSpace($PathCandidate)) { return $false }
    return (Test-Path (Join-Path $PathCandidate "src\main.bas") -PathType Leaf) -and `
           (Test-Path (Join-Path $PathCandidate "compiler\scripts") -PathType Container)
}

function Resolve-UxbWorkspaceRoot {
    param([string]$HintPath = "")

    $candidates = @()
    if (-not [string]::IsNullOrWhiteSpace($HintPath)) { $candidates += $HintPath }
    if (-not [string]::IsNullOrWhiteSpace($env:UXB_WORKSPACE_ROOT)) { $candidates += $env:UXB_WORKSPACE_ROOT }
    $candidates += (Get-Location).Path
    $candidates += (Join-Path $PSScriptRoot "..\..\..")

    foreach ($candidate in $candidates) {
        if ([string]::IsNullOrWhiteSpace($candidate)) { continue }

        $start = $null
        try {
            $start = (Resolve-Path $candidate).Path
        } catch {
            continue
        }

        $cursor = $start
        while ($true) {
            if (Test-UxbRepoRoot -PathCandidate $cursor) {
                return (Resolve-Path $cursor).Path
            }

            if (Test-UxbSubRoot -PathCandidate $cursor) {
                $parent = Split-Path -Parent $cursor
                if (-not [string]::IsNullOrWhiteSpace($parent) -and (Test-UxbRepoRoot -PathCandidate $parent)) {
                    return (Resolve-Path $parent).Path
                }
                return (Resolve-Path $cursor).Path
            }

            $parent = Split-Path -Parent $cursor
            if ([string]::IsNullOrWhiteSpace($parent) -or $parent -eq $cursor) { break }
            $cursor = $parent
        }
    }

    throw "uXBasic workspace root cozumlenemedi. Hint='$HintPath', PSScriptRoot='$PSScriptRoot'"
}

function Resolve-UxbPath {
    param(
        [Parameter(Mandatory = $true)] [string]$WorkspaceRoot,
        [Parameter(Mandatory = $true)] [string]$PathText
    )
    if ([System.IO.Path]::IsPathRooted($PathText)) {
        return (Resolve-Path $PathText).Path
    }
    return (Join-Path $WorkspaceRoot $PathText)
}

function Resolve-UxbCompilerMainSource {
    param([Parameter(Mandatory = $true)] [string]$WorkspaceRoot)

    $candidateRepo = Join-Path $WorkspaceRoot "uxb\src\main.bas"
    if (Test-Path $candidateRepo -PathType Leaf) { return $candidateRepo }

    $candidateSub = Join-Path $WorkspaceRoot "src\main.bas"
    if (Test-Path $candidateSub -PathType Leaf) { return $candidateSub }

    throw "main.bas bulunamadi. root=$WorkspaceRoot"
}

function Resolve-UxbCompilerExe {
    param(
        [Parameter(Mandatory = $true)] [string]$WorkspaceRoot,
        [ValidateSet("x64", "x86", "default")] [string]$Arch = "x64"
    )

    # S-666 (x86 emeklilik, Asama 4): main_32.exe (32 bit derleyici) artik uretilmiyor.
    if ($Arch -eq "x86") { throw "x86 (main_32.exe) emekli edildi (S-666): yalniz x64 desteklenir." }
    $name = "main_64.exe"
    if ($Arch -eq "default") { $name = "main.exe" }

    $candidateRepo = Join-Path $WorkspaceRoot ("uxb\src\" + $name)
    if (Test-Path $candidateRepo -PathType Leaf) { return $candidateRepo }

    $candidateSub = Join-Path $WorkspaceRoot ("src\" + $name)
    if (Test-Path $candidateSub -PathType Leaf) { return $candidateSub }

    return $candidateRepo
}

function Resolve-UxbCompilerMainArg {
    param([Parameter(Mandatory = $true)] [string]$WorkspaceRoot)

    $repoStyle = "uxb\src\main.bas"
    if (Test-Path (Join-Path $WorkspaceRoot $repoStyle) -PathType Leaf) { return $repoStyle }
    return "src\main.bas"
}

