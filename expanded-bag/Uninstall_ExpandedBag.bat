@echo off
cd /d "%~dp0"
echo.
echo  Etrian Odyssey HD - Expanded Item Bag - UNINSTALL
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0EOHD_ExpandedBag\patch.ps1" -Mode Uninstall
echo.
pause
