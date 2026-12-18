# S-785 (R2 F-021/F-022, 2026-12-17): GETKEY() / INKEY(flags[, state]) on AST, MIR, native x64, legacy AST-x64,
#   and (S-788) JS and WASM under Node (the Node terminal provider of runtime/js and runtime/wasm).
#   Key source: the console keyboard, or redirected standard input (file/pipe) -- the stream INPUT reads.
#   ck_getkey      GETKEY waits and returns each byte; Enter (CR LF) is one 13 on every engine   (positive)
#   ck_inkey       INKEY never waits; a key gives its code and state 1, none gives 0 and state 0  (positive)
#   ck_input_mix   GETKEY and INPUT share one stream                                              (positive)
#   ck_input_types S-787: INPUT reads a whole line into text (with blanks), F64, I32 and F32 targets  (positive)
#   ck_inkey_var   S-788: INKEY flags in a variable (0/1) work on every engine                      (positive)
#   ck_inkey_flags_runtime S-788: a variable flag other than 0/1 stops the program (UXB_INKEY_FLAGS) (negative, run time)
#   ck_getkey_eof  input ended: GETKEY stops with UXB_GETKEY_NO_INPUT, never a fake 0 (F-022)     (negative, run time)
#   neg_*          wrong argument shape is one compile-time error on every engine                 (negative)
# Usage: pwsh -File tests\console_key\run_console_key_tests.ps1 -Uxb bin\uxb_<ad>.exe [-RuntimeDir <dir>] [-Motorlar AST,MIR]
param([string]$Uxb = ".\bin\uxb.exe", [string]$RuntimeDir = "", [string]$Motorlar = "")
$ErrorActionPreference = "Continue"
$root = $PSScriptRoot
$repo = (Resolve-Path (Join-Path $root "..\..")).Path
if (-not [IO.Path]::IsPathRooted($Uxb)) { $Uxb = (Resolve-Path (Join-Path $repo $Uxb)).Path }
if ($RuntimeDir) { $env:UXB_NATIVE_RUNTIME_DIR = (Resolve-Path $RuntimeDir).Path }
$work = Join-Path ([IO.Path]::GetTempPath()) ("uxb_ck_" + [Guid]::NewGuid().ToString("N").Substring(0, 8))
New-Item -ItemType Directory -Force $work | Out-Null
$engines = @("AST", "MIR", "x64", "AST-x64", "JS", "WASM")
if ($Motorlar) { $engines = @($Motorlar -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ }) }
$script:pass = 0; $script:fail = 0; $script:fails = @()

# One process; stdin gets exactly $stdinBytes and is then closed (a pipe, so INKEY sees "nothing waiting" once read).
function Invoke-Ck([string]$exe, [string[]]$arguments, [byte[]]$stdinBytes) {
  $psi = [Diagnostics.ProcessStartInfo]::new($exe)
  foreach ($a in $arguments) { [void]$psi.ArgumentList.Add($a) }
  $psi.WorkingDirectory = $work
  $psi.RedirectStandardOutput = $true; $psi.RedirectStandardError = $true; $psi.RedirectStandardInput = $true
  $psi.UseShellExecute = $false; $psi.CreateNoWindow = $true
  $psi.StandardOutputEncoding = [Text.Encoding]::UTF8; $psi.StandardErrorEncoding = [Text.Encoding]::UTF8
  $p = [Diagnostics.Process]::Start($psi)
  if ($stdinBytes -and $stdinBytes.Length) { $p.StandardInput.BaseStream.Write($stdinBytes, 0, $stdinBytes.Length); $p.StandardInput.BaseStream.Flush() }
  $p.StandardInput.Close()
  $o = $p.StandardOutput.ReadToEndAsync(); $e = $p.StandardError.ReadToEndAsync()
  if (-not $p.WaitForExit(120000)) { try { $p.Kill($true) } catch {} }
  $p.WaitForExit()
  [pscustomobject]@{ Rc = $p.ExitCode; Out = ($o.Result -replace "`r", ""); Err = ($e.Result -replace "`r", "") }
}
# "INFO: uXBasic started" is the JS/WASM runtime banner, not program output.
function Lines([string]$s) { return (($s -split "`n") | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne "" -and $_ -notmatch '^INFO: uXBasic started' }) -join "`n" }
function Check([string]$name, [bool]$ok, [string]$detail) {
  if ($ok) { $script:pass++; Write-Host ("  PASS {0}" -f $name) }
  else { $script:fail++; $script:fails += $name; Write-Host ("  FAIL {0}`n{1}" -f $name, $detail) }
}
function Run-Engine([string]$engine, [string]$prog, [byte[]]$stdinBytes) {
  switch ($engine) {
    "AST" { return Invoke-Ck $Uxb @("run", $prog, "-q") $stdinBytes }
    "MIR" { return Invoke-Ck $Uxb @("run", $prog, "-q", "-e", "mir") $stdinBytes }
    "JS" {
      $js = Join-Path $work ("ck_" + [IO.Path]::GetFileNameWithoutExtension($prog) + ".js")
      $b = Invoke-Ck $Uxb @("jsw", $prog, "-o", $js, "-q") $null
      if ($b.Rc -ne 0 -or -not (Test-Path $js)) { return [pscustomobject]@{ Rc = 999; Out = ""; Err = "BUILDFAIL rc=$($b.Rc): " + $b.Out + $b.Err } }
      return Invoke-Ck "node" @($js) $stdinBytes
    }
    "WASM" {
      $dir = Join-Path $work ("ckw_" + [IO.Path]::GetFileNameWithoutExtension($prog))
      $b = Invoke-Ck $Uxb @("wat", $prog, "--out-root", $dir, "--emit-wasm", "--wat-out", (Join-Path $dir "p.wat"), "--wasm-out", (Join-Path $dir "p.wasm"), "--wat2wasm", (Join-Path $repo "tools\wabt\bin\wat2wasm.exe"), "-q") $null
      $runner = Join-Path $dir "run_wasm.js"
      if ($b.Rc -ne 0 -or -not (Test-Path $runner)) { return [pscustomobject]@{ Rc = 999; Out = ""; Err = "BUILDFAIL rc=$($b.Rc): " + $b.Out + $b.Err } }
      return Invoke-Ck "node" @($runner) $stdinBytes
    }
    default {
      $exeName = "ck_" + [IO.Path]::GetFileNameWithoutExtension($prog) + "_" + ($engine -replace '-', '') + ".exe"
      $extra = @(); if ($engine -eq "AST-x64") { $extra = @("--x64-mode", "AST") }
      $b = Invoke-Ck $Uxb (@("bld", $prog) + $extra + @("-o", $exeName)) $null
      $exe = Join-Path $work $exeName
      if ($b.Rc -ne 0 -or -not (Test-Path $exe)) { return [pscustomobject]@{ Rc = 999; Out = ""; Err = "BUILDFAIL rc=$($b.Rc): " + $b.Out + $b.Err } }
      return Invoke-Ck $exe @() $stdinBytes
    }
  }
}
function Bytes([string]$s) { return [Text.Encoding]::ASCII.GetBytes($s) }

Write-Host "== olumlu: tus kaynagi standart girdi"
$positives = @(
  @{ n = "ck_getkey"; in = (Bytes "ab`r`nc") },
  @{ n = "ck_inkey"; in = (Bytes "x") },
  @{ n = "ck_input_mix"; in = (Bytes "q42`r`n") },
  @{ n = "ck_input_types"; in = (Bytes "Xmerhaba dunya`r`n2.5`r`n-7`r`n1.25`r`n") },
  @{ n = "ck_inkey_var"; in = (Bytes "z") }
)
foreach ($m in $engines) {
  foreach ($case in $positives) {
    $prog = Join-Path $root ($case.n + ".uxb")
    $want = Lines ((Get-Content (Join-Path $root ("expected\" + $case.n + ".txt")) -Raw -Encoding utf8) -replace "`r", "")
    $r = Run-Engine $m $prog $case.in
    $got = Lines $r.Out
    Check ("{0} {1}" -f $case.n, $m) ($r.Rc -eq 0 -and $got -eq $want) ("    rc={0}`n    beklenen:`n{1}`n    gelen:`n{2}`n    stderr: {3}" -f $r.Rc, $want, $got, $r.Err)
  }
}

Write-Host "== olumsuz (calisma zamani): girdi bitti, GETKEY sahte 0 dondurmez"
foreach ($m in $engines) {
  $r = Run-Engine $m (Join-Path $root "ck_getkey_eof.uxb") ([byte[]]@())
  Check ("ck_getkey_eof {0}" -f $m) ($r.Rc -ne 0 -and ($r.Out + $r.Err).Contains("UXB_GETKEY_NO_INPUT") -and (Lines $r.Out) -notmatch 'sonra') ("    rc={0} stdout=[{1}] stderr=[{2}]" -f $r.Rc, $r.Out, $r.Err)
}

Write-Host "== olumsuz (calisma zamani): degiskenle verilen INKEY bayragi 0/1 degil (S-788)"
foreach ($m in $engines) {
  $r = Run-Engine $m (Join-Path $root "ck_inkey_flags_runtime.uxb") (Bytes "z")
  Check ("ck_inkey_flags_runtime {0}" -f $m) ($r.Rc -ne 0 -and ($r.Out + $r.Err).Contains("UXB_INKEY_FLAGS: INKEY flags must be 0 or 1, not 5") -and (Lines $r.Out) -eq "once") ("    rc={0} stdout=[{1}] stderr=[{2}]" -f $r.Rc, $r.Out, $r.Err)
}
Write-Host "== olumsuz: yanlis bicim derleme aninda tek hata"
$negatives = [ordered]@{}
Get-Content (Join-Path $root "expected\negatives.txt") -Encoding utf8 | Where-Object { $_ -match '^\s*[^#\s]' } | ForEach-Object {
  $k, $v = $_ -split '\s*=\s*', 2; $negatives[$k.Trim()] = $v.Trim()
}
foreach ($m in $engines) {
  foreach ($n in $negatives.Keys) {
    $prog = Join-Path $root ($n + ".uxb")
    if ($m -in "AST", "MIR") { $r = Run-Engine $m $prog ([byte[]]@()) } else {
      if ($m -eq "JS") { $r = Invoke-Ck $Uxb @("jsw", $prog, "-o", (Join-Path $work "neg.js")) $null }
      elseif ($m -eq "WASM") { $r = Invoke-Ck $Uxb @("wat", $prog, "--out-root", (Join-Path $work "negw"), "--emit-wasm") $null }
      else {
        $extra = @(); if ($m -eq "AST-x64") { $extra = @("--x64-mode", "AST") }
        $r = Invoke-Ck $Uxb (@("bld", $prog) + $extra + @("-o", "neg.exe")) $null
      }
    }
    $all = $r.Out + $r.Err
    Check ("{0} {1}" -f $n, $m) ($r.Rc -ne 0 -and $all.Contains($negatives[$n]) -and $r.Out -notmatch 'ERROR:') ("    rc={0} stdout=[{1}] stderr=[{2}]" -f $r.Rc, $r.Out, $r.Err)
  }
}

Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
Write-Host ("==================== OZET ====================`nToplam: {0}   PASS: {1}   FAIL: {2}" -f ($script:pass + $script:fail), $script:pass, $script:fail)
if ($script:fail -gt 0) { Write-Host ("Dusenler: " + ($script:fails -join ", ")); exit 1 }
Write-Host "Tum kontroller gecti."
exit 0
