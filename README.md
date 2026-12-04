# Kantor AI - PT. AI Sentosa

Program Python yang membuka **kantor virtual berisi 18 karyawan AI** di
dashboard web. Anda berperan sebagai atasan: pilih karyawan mana pun,
tulis perintah dalam Bahasa Indonesia (contoh: *"Rizky, perbaiki bug di
halaman laporan"*), dan karyawan itu langsung mengerjakan serta
melaporkan hasil kerjanya di layar.

Butuh banyak orang bekerja sekaligus? Tulis satu perintah di bar
**Kerja Paralel** dan **seluruh 18 karyawan mengerjakannya serentak** -
setiap karyawan berjalan di thread sendiri, satu perintah untuk satu divisi
juga bisa lewat dropdown pilihan divisi.

Dibuat dengan Python murni + Flask, tanpa database, tanpa konfigurasi
rumit. Cukup klik **`start_kantor_ai.bat`** di Windows dan kantornya hidup.

## Fitur

- **18 karyawan AI** dalam 7 divisi (Manajemen, TI, **Desain**, Keuangan,
  SDM, Marketing, Keamanan), masing-masing punya jabatan, kepribadian,
  dan keahlian sendiri. Divisi Desain diisi Bu Gita (Kepala Divisi),
  Fajar (Desainer Grafis), Raka (UI/UX), Melati (Ilustrator), dan
  Danu (Editor Video & Motion).
- **Asisten interaktif**: kirim perintah bebas ke karyawan pilihan Anda.
  Perintah dipahami lewat kata kunci Bahasa Indonesia (rapat, bug, logo,
  anggaran, absensi, kampanye, komputer rusak, wifi, CCTV, wireframe,
  ilustrasi, video, branding, dan banyak lagi).
- **Distribusi tugas otomatis oleh Bu Sari**: minta Bu Sari membagikan
  tugas (contoh: *"bagikan tugas hari ini"*) dan ia menganalisis kebutuhan
  perintah, menugaskan tiap karyawan sesuai keahlian/divisinya, melewatkan
  divisi yang tidak dibutuhkan, serta meminjamkan personil Keuangan, SDM,
  dan Marketing ke divisi lain (utama Desain dan Teknologi Informasi).
- **Keahlian pemimpin teknis Bu Sari**: keahlian Bu Sari diperluas mengacu
  daftar kepemimpinan teknologi di GitHub (kuchin/awesome-cto,
  charlax/engineering-management,
  engineering-management/awesome-engineering-management): manajemen proyek
  agile (scrum/kanban), penyusunan roadmap produk, prioritisasi backlog,
  delegasi tugas lintas divisi, mentoring dan evaluasi kinerja, wawancara
  rekrutmen teknis, serta komunikasi pemangku kepentingan.
- **Proyek paralel**: satu perintah untuk SEMUA karyawan (atau satu divisi)
  sekaligus; setiap karyawan mengerjakan di thread sendiri sehingga
  benar-benar serentak, lengkap dengan penghitung proyek paralel.
- **Penjaminan mutu hasil kerja**: setiap hasil kerja otomatis dilengkapi
  blok **PENJAMINAN MUTU** di bagian akhirnya: checklist pemeriksaan
  (kesesuaian perintah, kelengkapan struktur, cek angka & data, format
  dan ejaan), **skor mutu 60-100 dengan grade A-D** (standar naik sesuai
  senioritas jabatan dan jumlah keahlian), nama pemeriksa (self-review),
  dan status SIAP DIPAKAI / PERLU REVIEW KOORDINATOR.
- **Minta Perbaikan Hasil (revisi)**: tidak puas dengan hasil kerja?
  Klik tombol **Minta Perbaikan Hasil** di bawah hasil terakhir dan
  karyawan mengerjakan ulang perintahnya dalam mode perbaikan: hasil baru
  dibuka **CATATAN PERBAIKAN** (skor lama -> baru, daftar yang ditingkatkan),
  ditambah tinjauan risiko & mitigasi serta langkah tindak lanjut dengan
  PIC dan tenggat, dan skor mutunya pasti naik. Maksimal 3 kali perbaikan
  per hasil; jumlah perbaikan tampil di statistik dan di kepala obrolan.
- **Kartu karyawan 3D + progres langsung**: kartu karyawan punya efek 3D
  (miring saat kursor menyentuh, avatar melayang, keahlian muncul di
  tooltip). Saat karyawan bekerja, kartunya menyala kuning dengan avatar
  berdenyut, menampilkan aktivitas yang sedang dilakukan (menganalisis
  perintah -> menyusun rencana -> mengerjakan -> memeriksa -> merapikan
  laporan) dan **persentase progres yang naik** sampai tugas selesai.
- **Denah Kantor 3D (tab Kantor 3D)**: kantor utuh dalam tampilan tiga
  dimensi berisi tempat kerja setiap karyawan. Tiap karyawan punya meja,
  monitor, dan kursi di zona divisinya (Manajemen, TI, Desain, Keuangan,
  SDM, Marketing, Keamanan, plus lobi & resepsionis). Di atas setiap meja
  melayang kartu yang selalu menghadap kamera berisi nama, status,
  **aktivitas yang sedang dikerjakan, dan persentase progres secara
  langsung**; meja yang sedang dipakai menyala kuning berdenyut dan
  layar monitornya ikut menyala. Setiap karakter juga membawa **papan
  nama & jabatan** yang mengambang di atas kepalanya dan selalu menghadap
  kamera. Lantai bisa **diseret untuk diputar**, digulir untuk zum, atau
  diatur lewat tombol Putar / Miring / Zum / Reset. Klik meja karyawan
  untuk memilihnya, lalu tombol **Beri Perintah** membawa Anda kembali
  ke dashboard dengan karyawan itu sudah terpilih. Dibangun murni CSS 3D
  tanpa pustaka eksternal sehingga tetap berjalan tanpa internet.
- **Akses dari HP (Cloudflare Tunnel)**: jalankan `MULAI-SERVER-HP.bat`
  dan kantornya bisa dibuka dari ponsel lewat internet. Server dan
  seluruh mesin AI tetap bekerja di PC; HP hanya membuka dashboard dan
  mengirim perintah. Di layar sentuh: satu jari memutar denah 3D, dua
  jari untuk zum (pinch). Alamatnya otomatis tersimpan di
  `url-tunnel.txt` dan bisa dipanggil ulang lewat `ALAMAT-HP.bat`.
  Matikan semuanya lewat `HENTIKAN-SERVER-HP.bat`. Panduan lengkap:
  `PANDUAN-AKSES-HP.txt`.
- **Dashboard web realtime**: daftar karyawan + status (tersedia / sedang
  bekerja / istirahat), ruang obrolan per karyawan, dan log aktivitas kantor
  yang terus bergerak.
- **Mesin AI hibrida**:
  - Tanpa API key -> **Simulasi Lokal** (template pekerjaan, langsung jalan,
    tanpa internet).
  - Ada API key di `.env` -> otomatis pakai **API LLM kompatibel OpenAI**;
    bila API gagal, kantor tetap berjalan dengan mundur ke simulasi lokal.
- **Akun AI per karyawan (tab Akun AI)**: sambungkan tiap karyawan ke satu
  atau lebih akun AI (OpenAI, Gemini, Claude, DeepSeek, Groq, OpenRouter,
  atau penyedia kompatibel OpenAI lain). Urutan akun = prioritas: akun
  paling atas (UTAMA) dipakai lebih dulu; bila gagal, otomatis pindah ke
  akun aktif berikutnya; bila semua gagal (atau karyawan belum punya akun),
  karyawan memakai mesin bawaan kantor sehingga kerjanya tidak pernah
  berhenti. Kunci API disimpan di `akun_ai.json` di PC tempat program
  berjalan dan TIDAK pernah dikirim balik ke browser - dashboard hanya
  menerima versi samaran (contoh: "••••a1b2"). Ada tombol Tes Koneksi,
  Jadikan Utama, Nonaktifkan, Ubah, Hapus, serta statistik pemakaian dan
  kegagalan tiap akun (maksimal 10 akun per karyawan).
- **Arsip hasil kerja otomatis (folder output/)**: setiap tugas yang
  selesai (tugas biasa, perbaikan, maupun proyek paralel) otomatis
  disalin menjadi berkas teks di `output/<id-karyawan>/` di PC tempat
  program berjalan. Perbaikan diberi akhiran `_perbaikan-v1`, `-v2`, dst.
- **Pengelolaan tim sederhana**: kirim karyawan istirahat, panggil kembali,
  dan pantau statistik tugas selesai.

## Cara Menjalankan

### Windows (paling mudah)

1. Pasang Python 3.9+ dari [python.org](https://www.python.org/downloads/)
   dan centang **Add Python to PATH** saat instalasi.
2. Klik dua kali **`start_kantor_ai.bat`**.
3. Browser akan membuka dashboard otomatis di
   [http://127.0.0.1:5000](http://127.0.0.1:5000).

File `.bat` otomatis membuat virtual environment, memasang dependensi,
lalu menjalankan server. Lain kali cukup klik dua kali lagi.

### Windows + akses dari HP (Cloudflare Tunnel)

Ingin kantornya dibuka juga dari HP? Pakai launcher khusus:

1. Klik dua kali **`MULAI-SERVER-HP.bat`** di PC.
2. Tunggu alamat seperti `https://xxx-yyy.trycloudflare.com` muncul -
   alamat itu juga otomatis tersimpan di `url-tunnel.txt`.
3. Buka alamat tersebut di browser HP (PC dan HP perlu internet).

Server dan seluruh mesin AI tetap bekerja di PC; HP hanya mengirim
perintah dan melihat hasil. Untuk mematikan semuanya, klik dua kali
**`HENTIKAN-SERVER-HP.bat`**. Detail lengkap ada di
`PANDUAN-AKSES-HP.txt`. Catatan: alamat tunnel gratis berubah setiap
kali dijalankan ulang dan belum ada kata sandi - jangan sebarkan
alamatnya ke orang lain.

### Linux / Mac

```bash
bash jalankan.sh
```

### Manual (semua sistem)

```bash
python -m venv .venv
.venv/Scripts/activate        # Windows  (di Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
python main.py
```

## Mengaktifkan Mesin AI Sungguhan (opsional)

1. Salin `.env.example` menjadi `.env`.
2. Isi `KANTOR_AI_API_KEY` dengan API key Anda (bisa OpenAI atau penyedia
   apa pun yang kompatibel OpenAI).
3. Sesuaikan `KANTOR_AI_API_BASE` dan `KANTOR_AI_MODEL` bila perlu.
4. Jalankan ulang program. Label mesin di pojok kanan atas dashboard akan
   berubah dari "Simulasi Lokal" menjadi nama API/model.

Tanpa `.env`, program tetap berjalan penuh dengan simulasi lokal.

## Menyambungkan Akun AI ke Karyawan (opsional)

Selain mesin bawaan kantor, tiap karyawan bisa diberi akun AI miliknya
sendiri lewat tab **Akun AI**:

1. Buka tab **Akun AI** di bagian atas dashboard, lalu pilih karyawan.
2. Klik **+ Tambah Akun**, pilih penyedia (OpenAI, Gemini, Claude,
   DeepSeek, Groq, OpenRouter, atau Kustom), tempel kunci API Anda, lalu
   Simpan. Alamat API dan nama model otomatis terisi sesuai penyedia dan
   tetap bisa diubah bebas.
3. Klik **Tes Koneksi** untuk memastikan akun benar-benar tersambung.
4. Urutan akun = prioritas. Akun paling atas (bertanda UTAMA) dipakai
   lebih dulu; bila gagal, otomatis pindah ke akun berikutnya; bila semua
   gagal, karyawan kembali memakai mesin bawaan kantor.

Kunci API tersimpan di berkas `akun_ai.json` di PC tempat program
berjalan (otomatis diabaikan git) dan tidak pernah dikirim kembali ke
browser dalam bentuk utuh.

## Contoh Perintah

| Pilih karyawan | Contoh perintah |
| --- | --- |
| Pak Budi (Direktur) | "tentukan strategi kuartal depan" |
| Bu Sari (Sekretaris) | "bagikan tugas hari ini sesuai keahlian dan kebutuhan" |
| Rizky (Programmer) | "buat kode fungsi hitung diskon" |
| Dewi (Programmer) | "perbaiki bug di laporan bulanan" |
| Fajar (Desainer) | "desain logo untuk produk baru" |
| Bu Gita (Kepala Desain) | "susun panduan merek kantor" |
| Raka (UI/UX) | "desain wireframe halaman checkout" |
| Melati (Ilustrator) | "buat ilustrasi maskot kantor" |
| Danu (Editor Video) | "edit video profil kantor 60 detik" |
| Bu Lina (Keuangan) | "buat laporan keuangan hari ini" |
| Tono (Keuangan) | "buat faktur untuk klien baru" |
| Bu Maya (HRD) | "rekrut kandidat programmer junior" |
| Agus (HRD) | "laporkan absensi hari ini" |
| Bu Rina (Marketing) | "susun kampanye instagram bulan depan" |
| Sinta (Marketing) | "buat konten caption produk" |
| Joko (IT Support) | "wifi di lantai satu lambat" |
| Pak Udan (Keamanan) | "lapor hasil patroli malam" |

## Struktur Project

```
kantor-ai/
  main.py                  titik masuk program (server + buka browser)
  start_kantor_ai.bat      launcher Windows (klik dua kali untuk mulai)
  MULAI-SERVER-HP.bat      launcher Windows + tunnel Cloudflare (akses HP)
  HENTIKAN-SERVER-HP.bat   mematikan server + tunnel akses HP
  ALAMAT-HP.bat            menampilkan alamat HP terakhir
  PANDUAN-AKSES-HP.txt     panduan akses kantor dari HP
  jalankan.sh              launcher Linux/Mac
  requirements.txt         dependensi (hanya Flask)
  .env.example             contoh konfigurasi API
  kantor/
    data_karyawan.py       data 18 karyawan AI + kepribadian
    pelaksana.py           generator hasil kerja (simulasi lokal)
    mesin_ai.py            mesin hibrida: lokal / API LLM + akun AI karyawan
                           + fallback
    server.py              server Flask + API dashboard
    akun_ai.py             akun AI milik tiap karyawan (multi-akun berurutan,
                           kunci disimpan lokal di akun_ai.json)
    hasil_berkas.py        arsip hasil kerja ke folder output/
  templates/
    dashboard.html         halaman dashboard
  static/
    style.css              tampilan dashboard (tema Aurora Glass)
    style-3d.css           denah kantor 3D (panggung, lantai, dinding,
                           zona divisi, dekorasi lobi)
    style-karakter.css     meja karyawan, kartu status, figur karakter,
                           papan nama (k-label) & pose animasi
    style-akun.css         tampilan menu Akun AI
    app.js                 logika realtime (polling status, kirim perintah,
                           denah kantor 3D)
    akun-ai.js             logika menu Akun AI (tambah/ubah/tes koneksi)
  output/
    BACA-SAYA.txt          penjelasan folder arsip hasil kerja (berkas hasil
                           kerja otomatis dibuat di sini saat karyawan bekerja)
  scripts/
    uji_api.py             uji menyeluruh API kantor (server harus hidup)
    uji_label.py           uji papan nama & jabatan tiap karakter 3D
```

Skrip pengujian ada di folder `scripts/` (jalankan setelah server hidup;
cukup Python standar, tanpa dependensi tambahan): `uji_label.py`
memeriksa papan nama & jabatan (nama + role) di tiap karakter 3D
beserta datanya, sedangkan `uji_api.py` menguji API kantor menyeluruh
(status, perintah, perbaikan hasil, kerja paralel, istirahat/kembali,
penanganan salah input). Contoh: `python scripts/uji_label.py` lalu
`python scripts/uji_api.py`.

## API Internal (untuk pengembangan lanjutan)

| Rute | Metode | Fungsi |
| --- | --- | --- |
| `/` | GET | halaman dashboard |
| `/api/status` | GET | kondisi kantor (karyawan, log, statistik, mesin) |
| `/api/perintah` | POST | beri perintah `{ "karyawan_id": "...", "teks": "..." }` |
| `/api/perbaiki` | POST | minta perbaikan hasil terakhir: `{ "karyawan_id": "..." }` (maksimal 3 revisi) |
| `/api/proyek-paralel` | POST | satu perintah untuk banyak karyawan paralel: `{ "teks": "...", "divisi": "Desain" }` (divisi opsional) |
| `/api/karyawan/<id>/status` | POST | `{ "aksi": "istirahat" }` atau `{ "aksi": "kembali" }` |
| `/api/akun-ai` | GET | daftar akun AI per karyawan + pilihan penyedia |
| `/api/akun-ai` | POST | tambah akun: `{ "karyawan_id": "...", "penyedia": "openai", "api_key": "...", "model": "...", "api_base": "..." }` |
| `/api/akun-ai/<id>/ubah` | POST | ubah nama/penyedia/alamat/model (kunci kosong = pakai kunci lama) |
| `/api/akun-ai/<id>/hapus` | POST | hapus akun |
| `/api/akun-ai/<id>/utama` | POST | jadikan akun paling atas (prioritas utama) |
| `/api/akun-ai/<id>/aktif` | POST | aktifkan/nonaktifkan: `{ "aktif": false }` |
| `/api/akun-ai/<id>/tes` | POST | tes koneksi akun ke penyedianya |
