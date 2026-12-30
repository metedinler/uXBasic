Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Get-UxbRunnerRoot {
    param([string]$Root)
    if ([string]::IsNullOrWhiteSpace($Root)) {
        $scriptDir = Split-Path -Parent $PSCommandPath
        return (Resolve-Path (Join-Path $scriptDir "..\..\..")).Path
    }
    return (Resolve-Path $Root).Path
}

function Get-UxbExePath {
    param([string]$Root, [string]$UxbExe)
    if (-not [string]::IsNullOrWhiteSpace($UxbExe)) {
        return (Resolve-Path $UxbExe).Path
    }
    $candidate = Join-Path $Root "bin\uxb.exe"
    if (Test-Path $candidate) { return (Resolve-Path $candidate).Path }
    $wrapper = Join-Path $Root "compiler\wrappers\uxb_main_wrapper_64.exe"
    if (Test-Path $wrapper) { return (Resolve-Path $wrapper).Path }
    throw "uXBasic exe bulunamadi. Beklenen: bin\uxb.exe veya compiler\wrappers\uxb_main_wrapper_64.exe"
}

function New-UxbRunId {
    return (Get-Date).ToString("yyyyMMdd_HHmmss")
}

function New-UxbSafeName {
    param([string]$Path)
    $name = [IO.Path]::GetFileNameWithoutExtension($Path)
    $name = $name -replace '[^A-Za-z0-9_\-]+', '_'
    if ([string]::IsNullOrWhiteSpace($name)) { $name = "source" }
    return $name
}

function Ensure-Dir {
    param([string]$Path)
    if (-not (Test-Path $Path)) { New-Item -ItemType Directory -Force -Path $Path | Out-Null }
    return (Resolve-Path $Path).Path
}

function Write-TextFileUtf8 {
    param([string]$Path, [string]$Text)
    $dir = Split-Path -Parent $Path
    if ($dir) { Ensure-Dir $dir | Out-Null }
    Set-Content -Path $Path -Value $Text -Encoding UTF8
}

function Invoke-UxbLogged {
    param(
        [Parameter(Mandatory=$true)][string]$Exe,
        [Parameter(Mandatory=$true)][string[]]$Arguments,
        [Parameter(Mandatory=$true)][string]$WorkDir,
        [Parameter(Mandatory=$true)][string]$LogDir,
        [string]$Name = "command"
    )
    Ensure-Dir $LogDir | Out-Null
    $cmdText = '"' + $Exe + '" ' + (($Arguments | ForEach-Object { if ($_ -match '\s') { '"' + $_ + '"' } else { $_ } }) -join ' ')
    Write-TextFileUtf8 (Join-Path $LogDir "$Name.command.txt") $cmdText
    $stdout = Join-Path $LogDir "$Name.stdout.log"
    $stderr = Join-Path $LogDir "$Name.stderr.log"
    Push-Location $WorkDir
    try {
        & $Exe @Arguments 1> $stdout 2> $stderr
        $rc = $LASTEXITCODE
    } finally {
        Pop-Location
    }
    $result = [ordered]@{
        name = $Name
        rc = $rc
        command = $cmdText
        stdout = $stdout
        stderr = $stderr
    }
    $result | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 -Path (Join-Path $LogDir "$Name.result.json")
    return $result
}

function Find-Wat2Wasm {
    param([string]$Root, [string]$Wat2Wasm)
    if (-not [string]::IsNullOrWhiteSpace($Wat2Wasm) -and (Test-Path $Wat2Wasm)) { return (Resolve-Path $Wat2Wasm).Path }
    $candidates = @(
        (Join-Path $Root "tools\wabt\bin\wat2wasm.exe"),
        (Join-Path $Root "wabt\bin\wat2wasm.exe"),
        "C:\msys64\ucrt64\bin\wat2wasm.exe",
        "C:\msys64\mingw64\bin\wat2wasm.exe"
    )
    foreach ($c in $candidates) { if (Test-Path $c) { return (Resolve-Path $c).Path } }
    $cmd = Get-Command wat2wasm.exe -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    return ""
}

function New-HeaderDriverIfNeeded {
    param([string]$Source, [string]$OutDir)
    $ext = [IO.Path]::GetExtension($Source).ToLowerInvariant()
    if ($ext -ne ".uxbh") { return (Resolve-Path $Source).Path }
    Ensure-Dir $OutDir | Out-Null
    $full = (Resolve-Path $Source).Path
    $driver = Join-Path $OutDir "__header_driver.uxb"
    $safe = $full.Replace('"', '""')
    $text = @"
REM Otomatik header driver. .uxbh dogrudan program degildir.
INCLUDE "$safe"
PRINT "HEADER_DRIVER_OK"
"@
    Write-TextFileUtf8 $driver $text
    return (Resolve-Path $driver).Path
}

function Copy-BrowserFallbackIfNeeded {
    param([string]$Root, [string]$WebDir, [string]$HtmlPath)
    if (Test-Path $HtmlPath) { return }
    $tpl = Join-Path $Root "tools\release_runners\templates\browser_index_fallback.html"
    if (Test-Path $tpl) {
        Copy-Item $tpl $HtmlPath -Force
    } else {
        Write-TextFileUtf8 $HtmlPath "<html><body><h1>uXBasic Browser Runner</h1><script type='module' src='./program.js'></script></body></html>"
    }
}
