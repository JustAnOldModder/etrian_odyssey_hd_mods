@echo off
cd /d "%~dp0"
echo.
echo  Etrian Odyssey HD - Smart Auto-Battle Targeting - INSTALL
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0EOHD_SmartAutoBattle\patch.ps1" -Mode Install
echo.
pause
