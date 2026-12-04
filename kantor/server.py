"""Server web dashboard Kantor AI (Flask).

Menyediakan:
  GET  /                        -> halaman dashboard
  GET  /api/status              -> kondisi kantor realtime (karyawan, log, statistik)
  POST /api/perintah            -> beri perintah kepada satu karyawan
  POST /api/proyek-paralel      -> beri satu perintah ke BANYAK karyawan sekaligus;
                                   setiap karyawan dikerjakan di thread sendiri
                                   sehingga semua bekerja secara paralel
  POST /api/karyawan/<id>/status -> kirim istirahat / panggil kembali kerja

Semua perintah dikerjakan di latar belakang (thread) agar dashboard
tetap responsif, dan status diperbarui lewat polling /api/status.
"""

import itertools
import os
import random
import threading
import time
from datetime import datetime

from flask import Flask, jsonify, render_template, request

from . import akun_ai, hasil_berkas, mesin_ai
from .data_karyawan import DIVISI_URUT, KARYAWAN

# Folder template/statik ada di akar project (satu tingkat di atas paket kantor)
AKAR_PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app = Flask(
    __name__,
    template_folder=os.path.join(AKAR_PROJECT, "templates"),
    static_folder=os.path.join(AKAR_PROJECT, "static"),
)

KUNCI = threading.Lock()
PENGHITUNG_TUGAS = itertools.count(1)
BATAS_LOG = 200
BATAS_RIWAYAT = 40

# Durasi tiap tugas (detik) supaya progres terlihat bergerak di dashboard.
DURASI_TUGAS_MIN = 6.0
DURASI_TUGAS_MAX = 10.0

# Fase aktivitas karyawan saat mengerjakan tugas, sesuai persentase progres.
FASE_KERJA = [
    "menganalisis perintah",
    "menyusun rencana kerja",
    "mengerjakan bagian inti",
    "memeriksa hasil",
    "merapikan laporan",
]


def _fase_dari_progres(progres):
    """Nama aktivitas sesuai persentase progres (0-100)."""
    indeks = min(len(FASE_KERJA) - 1, int(progres // 20))
    return FASE_KERJA[indeks]

# Kondisi kantor (semua akses diamankan dengan KUNCI)
KEADAAN = {
    kar["id"]: {
        "id": kar["id"],
        "nama": kar["nama"],
        "panggilan": kar["panggilan"],
        "jabatan": kar["jabatan"],
        "divisi": kar["divisi"],
        "nip": kar["nip"],
        "keahlian": kar["keahlian"],
        "kepribadian": kar["kepribadian"],
        # Watak bebas karyawan, dipakai tampilan kantor 3D untuk
        # menentukan perilaku otomatis saat tidak diberi tugas.
        "karakter": kar["karakter"],
        "status": "tersedia",
        "riwayat": [],
        "tugas_saat_ini": "",
        "tugas_mulai": 0.0,
        "tugas_durasi": 0.0,
        # Pelacakan perbaikan hasil kerja: perintah asli, jumlah revisi,
        # dan skor mutu terakhir (dipakai endpoint /api/perbaiki).
        "tugas_asli": "",
        "revisi_ke": 0,
        "skor_mutu": 0,
    }
    for kar in KARYAWAN
}
LOG_AKTIVITAS = []
STATISTIK = {
    "tugas_selesai": 0,
    "tugas_berjalan": 0,
    "proyek_paralel": 0,
    "perbaikan": 0,
}
BATAS_REVISI = 3  # maksimal perbaikan per hasil kerja


def catat_log(teks):
    """Tambah baris ke log aktivitas kantor."""
    LOG_AKTIVITAS.append(
        {"waktu": datetime.now().strftime("%H:%M:%S"), "teks": teks}
    )
    if len(LOG_AKTIVITAS) > BATAS_LOG:
        del LOG_AKTIVITAS[:-BATAS_LOG]


# --------------------------------------------------------- latar belakang

def _proses_perintah(kar_id, perintah, revisi_ke=0, skor_lama=None):
    """Dijalankan di thread: kerjakan tugas (atau perbaikan hasil), lalu laporkan."""
    kar = KEADAAN[kar_id]
    with KUNCI:
        durasi = kar["tugas_durasi"] or random.uniform(
            DURASI_TUGAS_MIN, DURASI_TUGAS_MAX
        )
    # Jeda "sedang bekerja": progres dihitung /api/status dari tugas_mulai
    # dan tugas_durasi sehingga persentasenya bergerak mulus di dashboard.
    time.sleep(durasi)
    hasil = mesin_ai.buat_hasil(
        kar, perintah, revisi_ke=revisi_ke, skor_lama=skor_lama
    )
    # Salin hasil kerja ke berkas di folder output/ (gagal menyimpan tidak
    # boleh menghentikan pekerjaan karyawan).
    try:
        berkas_hasil = hasil_berkas.simpan(kar, perintah, hasil, revisi_ke)
    except OSError:
        berkas_hasil = None
    waktu = datetime.now().strftime("%H:%M:%S")
    with KUNCI:
        kar["riwayat"].append(
            {
                "waktu": waktu,
                "peran": "karyawan",
                "teks": hasil["pembuka"],
                "hasil": hasil["hasil"],
                "penutup": hasil["penutup"],
                "mesin": hasil["mesin"],
                "skor": hasil.get("skor", 0),
                "revisi": hasil.get("revisi", 0),
            }
        )
        if len(kar["riwayat"]) > BATAS_RIWAYAT:
            del kar["riwayat"][:-BATAS_RIWAYAT]
        kar["status"] = "tersedia"
        kar["tugas_saat_ini"] = ""
        kar["tugas_mulai"] = 0.0
        kar["tugas_durasi"] = 0.0
        kar["skor_mutu"] = hasil.get("skor", 0)
        STATISTIK["tugas_selesai"] += 1
        STATISTIK["tugas_berjalan"] = max(0, STATISTIK["tugas_berjalan"] - 1)
        if revisi_ke > 0:
            STATISTIK["perbaikan"] += 1
            catat_log(
                f"{kar['panggilan']} menyelesaikan perbaikan hasil (revisi v"
                f"{revisi_ke}, skor mutu {hasil.get('skor', 0)}/100)"
            )
        else:
            catat_log(
                f"{kar['panggilan']} menyelesaikan tugas (skor mutu "
                f"{hasil.get('skor', 0)}/100)"
            )
        if berkas_hasil:
            catat_log(f"Hasil {kar['panggilan']} tersimpan: {berkas_hasil}")
        else:
            catat_log(f"Hasil {kar['panggilan']} gagal disimpan ke folder output.")


def _pekerja_santai():
    """Aktivitas sela: karyawan yang tersedia sesekali terlihat bekerja."""
    while True:
        time.sleep(random.uniform(18, 32))
        with KUNCI:
            kandidat = [
                kar for kar in KEADAAN.values() if kar["status"] == "tersedia"
            ]
        if not kandidat:
            continue
        kar = random.choice(kandidat)
        kalimat = mesin_ai.kalimat_santai(kar["divisi"])
        if kalimat:
            catat_log(f"{kar['panggilan']} {kalimat}.")


def mulai_latar_belakang():
    """Jalankan sekali saat server pertama kali aktif."""
    catat_log("Kantor PT. AI Sentosa dibuka. Semua karyawan siap bekerja.")
    threading.Thread(target=_pekerja_santai, daemon=True).start()


# ------------------------------------------------------------- rute HTTP

@app.route("/")
def halaman_dashboard():
    return render_template("dashboard.html")


@app.route("/api/status")
def api_status():
    with KUNCI:
        karyawan = []
        for kar_id in KEADAAN:
            kar = KEADAAN[kar_id]
            if kar["status"] == "sibuk" and kar["tugas_durasi"] > 0:
                berlalu = time.time() - kar["tugas_mulai"]
                progres = min(100, int(berlalu / kar["tugas_durasi"] * 100))
                aktivitas = _fase_dari_progres(progres)
            else:
                progres = 0
                aktivitas = ""
            karyawan.append(
                {
                    "id": kar["id"],
                    "nama": kar["nama"],
                    "panggilan": kar["panggilan"],
                    "jabatan": kar["jabatan"],
                    "divisi": kar["divisi"],
                    "nip": kar["nip"],
                    "keahlian": kar["keahlian"],
                    "karakter": kar["karakter"],
                    "status": kar["status"],
                    "tugas_saat_ini": kar["tugas_saat_ini"],
                    "progres": progres,
                    "aktivitas": aktivitas,
                    "skor_mutu": kar["skor_mutu"],
                    "revisi_ke": kar["revisi_ke"],
                    "riwayat": list(kar["riwayat"]),
                }
            )
        log = list(LOG_AKTIVITAS)
        statistik = dict(STATISTIK)
    urutan_divisi = {nama: i for i, nama in enumerate(DIVISI_URUT)}
    karyawan.sort(key=lambda k: (urutan_divisi.get(k["divisi"], 99), k["nama"]))
    return jsonify(
        {
            "kantor": "PT. AI Sentosa",
            "mesin": mesin_ai.status_mesin(),
            "waktu": datetime.now().strftime("%H:%M:%S"),
            "karyawan": karyawan,
            "log": log[-60:],
            "statistik": statistik,
        }
    )


@app.route("/api/perintah", methods=["POST"])
def api_perintah():
    isi = request.get_json(silent=True) or {}
    kar_id = isi.get("karyawan_id", "")
    teks = (isi.get("teks") or "").strip()
    if kar_id not in KEADAAN:
        return jsonify({"ok": False, "pesan": "Karyawan tidak ditemukan."}), 400
    if not teks:
        return jsonify({"ok": False, "pesan": "Perintah masih kosong."}), 400
    if len(teks) > 300:
        teks = teks[:300]

    with KUNCI:
        kar = KEADAAN[kar_id]
        if kar["status"] == "sibuk":
            return (
                jsonify(
                    {
                        "ok": False,
                        "pesan": f"{kar['panggilan']} sedang mengerjakan tugas lain, tunggu sebentar.",
                    }
                ),
                409,
            )
        if kar["status"] in ("istirahat", "rapat"):
            catat_log(f"{kar['panggilan']} kembali bekerja karena menerima perintah.")
        nomor = next(PENGHITUNG_TUGAS)
        ringkas = teks if len(teks) <= 48 else teks[:45] + "..."
        kar["status"] = "sibuk"
        kar["tugas_saat_ini"] = f"Tugas #{nomor}: {ringkas}"
        kar["tugas_mulai"] = time.time()
        kar["tugas_durasi"] = random.uniform(DURASI_TUGAS_MIN, DURASI_TUGAS_MAX)
        kar["tugas_asli"] = teks
        kar["revisi_ke"] = 0
        kar["riwayat"].append(
            {
                "waktu": datetime.now().strftime("%H:%M:%S"),
                "peran": "anda",
                "teks": teks,
            }
        )
        if len(kar["riwayat"]) > BATAS_RIWAYAT:
            del kar["riwayat"][:-BATAS_RIWAYAT]
        STATISTIK["tugas_berjalan"] += 1
        catat_log(f"{kar['panggilan']} menerima Tugas #{nomor}: {ringkas}")

    threading.Thread(
        target=_proses_perintah, args=(kar_id, teks), daemon=True
    ).start()
    return jsonify({"ok": True, "tugas": nomor})


@app.route("/api/perbaiki", methods=["POST"])
def api_perbaiki():
    """Minta karyawan MEMPERBAIKI hasil kerja terakhirnya (revisi).

    Body JSON:
        karyawan_id : id karyawan yang hasil kerjanya mau diperbaiki

    Karyawan mengerjakan ulang perintah terakhirnya dalam mode perbaikan:
    hasil baru berisi catatan perbaikan (skor lama -> baru, daftar yang
    ditingkatkan), tinjauan risiko & tindak lanjut, dan skor mutu lebih tinggi.
    """
    isi = request.get_json(silent=True) or {}
    kar_id = isi.get("karyawan_id", "")
    if kar_id not in KEADAAN:
        return jsonify({"ok": False, "pesan": "Karyawan tidak ditemukan."}), 400

    with KUNCI:
        kar = KEADAAN[kar_id]
        if kar["status"] == "sibuk":
            return (
                jsonify(
                    {
                        "ok": False,
                        "pesan": f"{kar['panggilan']} sedang bekerja, tunggu tugasnya selesai.",
                    }
                ),
                409,
            )
        if not kar["tugas_asli"]:
            return (
                jsonify(
                    {
                        "ok": False,
                        "pesan": f"{kar['panggilan']} belum punya hasil kerja yang bisa diperbaiki.",
                    }
                ),
                400,
            )
        if kar["revisi_ke"] >= BATAS_REVISI:
            return (
                jsonify(
                    {
                        "ok": False,
                        "pesan": f"Hasil ini sudah diperbaiki {kar['revisi_ke']} kali. "
                        f"Beri tugas baru agar hasilnya benar-benar berubah.",
                    }
                ),
                400,
            )
        if kar["status"] in ("istirahat", "rapat"):
            catat_log(f"{kar['panggilan']} kembali bekerja untuk memperbaiki hasil.")

        kar["revisi_ke"] += 1
        revisi = kar["revisi_ke"]
        nomor = next(PENGHITUNG_TUGAS)
        asli = kar["tugas_asli"]
        ringkas = asli if len(asli) <= 48 else asli[:45] + "..."
        kar["status"] = "sibuk"
        kar["tugas_saat_ini"] = f"Perbaikan v{revisi}: {ringkas}"
        kar["tugas_mulai"] = time.time()
        kar["tugas_durasi"] = random.uniform(DURASI_TUGAS_MIN, DURASI_TUGAS_MAX)
        kar["riwayat"].append(
            {
                "waktu": datetime.now().strftime("%H:%M:%S"),
                "peran": "anda",
                "teks": f"[Perbaikan v{revisi}] Mohon perbaiki hasil kerja di atas "
                "agar lebih lengkap, akurat, dan rapi.",
            }
        )
        if len(kar["riwayat"]) > BATAS_RIWAYAT:
            del kar["riwayat"][:-BATAS_RIWAYAT]
        STATISTIK["tugas_berjalan"] += 1
        skor_lama = kar["skor_mutu"]
        catat_log(
            f"{kar['panggilan']} menerima permintaan Perbaikan v{revisi}: {ringkas}"
        )

    threading.Thread(
        target=_proses_perintah,
        args=(kar_id, asli, revisi, skor_lama),
        daemon=True,
    ).start()
    return jsonify({"ok": True, "tugas": nomor, "revisi": revisi})


@app.route("/api/proyek-paralel", methods=["POST"])
def api_proyek_paralel():
    """Beri satu perintah ke banyak karyawan sekaligus (kerja paralel).

    Body JSON:
        teks   : perintah yang dikirim ke semua karyawan terpilih
        divisi : (opsional) batasi hanya ke satu divisi; kosong = semua
    Setiap karyawan yang menerima tugas dikerjakan di thread sendiri,
    jadi seluruh divisi menyelesaikan tugasnya secara bersamaan.
    """
    isi = request.get_json(silent=True) or {}
    teks = (isi.get("teks") or "").strip()
    divisi = (isi.get("divisi") or "").strip()
    if not teks:
        return jsonify({"ok": False, "pesan": "Perintah masih kosong."}), 400
    if len(teks) > 300:
        teks = teks[:300]
    if divisi and divisi not in DIVISI_URUT:
        return jsonify({"ok": False, "pesan": "Divisi tidak dikenal."}), 400

    nomor = next(PENGHITUNG_TUGAS)
    ringkas = teks if len(teks) <= 48 else teks[:45] + "..."
    waktu = datetime.now().strftime("%H:%M:%S")
    ditugaskan = []
    dilewati = []

    with KUNCI:
        for kar in KEADAAN.values():
            if divisi and kar["divisi"] != divisi:
                continue
            if kar["status"] == "sibuk":
                dilewati.append(kar["panggilan"])
                continue
            if kar["status"] in ("istirahat", "rapat"):
                catat_log(f"{kar['panggilan']} kembali bekerja karena proyek paralel.")
            kar["status"] = "sibuk"
            kar["tugas_saat_ini"] = f"Paralel #{nomor}: {ringkas}"
            kar["tugas_mulai"] = time.time()
            kar["tugas_durasi"] = random.uniform(
                DURASI_TUGAS_MIN, DURASI_TUGAS_MAX
            )
            kar["riwayat"].append(
                {
                    "waktu": waktu,
                    "peran": "anda",
                    "teks": f"[Paralel #{nomor}] {teks}",
                }
            )
            if len(kar["riwayat"]) > BATAS_RIWAYAT:
                del kar["riwayat"][:-BATAS_RIWAYAT]
            STATISTIK["tugas_berjalan"] += 1
            catat_log(f"{kar['panggilan']} menerima Paralel #{nomor}: {ringkas}")
            ditugaskan.append(kar["id"])
        STATISTIK["proyek_paralel"] += 1

    # Semua tugas dilempar hampir bersamaan: satu thread per karyawan.
    for kar_id in ditugaskan:
        threading.Thread(
            target=_proses_perintah, args=(kar_id, teks), daemon=True
        ).start()

    pesan = f"Proyek paralel #{nomor} dimulai: {len(ditugaskan)} karyawan bekerja serentak."
    if dilewati:
        daftar = ", ".join(dilewati[:5]) + ("..." if len(dilewati) > 5 else "")
        pesan += f" Dilewati karena sibuk ({len(dilewati)}): {daftar}"
    return jsonify(
        {
            "ok": True,
            "tugas": nomor,
            "jumlah": len(ditugaskan),
            "dilewati": dilewati,
            "pesan": pesan,
        }
    )


@app.route("/api/karyawan/<kar_id>/status", methods=["POST"])
def api_status_karyawan(kar_id):
    if kar_id not in KEADAAN:
        return jsonify({"ok": False, "pesan": "Karyawan tidak ditemukan."}), 400
    isi = request.get_json(silent=True) or {}
    aksi = isi.get("aksi", "")
    with KUNCI:
        kar = KEADAAN[kar_id]
        if aksi == "istirahat":
            if kar["status"] == "sibuk":
                return (
                    jsonify(
                        {"ok": False, "pesan": f"{kar['panggilan']} masih menyelesaikan tugas."}
                    ),
                    409,
                )
            kar["status"] = "istirahat"
            catat_log(f"{kar['panggilan']} pergi istirahat.")
        elif aksi == "kembali":
            if kar["status"] == "sibuk":
                return jsonify({"ok": True, "pesan": "Sudah bekerja."})
            kar["status"] = "tersedia"
            catat_log(f"{kar['panggilan']} kembali ke meja kerja.")
        else:
            return jsonify({"ok": False, "pesan": "Aksi tidak dikenal."}), 400
    return jsonify({"ok": True})


# ------------------------------------------------- menu Akun AI karyawan
# Tiap karyawan boleh punya beberapa akun AI. Akun paling atas = utama;
# bila gagal, pekerjaan otomatis pindah ke akun aktif berikutnya.
# Kunci API tidak pernah dikirim balik ke browser (hanya versi samaran).

def _galat_akun(pesan, kode=400):
    return jsonify({"ok": False, "pesan": pesan}), kode


def _tak_ditemukan():
    return _galat_akun("Akun AI tidak ditemukan.", 404)


def _nama_karyawan(kar_id):
    kar = KEADAAN.get(kar_id)
    return kar["panggilan"] if kar else kar_id


@app.route("/api/akun-ai")
def api_akun_daftar():
    return jsonify(
        {
            "ok": True,
            "penyedia": akun_ai.PENYEDIA,
            "batas": akun_ai.BATAS_AKUN_PER_KARYAWAN,
            "akun": akun_ai.daftar_semua(),
        }
    )


@app.route("/api/akun-ai", methods=["POST"])
def api_akun_tambah():
    isi = request.get_json(silent=True) or {}
    kar_id = isi.get("karyawan_id", "")
    if kar_id not in KEADAAN:
        return _galat_akun("Karyawan tidak ditemukan.")
    try:
        akun = akun_ai.tambah(kar_id, isi)
    except ValueError as galat:
        return _galat_akun(str(galat))
    with KUNCI:
        catat_log(
            f"Akun AI \"{akun['nama']}\" ({akun['model']}) disambungkan "
            f"ke {_nama_karyawan(kar_id)}."
        )
    return jsonify({"ok": True, "akun": akun})


@app.route("/api/akun-ai/<akun_id>/ubah", methods=["POST"])
def api_akun_ubah(akun_id):
    isi = request.get_json(silent=True) or {}
    try:
        akun = akun_ai.ubah(akun_id, isi)
    except ValueError as galat:
        return _galat_akun(str(galat))
    if akun is None:
        return _tak_ditemukan()
    return jsonify({"ok": True, "akun": akun})


@app.route("/api/akun-ai/<akun_id>/hapus", methods=["POST"])
def api_akun_hapus(akun_id):
    akun = akun_ai.hapus(akun_id)
    if akun is None:
        return _tak_ditemukan()
    with KUNCI:
        catat_log(
            f"Akun AI \"{akun['nama']}\" dilepas dari "
            f"{_nama_karyawan(akun['karyawan_id'])}."
        )
    return jsonify({"ok": True})


@app.route("/api/akun-ai/<akun_id>/utama", methods=["POST"])
def api_akun_utama(akun_id):
    akun = akun_ai.jadikan_utama(akun_id)
    if akun is None:
        return _tak_ditemukan()
    return jsonify({"ok": True, "akun": akun})


@app.route("/api/akun-ai/<akun_id>/aktif", methods=["POST"])
def api_akun_aktif(akun_id):
    isi = request.get_json(silent=True) or {}
    akun = akun_ai.atur_aktif(akun_id, bool(isi.get("aktif", True)))
    if akun is None:
        return _tak_ditemukan()
    return jsonify({"ok": True, "akun": akun})


@app.route("/api/akun-ai/<akun_id>/tes", methods=["POST"])
def api_akun_tes(akun_id):
    """Kirim permintaan singkat ke API akun untuk memastikan tersambung."""
    akun = akun_ai.ambil_untuk_tes(akun_id)
    if akun is None:
        return _tak_ditemukan()
    ok, pesan = mesin_ai.tes_koneksi(akun)
    akun_ai.catat(akun_id, ok, pesan, dari_tes=True)
    terbaru = akun_ai.daftar_semua().get(akun["karyawan_id"], [])
    publik = next((a for a in terbaru if a["id"] == akun_id), None)
    return jsonify({"ok": True, "tersambung": ok, "pesan": pesan, "akun": publik})