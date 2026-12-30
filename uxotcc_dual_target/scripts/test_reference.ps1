$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
python tests\test_reference.py
if ($LASTEXITCODE -ne 0) { throw "Reference tests failed" }
python reference\uxotcc_reference.py examples\fib.c --asm build\reference_fib.asm --wat build\reference_fib.wat --run-mir
if ($LASTEXITCODE -ne 0) { throw "Reference fib compile failed" }
