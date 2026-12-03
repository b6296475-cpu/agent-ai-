"""Uji menyeluruh API Kantor AI - PT. AI Sentosa.

Cara pakai:
    1. Hidupkan server dulu (start_kantor_ai.bat, atau: python main.py).
    2. python scripts/uji_api.py            -> uji http://127.0.0.1:5000
       python scripts/uji_api.py http://URL -> uji alamat lain (mis. tunnel)

Menguji: halaman dashboard, /api/status (18 karyawan lengkap dengan nama,
jabatan, dan divisi), perintah tunggal + skor mutu, perbaikan hasil,
kerja paralel per divisi, istirahat/kembali, serta penanganan salah input.
Hanya pakai pustaka standar Python, keluar 0 bila semua lulus.
"""

import json
import sys
import time
import urllib.error
import urllib.request

BASIS = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000"
BASIS = BASIS.rstrip("/")
BATAS_TUGAS = 45  # detik maksimal menunggu satu tugas selesai

hasil_uji = []


def cek(nama, lulus, rincian=""):
    hasil_uji.append((nama, bool(lulus), rincian))
    tanda = "LULUS " if lulus else "GAGAL "
    print(f"  [{tanda}] {nama}" + (f" - {rincian}" if rincian else ""))


def minta(jalur, data=None, metode=None):
    """Kirim permintaan HTTP; kembalikan (kode_status, dict_json atau teks)."""
    url = BASIS + jalur
    body = None
    headers = {}
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers, method=metode)
    try:
        with urllib.request.urlopen(req, timeout=15) as balasan:
            isi = balasan.read().decode("utf-8")
            kode = balasan.status
    except urllib.error.HTTPError as galat:
        isi = galat.read().decode("utf-8")
        kode = galat.code
    try:
        return kode, json.loads(isi)
    except (ValueError, json.JSONDecodeError):
        return kode, isi


def tunggu_kosong(id_karyawan, batas=BATAS_TUGAS):
    """Tunggu satu karyawan selesai bekerja (status kembali tersedia)."""
    tenggat = time.time() + batas
    while time.time() < tenggat:
        _, status = minta("/api/status")
        for kar in status.get("karyawan", []):
            if kar["id"] == id_karyawan:
                if kar["status"] == "tersedia":
                    return kar
        time.sleep(1)
    return None


print("=" * 60)
print(f"UJI API KANTOR AI - target: {BASIS}")
print("=" * 60)

# 1) Halaman dashboard
kode, html = minta("/")
cek("GET / halaman dashboard terbuka", kode == 200 and "PT. AI Sentosa" in html,
    f"kode {kode}")

# 2) Status kantor: 18 karyawan, tiap karakter punya nama + jabatan + divisi
kode, status = minta("/api/status")
karyawan = status.get("karyawan", []) if isinstance(status, dict) else []
lengkap = all(
    kar.get("nama") and kar.get("jabatan") and kar.get("divisi") and kar.get("karakter")
    for kar in karyawan
)
divisi_set = {kar.get("divisi") for kar in karyawan}
cek("/api/status 18 karyawan dengan nama+jabatan+divisi",
    kode == 200 and len(karyawan) == 18 and lengkap,
    f"jumlah {len(karyawan)}")
cek("7 divisi terkumpul", len(divisi_set) == 7, ", ".join(sorted(divisi_set)))
cek("mesin AI terdeteksi", isinstance(status, dict) and bool(status.get("mesin", {}).get("label")),
    status.get("mesin", {}).get("label", "") if isinstance(status, dict) else "")

# 3) Perintah tunggal -> tunggu selesai -> ada hasil + skor mutu
kode, jawab = minta("/api/perintah", {"karyawan_id": "rizky",
                                      "teks": "buat kode fungsi hitung diskon"})
cek("POST /api/perintah diterima", kode == 200 and jawab.get("ok") is True,
    jawab.get("pesan", "") if isinstance(jawab, dict) else str(jawab)[:60])
kar = tunggu_kosong("rizky")
pesan_hasil = [p for p in kar["riwayat"] if p.get("peran") == "karyawan"] if kar else []
ada_skor = pesan_hasil and 60 <= pesan_hasil[-1].get("skor", 0) <= 100
ada_mutu = pesan_hasil and "PENJAMINAN MUTU" in pesan_hasil[-1].get("hasil", "")
skor_lama = pesan_hasil[-1]["skor"] if pesan_hasil else 0
cek("hasil kerja muncul dengan skor mutu + blok PENJAMINAN MUTU",
    bool(pesan_hasil and ada_skor and ada_mutu), f"skor {skor_lama}")

# 4) Perbaikan hasil -> revisi v1, skor tidak turun
kode, jawab = minta("/api/perbaiki", {"karyawan_id": "rizky"})
revisi_ok = kode == 200 and jawab.get("ok") is True and jawab.get("revisi") == 1
cek("POST /api/perbaiki dimulai (revisi v1)", revisi_ok,
    jawab.get("pesan", "") if isinstance(jawab, dict) else str(jawab)[:60])
kar = tunggu_kosong("rizky")
pesan_hasil = [p for p in kar["riwayat"] if p.get("peran") == "karyawan"] if kar else []
skor_baru = pesan_hasil[-1].get("skor", 0) if pesan_hasil else 0
label_revisi = pesan_hasil[-1].get("revisi") == 1 if pesan_hasil else False
cek("hasil perbaikan: revisi tercatat, skor mutu tidak turun",
    bool(pesan_hasil and label_revisi and skor_baru >= skor_lama),
    f"skor {skor_lama} -> {skor_baru}")

# 5) Kerja paralel satu divisi: Desain = 5 karyawan bekerja serentak
kode, jawab = minta("/api/proyek-paralel",
                    {"teks": "siapkan peluncuran produk baru", "divisi": "Desain"})
cek("POST /api/proyek-paralel divisi Desain = 5 karyawan",
    kode == 200 and jawab.get("jumlah") == 5,
    jawab.get("pesan", "") if isinstance(jawab, dict) else str(jawab)[:60])
tenggat = time.time() + BATAS_TUGAS + 5
selesai = 0
while time.time() < tenggat:
    _, status = minta("/api/status")
    desain = [k for k in status.get("karyawan", []) if k["divisi"] == "Desain"]
    selesai = sum(1 for k in desain if k["status"] == "tersedia")
    if selesai == 5:
        break
    time.sleep(1)
cek("semua 5 karyawan Desain menyelesaikan paralel", selesai == 5, f"{selesai}/5")

# 6) Istirahat + panggil kembali
minta("/api/karyawan/lina/status", {"aksi": "istirahat"})
_, status = minta("/api/status")
lina = next((k for k in status["karyawan"] if k["id"] == "lina"), {})
cek("karyawan bisa dikirim istirahat", lina.get("status") == "istirahat")
minta("/api/karyawan/lina/status", {"aksi": "kembali"})
_, status = minta("/api/status")
lina = next((k for k in status["karyawan"] if k["id"] == "lina"), {})
cek("karyawan bisa dipanggil kembali", lina.get("status") == "tersedia")

# 7) Penanganan salah input
kode, _ = minta("/api/perintah", {"karyawan_id": "tidak-ada", "teks": "halo"})
cek("perintah ke karyawan tak dikenal ditolak (400)", kode == 400, f"kode {kode}")
kode, _ = minta("/api/perintah", {"karyawan_id": "rizky", "teks": "   "})
cek("perintah kosong ditolak (400)", kode == 400, f"kode {kode}")

# ------------------------------------------------------------- ringkasan
gagal = [h for h in hasil_uji if not h[1]]
print("-" * 60)
print(f"HASIL: {len(hasil_uji) - len(gagal)} lulus, {len(gagal)} gagal "
      f"dari {len(hasil_uji)} pemeriksaan")
for nama, _, rincian in gagal:
    print(f"  GAGAL: {nama} {rincian}")
sys.exit(1 if gagal else 0)
