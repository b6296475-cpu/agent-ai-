"""Pelaksana tugas - versi Simulasi Lokal.

Modul ini menerjemahkan perintah Bahasa Indonesia dari pengguna menjadi
"hasil kerja" konkret sesuai jabatan karyawan, tanpa perlu API LLM.
Setiap generator mengembalikan teks multi-baris yang tampil di dashboard.
"""

import random
from datetime import datetime, timedelta

GARIS_SAMA = "=" * 46
GARIS_TIPIS = "-" * 46

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]

NAMA_ORANG = [
    "Hendra", "Putri", "Bayu", "Nadia", "Ilham", "Citra",
    "Dimas", "Ratna", "Yoga", "Mega", "Arif", "Laras",
]

NAMA_KLIEN = [
    "PT Maju Jaya Sentosa", "CV Berkah Abadi", "PT Nusantara Teknologi",
    "PT Sinar Pagi Group", "CV Amanah Store", "PT Karya Digital Indo",
    "Toko Sejahtera Makmur", "PT Bumi Raya",
]

PRODUK = [
    "Paket Website Company Profile", "Aplikasi Kasir Mini",
    "Dashboard Analitik Penjualan", "Sistem Absensi Online",
    "Landing Page Produk Baru", "Portal Layanan Pelanggan",
]

POSISI_LOWONGAN = [
    "Programmer Junior", "Staf Marketing", "Admin Penjualan",
    "Desainer Grafis", "Staf Gudang",
]

FONT_JUDUL = ["Poppins Bold", "Montserrat ExtraBold", "Rubik Black", "Bebas Neue"]
FONT_TEKS = ["Inter Regular", "Open Sans Regular", "Nunito Regular"]


# ---------------------------------------------------------------- utilitas

def rp(angka):
    """Format angka menjadi Rupiah gaya Indonesia: Rp12.500.000."""
    return "Rp" + f"{angka:,.0f}".replace(",", ".")


def _tanggal_baik(hari_offset=0):
    """Tanggal berbahasa Indonesia, contoh: Senin, 2 Desember 2026."""
    t = datetime.now() + timedelta(days=hari_offset)
    return f"{HARI[t.weekday()]}, {t.day} {BULAN[t.month - 1]} {t.year}"


def _hari_kerja_berikut():
    """Tanggal hari kerja berikutnya (skip Sabtu/Minggu)."""
    t = datetime.now() + timedelta(days=1)
    while t.weekday() >= 5:
        t += timedelta(days=1)
    return f"{HARI[t.weekday()]}, {t.day} {BULAN[t.month - 1]} {t.year}"


def _slug(teks):
    """Ubah teks menjadi nama file: 'Laporan Penjualan' -> laporan-penjualan."""
    bersih = "".join(c if c.isalnum() else "-" for c in teks.lower())
    return "-".join(x for x in bersih.split("-") if x)[:40] or "tugas"


def _waktu_kerja():
    jam = random.randint(9, 16)
    menit = random.choice([0, 15, 30, 45])
    return f"{jam:02d}.{menit:02d} WIB"


# ------------------------------------------------------- generator tugas

def gen_rapat(kar, perintah):
    topik = perintah.strip().capitalize() or "Evaluasi Mingguan"
    if len(topik) > 60:
        topik = "Koordinasi Lintas Divisi"
    agenda = random.sample(
        [
            "Pembukaan dan catatan kemarin oleh notulis",
            "Laporan progres tiap divisi (maksimal 5 menit per divisi)",
            "Evaluasi kendala dan usulan solusi",
            "Target minggu depan dan pembagian penanggung jawab",
            "Diskusi bebas dan penutup",
        ],
        4,
    )
    agenda[1] = "Laporan progres: " + ", ".join(
        random.sample(
            ["Teknologi Informasi", "Keuangan", "Marketing", "SDM", "Kreatif"],
            random.randint(2, 4),
        )
    )
    peserta = ["Pak Budi", "Pak Andi", "Bu Lina", "Bu Maya", "Bu Rina"]
    return (
        f"JADWAL RAPAT\n"
        f"{GARIS_SAMA}\n"
        f"Topik       : {topik}\n"
        f"Hari/Tanggal: {_hari_kerja_berikut()}\n"
        f"Waktu       : 09.30 - 10.30 WIB\n"
        f"Tempat      : {random.choice(['Ruang Rapat Garuda', 'Ruang Rapat Rajawali', 'Zoom Meeting (tautan terkirim via email)'])}\n"
        f"Pemimpin rapat: Pak Budi Santoso (Direktur Utama)\n"
        f"Notulis     : {kar['panggilan']}\n"
        f"\n"
        f"Agenda:\n"
        + "\n".join(f" {i+1}. {a}" for i, a in enumerate(agenda))
        + f"\n\nPeserta diundang: {', '.join(peserta)}\n"
        f"Catatan: undangan resmi sudah dikirim ke email masing-masing.\n"
    )


def gen_notulen(kar, perintah):
    keputusan = random.sample(
        [
            "Budget kampanye bulan depan disetujui dengan revisi 10 persen.",
            "Migrasi server dijadwalkan akhir bulan oleh divisi TI.",
            "Rekrutmen satu staf gudang diteruskan ke tahap wawancara.",
            "Laporan mingguan wajib dikumpulkan setiap Jumat pukul 16.00.",
        ],
        3,
    )
    return (
        f"NOTULEN RAPAT - {_tanggal_baik(0)}\n"
        f"{GARIS_SAMA}\n"
        f"Pemimpin rapat : Pak Budi Santoso\n"
        f"Notulis        : {kar['panggilan']}\n"
        f"Kehadiran      : {random.randint(9, 13)} dari 14 karyawan\n"
        f"\n"
        f"Ringkasan pembahasan:\n"
        f" 1. Progres masing-masing divisi berjalan sesuai target mingguan.\n"
        f" 2. Ada satu kendala teknis dan satu kendala anggaran yang dibahas.\n"
        f"\n"
        f"Keputusan rapat:\n"
        + "\n".join(f" {i+1}. {k}" for i, k in enumerate(keputusan))
        + f"\n\nTindak lanjut ditugaskan dan tenggat tercatat di sistem.\n"
    )


def gen_undangan(kar, perintah):
    return (
        f"DRAF SURAT UNDANGAN\n"
        f"{GARIS_SAMA}\n"
        f"Kepada : Yth. Bapak/Ibu Karyawan PT. AI Sentosa\n"
        f"Dari   : Sekretaris Direksi\n"
        f"Perihal: Undangan Rapat Evaluasi Bulanan\n"
        f"\n"
        f"Dengan hormat,\n"
        f"\n"
        f"Kami mengundang Bapak/Ibu untuk menghadiri rapat evaluasi bulanan\n"
        f"yang akan dilaksanakan pada:\n"
        f"\n"
        f"  Hari/Tanggal : {_hari_kerja_berikut()}\n"
        f"  Waktu        : 09.30 WIB - selesai\n"
        f"  Tempat       : Ruang Rapat Garuda, Lantai 2\n"
        f"\n"
        f"Mohon hadir tepat waktu dan membawa laporan progres masing-masing\n"
        f"divisi. Atas perhatian dan kehadiran Bapak/Ibu, kami ucapkan terima kasih.\n"
        f"\n"
        f"Hormat kami,\n"
        f"{kar['nama']}\n"
        f"Sekretaris Direksi - PT. AI Sentosa\n"
    )


SNIPPET_KODE = {
    "email": (
        "def validasi_email(email: str) -> bool:\n"
        '    """Cek format email kantor."""\n'
        '    return "@" in email and email.endswith("@aisentosa.co.id")\n'
    ),
    "diskon": (
        "def hitung_diskon(harga: float, persen: float) -> float:\n"
        '    """Hitung harga akhir setelah diskon."""\n'
        "    if harga < 0 or not 0 <= persen <= 100:\n"
        '        raise ValueError("Masukan tidak valid")\n'
        "    return harga * (100 - persen) / 100"
    ),
    "penjualan": (
        "def ringkas_penjualan(transaksi: list[dict]) -> dict:\n"
        '    """Ringkas daftar transaksi jadi statistik sederhana."""\n'
        "    if not transaksi:\n"
        '        return {"total": 0, "rata_rata": 0}\n'
        "    nilai = [t[\"nominal\"] for t in transaksi]\n"
        "    return {\n"
        "        \"total\": sum(nilai),\n"
        "        \"rata_rata\": round(sum(nilai) / len(nilai)),\n"
        "        \"terbesar\": max(nilai),\n"
        "    }"
    ),
    "backup": (
        "def backup_database(folder: str) -> str:\n"
        '    """Jalankan pg_dump dan beri nama berkas bertanggal."""\n'
        "    from datetime import datetime\n"
        "    import subprocess\n"
        "    nama = datetime.now().strftime(\"backup-%Y%m%d.sql\")\n"
        "    tujuan = os.path.join(folder, nama)\n"
        "    subprocess.run(\n"
        "        [\"pg_dump\", \"-f\", tujuan, \"kantor_ai\"], check=True\n"
        "    )\n"
        "    return tujuan"
    ),
    "absensi": (
        "def hitung_hadir(daftar_absen: list[dict]) -> float:\n"
        '    """Persentase kehadiran karyawan hari ini."""\n'
        "    total = len(daftar_absen) or 1\n"
        "    hadir = sum(1 for a in daftar_absen if a[\"status\"] == \"hadir\")\n"
        "    return round(hadir / total * 100, 1)"
    ),
}


def gen_kode(kar, perintah):
    teks = perintah.lower()
    contoh_kode = None
    for kunci, snippet in SNIPPET_KODE.items():
        if kunci in teks:
            contoh_kode = snippet
            break
    if contoh_kode is None:
        contoh_kode = random.choice(list(SNIPPET_KODE.values()))
    return (
        f"HASIL PENGEMBANGAN KODE\n"
        f"{GARIS_SAMA}\n"
        f"Permintaan : {perintah.strip()}\n"
        f"Pelaksana  : {kar['panggilan']} ({kar['jabatan']})\n"
        f"\n"
        f"Potongan kode siap pakai (Python):\n\n"
        f"{contoh_kode}\n\n"
        f"Catatan implementasi:\n"
        f" 1. Fungsi sudah diberi docstring dan validasi masukan.\n"
        f" 2. Disarankan unit test 3 kasus: normal, batas bawah, dan tidak valid.\n"
        f" 3. Estimasi integrasi ke aplikasi utama: {random.randint(1, 3)} hari kerja.\n"
        f" 4. Kode diunggah ke cabang fitur/{_slug(perintah)} di repository internal.\n"
    )


def gen_bug(kar, perintah):
    akar, solusi = random.choice(
        [
            ("perulangan laporan meleset satu (off-by-one) saat bulan berumur 30 hari",
             "ganti batas perulangan menjadi <= panjang data dan tambah unit test batas"),
            ("variabel koneksi basis data belum ditutup sehingga kunci baris menggantung",
             "bungkus query dengan blok with agar koneksi otomatis ditutup"),
            ("dua pengguna menyimpan laporan bersamaan sehingga data saling menimpa",
             "tambah nomor versi pada form dan tolak simpan jika versi sudah basi"),
        ]
    )
    return (
        f"DIAGNOSA DAN PERBAIKAN BUG\n"
        f"{GARIS_SAMA}\n"
        f"Laporan   : {perintah.strip()}\n"
        f"Status    : Diperbaiki\n"
        f"\n"
        f"Gejala     : fitur gagal/keluar hasil aneh pada kondisi tertentu\n"
        f"Akar masalah: {akar}\n"
        f"Perbaikan  : {solusi}\n"
        f"\n"
        f"Pengujian ulang: 10 kasus dijalankan, 10 lulus.\n"
        f"Rencana rilis : digabung ke rilis stabil besok pagi oleh Pak Andi.\n"
    )


def gen_desain(kar, perintah):
    hex1 = "#{:06X}".format(random.randint(0x111111, 0x999999))
    hex2 = "#{:06X}".format(random.randint(0x00AA00, 0xEEEEEE))
    konsep = random.choice(
        ["Aurora Korporat", "Sentosa Minimalis", "Sinar Pagi", "Kotak Modern", "Gelombang Biru"]
    )
    return (
        f"KONSEP DESAIN\n"
        f"{GARIS_SAMA}\n"
        f"Permintaan : {perintah.strip()}\n"
        f"Nama konsep: \"{konsep}\"\n"
        f"\n"
        f"Palet warna : {hex1} (warna utama), {hex2} (aksen), #FFFFFF (latar)\n"
        f"Tipografi   : {random.choice(FONT_JUDUL)} untuk judul, {random.choice(FONT_TEKS)} untuk teks\n"
        f"Komposisi   : {random.choice(['grid rapi dengan ruang kosong lega', 'tumpukan asimetris dengan aksen diagonal', 'tengah simetris dengan bingkai tipis'])}\n"
        f"Elemen utama: {random.choice(['ikon geometris garis tipis', 'ilustrasi datar bernuansa hangat', 'foto produk dengan latar gradasi lembut'])}\n"
        f"\n"
        f"File final  : desain/{_slug(perintah)}-v1.png\n"
        f"Catatan     : dua alternatif warna dilampirkan; revisi gratis 2 putaran.\n"
    )


def gen_ui_ux(kar, perintah):
    layar = random.choice(
        ["beranda", "halaman login", "dashboard admin", "halaman checkout", "profil pengguna"]
    )
    return (
        f"RANCANGAN UI/UX\n"
        f"{GARIS_SAMA}\n"
        f"Permintaan : {perintah.strip()}\n"
        f"Layar utama: {layar}\n"
        f"\n"
        f"Alur pengguna: buka halaman -> {random.choice(['isi formulir', 'telusuri katalog', 'pilih paket'])} "
        f"-> {random.choice(['tinjau ulang', 'konfirmasi data'])} -> selesai\n"
        f"Komponen    : {random.choice(['kartu produk', 'tabel data', 'formulir input'])}, "
        f"{random.choice(['tombol aksi utama', 'notifikasi', 'menu navigasi bawah'])}, "
        f"{random.choice(['modal konfirmasi', 'filter pencarian', 'indikator progres'])}\n"
        f"Breakpoint  : desktop 1440px, tablet 768px, ponsel 375px\n"
        f"Catatan UX  : {random.choice(['tombol utama diletakkan di area jempol di versi ponsel', 'kontras warna lolos standar aksesibilitas', 'formulir panjang dipecah menjadi 2 langkah agar ringan'])}\n"
        f"\n"
        f"File        : desain/{_slug(perintah)}-wireframe-v1.fig\n"
        f"Rencana     : uji kegunaan dengan 5 pengguna pada {_hari_kerja_berikut()}.\n"
    )


def gen_ilustrasi(kar, perintah):
    gaya = random.choice(
        ["flat modern", "cat air digital", "line art (garis tangan)", "kartun ramah", "semi-realistis"]
    )
    kanvas = random.choice(
        ["1080x1080 px (kotak)", "1920x1080 px (layar)", "1080x1920 px (vertikal)", "A4 300dpi (cetak)"]
    )
    return (
        f"PERENCANAAN ILUSTRASI\n"
        f"{GARIS_SAMA}\n"
        f"Permintaan : {perintah.strip()}\n"
        f"Gaya       : {gaya}\n"
        f"Kanvas     : {kanvas}\n"
        f"Palet      : maksimal {random.randint(3, 5)} warna, dominan "
        f"{random.choice(['hangat', 'sejuk', 'netral lembut', 'cerah kontras'])}\n"
        f"\n"
        f"Tahapan    : sketsa kasar -> line art -> pewarnaan dasar -> cahaya & bayangan -> finalisasi\n"
        f"Elemen     : {random.choice(['karakter utama di tengah', 'latar gedung kantor', 'ornamen daun dan bunga', 'bentuk geometris mengambang'])}\n"
        f"Estimasi   : {random.randint(2, 4)} hari kerja, update progres tiap sore\n"
        f"File       : ilustrasi/{_slug(perintah)}-sketsa-v1.png\n"
    )


def gen_video(kar, perintah):
    durasi = random.choice(["30 detik", "60 detik", "90 detik"])
    jumlah_scene = random.randint(4, 7)
    bahan = [
        "pembuka logo 2 detik", "foto produk", "footage kantor",
        "teks ajakan (call to action)", "narasi suara", "testimoni singkat", "penutup logo",
    ]
    potongan = "\n".join(
        f"  Scene {i}: {random.choice(bahan)}"
        for i in range(1, jumlah_scene + 1)
    )
    return (
        f"RENCANA EDITING VIDEO\n"
        f"{GARIS_SAMA}\n"
        f"Permintaan : {perintah.strip()}\n"
        f"Durasi     : {durasi} | Resolusi {random.choice(['1080p 30fps', '4K 30fps'])} | Format MP4 (H.264)\n"
        f"\n"
        f"Storyboard:\n{potongan}\n"
        f"\n"
        f"Transisi   : {random.choice(['cut bersih', 'fade lembut', 'slide cepat'])} antar scene\n"
        f"Musik      : {random.choice(['upbeat korporat', 'lo-fi santai', 'elektronik modern'])}, volume -12dB di bawah narasi\n"
        f"Font teks  : {random.choice(FONT_JUDUL)}\n"
        f"File       : video/{_slug(perintah)}-draft-v1.mp4\n"
    )


def gen_branding(kar, perintah):
    return (
        f"ARAH DESAIN (ART DIRECTION)\n"
        f"{GARIS_SAMA}\n"
        f"Permintaan : {perintah.strip()}\n"
        f"Moodboard  : {random.choice(['bersih minimalis', 'berani kontras tinggi', 'hangat kemanusiaan', 'teknis futuristik'])}\n"
        f"Kata kunci : {random.choice(['tepercaya', 'inovatif', 'ramah', 'profesional'])}, "
        f"{random.choice(['modern', 'hangat', 'tegas', 'mudah dekat'])}\n"
        f"\n"
        f"Boleh      : ruang kosong lega, maksimal 2 jenis font, foto asli suasana kantor\n"
        f"Larangan   : gradien ramai, font bergaya berlebihan, warna neon tanpa makna\n"
        f"Palet dasar: {random.choice(['#0F172A + #38BDF8', '#1E293B + #F59E0B', '#14532D + #A3E635', '#312E81 + #F472B6'])}\n"
        f"\n"
        f"Deliverable: panduan merek 12 halaman, template media sosial, template presentasi\n"
        f"Jadwal     : review lintas divisi pada {_hari_kerja_berikut()}.\n"
    )


def gen_laporan_keuangan(kar, perintah):
    pemasukan = random.randint(35_000_000, 90_000_000)
    pengeluaran = int(pemasukan * random.uniform(0.45, 0.75))
    laba = pemasukan - pengeluaran
    persen = round(laba / pemasukan * 100, 1)
    return (
        f"LAPORAN KEUANGAN HARIAN - PT. AI SENTOSA\n"
        f"{GARIS_SAMA}\n"
        f"Tanggal: {_tanggal_baik(0)}\n"
        f"\n"
        f"Pemasukan hari ini      : {rp(pemasukan)}\n"
        f"Pengeluaran operasional : {rp(pengeluaran)}\n"
        f"{GARIS_TIPIS}\n"
        f"Laba bersih             : {rp(laba)}  (margin {persen}%)\n"
        f"Kas tersedia            : {rp(random.randint(120_000_000, 480_000_000))}\n"
        f"\n"
        f"Catatan: {random.choice(['belanja kertas dan ATK minggu ini naik, disarankan kontrak pemasok tetap', 'pembayaran klien PT Maju Jaya masuk tepat waktu, pertahankan', 'satu langganan software belum dipakai, usulkan dihentikan'])}\n"
        f"Dibuat oleh: {kar['panggilan']} ({kar['jabatan']})\n"
    )


def gen_anggaran(kar, perintah):
    total = random.randint(40_000_000, 120_000_000)
    alokasi = {
        "Gaji dan honor": 0.55,
        "Operasional kantor": 0.15,
        "Marketing dan kampanye": 0.15,
        "Teknologi dan langganan": 0.10,
        "Dana cadangan": 0.05,
    }
    baris = "\n".join(
        f"  {nama:<26}: {rp(int(total * porsi))}" for nama, porsi in alokasi.items()
    )
    return (
        f"PROPOSAL ALOKASI ANGGARAN\n"
        f"{GARIS_SAMA}\n"
        f"Periode: {random.choice(['Desember 2026', 'Triwulan I 2027'])}\n"
        f"Total anggaran: {rp(total)}\n"
        f"\n"
        f"Rincian alokasi:\n"
        f"{baris}\n"
        f"\n"
        f"Prinsip: {random.choice(['porsi cadangan tidak boleh dipotong di bawah 5 persen', 'belanja marketing menyesuaikan target omzet', 'langganan software dievaluasi tiap tiga bulan'])}\n"
        f"Menunggu persetujuan: Pak Budi (Direktur Utama).\n"
    )


def gen_faktur(kar, perintah):
    nominal = random.randint(4_000_000, 60_000_000)
    return (
        f"FRAKUR / TAGIHAN\n"
        f"{GARIS_SAMA}\n"
        f"Nomor faktur : INV/{datetime.now().strftime('%Y%m')}/{random.randint(100, 999)}\n"
        f"Tanggal      : {_tanggal_baik(0)}\n"
        f"Klien        : {random.choice(NAMA_KLIEN)}\n"
        f"Layanan      : {random.choice(PRODUK)}\n"
        f"Nilai tagihan: {rp(nominal)} (belum termasuk pajak 11 persen)\n"
        f"Jatuh tempo  : {_tanggal_baik(14)}\n"
        f"\n"
        f"Status: terkirim ke email klien, arsip tersimpan di folder keuangan.\n"
        f"Diproses oleh: {kar['panggilan']}\n"
    )
