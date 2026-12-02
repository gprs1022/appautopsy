@echo off
setlocal
REM Run from Command Prompt: setup.bat -Target "C:\project\.agents\skills"
if "%~1"=="" (
    echo Usage: setup.bat -Target "C:\path\to\ide\skills" [-DryRun] [-Force]
    echo Choose the skills directory supported by your IDE agent.
    exit /b 2
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1" %*
exit /b %ERRORLEVEL%
