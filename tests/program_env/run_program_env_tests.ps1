# S-779 / S-781 / S-782 (Mete 2026-12-16): program environment and output channels.
#   pe_args / pe_noargs : ENVIRON, ARGC, ARGV on AST, MIR, native x64, legacy AST-x64, JS (jsw --run -- args) and WASM under Node (positive)
#   neg_*_parantezsiz   : S-783 (Mete 2026-12-16) built-ins always take parentheses; the bare form is a compile error
#   neg_*               : wrong argument shape is one compile-time error on every engine (negative)
#   pe_output           : diagnostics never on stdout (S-781); --stdout-out keeps the terminal clean (S-782)
# Interpreters get their arguments after `--` (uxb run p.uxb -- a b); compiled programs get them directly.
# Usage: pwsh -File tests\program_env\run_program_env_tests.ps1 -Uxb bin\uxb_<ad>.exe [-RuntimeDir <dir>] [-Motorlar AST,MIR]
param([string]$Uxb = ".\bin\uxb.exe", [string]$RuntimeDir = "", [string]$Motorlar = "")
$ErrorActionPreference = "Continue"
$root = $PSScriptRoot
$repo = (Resolve-Path (Join-Path $root "..\..")).Path
if (-not [IO.Path]::IsPathRooted($Uxb)) { $Uxb = (Resolve-Path (Join-Path $repo $Uxb)).Path }
if ($RuntimeDir) { $env:UXB_NATIVE_RUNTIME_DIR = (Resolve-Path $RuntimeDir).Path }
$work = Join-Path ([IO.Path]::GetTempPath()) ("uxb_pe_" + [Guid]::NewGuid().ToString("N").Substring(0, 8))
New-Item -ItemType Directory -Force $work | Out-Null
$engines = @("AST", "MIR", "x64", "AST-x64", "JS", "WASM")
if ($Motorlar) { $engines = @($Motorlar -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ }) }
$progArgs = @("birinci", "iki kelime", "--quiet")
$script:pass = 0; $script:fail = 0; $script:fails = @()

# One process, stdout and stderr kept apart (the point of S-781), bounded time, extra environment.
function Invoke-Pe([string]$exe, [string[]]$arguments, [hashtable]$envExtra = @{}) {
  $psi = [Diagnostics.ProcessStartInfo]::new($exe)
  foreach ($a in $arguments) { [void]$psi.ArgumentList.Add($a) }
  $psi.WorkingDirectory = $work
  $psi.RedirectStandardOutput = $true; $psi.RedirectStandardError = $true
  $psi.UseShellExecute = $false; $psi.CreateNoWindow = $true
  $psi.StandardOutputEncoding = [Text.Encoding]::UTF8; $psi.StandardErrorEncoding = [Text.Encoding]::UTF8
  [void]$psi.Environment.Remove("UXB_PE_YOK")
  foreach ($k in $envExtra.Keys) { $psi.Environment[$k] = $envExtra[$k] }
  $psi.RedirectStandardInput = $true   # empty, closed stdin: GETKEY/INPUT never wait for a keyboard
  $p = [Diagnostics.Process]::Start($psi)
  $p.StandardInput.Close()
  $o = $p.StandardOutput.ReadToEndAsync(); $e = $p.StandardError.ReadToEndAsync()
  if (-not $p.WaitForExit(300000)) { try { $p.Kill($true) } catch {} }
  $p.WaitForExit()
  [pscustomobject]@{ Rc = $p.ExitCode; Out = ($o.Result -replace "`r", ""); Err = ($e.Result -replace "`r", "") }
}
# "INFO: uXBasic started" is the JS/WASM runtime banner, not program output.
function Lines([string]$s) { return (($s -split "`n") | Where-Object { $_ -ne "" -and $_ -notmatch '^INFO: uXBasic started' }) -join "`n" }
function Check([string]$name, [bool]$ok, [string]$detail) {
  if ($ok) { $script:pass++; Write-Host ("  PASS {0}" -f $name) }
  else { $script:fail++; $script:fails += $name; Write-Host ("  FAIL {0}`n{1}" -f $name, $detail) }
}
# Runs `prog` on one engine with the program arguments; returns the program's own run.
function Run-Engine([string]$engine, [string]$prog, [string[]]$pargs, [hashtable]$envExtra) {
  switch ($engine) {
    "AST" { return Invoke-Pe $Uxb (@("run", $prog, "-q") + $(if ($pargs.Count) { @("--") + $pargs } else { @() })) $envExtra }
    "MIR" { return Invoke-Pe $Uxb (@("run", $prog, "-q", "-e", "mir") + $(if ($pargs.Count) { @("--") + $pargs } else { @() })) $envExtra }
    "JS" {
      # S-788: `jsw --run p.uxb -- args` hands the program's own arguments to node
      $js = Join-Path $work ("pe_" + [IO.Path]::GetFileNameWithoutExtension($prog) + ".js")
      return Invoke-Pe $Uxb (@("jsw", $prog, "-o", $js, "-q", "--run") + $(if ($pargs.Count) { @("--") + $pargs } else { @() })) $envExtra
    }
    "WASM" {
      $dir = Join-Path $work ("pew_" + [IO.Path]::GetFileNameWithoutExtension($prog))
      $b = Invoke-Pe $Uxb @("wat", $prog, "--out-root", $dir, "--emit-wasm", "--wat-out", (Join-Path $dir "p.wat"), "--wasm-out", (Join-Path $dir "p.wasm"), "--wat2wasm", (Join-Path $repo "tools\wabt\bin\wat2wasm.exe"), "-q")
      $runner = Join-Path $dir "run_wasm.js"
      if ($b.Rc -ne 0 -or -not (Test-Path $runner)) { return [pscustomobject]@{ Rc = 999; Out = ""; Err = "BUILDFAIL rc=$($b.Rc): " + $b.Out + $b.Err } }
      return Invoke-Pe "node" (@($runner) + $pargs) $envExtra
    }
    default {
      $exeName = "pe_" + [IO.Path]::GetFileNameWithoutExtension($prog) + "_" + ($engine -replace '-', '') + ".exe"
      $extra = @(); if ($engine -eq "AST-x64") { $extra = @("--x64-mode", "AST") }
      $b = Invoke-Pe $Uxb (@("bld", $prog) + $extra + @("-o", $exeName))
      $exe = Join-Path $work $exeName
      if ($b.Rc -ne 0 -or -not (Test-Path $exe)) { return [pscustomobject]@{ Rc = 999; Out = ""; Err = "BUILDFAIL rc=$($b.Rc): " + $b.Out + $b.Err } }
      return Invoke-Pe $exe $pargs $envExtra
    }
  }
}

$envSet = @{ "UXB_PE_DENEME" = "merhaba dünya" }
Write-Host "== olumlu: ENVIRON / ARGC / ARGV"
foreach ($m in $engines) {
  foreach ($case in @(@{ n = "pe_args"; a = $progArgs }, @{ n = "pe_noargs"; a = @() })) {
    $prog = Join-Path $root ($case.n + ".uxb")
    $want = Lines ((Get-Content (Join-Path $root ("expected\" + $case.n + ".txt")) -Raw -Encoding utf8) -replace "`r", "")
    $r = Run-Engine $m $prog $case.a $envSet
    $got = Lines $r.Out
    Check ("{0} {1}" -f $case.n, $m) ($r.Rc -eq 0 -and $got -eq $want) ("    rc={0}`n    beklenen:`n{1}`n    gelen:`n{2}`n    stderr: {3}" -f $r.Rc, $want, $got, $r.Err)
  }
}

Write-Host "== olumsuz: yanlis bicim derleme aninda tek hata"
$negatives = [ordered]@{
  "neg_environ_sayi"   = "ENVIRON takes the variable name as text"
  "neg_environ_iki"    = "ENVIRON takes exactly one argument"
  "neg_environ_bos"    = "ENVIRON takes exactly one argument"
  "neg_argv_metin"     = "ARGV takes a numeric index"
  "neg_argv_bos"       = "ARGV takes exactly one argument"
  "neg_argc_arguman"   = "ARGC takes no argument"
  "neg_argc_parantezsiz" = "UXB_CALL_PAREN_REQUIRED: ARGC is a built-in function and needs parentheses"
  "neg_csrlin_parantezsiz" = "UXB_CALL_PAREN_REQUIRED: CSRLIN is a built-in function and needs parentheses"
  "neg_timer_parantezsiz" = "UXB_CALL_PAREN_REQUIRED: TIMER is a built-in function and needs parentheses"
  "neg_rnd_parantezsiz" = "UXB_CALL_PAREN_REQUIRED: RND is a built-in function and needs parentheses"
  "neg_getkey_parantezsiz" = "UXB_CALL_PAREN_REQUIRED: GETKEY is a built-in function and needs parentheses"
  "neg_randomize_timer" = "UXB_CALL_PAREN_REQUIRED: TIMER is a built-in function and needs parentheses"
}
foreach ($m in $engines) {
  foreach ($n in $negatives.Keys) {
    $prog = Join-Path $root ($n + ".uxb")
    if ($m -in "AST", "MIR") { $r = Run-Engine $m $prog @() @{} } else {
      if ($m -eq "JS") { $r = Invoke-Pe $Uxb @("jsw", $prog, "-o", (Join-Path $work "neg.js")) }
      elseif ($m -eq "WASM") { $r = Invoke-Pe $Uxb @("wat", $prog, "--out-root", (Join-Path $work "negw"), "--emit-wasm") }
      else {
        $extra = @(); if ($m -eq "AST-x64") { $extra = @("--x64-mode", "AST") }
        $r = Invoke-Pe $Uxb (@("bld", $prog) + $extra + @("-o", "neg.exe"))
      }
    }
    $all = $r.Out + $r.Err
    Check ("{0} {1}" -f $n, $m) ($r.Rc -ne 0 -and $all.Contains($negatives[$n]) -and $r.Out -notmatch 'ERROR:') ("    rc={0} stdout=[{1}] stderr=[{2}]" -f $r.Rc, $r.Out, $r.Err)
  }
}

Write-Host "== S-781: tani iletileri yalniz stderr'de"
$po = Join-Path $root "pe_output.uxb"
foreach ($m in @("AST", "MIR") | Where-Object { $engines -contains $_ }) {
  $a = @("run", $po); if ($m -eq "MIR") { $a += @("-e", "mir") }
  $r = Invoke-Pe $Uxb $a
  Check ("stdout yalniz program {0}" -f $m) ($r.Rc -eq 0 -and (Lines $r.Out) -eq "SATIR1`n3") ("    stdout=[{0}]" -f $r.Out)
  Check ("stderr INFO tek CRLF {0}" -f $m) ($r.Err -match '(?m)^INFO: ' -and $r.Err -notmatch "`n`n") ("    stderr=[{0}]" -f $r.Err)
  $na = @("run", (Join-Path $root "neg_argc_arguman.uxb")); if ($m -eq "MIR") { $na += @("-e", "mir") }
  $neg = Invoke-Pe $Uxb $na
  Check ("derleme hatasi stderr'de {0}" -f $m) ($neg.Rc -ne 0 -and $neg.Out -notmatch 'ERROR' -and $neg.Err -match 'ERROR: ') ("    stdout=[{0}] stderr=[{1}]" -f $neg.Out, $neg.Err)
}

Write-Host "== S-782: --stdout-out"
foreach ($m in @("AST", "MIR") | Where-Object { $engines -contains $_ }) {
  $f = Join-Path $work ("so_" + $m + ".txt")
  $a = @("run", $po, "--stdout-out", $f); if ($m -eq "MIR") { $a += @("-e", "mir") }
  $r = Invoke-Pe $Uxb $a
  $fileText = if (Test-Path $f) { Lines ((Get-Content $f -Raw) -replace "`r", "") } else { "<YOK>" }
  Check ("--stdout-out dosya {0}" -f $m) ($r.Rc -eq 0 -and $fileText -eq "SATIR1`n3") ("    dosya=[{0}]" -f $fileText)
  Check ("--stdout-out terminal bos {0}" -f $m) ((Lines $r.Out) -eq "") ("    stdout=[{0}]" -f $r.Out)
  $bad = @("run", $po, "--stdout-out", "Z:\uxb_pe_olmayan_klasor\x\so.txt"); if ($m -eq "MIR") { $bad += @("-e", "mir") }
  $rb = Invoke-Pe $Uxb $bad
  Check ("--stdout-out yazilamaz yol {0}" -f $m) ($rb.Rc -eq 22 -and $rb.Err -match 'stdout yazilamadi') ("    rc={0} stderr=[{1}]" -f $rb.Rc, $rb.Err)
}
if ($engines -contains "x64") {
  $r = Invoke-Pe $Uxb @("bld", $po, "-o", "so.exe", "--stdout-out", "so_bld.txt")
  Check "--stdout-out bld ile acik ret" ($r.Rc -ne 0 -and $r.Err -match 'interpreter/runtime calistirilmadi') ("    rc={0} stderr=[{1}]" -f $r.Rc, $r.Err)
}

Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
Write-Host ("==================== OZET ====================`nToplam: {0}   PASS: {1}   FAIL: {2}" -f ($script:pass + $script:fail), $script:pass, $script:fail)
if ($script:fail -gt 0) { Write-Host ("Dusenler: " + ($script:fails -join ", ")); exit 1 }
Write-Host "Tum kontroller gecti."
exit 0
