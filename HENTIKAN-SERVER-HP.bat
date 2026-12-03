@echo off
setlocal
chcp 65001 >nul
title Kantor AI - Matikan Server + Tunnel
cd /d "%~dp0"

rem ------------------------------------------------------------------
rem  HENTIKAN-SERVER-HP.bat - PT. AI SENTOSA
rem  Mematikan server kantor (python main.py) dan tunnel Cloudflare
rem  yang dijalankan oleh MULAI-SERVER-HP.bat.
rem ------------------------------------------------------------------

echo Mematikan Kantor AI (server PC + tunnel Cloudflare) ...

rem 1) Tutup jendela server dan tunnel beserta proses di dalamnya
taskkill /f /t /fi "WINDOWTITLE eq KANTOR-AI-FLASK*" >nul 2>nul
taskkill /f /t /fi "WINDOWTITLE eq KANTOR-AI-TUNNEL*" >nul 2>nul

rem 2) Pastikan proses tunnel cloudflared berhenti
taskkill /f /im cloudflared.exe >nul 2>nul

rem 3) Pastikan proses python yang menjalankan main.py berhenti
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.ProcessName -like '*python*' -and $_.CommandLine -like '*main.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }" >nul 2>nul

rem 4) Hapus log tunnel yang lama
del /q tunnel-log.txt >nul 2>nul

echo.
echo Selesai. Server dan tunnel sudah dimatikan.
echo Dashboard di HP tidak akan bisa dibuka lagi sampai
echo MULAI-SERVER-HP.bat dijalankan kembali.
echo.
pause
endlocal
