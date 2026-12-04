"""Akun AI milik tiap karyawan PT. AI Sentosa (menu "Akun AI").

Setiap karyawan boleh punya BEBERAPA akun AI (penyedia API yang kompatibel
OpenAI: OpenAI, Gemini, Claude, DeepSeek, dst). Urutan akun = prioritas:

  - akun paling atas  = UTAMA, dipakai lebih dulu saat karyawan bekerja;
  - bila akun utama gagal, otomatis pindah ke akun aktif berikutnya;
  - bila semua akun gagal (atau karyawan belum punya akun), kantor memakai
    jalur lama (API global di .env, atau Simulasi Lokal).

Akun disimpan di berkas akun_ai.json di akar project. Kunci API TIDAK
pernah dikirim balik ke browser; dashboard hanya menerima versi samaran
(contoh: "••••a1b2").
"""

import json
import os
import re
import threading
import urllib.error
import uuid
from datetime import datetime

_AKAR_PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BERKAS = os.environ.get("KANTOR_AI_AKUN_BERKAS") or os.path.join(
    _AKAR_PROJECT, "akun_ai.json"
)

BATAS_AKUN_PER_KARYAWAN = 10

# Pilihan penyedia di formulir. Alamat & model hanya isian awal; keduanya
# tetap bisa diubah bebas (model di tiap penyedia sering berganti nama).
PENYEDIA = [
    {"id": "openai", "nama": "OpenAI",
     "api_base": "https://api.openai.com/v1", "model": "gpt-4o-mini"},
    {"id": "gemini", "nama": "Google Gemini",
     "api_base": "https://generativelanguage.googleapis.com/v1beta/openai",
     "model": "gemini-3.8-flash"},
    {"id": "claude", "nama": "Anthropic Claude",
     "api_base": "https://api.anthropic.com/v1", "model": "claude-haiku-5-5"},
    {"id": "deepseek", "nama": "DeepSeek",
     "api_base": "https://api.deepseek.com/v1", "model": "deepseek-chat"},
    {"id": "groq", "nama": "Groq",
     "api_base": "https://api.groq.com/openai/v1",
     "model": "llama-3.3-70b-versatile"},
    {"id": "openrouter", "nama": "OpenRouter",
     "api_base": "https://openrouter.ai/api/v1", "model": "openai/gpt-4o-mini"},
    {"id": "kustom", "nama": "Kustom (kompatibel OpenAI)",
     "api_base": "", "model": ""},
]
_PENYEDIA_PER_ID = {p["id"]: p for p in PENYEDIA}

_KUNCI = threading.RLock()
_AKUN = []  # daftar semua akun; urutan dalam satu karyawan = prioritas


# ------------------------------------------------------------ penyimpanan

def _muat():
    """Baca berkas akun saat program mulai (berkas rusak = mulai kosong)."""
    global _AKUN
    try:
        with open(BERKAS, "r", encoding="utf-8") as berkas:
            isi = json.load(berkas)
        daftar = isi.get("akun", []) if isinstance(isi, dict) else []
        _AKUN = [a for a in daftar if isinstance(a, dict) and a.get("id")
                 and a.get("karyawan_id")]
    except (OSError, ValueError):
        _AKUN = []


def _simpan():
    """Tulis akun ke berkas secara atomik (tulis sementara lalu ganti)."""
    sementara = BERKAS + ".tmp"
    with open(sementara, "w", encoding="utf-8") as berkas:
        json.dump({"akun": _AKUN}, berkas, ensure_ascii=False, indent=2)
    try:
        os.chmod(sementara, 0o600)  # berisi kunci API: hanya pemilik
    except OSError:
        pass
    os.replace(sementara, BERKAS)


_muat()


# ------------------------------------------------------------- bentuk data

def samarkan(kunci):
    """Kunci API versi aman ditampilkan: hanya 4 karakter terakhir."""
    if not kunci:
        return ""
    if len(kunci) <= 8:
        return "••••"
    return "••••" + kunci[-4:]


def _publik(akun, utama):
    """Salinan akun tanpa kunci API asli (aman dikirim ke browser)."""
    return {
        "id": akun["id"],
        "karyawan_id": akun["karyawan_id"],
        "nama": akun.get("nama", ""),
        "penyedia": akun.get("penyedia", "kustom"),
        "api_base": akun.get("api_base", ""),
        "model": akun.get("model", ""),
        "kunci_tampil": samarkan(akun.get("api_key", "")),
        "aktif": bool(akun.get("aktif", True)),
        "utama": utama,
        "status": akun.get("status", ""),
        "pesan": akun.get("pesan", ""),
        "terakhir": akun.get("terakhir", ""),
        "dipakai": int(akun.get("dipakai", 0)),
        "gagal": int(akun.get("gagal", 0)),
    }


def _milik(kar_id):
    return [a for a in _AKUN if a["karyawan_id"] == kar_id]


def daftar_semua():
    """Semua akun dikelompokkan per karyawan: {karyawan_id: [akun publik]}."""
    with _KUNCI:
        hasil = {}
        for akun in _AKUN:
            kelompok = hasil.setdefault(akun["karyawan_id"], [])
            kelompok.append(_publik(akun, utama=not kelompok))
        return hasil


def _cari(akun_id):
    for akun in _AKUN:
        if akun["id"] == akun_id:
            return akun
    return None


def _publik_satu(akun):
    """Akun publik dengan penanda utama yang benar."""
    return _publik(akun, utama=_milik(akun["karyawan_id"])[0] is akun)


# --------------------------------------------------------------- validasi

def _bersihkan(isi, lama=None):
    """Validasi isian formulir. Melempar ValueError berisi pesan Indonesia."""
    penyedia_id = (isi.get("penyedia") or (lama or {}).get("penyedia")
                   or "kustom")
    if penyedia_id not in _PENYEDIA_PER_ID:
        penyedia_id = "kustom"
    bawaan = _PENYEDIA_PER_ID[penyedia_id]

    nama = " ".join(str(isi.get("nama", (lama or {}).get("nama", ""))).split())
    api_base = str(isi.get("api_base", (lama or {}).get("api_base", "")) or ""
                   ).strip().rstrip("/")
    model = str(isi.get("model", (lama or {}).get("model", "")) or "").strip()
    kunci = str(isi.get("api_key") or "").strip()

    if not api_base:
        api_base = bawaan["api_base"]
    if not model:
        model = bawaan["model"]
    if not nama:
        nama = f"Akun {bawaan['nama'].split(' (')[0]}"
    if len(nama) > 40:
        raise ValueError("Nama akun maksimal 40 karakter.")
    if not re.fullmatch(r"https?://[^\s]+", api_base) or len(api_base) > 200:
        raise ValueError("Alamat API harus diawali http:// atau https://.")
    if not model:
        raise ValueError("Nama model wajib diisi.")
    if len(model) > 80 or re.search(r"\s", model):
        raise ValueError("Nama model tidak valid (tanpa spasi, maksimal 80 karakter).")
    if kunci and not re.fullmatch(r"[\x21-\x7E]{8,400}", kunci):
        raise ValueError("Kunci API tidak valid (8-400 karakter, tanpa spasi).")

    if lama is None:
        if not kunci:
            raise ValueError("Kunci API wajib diisi.")
    elif not kunci and api_base != lama.get("api_base", ""):
        # Mencegah kunci lama terkirim ke alamat baru tanpa sepengetahuan
        # pemilik: pindah alamat berarti kunci harus dimasukkan lagi.
        raise ValueError(
            "Alamat API diubah: masukkan kunci API lagi demi keamanan."
        )

    return {
        "nama": nama, "penyedia": penyedia_id, "api_base": api_base,
        "model": model, "api_key": kunci,
    }


# ------------------------------------------------------------------- aksi

def tambah(kar_id, isi):
    """Tambah akun untuk karyawan; akun pertama otomatis menjadi utama."""
    bersih = _bersihkan(isi)
    with _KUNCI:
        if len(_milik(kar_id)) >= BATAS_AKUN_PER_KARYAWAN:
            raise ValueError(
                f"Satu karyawan maksimal {BATAS_AKUN_PER_KARYAWAN} akun."
            )
        akun = {
            "id": uuid.uuid4().hex[:8],
            "karyawan_id": kar_id,
            **bersih,
            "aktif": True,
            "status": "",
            "pesan": "",
            "terakhir": "",
            "dipakai": 0,
            "gagal": 0,
            "dibuat": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        _AKUN.append(akun)
        _simpan()
        return _publik_satu(akun)


def ubah(akun_id, isi):
    """Ubah nama/penyedia/alamat/model; kunci kosong = pakai kunci lama."""
    with _KUNCI:
        akun = _cari(akun_id)
        if akun is None:
            return None
        bersih = _bersihkan(isi, lama=akun)
        kunci_baru = bersih.pop("api_key")
        berubah = (bersih["api_base"] != akun.get("api_base")
                   or bersih["model"] != akun.get("model")
                   or bool(kunci_baru))
        akun.update(bersih)
        if kunci_baru:
            akun["api_key"] = kunci_baru
        if berubah:  # status lama tidak berlaku lagi untuk setelan baru
            akun["status"], akun["pesan"], akun["terakhir"] = "", "", ""
        _simpan()
        return _publik_satu(akun)


def hapus(akun_id):
    """Hapus akun. True bila ada yang dihapus."""
    with _KUNCI:
        akun = _cari(akun_id)
        if akun is None:
            return None
        _AKUN.remove(akun)
        _simpan()
        return {"id": akun["id"], "karyawan_id": akun["karyawan_id"],
                "nama": akun.get("nama", "")}


def jadikan_utama(akun_id):
    """Pindahkan akun ke urutan paling atas milik karyawannya."""
    with _KUNCI:
        akun = _cari(akun_id)
        if akun is None:
            return None
        pertama = _milik(akun["karyawan_id"])[0]
        if pertama is not akun:
            _AKUN.remove(akun)
            _AKUN.insert(_AKUN.index(pertama), akun)
            _simpan()
        return _publik_satu(akun)


def atur_aktif(akun_id, aktif):
    """Aktifkan / nonaktifkan akun tanpa menghapusnya."""
    with _KUNCI:
        akun = _cari(akun_id)
        if akun is None:
            return None
        akun["aktif"] = bool(aktif)
        _simpan()
        return _publik_satu(akun)


def ambil_untuk_tes(akun_id):
    """Salinan lengkap (dengan kunci) satu akun, hanya untuk tes koneksi."""
    with _KUNCI:
        akun = _cari(akun_id)
        return dict(akun) if akun else None


def akun_siap(kar_id):
    """Akun aktif milik karyawan, berurutan dari yang utama (dengan kunci)."""
    with _KUNCI:
        return [dict(a) for a in _milik(kar_id)
                if a.get("aktif", True) and a.get("api_key")]


def catat(akun_id, berhasil, pesan="", dari_tes=False):
    """Catat hasil pemakaian/tes akun (status, waktu terakhir, hitungan)."""
    with _KUNCI:
        akun = _cari(akun_id)
        if akun is None:
            return
        akun["status"] = "ok" if berhasil else "gagal"
        akun["pesan"] = "" if berhasil else str(pesan)[:200]
        akun["terakhir"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if not dari_tes:
            key = "dipakai" if berhasil else "gagal"
            akun[key] = int(akun.get(key, 0)) + 1
        try:
            _simpan()
        except OSError:
            pass  # gagal menulis berkas tidak boleh menghentikan pekerjaan


def ringkas_galat(galat, kunci=""):
    """Ubah galat panggilan API jadi kalimat pendek (tanpa membocorkan kunci)."""
    if isinstance(galat, urllib.error.HTTPError):
        teks = f"HTTP {galat.code}"
        try:
            badan = json.loads(galat.read(2000).decode("utf-8", "replace"))
            # Gemini membungkus galat dalam daftar: [{"error": {...}}]
            if isinstance(badan, list) and badan:
                badan = badan[0]
            pesan = badan.get("error", badan) if isinstance(badan, dict) else ""
            if isinstance(pesan, dict):
                pesan = pesan.get("message", "")
            if pesan:
                teks += f" - {pesan}"
        except Exception:
            pass
    elif isinstance(galat, urllib.error.URLError):
        teks = f"tidak bisa terhubung ({galat.reason})"
    elif isinstance(galat, TimeoutError):
        teks = "waktu habis"
    else:
        teks = f"{type(galat).__name__}: {galat}" if str(galat) else type(galat).__name__
    if kunci:
        teks = teks.replace(kunci, "***")
    return " ".join(teks.split())[:200]