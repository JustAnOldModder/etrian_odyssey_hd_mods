@echo off
cd /d "%~dp0"
echo.
echo  Etrian Odyssey HD - Free Rest - UNINSTALL
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0EOHD_FreeRest\patch.ps1" -Mode Uninstall
echo.
pause
