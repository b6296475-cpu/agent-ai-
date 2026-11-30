"""Titik masuk program Kantor AI - PT. AI Sentosa.

Cara pakai:
    python main.py            -> server dashboard berjalan
    URL dashboard             : http://127.0.0.1:5000 (bisa diubah lewat .env)
"""

import os
import threading
import webbrowser

from kantor import VERSI
from kantor.mesin_ai import ambil, status_mesin
from kantor.server import app, mulai_latar_belakang


def buka_browser(url):
    """Buka dashboard di browser bawaan (dilewati bila KANTOR_AI_NO_BROWSER=1)."""
    if os.environ.get("KANTOR_AI_NO_BROWSER", "") == "1":
        return
    threading.Timer(1.5, lambda: webbrowser.open(url)).start()


if __name__ == "__main__":
    try:
        port = int(ambil("KANTOR_AI_PORT", "5000"))
    except ValueError:
        port = 5000
    alamat = f"http://127.0.0.1:{port}"

    mesin = status_mesin()
    print()
    print("=" * 56)
    print("  PT. AI SENTOSA - KANTOR AI PINTAR")
    print(f"  Versi program : {VERSI}")
    print(f"  Mesin AI      : {mesin['label']}")
    print(f"  Dashboard     : {alamat}")
    print("=" * 56)
    print()
    print("  Server berjalan. Buka alamat di atas jika browser tidak")
    print("  terbuka otomatis. Tekan Ctrl+C untuk menghentikan kantor.")
    print()

    mulai_latar_belakang()
    buka_browser(alamat)
    app.run(host="127.0.0.1", port=port, debug=False)
