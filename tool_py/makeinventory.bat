@echo off
setlocal EnableDelayedExpansion

set ROOT=%cd%
set OUTFILE=inventory_report.txt

echo UXBc Inventory Report > %OUTFILE%
echo ===================== >> %OUTFILE%
echo Root: %ROOT% >> %OUTFILE%
echo Date: %date% %time% >> %OUTFILE%
echo. >> %OUTFILE%

echo DIRECTORY TREE >> %OUTFILE%
echo -------------- >> %OUTFILE%
tree /f /a >> %OUTFILE%

echo. >> %OUTFILE%
echo FILE DETAILS >> %OUTFILE%
echo ------------ >> %OUTFILE%

for /r %%F in (*) do (
    set SIZE=%%~zF
    echo %%F ^| !SIZE! bytes >> %OUTFILE%
)

echo. >> %OUTFILE%
echo DONE >> %OUTFILE%

echo Inventory written to:
echo %OUTFILE%
pause