param(
    [string]$Source = "",
    [ValidateSet("json-all", "interp-ast", "interp-mir", "emit-x64", "codegen-x64", "build-x64", "interop", "build-compiler-x64", "build-compiler-x86", "native-toolchain-auto", "matrix-all")]
    [string]$Mode = "matrix-all",
    [string]$OutDir = "dist/uxb_switchboard",
    [ValidateSet("AST", "MIR")]
    [string]$CodegenSource = "AST",
    [ValidateSet("AST", "MIR")]
    [string]$InterpreterBackend = "AST",
    [ValidateSet("x86", "x64")]
    [string]$NativeArch = "x64",
    [string]$WorkspaceRoot = ""
)

$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "workspace_root_helpers.ps1")

# S-666 (x86 emeklilik, Asama 4): 32 bit derleyici ve 32 bit native hedef emekli edildi (build_32.bat ve fbc -arch 386 yok).
# Degerler ValidateSet'te kalir ki kullanici PowerShell'in "kumeye ait degil" hatasi yerine acik emekli iletisini gorsun.
if ($Mode -eq "build-compiler-x86" -or $NativeArch -eq "x86") {
    throw "x86 (32 bit) emekli edildi (S-666): yalniz x64 desteklenir. -Mode build-compiler-x64 ve -NativeArch x64 kullanin."
}

function Invoke-External {
    param(
        [Parameter(Mandatory = $true)] [string]$ExePath,
        [string[]]$Args = @(),
        [string]$Cwd = (Get-Location).Path
    )

    function Quote-Arg {
        param([string]$Arg)
        if ($null -eq $Arg) { return '""' }
        if ($Arg -match '[\s"]') {
            $escaped = $Arg -replace '"', '\"'
            return '"' + $escaped + '"'
        }
        return $Arg
    }

    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $ExePath
    $psi.WorkingDirectory = $Cwd
    $psi.UseShellExecute = $false
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.CreateNoWindow = $true
    $argParts = @()
    foreach ($a in $Args) { $argParts += (Quote-Arg([string]$a)) }
    $psi.Arguments = ($argParts -join " ")

    $proc = New-Object System.Diagnostics.Process
    $proc.StartInfo = $psi
    [void]$proc.Start()
    $stdout = $proc.StandardOutput.ReadToEnd()
    $stderr = $proc.StandardError.ReadToEnd()
    $proc.WaitForExit()

    return @{
        exitCode = $proc.ExitCode
        stdout = $stdout
        stderr = $stderr
        command = @($ExePath) + $Args
    }
}

function Get-FirstLine {
    param([string]$Text)
    if ([string]::IsNullOrWhiteSpace($Text)) { return "" }
    $lines = $Text -split "(`r`n|`n|`r)"
    foreach ($l in $lines) {
        if (-not [string]::IsNullOrWhiteSpace($l)) { return $l.Trim() }
    }
    return ""
}

function Resolve-Root {
    return (Resolve-UxbWorkspaceRoot -HintPath $WorkspaceRoot)
}

function Resolve-CompilerPath {
    param([string]$Root)
    $compiler = Resolve-UxbCompilerExe -WorkspaceRoot $Root -Arch "x64"
    if (Test-Path $compiler) { return $compiler }

    $buildScript = Join-Path $Root "build_64.bat"
    if (-not (Test-Path $buildScript)) {
        throw "build_64.bat bulunamadi"
    }

    Write-Host "[INFO] compiler yok; build_64.bat ile uretiliyor..."
    $mainArg = Resolve-UxbCompilerMainArg -WorkspaceRoot $Root
    $res = Invoke-External -ExePath "cmd.exe" -Args @("/d", "/c", ("build_64.bat " + $mainArg)) -Cwd $Root
    if ($res.stdout) { Write-Host $res.stdout.TrimEnd() }
    if ($res.stderr) { Write-Host $res.stderr.TrimEnd() }
    if ($res.exitCode -ne 0) {
        throw "compiler build basarisiz (exit=$($res.exitCode))"
    }
    if (-not (Test-Path $compiler)) {
        throw "compiler build tamamlandi fakat main_64.exe bulunamadi"
    }
    return $compiler
}

function Resolve-Tool {
    param(
        [string]$Name,
        [string[]]$LocalCandidates
    )

    foreach ($c in $LocalCandidates) {
        if ($c -and (Test-Path $c)) { return $c }
    }

    $cmd = Get-Command $Name -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    return ""
}

function Get-ToolchainStatus {
    param([string]$Root)
    $fbc = Resolve-Tool -Name "fbc" -LocalCandidates @(
        (Join-Path $Root "tools\FreeBASIC-1.10.1-win64\fbc.exe")
    )
    $nasm = Resolve-Tool -Name "nasm" -LocalCandidates @(
        (Join-Path $Root "tools\FreeBASIC-1.10.1-win64\bin\win64\nasm.exe"),
        (Join-Path $Root "tools\FreeBASIC-1.10.1-win64\nasm.exe")
    )
    $gcc = Resolve-Tool -Name "gcc" -LocalCandidates @()
    $gxx = Resolve-Tool -Name "g++" -LocalCandidates @()

    $out = @{
        fbc = @{ path = $fbc; version = "" }
        nasm = @{ path = $nasm; version = "" }
        gcc = @{ path = $gcc; version = "" }
        gxx = @{ path = $gxx; version = "" }
    }

    if ($fbc) {
        $v = Invoke-External -ExePath $fbc -Args @("--version") -Cwd $Root
        $out.fbc.version = Get-FirstLine($v.stdout + "`n" + $v.stderr)
    }
    if ($nasm) {
        $v = Invoke-External -ExePath $nasm -Args @("-v") -Cwd $Root
        $out.nasm.version = Get-FirstLine($v.stdout + "`n" + $v.stderr)
    }
    if ($gcc) {
        $v = Invoke-External -ExePath $gcc -Args @("--version") -Cwd $Root
        $out.gcc.version = Get-FirstLine($v.stdout + "`n" + $v.stderr)
    }
    if ($gxx) {
        $v = Invoke-External -ExePath $gxx -Args @("--version") -Cwd $Root
        $out.gxx.version = Get-FirstLine($v.stdout + "`n" + $v.stderr)
    }
    return $out
}

function Parse-BilingualError {
    param([string]$CombinedText)
    $tr = ""
    $en = ""
    $code = ""

    $lines = $CombinedText -split "(`r`n|`n|`r)"
    for ($i = $lines.Length - 1; $i -ge 0; $i--) {
        $line = $lines[$i].Trim()
        if ($line -eq "") { continue }
        if ($line -like "ERROR:*" -or $line -like "*parse failed*" -or $line -like "*compiler run failed*") {
            if ($line -match "\| ham:\s*(.+)$") {
                $en = $matches[1].Trim()
                $tr = ($line -replace "\| ham:\s*.+$", "").Trim()
            } else {
                $tr = $line
                $en = $line
            }
            if ($line -match "\((\d{3,5})\)") {
                $code = $matches[1]
            }
            break
        }
    }

    return @{
        tr = $tr
        en = $en
        code = $code
    }
}

function Ensure-Dir {
    param([string]$Path)
    New-Item -ItemType Directory -Path $Path -Force | Out-Null
}

function New-RunContext {
    param([string]$Root, [string]$BaseOutDir, [string]$ModeName, [string]$SourcePath)
    $srcBase = "nosource"
    if ($SourcePath) {
        $srcBase = [System.IO.Path]::GetFileNameWithoutExtension($SourcePath)
        if (-not $srcBase) { $srcBase = "source" }
    }
    $baseOutAbs = $BaseOutDir
    if (-not [System.IO.Path]::IsPathRooted($baseOutAbs)) {
        $baseOutAbs = Join-Path $Root $baseOutAbs
    }

    $stamp = (Get-Date).ToString("yyyyMMdd_HHmmss")
    $runDir = Join-Path $baseOutAbs ("$stamp-$ModeName-$srcBase")
    Ensure-Dir $runDir

    return @{
        runDir = $runDir
        astJson = Join-Path $runDir "$srcBase.ast.json"
        hirJson = Join-Path $runDir "$srcBase.hir.json"
        mirPipelineJson = Join-Path $runDir "$srcBase.mir_pipeline.json"
        mirSurfaceJson = Join-Path $runDir "$srcBase.mir_surface.json"
        reportJson = Join-Path $runDir "$srcBase.report.json"
        nasmOut = Join-Path $runDir "$srcBase.nasm"
        summaryJson = Join-Path $runDir "run_summary.json"
    }
}

function Run-UxbMode {
    param(
        [string]$Root,
        [string]$CompilerPath,
        [string]$ModeName,
        [string]$SourcePath,
        [string]$CodegenSourceMode,
        [string]$InterpreterBackendMode,
        [string]$BaseOutDir
    )

    if (-not $SourcePath) {
        throw "Mode $ModeName icin -Source zorunlu."
    }
    if (-not (Test-Path $SourcePath)) {
        throw "Kaynak bulunamadi: $SourcePath"
    }

    $ctx = New-RunContext -Root $Root -BaseOutDir $BaseOutDir -ModeName $ModeName -SourcePath $SourcePath
    $args = @(
        $SourcePath,
        "--artifact-report-json-out", $ctx.reportJson
    )

    switch ($ModeName) {
        "json-all" {
            $args += @(
                "--ast-json-out", $ctx.astJson,
                "--hir-json-out", $ctx.hirJson,
                "--mir-pipeline-json-out", $ctx.mirPipelineJson,
                "--mir-opcodes-json-out", $ctx.mirSurfaceJson
            )
        }
        "interp-ast" {
            $args += @(
                "--execmem",
                "--interpreter-backend", "AST",
                "--ast-json-out", $ctx.astJson,
                "--hir-json-out", $ctx.hirJson
            )
        }
        "interp-mir" {
            $args += @(
                "--execmem",
                "--interpreter-backend", "MIR",
                "--hir-json-out", $ctx.hirJson,
                "--mir-pipeline-json-out", $ctx.mirPipelineJson,
                "--mir-opcodes-json-out", $ctx.mirSurfaceJson
            )
        }
        "emit-x64" {
            $args += @(
                "--emit-x64-nasm",
                "--emit-x64-nasm-out", $ctx.nasmOut,
                "--codegen-source", $CodegenSourceMode,
                "--hir-json-out", $ctx.hirJson,
                "--mir-pipeline-json-out", $ctx.mirPipelineJson
            )
        }
        "codegen-x64" {
            $args += @(
                "--codegen",
                "--codegen-source", $CodegenSourceMode,
                "--hir-json-out", $ctx.hirJson,
                "--mir-pipeline-json-out", $ctx.mirPipelineJson
            )
        }
        "build-x64" {
            $x64BuildDir = Join-Path $ctx.runDir "x64build"
            $args += @(
                "--build-x64",
                "--build-x64-out", $x64BuildDir,
                "--codegen-source", $CodegenSourceMode,
                "--hir-json-out", $ctx.hirJson,
                "--mir-pipeline-json-out", $ctx.mirPipelineJson
            )
        }
        "interop" {
            $args += @(
                "--interop",
                "--hir-json-out", $ctx.hirJson,
                "--mir-pipeline-json-out", $ctx.mirPipelineJson
            )
        }
        default {
            throw "Desteklenmeyen uXBasic mode: $ModeName"
        }
    }

    if ($InterpreterBackendMode -and ($ModeName -eq "json-all" -or $ModeName -eq "emit-x64" -or $ModeName -eq "codegen-x64" -or $ModeName -eq "build-x64" -or $ModeName -eq "interop")) {
        $args += @("--interpreter-backend", $InterpreterBackendMode)
    }

    $res = Invoke-External -ExePath $CompilerPath -Args $args -Cwd $Root
    $err = Parse-BilingualError -CombinedText ($res.stdout + "`n" + $res.stderr)

    $summary = @{
        mode = $ModeName
        source = $SourcePath
        exitCode = $res.exitCode
        command = $res.command
        outputs = @{
            runDir = $ctx.runDir
            astJson = $ctx.astJson
            hirJson = $ctx.hirJson
            mirPipelineJson = $ctx.mirPipelineJson
            mirSurfaceJson = $ctx.mirSurfaceJson
            runReportJson = $ctx.reportJson
            nasmOut = $ctx.nasmOut
        }
        error = $err
        stdout = $res.stdout
        stderr = $res.stderr
    }

    $summary | ConvertTo-Json -Depth 8 | Set-Content -Path $ctx.summaryJson
    return $summary
}

function Run-CompilerBuildMode {
    param(
        [string]$Root,
        [string]$ModeName,
        [string]$BaseOutDir
    )

    $mainSourceArg = Resolve-UxbCompilerMainArg -WorkspaceRoot $Root
    $ctx = New-RunContext -Root $Root -BaseOutDir $BaseOutDir -ModeName $ModeName -SourcePath $mainSourceArg
    $cmdLine = ""
    switch ($ModeName) {
        "build-compiler-x64" { $cmdLine = "build_64.bat " + $mainSourceArg }
        default { throw "Desteklenmeyen compiler build mode: $ModeName" }
    }

    $res = Invoke-External -ExePath "cmd.exe" -Args @("/d", "/c", $cmdLine) -Cwd $Root
    $err = Parse-BilingualError -CombinedText ($res.stdout + "`n" + $res.stderr)
    $summary = @{
        mode = $ModeName
        source = $mainSourceArg
        exitCode = $res.exitCode
        command = $res.command
        outputs = @{
            runDir = $ctx.runDir
        }
        error = $err
        stdout = $res.stdout
        stderr = $res.stderr
    }
    $summary | ConvertTo-Json -Depth 8 | Set-Content -Path $ctx.summaryJson
    return $summary
}

function Run-NativeToolchainAuto {
    param(
        [string]$Root,
        [string]$SourcePath,
        [string]$Arch,
        [string]$BaseOutDir
    )

    if (-not $SourcePath) { throw "native-toolchain-auto icin -Source zorunlu." }
    if (-not (Test-Path $SourcePath)) { throw "Kaynak bulunamadi: $SourcePath" }

    $ctx = New-RunContext -Root $Root -BaseOutDir $BaseOutDir -ModeName "native-toolchain-auto" -SourcePath $SourcePath
    $ext = [System.IO.Path]::GetExtension($SourcePath).ToLowerInvariant()
    $baseName = [System.IO.Path]::GetFileNameWithoutExtension($SourcePath)
    $outExe = Join-Path $ctx.runDir "$baseName.native.exe"
    $outObj = Join-Path $ctx.runDir "$baseName.obj"

    $fbc = Resolve-Tool -Name "fbc" -LocalCandidates @((Join-Path $Root "tools\FreeBASIC-1.10.1-win64\fbc.exe"))
    $nasm = Resolve-Tool -Name "nasm" -LocalCandidates @()
    $gcc = Resolve-Tool -Name "gcc" -LocalCandidates @()
    $gxx = Resolve-Tool -Name "g++" -LocalCandidates @()

    $res = $null
    switch ($ext) {
        ".bas" {
            if (-not $fbc) { throw "fbc bulunamadi" }
            $archFlag = "x86_64"
            $res = Invoke-External -ExePath $fbc -Args @("-lang", "fb", "-arch", $archFlag, $SourcePath, "-x", $outExe) -Cwd $Root
        }
        ".c" {
            if (-not $gcc) { throw "gcc bulunamadi" }
            $res = Invoke-External -ExePath $gcc -Args @($SourcePath, "-o", $outExe) -Cwd $Root
        }
        ".cpp" {
            if (-not $gxx) { throw "g++ bulunamadi" }
            $res = Invoke-External -ExePath $gxx -Args @($SourcePath, "-o", $outExe) -Cwd $Root
        }
        ".cc" {
            if (-not $gxx) { throw "g++ bulunamadi" }
            $res = Invoke-External -ExePath $gxx -Args @($SourcePath, "-o", $outExe) -Cwd $Root
        }
        ".cxx" {
            if (-not $gxx) { throw "g++ bulunamadi" }
            $res = Invoke-External -ExePath $gxx -Args @($SourcePath, "-o", $outExe) -Cwd $Root
        }
        ".asm" {
            if (-not $nasm) { throw "nasm bulunamadi" }
            $res = Invoke-External -ExePath $nasm -Args @("-f", "win64", $SourcePath, "-o", $outObj) -Cwd $Root
        }
        default {
            throw "native-toolchain-auto bu uzantiyi desteklemiyor: $ext"
        }
    }

    $err = Parse-BilingualError -CombinedText ($res.stdout + "`n" + $res.stderr)
    $summary = @{
        mode = "native-toolchain-auto"
        source = $SourcePath
        exitCode = $res.exitCode
        command = $res.command
        outputs = @{
            runDir = $ctx.runDir
            outputExe = $outExe
            outputObj = $outObj
        }
        error = $err
        stdout = $res.stdout
        stderr = $res.stderr
    }
    $summary | ConvertTo-Json -Depth 8 | Set-Content -Path $ctx.summaryJson
    return $summary
}

$root = Resolve-Root
Set-Location $root

if (-not [System.IO.Path]::IsPathRooted($OutDir)) {
    $OutDir = (Join-Path $root $OutDir)
}
Ensure-Dir $OutDir

if (-not [string]::IsNullOrWhiteSpace($Source)) {
    $Source = Resolve-UxbPath -WorkspaceRoot $root -PathText $Source
}

$status = Get-ToolchainStatus -Root $root

$results = @()

if ($Mode -eq "matrix-all") {
    if (-not $Source) { throw "matrix-all icin -Source zorunlu." }
    $compiler = Resolve-CompilerPath -Root $root
    $results += Run-UxbMode -Root $root -CompilerPath $compiler -ModeName "json-all" -SourcePath $Source -CodegenSourceMode $CodegenSource -InterpreterBackendMode $InterpreterBackend -BaseOutDir $OutDir
    $results += Run-UxbMode -Root $root -CompilerPath $compiler -ModeName "interp-ast" -SourcePath $Source -CodegenSourceMode $CodegenSource -InterpreterBackendMode "AST" -BaseOutDir $OutDir
    $results += Run-UxbMode -Root $root -CompilerPath $compiler -ModeName "interp-mir" -SourcePath $Source -CodegenSourceMode $CodegenSource -InterpreterBackendMode "MIR" -BaseOutDir $OutDir
    $results += Run-UxbMode -Root $root -CompilerPath $compiler -ModeName "emit-x64" -SourcePath $Source -CodegenSourceMode $CodegenSource -InterpreterBackendMode $InterpreterBackend -BaseOutDir $OutDir
    $results += Run-UxbMode -Root $root -CompilerPath $compiler -ModeName "build-x64" -SourcePath $Source -CodegenSourceMode $CodegenSource -InterpreterBackendMode $InterpreterBackend -BaseOutDir $OutDir
} elseif ($Mode -eq "build-compiler-x64") {
    $results += Run-CompilerBuildMode -Root $root -ModeName $Mode -BaseOutDir $OutDir
} elseif ($Mode -eq "native-toolchain-auto") {
    $results += Run-NativeToolchainAuto -Root $root -SourcePath $Source -Arch $NativeArch -BaseOutDir $OutDir
} else {
    $compiler = Resolve-CompilerPath -Root $root
    $results += Run-UxbMode -Root $root -CompilerPath $compiler -ModeName $Mode -SourcePath $Source -CodegenSourceMode $CodegenSource -InterpreterBackendMode $InterpreterBackend -BaseOutDir $OutDir
}

$final = @{
    timestamp = (Get-Date).ToString("s")
    root = $root
    mode = $Mode
    source = $Source
    toolchain = $status
    resultCount = $results.Count
    results = $results
}

$finalPath = Join-Path $OutDir "switchboard_summary.json"
$final | ConvertTo-Json -Depth 10 | Set-Content -Path $finalPath

$sessionLive = [ordered]@{
    schema_version = "1.0"
    generated_at_utc = (Get-Date).ToUniversalTime().ToString("o")
    mode = $Mode
    source = $Source
    source_short = if ($Source) { [System.IO.Path]::GetFileName($Source) } else { "" }
    toolchain = $status
    result_count = $results.Count
    results = $results
    summary_path = $finalPath
}
$sessionLivePath = Join-Path $OutDir "session.live.json"
$sessionLive | ConvertTo-Json -Depth 20 | Set-Content -Path $sessionLivePath

Write-Host "UXB_SWITCHBOARD_DONE"
Write-Host "summary=$finalPath"
Write-Host "session_live=$sessionLivePath"

$hasError = $false
foreach ($r in $results) {
    if ([int]$r.exitCode -ne 0) { $hasError = $true; break }
}
if ($hasError) { exit 1 }
exit 0
