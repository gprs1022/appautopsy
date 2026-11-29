@echo off
REM Double-click installer for AppAutopsy on Windows
title AppAutopsy Plugin Setup for Antigravity
echo ==========================================
echo         AppAutopsy Plugin Installer         
echo  Application Intelligence for Antigravity
echo ==========================================
echo.

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1"

echo.
pause
