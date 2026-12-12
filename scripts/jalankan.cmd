@echo off
rem Dijalankan oleh Windows Task Scheduler. Log ditulis ke .logs\run.log
setlocal
cd /d "%~dp0.."

if not exist ".logs" mkdir ".logs"

where node >nul 2>&1
if errorlevel 1 (
  echo [%DATE% %TIME%] GAGAL: node tidak ditemukan di PATH >> ".logs\run.log"
  exit /b 1
)

echo. >> ".logs\run.log"
node src\cli.mjs run >> ".logs\run.log" 2>&1
exit /b %ERRORLEVEL%
