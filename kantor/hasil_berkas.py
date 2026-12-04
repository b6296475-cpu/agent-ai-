"""Menyimpan hasil kerja karyawan sebagai berkas teks di folder output/.

Setiap tugas yang selesai (tugas biasa, perbaikan, maupun proyek paralel)
disalin ke:

    output/<id-karyawan>/<tanggal>_<jam>_<ringkasan-perintah>.txt

Perbaikan (revisi) diberi akhiran _perbaikan-v1, _perbaikan-v2, dst.
Dashboard tidak berubah; berkas ini hanya salinan hasil kerja di PC tempat
program berjalan. Nama berkas dibuat dari karakter aman (a-z, 0-9, - dan _)
sehingga isi perintah apa pun tidak bisa menulis ke luar folder output.
"""

import os
import re
import unicodedata
from datetime import datetime

_AKAR_PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER_OUTPUT = os.environ.get("KANTOR_AI_OUTPUT_DIR") or os.path.join(
    _AKAR_PROJECT, "output"
)


def _slug(teks, maks=40, cadangan="tugas"):
    """Ubah teks bebas menjadi potongan nama berkas yang aman."""
    teks = unicodedata.normalize("NFKD", str(teks))
    teks = teks.encode("ascii", "ignore").decode("ascii").lower()
    teks = re.sub(r"[^a-z0-9]+", "-", teks).strip("-")[:maks].strip("-")
    return teks or cadangan


def simpan(kar, perintah, hasil, revisi_ke=0):
    """Simpan hasil kerja ke berkas dan kembalikan jalurnya (output/...).

    kar      : data karyawan (nama, jabatan, divisi, id)
    perintah : perintah yang dikerjakan
    hasil    : dict dari mesin_ai.buat_hasil (mesin, skor, hasil)
    Melempar OSError bila berkas tidak bisa ditulis; pemanggil yang
    memutuskan (pekerjaan karyawan tidak boleh berhenti karena ini).
    """
    sekarang = datetime.now()
    sub = _slug(kar["id"], 30, "karyawan")
    folder = os.path.join(FOLDER_OUTPUT, sub)
    os.makedirs(folder, exist_ok=True)

    dasar = f"{sekarang:%Y-%m-%d_%H%M%S}_{_slug(perintah)}"
    jenis = "Tugas baru"
    if revisi_ke > 0:
        dasar += f"_perbaikan-v{revisi_ke}"
        jenis = f"Perbaikan v{revisi_ke}"

    garis = "=" * 60
    isi = (
        "PT. AI SENTOSA - HASIL KERJA KARYAWAN\n"
        f"{garis}\n"
        f"Karyawan : {kar['nama']} ({kar['jabatan']}, {kar['divisi']})\n"
        f"Waktu    : {sekarang:%Y-%m-%d %H:%M:%S}\n"
        f"Perintah : {' '.join(str(perintah).split())}\n"
        f"Jenis    : {jenis}\n"
        f"Mesin    : {hasil.get('mesin', '-')}\n"
        f"Skor mutu: {hasil.get('skor', 0)}/100\n"
        f"{garis}\n\n"
        f"{str(hasil.get('hasil', '')).rstrip()}\n"
    )

    # Mode "x": tidak pernah menimpa berkas yang sudah ada.
    for urutan in range(1, 100):
        nama = dasar + ("" if urutan == 1 else f"-{urutan}") + ".txt"
        try:
            with open(os.path.join(folder, nama), "x", encoding="utf-8") as berkas:
                berkas.write(isi)
            return f"output/{sub}/{nama}"
        except FileExistsError:
            continue
    raise OSError("nama berkas hasil kerja bentrok terus-menerus")
