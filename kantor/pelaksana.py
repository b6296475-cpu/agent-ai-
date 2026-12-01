"""Pelaksana tugas - versi Simulasi Lokal.

Modul ini menerjemahkan perintah Bahasa Indonesia dari pengguna menjadi
"hasil kerja" konkret sesuai jabatan karyawan, tanpa perlu API LLM.
Setiap generator mengembalikan teks multi-baris yang tampil di dashboard.
"""

import random
from datetime import datetime, timedelta

from .data_karyawan import DIVISI_URUT, KARYAWAN, karyawan_by_id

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
    penanggung = random.sample(NAMA_ORANG, 3)
    tenggat = random.choice(["Jumat pekan ini", "akhir bulan ini", "tiga hari kerja"])
    baris_keputusan = "\n".join(
        f" {i + 1}. {k} (PIC: {penanggung[i]}, tenggat: {tenggat})"
        for i, k in enumerate(keputusan)
    )
    return (
        f"NOTULEN RAPAT - {_tanggal_baik(0)}\n"
        f"{GARIS_SAMA}\n"
        f"Pemimpin rapat : Pak Budi Santoso\n"
        f"Notulis        : {kar['panggilan']}\n"
        f"Kehadiran      : {random.randint(9, 13)} dari {len(KARYAWAN)} karyawan\n"
        f"\n"
        f"Ringkasan pembahasan:\n"
        f" 1. Progres masing-masing divisi berjalan sesuai target mingguan.\n"
        f" 2. Ada satu kendala teknis dan satu kendala anggaran yang dibahas.\n"
        f" 3. Usulan efisiensi dicatat untuk ditinjau direksi pekan depan.\n"
        f"\n"
        f"Keputusan rapat:\n"
        f"{baris_keputusan}\n"
        f"\n"
        f"Tindak lanjut: setiap PIC melaporkan progres ke notulis sebelum tenggat;\n"
        f"keterlambatan dieskalasi ke pemimpin rapat pada hari yang sama.\n"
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


def gen_rekrutmen(kar, perintah):
    posisi = random.choice(POSISI_LOWONGAN)
    kandidat = random.sample(NAMA_ORANG, 3)
    skor = sorted(random.sample(range(62, 96), 3), reverse=True)
    kekuatan = random.sample(
        ["menguasai dasar SQL", "portofolio desain rapi", "pengalaman konten 2 tahun",
         "komunikasi lisan sangat baik", "terbiasa kerja target"],
        3,
    )
    return (
        f"LAPORAN REKRUTMEN - POSISI {posisi}\n"
        f"{GARIS_SAMA}\n"
        f"Tanggal: {_tanggal_baik(0)}\n"
        f"Pelamar masuk: {random.randint(9, 28)} orang | Lolos screening: 3 orang\n"
        f"\n"
        f"Kandidat teratas:\n"
        f" 1. {kandidat[0]} - skor {skor[0]}/100 - {kekuatan[0]}\n"
        f" 2. {kandidat[1]} - skor {skor[1]}/100 - {kekuatan[1]}\n"
        f" 3. {kandidat[2]} - skor {skor[2]}/100 - {kekuatan[2]}\n"
        f"\n"
        f"Rekomendasi: lanjutkan {kandidat[0]} ke tahap wawancara pada {_hari_kerja_berikut()} pukul 10.00 WIB.\n"
        f"Disusun oleh: {kar['panggilan']} ({kar['jabatan']})\n"
    )


def gen_absensi(kar, perintah):
    total = len(KARYAWAN)
    hadir = random.randint(total - 4, total)
    terlambat = total - hadir
    izin = random.randint(0, 2)
    return (
        f"LAPORAN ABSENSI HARI INI\n"
        f"{GARIS_SAMA}\n"
        f"Tanggal: {_tanggal_baik(0)}\n"
        f"\n"
        f"Hadir tepat waktu : {hadir}/{total} karyawan ({round(hadir / total * 100)} persen)\n"
        f"Terlambat         : {terlambat} orang\n"
        f"Izin/Cuti         : {izin} orang\n"
        f"\n"
        f"Catatan: {random.choice(['disiplin waktu minggu ini membaik dibanding minggu lalu', 'dua karyawan terlambat karena gangguan transportasi, telah dikonfirmasi', 'semua izin disertai surat resmi'])}\n"
        f"Dibuat oleh: {kar['panggilan']} ({kar['jabatan']})\n"
    )


def gen_kampanye(kar, perintah):
    anggaran = random.randint(5_000_000, 30_000_000)
    return (
        f"RENCANA KAMPANYE - {perintah.strip().capitalize()[:44] or 'Promosi Produk'}\n"
        f"{GARIS_SAMA}\n"
        f"Target audiens : usia 20-40, pekerja kota, pengguna ponsel aktif\n"
        f"Channel        : {', '.join(random.sample(['Instagram', 'TikTok', 'Facebook', 'Email newsletter'], 3))}\n"
        f"Durasi         : {random.randint(2, 6)} minggu\n"
        f"Anggaran       : {rp(anggaran)}\n"
        f"KPI utama      : {random.choice(['500 prospek baru', 'kenaikan kunjungan 30 persen', 'penjualan produk baru 100 unit'])}\n"
        f"\n"
        f"Milestone:\n"
        f" Minggu 1: penyiapan materi dan jadwal unggahan\n"
        f" Minggu 2-3: rilis konten utama dan iklan berbayar\n"
        f" Minggu akhir: evaluasi KPI dan laporan ke Bu Rina\n"
        f"\n"
        f"Disusun oleh: {kar['panggilan']} ({kar['jabatan']})\n"
    )


def gen_konten(kar, perintah):
    caption = random.choice(
        [
            "Kerja pintar bukan mimpi. PT. AI Sentosa siap bantu bisnismu tumbuh.",
            "Satu tim, sejuta ide. Temukan layanan terbaik kami hari ini.",
            "Dari ide jadi kenyataan. Cerita klien kami minggu ini menarik banget.",
        ]
    )
    return (
        f"DRAF KONTEN MEDIA SOSIAL\n"
        f"{GARIS_SAMA}\n"
        f"Platform  : {random.choice(['Instagram', 'TikTok', 'LinkedIn'])}\n"
        f"Jenis     : {random.choice(['feed edukatif', 'video singkat 15 detik', 'testimoni klien'])}\n"
        f"\n"
        f"Caption:\n"
        f" \"{caption}\"\n"
        f"\n"
        f"Hashtag: #{random.choice(['AIKantor', 'BisnisDigital', 'SentosaKreatif'])} #{random.choice(['Produktivitas', 'KerjaPintar', 'TimHebat'])}\n"
        f"Jadwal unggah: {_hari_kerja_berikut()} pukul {_waktu_kerja()}\n"
        f"Catatan: menunggu persetujuan Bu Rina sebelum tayang.\n"
        f"Dibuat oleh: {kar['panggilan']}\n"
    )


def gen_penjualan(kar, perintah):
    omzet = random.randint(45_000_000, 150_000_000)
    transaksi = random.randint(12, 60)
    return (
        f"LAPORAN PENJUALAN\n"
        f"{GARIS_SAMA}\n"
        f"Periode        : {_tanggal_baik(0)}\n"
        f"Total transaksi: {transaksi}\n"
        f"Omzet          : {rp(omzet)}\n"
        f"Produk terlaris: {random.choice(PRODUK)}\n"
        f"Klien baru     : {random.randint(2, 7)} (antara lain {random.choice(NAMA_KLIEN)})\n"
        f"\n"
        f"Rekomendasi: {random.choice(['tawarkan paket perpanjangan ke klien lama pekan depan', 'naikkan stok layanan landing page, permintaan sedang tinggi', 'hubungi ulang 5 prospek yang belum membalas penawaran'])}\n"
        f"Dibuat oleh: {kar['panggilan']} ({kar['jabatan']})\n"
    )


def gen_tiket_it(kar, perintah):
    nomor = random.randint(1000, 9999)
    diagnosa, solusi = random.choice(
        [
            ("kabel LAN mengendur di port switch lantai 1", "pasang ulang konektor dan uji kecepatan 1 Gbps"),
            ("penyimpanan laptop hampir penuh (sisa 2 persen)", "bersihkan berkas sementara dan pindah arsip ke server"),
            ("driver printer korup setelah pembaruan sistem", "instal ulang driver resmi versi terakhir"),
        ]
    )
    return (
        f"TIKET DUKUNGAN IT #{nomor}\n"
        f"{GARIS_SAMA}\n"
        f"Laporan : {perintah.strip()}\n"
        f"Status  : Selesai ditangani\n"
        f"\n"
        f"Diagnosa : {diagnosa}\n"
        f"Solusi   : {solusi}\n"
        f"Waktu    : {_waktu_kerja()}, durasi penanganan {random.randint(10, 45)} menit\n"
        f"\n"
        f"Peralatan sudah normal kembali. Simpan tiket ini sebagai rujukan bila\n"
        f"masalah serupa terulang. Ditangani oleh: {kar['panggilan']} (IT Support)\n"
    )


def gen_reset_password(kar, perintah):
    return (
        f"PROSES RESET AKUN\n"
        f"{GARIS_SAMA}\n"
        f"Permintaan: {perintah.strip()}\n"
        f"\n"
        f"Langkah yang sudah dijalankan:\n"
        f" 1. Verifikasi identitas pemohon melalui email kantor.\n"
        f" 2. Kata sandi sementara dibuat dan dikirim pribadi.\n"
        f" 3. Wajib ganti sandi saat login pertama (min. 12 karakter).\n"
        f"\n"
        f"Status: selesai. Sesi lama otomatis keluar demi keamanan.\n"
        f"Diproses oleh: {kar['panggilan']} (IT Support)\n"
    )


def gen_jaringan(kar, perintah):
    ping = random.randint(4, 38)
    return (
        f"PEMERIKSAAN JARINGAN\n"
        f"{GARIS_SAMA}\n"
        f"Permintaan : {perintah.strip()}\n"
        f"Waktu cek  : {_waktu_kerja()}\n"
        f"\n"
        f"Koneksi internet  : NORMAL (ping rata-rata {ping} ms)\n"
        f"Wi-Fi lantai 1    : {'stabil, 24 perangkat terhubung' if ping < 30 else 'sedikit padat di ruang meeting, disarankan tambah titik akses'}\n"
        f"Wi-Fi lantai 2    : stabil, 17 perangkat terhubung\n"
        f"Server internal   : aktif, pemakaian penyimpanan {random.randint(38, 82)} persen\n"
        f"\n"
        f"Rekomendasi: {random.choice(['jadwalkan pemeriksaan ulang pekan depan', 'tambah satu titik akses di area meeting', 'tidak ada tindakan, kondisi sehat'])}\n"
        f"Teknisi: {kar['panggilan']}\n"
    )


def gen_patroli(kar, perintah):
    shift = random.choice(["Pagi (07.00-15.00)", "Siang (15.00-23.00)", "Malam (23.00-07.00)"])
    return (
        f"LAPORAN KEAMANAN - SHIFT {shift}\n"
        f"{GARIS_SAMA}\n"
        f"Tanggal: {_tanggal_baik(0)}\n"
        f"Petugas: {kar['panggilan']}\n"
        f"\n"
        f"Hasil patroli:\n"
        f" 1. Semua pintu akses terkunci, kartu berfungsi normal.\n"
        f" 2. CCTV {random.randint(6, 9)} titik merekam normal, penyimpanan aman.\n"
        f" 3. Tamu hari ini: {random.randint(1, 5)} orang, semua tercatat di buku tamu.\n"
        f" 4. {random.choice(['Tidak ada temuan penyimpangan.', 'Satu kotak paket kurir disimpan di pos hingga diambil penerima.', 'Area parkir rapi, tidak ada kendaraan menginap.'])}\n"
        f"\n"
        f"Kesimpulan: kondisi kantor AMAN dan terkendali.\n"
    )


def gen_keputusan(kar, perintah):
    arahan = random.sample(
        [
            "Naikkan fokus ke layanan dengan margin tertinggi mulai bulan ini.",
            "Rapat evaluasi mingguan wajib dihadiri semua manajer tanpa kecuali.",
            "Kurangi langganan software yang pemakaiannya di bawah 20 persen.",
            "Setiap divisi menyampaikan satu usulan efisiensi sebelum akhir bulan.",
            "Prioritaskan kepuasan klien lama; biaya menjaga klien lebih murah daripada mencari baru.",
        ],
        3,
    )
    return (
        f"ARAHAN DIREKSI\n"
        f"{GARIS_SAMA}\n"
        f"Dari   : {kar['nama']} (Direktur Utama)\n"
        f"Tanggal: {_tanggal_baik(0)}\n"
        f"Menanggapi: {perintah.strip()}\n"
        f"\n"
        f"Keputusan dan arahan:\n"
        + "\n".join(f" {i+1}. {a}" for i, a in enumerate(arahan))
        + f"\n\nPesan penutup: mari kita eksekusi cepat dan laporkan hasilnya pekan depan.\n"
        f"Sekretaris mencatat arahan ini: Bu Sari.\n"
    )


def gen_target(kar, perintah):
    target = random.randint(80_000_000, 250_000_000)
    return (
        f"PENETAPAN TARGET\n"
        f"{GARIS_SAMA}\n"
        f"Periode: bulan depan\n"
        f"\n"
        f"Target omzet perusahaan : {rp(target)}\n"
        f"Bagian Marketing        : {rp(int(target * 0.6))}\n"
        f"Bagian Layanan TI       : {rp(int(target * 0.4))}\n"
        f"\n"
        f"Syarat bonus tim: tercapai minimal 90 persen dari target.\n"
        f"Pemantauan: laporan dua mingguan oleh masing-masing manajer.\n"
        f"Ditetapkan oleh: {kar['panggilan']}\n"
    )


def gen_laporan_divisi(kar, perintah):
    return (
        f"LAPORAN DIVISI {kar['divisi'].upper()}\n"
        f"{GARIS_SAMA}\n"
        f"Tanggal: {_tanggal_baik(0)}\n"
        f"Manajer: {kar['panggilan']}\n"
        f"\n"
        f"Progres minggu ini:\n"
        f" 1. {random.choice(['Tiga tugas utama selesai tepat waktu', 'Satu proyek melewati tenggat, sudah diberi jadwal tebus', 'Dua tugas baru masuk dan langsung didistribusikan'])}\n"
        f" 2. {random.choice(['Tidak ada kendala berarti minggu ini', 'Satu kendala teknis sedang dibereskan oleh tim', 'Kapasitas tim mulai penuh, usulkan tambah satu staf'])}\n"
        f" 3. {random.choice(['Moral tim baik, dua karyawan menyelesaikan pelatihan internal', 'Rapat internal rutin berjalan dua kali', 'Dokumentasi proses mulai dirapikan'])}\n"
        f"\n"
        f"Rencana pekan depan: {random.choice(['menuntaskan sisa pekerjaan dan memulai tugas berikutnya', 'evaluasi alat kerja tim', 'fokus pada tugas dengan dampak terbesar'])}\n"
    )


def gen_koordinasi(kar, perintah):
    tim = random.sample(
        ["Rizky", "Dewi", "Fajar", "Tono", "Agus", "Sinta", "Joko"], 3
    )
    tugas_tim = random.sample(
        [
            "menyiapkan data dan bahan pendukung",
            "mengerjakan bagian inti sesuai keahlian",
            "memeriksa ulang hasil sebelum dikirim",
            "menyusun ringkasan untuk koordinator",
            "menghubungi pihak terkait lintas divisi",
        ],
        3,
    )
    pembagian = "\n".join(
        f"  {i + 1}. {t} -> {tugas_tim[i]}" for i, t in enumerate(tim)
    )
    return (
        f"BRIEFING KOORDINASI - {kar['jabatan'].upper()}\n"
        f"{GARIS_SAMA}\n"
        f"Tanggal: {_tanggal_baik(0)} pukul {_waktu_kerja()}\n"
        f"Peserta: {', '.join(tim)}\n"
        f"\n"
        f"Pembagian tugas hari ini:\n{pembagian}\n"
        f"\n"
        f"Poin koordinasi:\n"
        f" 1. Prioritas: {random.choice(['tugas dari Pak Budi harus duluan.', 'tenggat klien hari Jumat tidak boleh bergeser.', 'semua hasil kerja direview sebelum dikirim ke klien.'])}\n"
        f" 2. Kendala secepatnya dilaporkan, jangan ditunggu tenggat.\n"
        f" 3. Setiap hasil diperiksa mutunya sebelum dilaporkan selesai.\n"
        f"\n"
        f"Catatan: {random.choice(['tidak ada hambatan besar', 'satu anggota izin, tugasnya dialihkan sementara', 'butuh satu pertemuan lanjutan dengan Keuangan'])}\n"
    )


def gen_tamu(kar, perintah):
    pengunjung = random.choice(NAMA_ORANG)
    klien = random.choice(NAMA_KLIEN)
    jam_masuk = random.randint(9, 10)
    jam_keluar = random.randint(jam_masuk + 1, 14)
    menit_a = random.choice(["00", "15", "30"])
    menit_k = random.choice(["00", "20", "40"])
    pendamping = random.choice(["Pak Andi", "Bu Rina", "Rizky", "Bu Maya"])
    return (
        f"LAPORAN BUKU TAMU\n"
        f"{GARIS_SAMA}\n"
        f"Tanggal: {_tanggal_baik(0)}\n"
        f"\n"
        f" 1. {pengunjung} - {klien} - keperluan: rapat penawaran kerja sama\n"
        f"    masuk {jam_masuk}.{menit_a} WIB, keluar {jam_keluar}.{menit_k} WIB,\n"
        f"    ditemani {pendamping} ke ruang rapat Garuda\n"
        f" 2. Kurir paket - keperluan: pengiriman dokumen - masuk 12.{random.choice(['00', '20', '40'])} WIB,\n"
        f"    paket ditandatangani resepsionis dan langsung diteruskan\n"
        f"\n"
        f"Semua tamu tercatat di buku tamu dan sudah ditemani ke tujuan\n"
        f"masing-masing. Tidak ada kejadian tidak normal selama kunjungan.\n"
        f"Petugas: {kar['panggilan']}\n"
    )


def gen_tugas_umum(kar, perintah):
    rambu = {  # (dipertahankan) identitas gaya tiap jabatan
        "Direktur Utama": "Arahan sudah saya catat dan akan menjadi perhatian perusahaan.",
        "Sekretaris Direksi": "Saya catat di agenda dan pantau sampai tuntas.",
        "Manajer TI": "Saya terjemahkan menjadi daftar tugas untuk tim TI.",
        "Programmer Senior": "Saya kerjakan sesuai standar kode tim kami.",
        "Programmer Junior": "Saya pelajari dulu lalu kerjakan, insya Allah cepat.",
        "Desainer Grafis": "Saya buatkan draf visualnya, kasih waktu sedikit ya.",
        "IT Support": "Saya turun tangan sekarang juga.",
        "Manajer Keuangan": "Saya periksa sisi angkanya dulu sebelum diputuskan.",
        "Staf Keuangan": "Saya proses sesuai alur pencatatan keuangan.",
        "Manajer HRD": "Saya tangani dengan memperhatikan kenyamanan tim.",
        "Staf HRD": "Saya siapkan dokumen dan jadwalnya.",
        "Manajer Marketing": "Saya susun strateginya dan bagi tugas ke tim.",
        "Staf Marketing": "Saya buatkan bahan promosinya segera.",
        "Petugas Keamanan": "Saya cek keliling dan pastikan kondisi aman.",
    }
    keluaran = KELUARAN_TUGAS_UMUM.get(
        kar["jabatan"], "dokumen hasil kerja sesuai keahlian saya"
    )
    return (
        f"CATATAN PENGERJAAN TUGAS\n"
        f"{GARIS_SAMA}\n"
        f"Perintah : {perintah.strip()}\n"
        f"Pelaksana: {kar['panggilan']} ({kar['jabatan']})\n"
        f"\n"
        f"Langkah yang saya ambil:\n"
        f" 1. Memahami perintah dan mencatat detail penting.\n"
        f" 2. Menyiapkan bahan/alat sesuai keahlian saya: {', '.join(kar['keahlian'][:3])}.\n"
        f" 3. Mengerjakan dan memeriksa ulang hasil sebelum dilaporkan.\n"
        f"\n"
        f"Rencana eksekusi:\n"
        f" 1. Persiapan bahan dan data pendukung ({random.randint(1, 2)} jam).\n"
        f" 2. Pengerjaan inti ({random.randint(2, 4)} jam).\n"
        f" 3. Pemeriksaan ulang dan perapian ({random.randint(1, 2)} jam).\n"
        f"\n"
        f"Keluaran konkret: {keluaran}.\n"
        f"{rambu.get(kar['jabatan'], 'Saya kerjakan sebaik mungkin.')}\n"
        f"Estimasi selesai: {_hari_kerja_berikut()}.\n"
    )


# ------------------------------------------------ penjaminan mutu hasil kerja

# Skor mutu dasar tiap jabatan: makin senior, makin tinggi standarnya.
MUTU_DASAR_JABATAN = {
    "Direktur Utama": 92,
    "Sekretaris Direksi": 88,
    "Manajer TI": 89,
    "Programmer Senior": 90,
    "Programmer Junior": 78,
    "Kepala Divisi Desain": 91,
    "Desainer Grafis": 84,
    "Desainer UI/UX": 87,
    "Ilustrator": 83,
    "Editor Video & Motion": 85,
    "IT Support": 80,
    "Manajer Keuangan": 89,
    "Staf Keuangan": 80,
    "Manajer HRD": 86,
    "Staf HRD": 79,
    "Manajer Marketing": 87,
    "Staf Marketing": 79,
    "Petugas Keamanan": 81,
}

# Peningkatan yang diterapkan saat karyawan memperbaiki hasil kerjanya.
PENINGKATAN_REVISI = [
    "rincian data diperluas dan semua angka diverifikasi ulang",
    "struktur laporan disusun ulang agar lebih mudah dibaca",
    "ditambah analisis risiko beserta mitigasinya",
    "ditambah langkah tindak lanjut dengan PIC dan tenggat",
    "istilah teknis dirapikan dan ejaan diperbaiki",
    "estimasi waktu dan biaya dihitung ulang lebih teliti",
    "format keluaran disesuaikan dengan standar dokumen perusahaan",
]

# Pasangan (risiko, mitigasi) untuk tinjauan tambahan versi perbaikan.
RISIKO_MITIGASI = [
    ("angka riil menyimpang dari estimasi",
     "beri rentang estimasi dan tinjau ulang saat data final masuk"),
    ("klien meminta perubahan di tengah pengerjaan",
     "kunci ruang lingkup dan catat permintaan perubahan secara resmi"),
    ("data pendukung belum lengkap",
     "tandai bagian yang menunggu data dan jadwalkan pemutakhiran"),
    ("tenggat bertabrakan dengan tugas lain",
     "susun prioritas dan laporkan penjadwalan ulang ke koordinator"),
    ("alat kerja atau langganan bermasalah saat dipakai",
     "siapkan alternatif manual agar pekerjaan tetap berjalan"),
]

LANGKAH_LANJUT = [
    "kirim hasil ke koordinator untuk persetujuan final",
    "arsipkan dokumen ke folder divisi dan catat di sistem",
    "jadwalkan tinjauan ulang bersama pihak terkait",
    "informasikan hasil ke divisi yang membutuhkan",
    "pantau penerapan hasil dan kumpulkan masukan pemakai",
]

# Keluaran konkret per jabatan untuk tugas umum agar hasil tidak generik.
KELUARAN_TUGAS_UMUM = {
    "Direktur Utama": "keputusan tertulis yang diteruskan ke semua manajer",
    "Sekretaris Direksi": "catatan tugas lengkap dengan PIC dan tenggat",
    "Manajer TI": "daftar tugas teknis yang siap dibagikan ke tim",
    "Programmer Senior": "kode teruji beserta catatan implementasi",
    "Programmer Junior": "modul selesai beserta dokumentasi singkat",
    "Desainer Grafis": "berkas desain final dalam dua alternatif warna",
    "Kepala Divisi Desain": "arah visual yang sudah disetujui tim",
    "Desainer UI/UX": "wireframe beserta catatan alur pengguna",
    "Ilustrator": "sketsa dan berkas ilustrasi siap pewarnaan",
    "Editor Video & Motion": "draf video dengan durasi sesuai brief",
    "IT Support": "perangkat/akun yang berfungsi normal kembali",
    "Manajer Keuangan": "laporan keuangan yang angkanya dicek ulang",
    "Staf Keuangan": "pencatatan transaksi selesai dan terarsip",
    "Manajer HRD": "jadwal dan dokumen personel yang siap dipakai",
    "Staf HRD": "dokumen administrasi personel yang lengkap",
    "Manajer Marketing": "rencana kerja marketing dengan target terukur",
    "Staf Marketing": "materi promosi yang siap diunggah",
    "Petugas Keamanan": "laporan keamanan dengan temuan dan status akhir",
}


def _grade(skor):
    """Konversi skor mutu menjadi grade A-D."""
    if skor >= 90:
        return "A"
    if skor >= 80:
        return "B"
    if skor >= 70:
        return "C"
    return "D"


def _skor_mutu(kar, tambah=0):
    """Skor mutu hasil kerja: dasar jabatan + bonus keahlian + variasi kecil."""
    dasar = MUTU_DASAR_JABATAN.get(kar["jabatan"], 78)
    bonus = min(4, len(kar.get("keahlian", [])) // 2)
    return max(60, min(99, dasar + bonus + random.randint(-2, 2) + tambah))


def _blok_penjaminan_mutu(kar, skor, revisi_ke=0):
    """Blok pemeriksaan mutu yang melekat di akhir setiap hasil kerja."""
    label = "PENJAMINAN MUTU HASIL"
    if revisi_ke:
        label += f" (REVISI v{revisi_ke})"
    return (
        f"\n{label}\n"
        f"{GARIS_TIPIS}\n"
        f"  Kesesuaian perintah  : lulus\n"
        f"  Kelengkapan struktur : lulus\n"
        f"  Cek angka & data     : lulus ({random.randint(3, 7)} titik data diverifikasi)\n"
        f"  Format dan ejaan     : lulus\n"
        f"  Skor mutu            : {skor}/100 (Grade {_grade(skor)})\n"
        f"  Pemeriksa            : {kar['panggilan']} (self-review)\n"
        f"  Status               : "
        f"{'SIAP DIPAKAI' if skor >= 80 else 'PERLU REVIEW KOORDINATOR'}\n"
    )


def _blok_catatan_perbaikan(revisi_ke, skor_lama, skor_baru):
    """Changelog perbaikan: apa yang berubah dari versi sebelumnya."""
    jumlah = min(3 + revisi_ke, len(PENINGKATAN_REVISI))
    baris = "\n".join(
        f" {i + 1}. {p}"
        for i, p in enumerate(random.sample(PENINGKATAN_REVISI, jumlah))
    )
    naik = skor_baru - skor_lama
    skor_teks = (
        f"(+{naik} poin, Grade {_grade(skor_baru)})"
        if naik > 0
        else f"(nilai sempurna, Grade {_grade(skor_baru)})"
    )
    return (
        f"CATATAN PERBAIKAN HASIL (REVISI v{revisi_ke})\n"
        f"{GARIS_SAMA}\n"
        f"Skor mutu : {skor_lama} -> {skor_baru} {skor_teks}\n"
        f"\n"
        f"Yang diperbaiki dari versi sebelumnya:\n{baris}\n"
    )


def _blok_tinjauan_tambahan(kar):
    """Isi tambahan pada hasil versi perbaikan: risiko dan tindak lanjut."""
    risiko = random.sample(RISIKO_MITIGASI, 2)
    langkah = random.sample(LANGKAH_LANJUT, 3)
    baris_risiko = "\n".join(
        f"  {i + 1}. {r.capitalize()} -> mitigasi: {m}"
        for i, (r, m) in enumerate(risiko)
    )
    baris_langkah = "\n".join(
        f"  {i + 1}. {l} (PIC: {kar['panggilan']}, tenggat: {_hari_kerja_berikut()})"
        for i, l in enumerate(langkah)
    )
    return (
        f"\nTINJAUAN TAMBAHAN HASIL PERBAIKAN\n"
        f"{GARIS_TIPIS}\n"
        f"Risiko & mitigasi:\n{baris_risiko}\n"
        f"\n"
        f"Langkah tindak lanjut:\n{baris_langkah}\n"
    )


# ---------------------------------------- distribusi tugas oleh Bu Sari

# Divisi yang personilnya dipinjam divisi lain sesuai arahan direksi.
# Karyawan tiga divisi ini tidak diberi tugas di divisinya sendiri.
DIVISI_PINJAMAN = ("Keuangan", "SDM", "Marketing")

# Urutan prioritas divisi tujuan penugasan silang.
PRIORITAS_TUJUAN = ("Desain", "Teknologi Informasi")

# Peta jabatan -> deskripsi tugas inti sesuai keahliannya.
TUGAS_PER_JABATAN = {
    "Direktur Utama": "menetapkan prioritas akhir dan menyetujui hasil kerja",
    "Manajer TI": "memecah kebutuhan menjadi daftar tugas teknis dan menetapkan tenggat",
    "Programmer Senior": "membangun bagian inti, memeriksa kode, dan menjaga kualitas",
    "Programmer Junior": "mengerjakan modul yang ditugaskan dan menulis dokumentasinya",
    "IT Support": "menyiapkan perangkat, akses, dan lingkungan kerja tim",
    "Kepala Divisi Desain": "menetapkan arah visual dan memeriksa hasil akhir tim",
    "Desainer Grafis": "mengerjakan aset visual utama sesuai kebutuhan",
    "Desainer UI/UX": "menyusun alur, wireframe, dan prototipe antarmuka",
    "Ilustrator": "membuat ilustrasi dan elemen visual pendukung",
    "Editor Video & Motion": "menyiapkan materi video dan motion bila dibutuhkan",
    "Petugas Keamanan": "mengawal akses tamu dan keamanan area selama pengerjaan",
}

# Penugasan silang tetap: personil Keuangan/SDM/Marketing membantu divisi
# lain dengan keahlian asalnya (utamakan Desain dan Teknologi Informasi).
PENUGASAN_SILANG = {
    "lina": ("Teknologi Informasi", "menyusun estimasi anggaran dan biaya proyek"),
    "tono": ("Teknologi Informasi", "membantu pengujian aplikasi dan mencatat hasil uji"),
    "agus": ("Teknologi Informasi", "menyiapkan dokumentasi dan panduan pemakaian"),
    "maya": ("Desain", "menata jadwal dan beban kerja tim desain"),
    "rina": ("Desain", "menyusun brief kebutuhan konten dan materi promosi"),
    "sinta": ("Desain", "menyiapkan teks caption dan copywriting materi"),
}

# Kata kunci perintah -> divisi inti yang dibutuhkan. Keuangan/SDM/Marketing
# sengaja tidak masuk daftar: personilnya selalu dipinjam divisi lain,
# sehingga divisinya sendiri bisa dilewati bila tidak dibutuhkan perintah.
KATA_KUNCI_DIVISI_INTI = [
    (("kode", "program", "script", "aplikasi", "fitur", "bug", "error", "sistem",
      "database", "server", "website", "backup", "jaringan", "wifi", "internet",
      "laptop", "komputer", "printer", "password", "sandi"), "Teknologi Informasi"),
    (("desain", "logo", "banner", "poster", "mockup", "ilustrasi", "maskot",
      "sketsa", "ui/ux", "ui ux", "wireframe", "prototipe", "branding",
      "moodboard", "video", "editing", "motion", "reel", "visual", "kreatif"), "Desain"),
    (("rapat", "meeting", "notulen", "undangan", "jadwal", "agenda", "surat",
      "arahan", "keputusan"), "Manajemen"),
    (("cctv", "patroli", "keamanan", "tamu"), "Keamanan"),
]


def _divisi_dibutuhkan(perintah):
    """Deteksi divisi inti yang dibutuhkan dari kata kunci perintah."""
    teks = perintah.lower()
    dibutuhkan = []
    for kata, divisi in KATA_KUNCI_DIVISI_INTI:
        if divisi in dibutuhkan:
            continue
        if any(k in teks for k in kata):
            dibutuhkan.append(divisi)
    if not dibutuhkan:
        dibutuhkan = ["Teknologi Informasi", "Desain"]
    return dibutuhkan


def gen_delegasi(kar, perintah):
    """Bu Sari membagikan tugas ke para karyawan sesuai keahlian, divisi,
    dan kebutuhan perintah. Divisi yang tidak dibutuhkan dilewati, dan
    personil Keuangan/SDM/Marketing dipinjam divisi lain (utama Desain/TI).
    """
    perlu = _divisi_dibutuhkan(perintah)
    tenggat = random.choice(
        ["hari ini pukul 16.00 WIB",
         "hari ini sebelum pukul 17.00 WIB",
         "besok pagi sebelum pukul 10.00 WIB"]
    )

    # Penugasan inti: karyawan divisi yang dibutuhkan, sesuai jabatannya.
    blok_divisi = []
    for divisi in perlu:
        anggota = [
            k for k in KARYAWAN
            if k["divisi"] == divisi and k["id"] != kar["id"]
        ]
        if not anggota:
            continue
        baris = [f" {divisi.upper()}:"]
        for nomor, a in enumerate(anggota, 1):
            tugas = TUGAS_PER_JABATAN.get(
                a["jabatan"], "mengerjakan bagian sesuai keahliannya"
            )
            baris.append(
                f"  {nomor}. {a['panggilan']} ({a['jabatan']}) -> {tugas}"
                f" | tenggat {tenggat}"
            )
        blok_divisi.append("\n".join(baris))

    # Penugasan silang: personil Keuangan/SDM/Marketing dipinjam divisi lain.
    baris_silang = []
    nomor = 1
    for k_id, (tujuan, tugas) in PENUGASAN_SILANG.items():
        a = karyawan_by_id(k_id)
        if a is None:
            continue
        baris_silang.append(
            f"  {nomor}. {a['panggilan']} ({a['jabatan']}) -> bantu {tujuan}:"
            f" {tugas} | tenggat {tenggat}"
        )
        nomor += 1

    # Divisi yang dilewati: tidak dibutuhkan dan tidak ada personilnya bekerja.
    terlibat = set(perlu) | set(PRIORITAS_TUJUAN) | {"Manajemen"}
    daftar_lewat = []
    for d in DIVISI_URUT:
        if d in terlibat:
            continue
        if d in DIVISI_PINJAMAN:
            daftar_lewat.append(
                f"  - {d}: dilewati, personil dipinjam divisi lain"
            )
        else:
            daftar_lewat.append(
                f"  - {d}: dilewati, tidak dibutuhkan perintah ini"
            )

    bagian_lewat = "\n".join(daftar_lewat) if daftar_lewat else "  (tidak ada)"
    bagian_inti = "\n\n".join(blok_divisi) if blok_divisi else "  (tidak ada)"
    return (
        f"DISTRIBUSI TUGAS HARIAN - PT. AI SENTOSA\n"
        f"{GARIS_SAMA}\n"
        f"Perintah    : {perintah.strip()[:70]}\n"
        f"Koordinator : {kar['panggilan']} ({kar['jabatan']})\n"
        f"Tanggal     : {_tanggal_baik(0)}\n"
        f"\n"
        f"Analisis kebutuhan: {', '.join(perlu)}\n"
        f"Divisi dilewati:\n"
        f"{bagian_lewat}\n"
        f"\n"
        f"PENUGASAN SESUAI KEAHLIAN DAN DIVISI\n"
        f"{GARIS_TIPIS}\n"
        f"{bagian_inti}\n"
        f"\n"
        f"PENUGASAN SILANG (KEUANGAN/SDM/MARKETING)\n"
        f"{GARIS_TIPIS}\n"
        f"Personil Keuangan, SDM, dan Marketing dipinjam divisi lain,\n"
        f"utamakan Desain dan Teknologi Informasi, sesuai arahan direksi.\n"
        f"\n"
        + "\n".join(baris_silang)
        + f"\n\n"
        f"Catatan: laporan progres dikumpulkan ke {kar['panggilan']}\n"
        f"sebelum pukul 16.30 WIB. Kendala dilaporkan segera, jangan menunggu\n"
        f"tenggat. Distribusi ini mengikuti keahlian, divisi, dan kebutuhan.\n"
    )


# ------------------------------------------------------------- router

# Daftar (kata kunci, generator). Urutan penting: yang lebih spesifik dulu.
KATA_KUNCI = [
    ("bagikan tugas", gen_delegasi),
    ("bagi tugas", gen_delegasi),
    ("bagikan pekerjaan", gen_delegasi),
    ("bagi pekerjaan", gen_delegasi),
    ("pembagian tugas", gen_delegasi),
    ("distribusikan", gen_delegasi),
    ("distribusi tugas", gen_delegasi),
    ("delegasikan", gen_delegasi),
    ("delegasi tugas", gen_delegasi),
    ("tugaskan ke karyawan", gen_delegasi),
    ("tugaskan ke tim", gen_delegasi),
    ("laporan keuangan", gen_laporan_keuangan),
    ("perbaiki komputer", gen_tiket_it),
    ("perbaiki laptop", gen_tiket_it),
    ("perbaiki printer", gen_tiket_it),
    ("komputer", gen_tiket_it),
    ("laptop", gen_tiket_it),
    ("printer", gen_tiket_it),
    ("password", gen_reset_password),
    ("sandi", gen_reset_password),
    ("wifi", gen_jaringan),
    ("jaringan", gen_jaringan),
    ("internet", gen_jaringan),
    ("bug", gen_bug),
    ("error", gen_bug),
    ("perbaiki", gen_bug),
    ("kode", gen_kode),
    ("program", gen_kode),
    ("script", gen_kode),
    ("aplikasi", gen_kode),
    ("fitur", gen_kode),
    ("wireframe", gen_ui_ux),
    ("ui/ux", gen_ui_ux),
    ("ui ux", gen_ui_ux),
    ("prototipe", gen_ui_ux),
    ("ilustrasi", gen_ilustrasi),
    ("maskot", gen_ilustrasi),
    ("sketsa", gen_ilustrasi),
    ("video", gen_video),
    ("editing", gen_video),
    ("motion", gen_video),
    ("reel", gen_video),
    ("branding", gen_branding),
    ("identitas visual", gen_branding),
    ("moodboard", gen_branding),
    ("desain", gen_desain),
    ("logo", gen_desain),
    ("banner", gen_desain),
    ("mockup", gen_desain),
    ("poster", gen_desain),
    ("notulen", gen_notulen),
    ("undangan", gen_undangan),
    ("rapat", gen_rapat),
    ("meeting", gen_rapat),
    ("jadwal", gen_rapat),
    ("anggaran", gen_anggaran),
    ("budget", gen_anggaran),
    ("faktur", gen_faktur),
    ("tagihan", gen_faktur),
    ("rekrut", gen_rekrutmen),
    ("kandidat", gen_rekrutmen),
    ("lamaran", gen_rekrutmen),
    ("absensi", gen_absensi),
    ("kehadiran", gen_absensi),
    ("kampanye", gen_kampanye),
    ("iklan", gen_kampanye),
    ("sosmed", gen_kampanye),
    ("instagram", gen_kampanye),
    ("konten", gen_konten),
    ("caption", gen_konten),
    ("penjualan", gen_penjualan),
    ("omzet", gen_penjualan),
    ("klien", gen_penjualan),
    ("cctv", gen_patroli),
    ("patroli", gen_patroli),
    ("keamanan", gen_patroli),
    ("tamu", gen_tamu),
    ("target", gen_target),
    ("laporan divisi", gen_laporan_divisi),
    ("koordinasi", gen_koordinasi),
    ("keputusan", gen_keputusan),
    ("strategi", gen_keputusan),
    ("arahan", gen_keputusan),
]

# Tugas bawaan jika tidak ada kata kunci yang cocok
BAWAAN_JABATAN = {
    "Direktur Utama": gen_keputusan,
    "Sekretaris Direksi": gen_delegasi,
    "Manajer TI": gen_laporan_divisi,
    "Programmer Senior": gen_kode,
    "Programmer Junior": gen_kode,
    "Desainer Grafis": gen_desain,
    "Kepala Divisi Desain": gen_branding,
    "Desainer UI/UX": gen_ui_ux,
    "Ilustrator": gen_ilustrasi,
    "Editor Video & Motion": gen_video,
    "IT Support": gen_tiket_it,
    "Manajer Keuangan": gen_laporan_keuangan,
    "Staf Keuangan": gen_faktur,
    "Manajer HRD": gen_rekrutmen,
    "Staf HRD": gen_absensi,
    "Manajer Marketing": gen_kampanye,
    "Staf Marketing": gen_konten,
    "Petugas Keamanan": gen_patroli,
}

# Kalimat pembuka dan penutup sesuai karakter
PEMBUKA_UMUM = [
    "Siap, langsung saya kerjakan sekarang.",
    "Baik, saya proses ya, mohon sebentar.",
    "Oke, saya tangani dari sini.",
    "Noted. Saya mulai sekarang dan lapor begitu selesai.",
    "Baik, ini pekerjaan saya. Sedang saya rapikan hasilnya.",
]
PEMBUKA_REVISI = [
    "Baik, saya perbaiki hasilnya sekarang.",
    "Siap, saya tinjau ulang dan sempurnakan hasilnya.",
    "Oke, saya rapikan bagian yang kurang lalu kirim versi terbaik.",
]
PEMBUKA_PERAN = {
    "Direktur Utama": ["Baik, mari kita eksekusi.", "Ini penting. Saya putuskan sekarang."],
    "Sekretaris Direksi": ["Baik, saya susun pembagian tugasnya sekarang.", "Siap, saya bagi tugas ke masing-masing divisi."],
    "Petugas Keamanan": ["Siap, saya cek keliling dulu.", "Dimengerti. Saya periksa sekarang."],
    "Programmer Senior": ["Oke, saya buka editor dulu.", "Baik, saya tulis kodenya."],
    "Kepala Divisi Desain": ["Baik, tim desain saya gerakkan sekarang.", "Siap. Saya tetapkan arah visualnya."],
    "Desainer UI/UX": ["Oke, saya buka kanvas dulu.", "Siap, saya mulai dari alur penggunanya."],
    "Ilustrator": ["Siap, saya ambil pensil digital dulu.", "Menarik. Saya mulai sketsanya sekarang."],
    "Editor Video & Motion": ["Oke, timeline saya siapkan.", "Siap, saya potong-potong materinya dulu."],
}
PENUTUP_UMUM = [
    "Selesai, silakan dicek ya.",
    "Hasilnya sudah siap, semoga sesuai harapan.",
    "Tugas selesai. Kalau ada revisi, tinggal bilang saja.",
    "Sudah saya rampungkan, silakan dipakai.",
    "Beres. Detail lengkap ada di laporan di atas.",
]


def buat_hasil_lokal(kar, perintah, revisi_ke=0, skor_lama=None):
    """Jalankan perintah dengan mesin lokal.

    Mengembalikan tuple (pembuka, hasil_kerja, penutup, skor_mutu).

    Setiap hasil kerja otomatis dilengkapi blok PENJAMINAN MUTU (skor,
    checklist pemeriksaan, status) sehingga kualitasnya terukur.

    revisi_ke > 0 berarti karyawan sedang MEMPERBAIKI hasil sebelumnya:
    hasilnya dibuka dengan catatan perbaikan (skor lama -> baru), ditambah
    tinjauan risiko & tindak lanjut, dan skor mutunya lebih tinggi.
    """
    teks = perintah.lower()
    generator = None
    for kata, gen in KATA_KUNCI:
        if kata in teks:
            generator = gen
            break
    if generator is None:
        generator = BAWAAN_JABATAN.get(kar["jabatan"], gen_tugas_umum)

    if revisi_ke > 0:
        pembuka = random.choice(PEMBUKA_REVISI)
        skor_baru = _skor_mutu(kar, tambah=6 + 2 * min(revisi_ke, 3))
        if not skor_lama or skor_lama <= 0:
            skor_lama = max(60, skor_baru - random.randint(6, 12))
        else:
            # Jamin skor revisi selalu lebih tinggi dari versi sebelumnya,
            # sampai nilai sempurna 100 (setelah itu tetap di nilai maksimal).
            skor_baru = max(skor_baru, min(100, skor_lama + random.randint(3, 7)))
        inti = generator(kar, perintah)
        hasil = (
            _blok_catatan_perbaikan(revisi_ke, skor_lama, skor_baru)
            + "\n"
            + inti
            + _blok_tinjauan_tambahan(kar)
            + _blok_penjaminan_mutu(kar, skor_baru, revisi_ke)
        )
        return pembuka, hasil, random.choice(PENUTUP_UMUM), skor_baru

    pembuka = random.choice(PEMBUKA_PERAN.get(kar["jabatan"], PEMBUKA_UMUM))
    skor = _skor_mutu(kar)
    inti = generator(kar, perintah)
    hasil = inti + _blok_penjaminan_mutu(kar, skor)
    return pembuka, hasil, random.choice(PENUTUP_UMUM), skor
