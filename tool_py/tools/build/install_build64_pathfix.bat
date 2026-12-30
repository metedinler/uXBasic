@echo off
setlocal EnableExtensions
REM Bu dosya patch paketi proje kokune acilmadiysa elle kopyalama icin yardimcidir.
REM Kullanim: tools\build\install_build64_pathfix.bat C:\...\UXBc_Clean\UXBc\uxb

if "%~1"=="" (
    echo Kullanim: %~nx0 PROJE_KOKU
    exit /b 2
)
set "TARGET=%~1"
if not exist "%TARGET%" (
    echo ERROR: Hedef klasor yok: "%TARGET%"
    exit /b 2
)
copy /Y "%~dp0..\..\build_64.bat" "%TARGET%\build_64.bat" >nul
copy /Y "%~dp0..\..\build_64.ps1" "%TARGET%\build_64.ps1" >nul
mkdir "%TARGET%\tools\build" >nul 2>nul
copy /Y "%~dp0diagnose_build64_paths.py" "%TARGET%\tools\build\diagnose_build64_paths.py" >nul
mkdir "%TARGET%\uxb\compiler\wrappers" >nul 2>nul
copy /Y "%~dp0..\..\uxb\compiler\wrappers\uxb_main_wrapper.bas" "%TARGET%\uxb\compiler\wrappers\uxb_main_wrapper.bas" >nul

echo OK: build_64 pathfix kuruldu: "%TARGET%"
