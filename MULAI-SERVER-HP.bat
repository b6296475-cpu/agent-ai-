@echo off
setlocal EnableDelayedExpansion
chcp 65001 >nul
title Kantor AI - Server PC + Akses HP
cd /d "%~dp0"

rem ------------------------------------------------------------------
rem  MULAI-SERVER-HP.bat - PT. AI SENTOSA
rem  Menjalankan server kantor di PC, lalu menyambungkan Cloudflare
rem  Tunnel agar dashboard bisa dibuka dari HP lewat internet.
rem  Semua AI tetap bekerja di PC; HP hanya kirim perintah + lihat hasil.
rem ------------------------------------------------------------------

set "PORT=5000"

echo ============================================================
echo    PT. AI SENTOSA - KANTOR AI (MODE AKSES HP)
echo    Server + AI bekerja di PC ini. HP hanya membuka
echo    dashboard dan mengirim perintah lewat internet.
echo ============================================================
echo.

rem --- 1) Cari Python (python atau py) ---
set "PYTHON=python"
where python >nul 2>nul
if errorlevel 1 (
    where py >nul 2>nul
    if errorlevel 1 (
        echo [GAGAL] Python tidak ditemukan di komputer ini.
        echo Pasang dulu dari https://www.python.org/downloads/
        echo dan centang "Add Python to PATH" saat instalasi.
        echo.
        pause
        exit /b 1
    )
    set "PYTHON=py"
)

rem --- 2) Virtual environment + dependensi ---
if exist ".venv\Scripts\python.exe" (
    echo [1/4] Virtual environment sudah ada, lewati.
) else (
    echo [1/4] Membuat virtual environment .venv ...
    %PYTHON% -m venv .venv
    if errorlevel 1 (
        echo [GAGAL] Tidak bisa membuat virtual environment.
        pause
        exit /b 1
    )
)
call ".venv\Scripts\activate.bat"

echo [2/4] Memastikan dependensi terpasang (Flask) ...
python -m pip install --upgrade pip --quiet >nul 2>nul
python -m pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [GAGAL] Tidak bisa memasang dependensi. Periksa internet,
    echo lalu jalankan file ini lagi.
    pause
    exit /b 1
)

rem --- 3) cloudflared: pakai yang ada di folder / PATH, atau download ---
set "CFD="
if exist "cloudflared.exe" set "CFD=%~dp0cloudflared.exe"
if defined CFD goto CFD_SIAP
where cloudflared >nul 2>nul
if errorlevel 1 goto CFD_DOWNLOAD
set "CFD=cloudflared"
goto CFD_SIAP

:CFD_DOWNLOAD
echo [3/4] Mendownload cloudflared (sekali saja, sekitar 15 MB) ...
curl -L -o cloudflared.exe https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe
if errorlevel 1 (
    echo [GAGAL] Download cloudflared gagal. Periksa koneksi internet.
    echo Bisa juga download manual dari:
    echo https://github.com/cloudflare/cloudflared/releases/latest
    echo (ambil cloudflared-windows-amd64.exe, simpan di folder ini)
    pause
    exit /b 1
)
set "CFD=%~dp0cloudflared.exe"

:CFD_SIAP
echo [3/4] Cloudflare siap: !CFD!

rem --- 4) Jalankan server Flask di jendela sendiri ---
echo [4/4] Menjalankan server kantor di PC ...
netstat -ano | findstr /C:":%PORT% " | findstr /C:"LISTENING" >nul 2>nul
if errorlevel 1 goto SERVER_BARU
echo       Port %PORT% sudah dipakai - kemungkinan server kantor
echo       sudah hidup, jadi tidak dijalankan ulang.
goto TUNNEL

:SERVER_BARU
start "KANTOR-AI-FLASK" cmd /k "set KANTOR_AI_NO_BROWSER=1&& .venv\Scripts\python.exe main.py"

:CEK_SERVER
timeout /t 2 /nobreak >nul
.venv\Scripts\python.exe -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:%PORT%/api/status',timeout=3)" >nul 2>nul
if errorlevel 1 (
    set /a NUNGGU+=1
    if !NUNGGU! LSS 15 goto CEK_SERVER
    echo [GAGAL] Server tidak merespons di http://127.0.0.1:%PORT%
    echo Lihat jendela "KANTOR-AI-FLASK" untuk pesan kesalahannya.
    pause
    exit /b 1
)
echo       Server hidup di http://127.0.0.1:%PORT%

rem --- Sambungkan Cloudflare Tunnel (alamat publik sementara) ---
:TUNNEL
echo.
echo Menyambungkan Cloudflare Tunnel (agar bisa dibuka dari HP) ...
del /q tunnel-log.txt >nul 2>nul
start "KANTOR-AI-TUNNEL" /min cmd /c ""%CFD%" tunnel --url http://127.0.0.1:%PORT% --logfile tunnel-log.txt"

set "KETEMU="
set /a NUNGGU2=0

:CEK_URL
timeout /t 2 /nobreak >nul
set "KETEMU="
rem  Hanya cocok dengan ".trycloudflare.com" (baris URL asli), BUKAN baris
rem  "Requesting new quick Tunnel on trycloudflare.com" yang muncul duluan;
rem  begitu alamat baru ditulis, skrip tetap menunggu sampai benar-benar ada.
if exist "tunnel-log.txt" findstr /C:".trycloudflare.com" "tunnel-log.txt" >nul 2>nul && set "KETEMU=1"
if defined KETEMU goto URL_KETEMU
set /a NUNGGU2+=1
if !NUNGGU2! LSS 20 goto CEK_URL
echo [GAGAL] Alamat Cloudflare tidak muncul dalam 40 detik.
echo Kemungkinan: internet PC tidak aktif, atau tunnel gratis sedang
echo dibatasi Cloudflare. Tunggu sebentar lalu jalankan lagi, atau
echo lihat isi file tunnel-log.txt untuk pesan kesalahannya.
pause
exit /b 1

:URL_KETEMU
rem Ambil baris terakhir yang memuat alamat, bersihkan sampai tersisa URL.
set "BARISURL="
set "URLHP="
for /f "usebackq tokens=*" %%a in (`findstr /C:".trycloudflare.com" "tunnel-log.txt"`) do set "BARISURL=%%a"
set "URLHP=!BARISURL:*https://=https://!"
for /f "tokens=1 delims=| " %%b in ("!URLHP!") do set "URLHP=%%b"
if /i "!URLHP:~0,8!"=="https://" goto URL_OK

:URL_GAGAL
echo [GAGAL] Alamat tunnel tidak terbaca dari tunnel-log.txt.
echo Coba jalankan MULAI-SERVER-HP.bat sekali lagi.
pause
exit /b 1

:URL_OK
> "url-tunnel.txt" echo !URLHP!

echo.
echo  ============================================================
echo    SERVER KANTOR HIDUP DI PC INI
echo.
echo    Buka alamat ini di browser HP (lewat internet):
echo.
echo        !URLHP!
echo.
echo    - Alamat juga tersimpan di file url-tunnel.txt
echo    - Alamat BERUBAH setiap kali file ini dijalankan ulang
echo    - Jangan tutup jendela KANTOR-AI-FLASK dan
echo      KANTOR-AI-TUNNEL selama kantornya dipakai
echo    - Untuk mematikan semuanya: HENTIKAN-SERVER-HP.bat
echo    - Ingin melihat alamat lagi nanti: ALAMAT-HP.bat
echo  ============================================================
echo.
echo Jendela ini boleh ditutup setelah alamatnya dicatat;
echo server dan tunnel tetap berjalan di jendela lainnya.
echo.
pause
endlocal
