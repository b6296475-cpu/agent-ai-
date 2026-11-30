@echo off
setlocal
chcp 65001 >nul
title Kantor AI - PT. AI Sentosa
cd /d "%~dp0"

echo ==========================================================
echo    PT. AI SENTOSA - KANTOR AI
echo    Menyiapkan program, mohon tunggu sebentar...
echo ==========================================================
echo.

rem --- Cari Python (python atau py) ---
set "PYTHON=python"
where python >nul 2>nul
if errorlevel 1 (
    where py >nul 2>nul
    if errorlevel 1 (
        echo [GAGAL] Python tidak ditemukan di komputer ini.
        echo.
        echo Silakan pasang Python dari https://www.python.org/downloads/
        echo dan centang "Add Python to PATH" saat instalasi.
        echo Lalu jalankan file ini lagi.
        echo.
        pause
        exit /b 1
    )
    set "PYTHON=py"
)

rem --- Siapkan virtual environment ---
if exist ".venv\Scripts\python.exe" (
    echo [1/3] Virtual environment sudah ada, lewati.
) else (
    echo [1/3] Membuat virtual environment .venv ...
    %PYTHON% -m venv .venv
    if errorlevel 1 (
        echo [GAGAL] Tidak bisa membuat virtual environment.
        pause
        exit /b 1
    )
)

call ".venv\Scripts\activate.bat"

rem --- Pasang dependensi ---
echo [2/3] Memasang dependensi (Flask) ...
python -m pip install --upgrade pip --quiet >nul 2>nul
python -m pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [GAGAL] Tidak bisa memasang dependensi.
    echo Periksa koneksi internet, lalu jalankan file ini lagi.
    pause
    exit /b 1
)

rem --- Jalankan server ---
echo [3/3] Menjalankan server kantor AI ...
echo.
echo  Dashboard akan terbuka otomatis di browser:
echo  http://127.0.0.1:5000
echo.
echo  Tekan Ctrl+C di jendela ini untuk menghentikan kantor.
echo.
python main.py

echo.
echo Kantor sudah ditutup. Terima kasih!
pause
