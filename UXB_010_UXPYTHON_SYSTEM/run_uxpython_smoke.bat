@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0compiler\scripts\run_library_uxpython_smoke.ps1" -Root "%~dp0.." %*
exit /b %ERRORLEVEL%
