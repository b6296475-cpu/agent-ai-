@echo off
setlocal
chcp 65001 >nul
title Kantor AI - Alamat untuk HP
cd /d "%~dp0"

rem ------------------------------------------------------------------
rem  ALAMAT-HP.bat - PT. AI SENTOSA
rem  Menampilkan kembali alamat Cloudflare yang terakhir tersimpan
rem  di url-tunnel.txt, agar mudah dibuka lagi dari HP.
rem ------------------------------------------------------------------

if exist "url-tunnel.txt" goto ADA
echo Belum ada alamat tersimpan.
echo.
echo Jalankan dulu MULAI-SERVER-HP.bat di PC; alamatnya akan
echo otomatis tersimpan di file url-tunnel.txt.
echo.
pause
exit /b 0

:ADA
set "URLHP="
set /p URLHP=<"url-tunnel.txt"
if defined URLHP goto TAMPIL
echo File url-tunnel.txt kosong. Jalankan ulang MULAI-SERVER-HP.bat.
echo.
pause
exit /b 0

:TAMPIL
echo ============================================================
echo   KANTOR AI - PT. AI SENTOSA
echo   Alamat untuk dibuka di browser HP:
echo.
echo     %URLHP%
echo.
echo   PC dan HP sama-sama perlu terhubung internet.
echo   Alamat berubah setiap kali MULAI-SERVER-HP.bat diulang.
echo ============================================================
echo.
pause
endlocal
