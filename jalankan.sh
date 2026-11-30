#!/usr/bin/env bash
# Jalankan Kantor AI di Linux/Mac.
# Penggunaan: ./jalankan.sh  atau: bash jalankan.sh
set -e
cd "$(dirname "$0")"

echo "=========================================================="
echo "  PT. AI SENTOSA - KANTOR AI"
echo "  Menyiapkan program, mohon tunggu..."
echo "=========================================================="

if ! command -v python3 >/dev/null 2>&1; then
    echo "[GAGAL] Python 3 tidak ditemukan. Pasang dulu python3."
    exit 1
fi

if [ ! -x ".venv/bin/python" ]; then
    echo "[1/3] Membuat virtual environment .venv ..."
    python3 -m venv .venv
fi

source .venv/bin/activate
echo "[2/3] Memasang dependensi (Flask) ..."
pip install --upgrade pip --quiet >/dev/null 2>&1 || true
pip install -r requirements.txt --quiet

echo "[3/3] Menjalankan server kantor AI ..."
echo "  Dashboard: http://127.0.0.1:5000"
echo "  Tekan Ctrl+C untuk menghentikan."
echo
python main.py
