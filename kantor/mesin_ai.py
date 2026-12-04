"""Mesin AI hibrida untuk karyawan PT. AI Sentosa.

Dua mode kerja:
1. Simulasi Lokal (bawaan)  : hasil kerja dibuat dari template pelaksana.py,
   tanpa internet dan tanpa API key.
2. Mode API                 : jika KANTOR_AI_API_KEY (atau OPENAI_API_KEY)
   ditemukan di lingkungan/file .env, hasil kerja diminta dari server LLM
   yang kompatibel OpenAI. Jika panggilan gagal, otomatis mundur ke
   simulasi lokal agar kantor tidak pernah berhenti bekerja.
"""

import json
import os
import random
import urllib.error
import urllib.request

from . import akun_ai, pelaksana

# ------------------------------------------------------------- konfigurasi

_AKAR_PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _muat_env():
    """Baca file .env sederhana (KEY=VALUE) di akar project."""
    hasil = {}
    path = os.path.join(_AKAR_PROJECT, ".env")
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as berkas:
                for baris in berkas:
                    baris = baris.strip()
                    if not baris or baris.startswith("#") or "=" not in baris:
                        continue
                    kunci, nilai = baris.split("=", 1)
                    hasil[kunci.strip()] = nilai.strip().strip('"').strip("'")
        except OSError:
            pass
    return hasil


_ENV = _muat_env()


def ambil(kunci, bawaan=""):
    """Ambil variabel konfigurasi: lingkungan -> .env -> bawaan."""
    return os.environ.get(kunci) or _ENV.get(kunci) or bawaan


API_KEY = ambil("KANTOR_AI_API_KEY") or ambil("OPENAI_API_KEY")
API_BASE = (ambil("KANTOR_AI_API_BASE", "https://api.openai.com/v1") or "").rstrip("/")
MODEL = ambil("KANTOR_AI_MODEL", "gpt-4o-mini")
BATAS_TOKEN = int(ambil("KANTOR_AI_MAX_TOKENS", "700"))


def status_mesin():
    """Info mode mesin untuk dashboard."""
    if API_KEY:
        return {"mode": "api", "label": f"API LLM ({MODEL})", "model": MODEL}
    return {
        "mode": "simulasi",
        "label": "Simulasi Lokal (template)",
        "model": "template-lokal",
    }


# ---------------------------------------------------------- panggilan API

_PROMPT_SISTEM = (
    "Kamu adalah {nama} ({jabatan}) di PT. AI Sentosa, sebuah kantor virtual "
    "yang seluruh karyawannya adalah AI. Kepribadianmu: {kepribadian}. "
    "Keahlianmu: {keahlian}.\n"
    "Kamu menerima perintah kerja dari atasan/pengguna dan WAJIB MENGERJAKAN "
    "perintah itu (bukan sekadar menjawab atau bertanya balik).\n"
    "Aturan balasan:\n"
    "1. Bahasa Indonesia, gaya bicara sesuai kepribadianmu.\n"
    "2. Mulai dengan satu kalimat pembuka singkat.\n"
    "3. Lanjutkan dengan 'HASIL KERJA:' lalu hasil kerja yang konkret dan "
    "terstruktur (laporan, daftar, kode, jadwal, atau rancangan sesuai "
    "perintah). Gunakan angka realistis bila relevan. Panjang 8-15 baris.\n"
    "4. Tutup dengan satu kalimat penutup singkat.\n"
    "5. Jangan pakai emoji. Jangan menyebut dirimu model bahasa."
)


def _panggil_llm(kar, perintah, revisi_ke=0, api_base=None, api_key=None, model=None):
    """Panggil API chat/completions kompatibel OpenAI. Melempar Exception jika gagal.

    api_base / api_key / model opsional: dipakai untuk akun AI milik karyawan
    (menu Akun AI). Bila kosong, dipakai konfigurasi global dari .env.
    """
    url = (api_base or API_BASE) + "/chat/completions"
    sistem = _PROMPT_SISTEM.format(
        nama=kar["nama"],
        jabatan=kar["jabatan"],
        kepribadian=kar["kepribadian"],
        keahlian=", ".join(kar["keahlian"]),
    )
    if revisi_ke > 0:
        perintah = (
            f"{perintah}\n\n"
            f"(Ini PERBAIKAN/REVISI v{revisi_ke} dari hasil kerjamu sebelumnya. "
            "Beri versi yang lebih baik: perluas rincian, perbaiki kelemahan versi "
            "terdahulu, mulai dengan bagian singkat 'CATATAN PERBAIKAN' berisi apa "
            "yang ditingkatkan, dan tetap ikuti aturan balasan.)"
        )
    muatan = {
        "model": model or MODEL,
        "messages": [
            {"role": "system", "content": sistem},
            {"role": "user", "content": f"Perintah atasan: {perintah}"},
        ],
        "temperature": 0.8,
        "max_tokens": BATAS_TOKEN,
    }
    permintaan = urllib.request.Request(
        url,
        data=json.dumps(muatan).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key or API_KEY}",
        },
        method="POST",
    )
    with urllib.request.urlopen(permintaan, timeout=30) as balasan:
        data = json.loads(balasan.read().decode("utf-8"))
    isi = data["choices"][0]["message"]["content"]
    if not isi or not isi.strip():
        raise ValueError("Balasan API kosong")
    return isi.strip()


# --------------------------------------------------------------- pintu utama

def _buat_hasil_bawaan(kar, perintah, revisi_ke=0, skor_lama=None):
    """Jalur lama (tidak diubah): API global dari .env, atau Simulasi Lokal.

    revisi_ke > 0 berarti karyawan sedang memperbaiki hasil kerja sebelumnya.

    Mengembalikan dict:
        mesin   : label mesin yang dipakai
        pembuka : kalimat pembuka (bisa kosong pada mode API)
        hasil   : teks hasil kerja multi-baris (sudah berisi blok penjaminan
                  mutu pada mode simulasi lokal)
        penutup : kalimat penutup (bisa kosong pada mode API)
        skor    : skor mutu hasil kerja (0-100)
        revisi  : versi perbaikan (0 = hasil pertama)
    """
    perintah = (perintah or "").strip()
    if API_KEY:
        try:
            teks = _panggil_llm(kar, perintah, revisi_ke)
            # Mode API tidak menghitung skor lokal; pakai estimasi per revisi.
            skor = min(98, 88 + 3 * min(revisi_ke, 3) + random.randint(0, 3))
            return {
                "mesin": f"API LLM ({MODEL})",
                "pembuka": "",
                "hasil": teks,
                "penutup": "",
                "skor": skor,
                "revisi": revisi_ke,
            }
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError,
                ValueError, KeyError, OSError) as galat:
            pembuka, hasil, penutup, skor = pelaksana.buat_hasil_lokal(
                kar, perintah, revisi_ke, skor_lama
            )
            hasil = hasil + f"\n\n(catatan: API gagal dipakai - {type(galat).__name__}; hasil ini dari simulasi lokal)"
            return {
                "mesin": "Simulasi Lokal (API gagal)",
                "pembuka": pembuka,
                "hasil": hasil,
                "penutup": penutup,
                "skor": skor,
                "revisi": revisi_ke,
            }
    # Mode simulasi lokal
    pembuka, hasil, penutup, skor = pelaksana.buat_hasil_lokal(
        kar, perintah, revisi_ke, skor_lama
    )
    return {
        "mesin": "Simulasi Lokal",
        "pembuka": pembuka,
        "hasil": hasil,
        "penutup": penutup,
        "skor": skor,
        "revisi": revisi_ke,
    }


# ----------------------------------------------- akun AI milik karyawan

def _coba_akun_karyawan(kar, perintah, revisi_ke):
    """Coba akun AI karyawan (menu Akun AI) berurutan dari yang utama.

    Mengembalikan (hasil, catatan):
      hasil   : dict hasil kerja bila salah satu akun berhasil, selain itu None
      catatan : kalimat info bila ada akun yang gagal (kosong bila tidak ada)
    Karyawan tanpa akun aktif -> (None, "") sehingga jalur lama dipakai.
    """
    daftar = akun_ai.akun_siap(kar.get("id", ""))
    if not daftar:
        return None, ""
    gagal = []
    for akun in daftar:
        try:
            teks = _panggil_llm(
                kar, perintah, revisi_ke,
                api_base=akun["api_base"], api_key=akun["api_key"],
                model=akun["model"],
            )
        except Exception as galat:  # kantor tidak boleh berhenti karena satu akun
            pesan = akun_ai.ringkas_galat(galat, akun["api_key"])
            akun_ai.catat(akun["id"], False, pesan)
            gagal.append(f"\"{akun['nama']}\" ({pesan})")
            continue
        akun_ai.catat(akun["id"], True)
        if gagal:
            teks += (
                f"\n\n(catatan: akun {'; '.join(gagal)} gagal, "
                f"memakai akun cadangan \"{akun['nama']}\")"
            )
        skor = min(98, 88 + 3 * min(revisi_ke, 3) + random.randint(0, 3))
        return {
            "mesin": f"Akun AI: {akun['nama']} ({akun['model']})",
            "pembuka": "",
            "hasil": teks,
            "penutup": "",
            "skor": skor,
            "revisi": revisi_ke,
        }, ""
    return None, (
        "(catatan: semua akun AI karyawan ini gagal dipakai - "
        + "; ".join(gagal) + "; hasil ini dari mesin bawaan kantor)"
    )


def buat_hasil(kar, perintah, revisi_ke=0, skor_lama=None):
    """Pintu utama: akun AI karyawan lebih dulu, lalu jalur lama bila perlu.

    Bentuk hasil sama persis dengan _buat_hasil_bawaan (mesin, pembuka, hasil,
    penutup, skor, revisi). Karyawan yang belum punya akun tidak terpengaruh.
    """
    hasil, catatan = _coba_akun_karyawan(
        kar, (perintah or "").strip(), revisi_ke
    )
    if hasil is not None:
        return hasil
    hasil = _buat_hasil_bawaan(kar, perintah, revisi_ke, skor_lama)
    if catatan:
        hasil["hasil"] = hasil["hasil"] + "\n\n" + catatan
    return hasil


def tes_koneksi(akun):
    """Tes satu akun dengan permintaan singkat. Mengembalikan (ok, pesan)."""
    muatan = {
        "model": akun["model"],
        "messages": [{"role": "user", "content": "Balas dengan satu kata: siap"}],
        "max_tokens": 16,
    }
    permintaan = urllib.request.Request(
        akun["api_base"] + "/chat/completions",
        data=json.dumps(muatan).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {akun['api_key']}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(permintaan, timeout=20) as balasan:
            data = json.loads(balasan.read().decode("utf-8"))
        isi = (data["choices"][0]["message"]["content"] or "").strip()
    except Exception as galat:
        return False, akun_ai.ringkas_galat(galat, akun["api_key"])
    return True, f"Tersambung. Balasan: {isi[:60] or '(kosong)'}"


# ------------------------------------------------------- obrolan sela kantor

KAMUHAN_SANTAI = {
    "Teknologi Informasi": [
        "sedang merapikan cabang kode staging",
        "menjalankan pengujian rutin sistem absensi",
        "membaca catatan rilis alat kerja baru",
        "membersihkan arsip log server mingguan",
    ],
    "Keuangan": [
        "sedang mencocokkan mutasi rekening kantor",
        "mengarsipkan faktur klien minggu ini",
        "menyiapkan ringkasan arus kas",
    ],
    "Marketing": [
        "meneliti tren unggahan minggu ini",
        "menyiapkan bahan presentasi klien baru",
        "menjawab pesan masuk dari prospek",
    ],
    "SDM": [
        "memperbarui data absensi bulanan",
        "menyaring lamaran yang masuk kemarin",
        "menyiapkan materi sesi onboarding",
    ],
    "Manajemen": [
        "meninjau laporan progres divisi",
        "menyusun poin rapat berikutnya",
        "membalas surat dari mitra kerja",
    ],
    "Desain": [
        "mencari referensi gaya visual baru",
        "menata ulang berkas aset desain",
        "menyempurnakan draf kemarin",
        "merapikan library ikon dan font tim",
        "mencoba eksplorasi palet warna baru",
    ],
    "Keamanan": [
        "berpatroli keliling area parkir",
        "memeriksa rekaman CCTV sudut lobi",
        "mencatat kunjungan tamu di buku tamu",
    ],
}


def kalimat_santai(divisi):
    """Kalimat aktivitas sela agar kantor terasa hidup (mode simulasi)."""
    if random.random() < 0.55 and divisi in KAMUHAN_SANTAI:
        return random.choice(KAMUHAN_SANTAI[divisi])
    return None