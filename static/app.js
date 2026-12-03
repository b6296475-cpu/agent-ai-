// Logika dashboard Kantor AI - PT. AI Sentosa
// Semua data diperbarui lewat polling /api/status adaptif (1-2,5 detik).

"use strict";

let data = null;          // hasil terakhir /api/status
let terpilih = null;      // id karyawan yang dipilih
let mengirim = false;

const LABEL_STATUS = {
  tersedia: "Tersedia",
  sibuk: "Sedang Bekerja",
  rapat: "Rapat",
  istirahat: "Istirahat",
};

const WARNA_AVATAR = [
  "#38bdf8", "#f472b6", "#a3e635", "#fbbf24", "#c084fc",
  "#34d399", "#fb923c", "#60a5fa", "#f87171", "#2dd4bf",
];

const $daftar = document.getElementById("daftar-karyawan");
const $obrolan = document.getElementById("obrolan");
const $kepalaObrolan = document.getElementById("kepala-obrolan");
const $areaPerintah = document.getElementById("area-perintah");
const $input = document.getElementById("input-perintah");
const $tombolKirim = document.getElementById("tombol-kirim");
const $log = document.getElementById("log");
const $statistik = document.getElementById("statistik");
const $chipMesin = document.getElementById("chip-mesin");
const $barisPesan = document.getElementById("baris-pesan");
const $pilihDivisi = document.getElementById("pilih-divisi");
const $inputParalel = document.getElementById("input-paralel");
const $tombolParalel = document.getElementById("tombol-paralel");
let divisiSudahDiisi = false;

function warnaAvatar(nama) {
  let jumlah = 0;
  for (const huruf of nama) jumlah += huruf.charCodeAt(0);
  return WARNA_AVATAR[jumlah % WARNA_AVATAR.length];
}

function inisial(nama) {
  const bagian = nama.trim().split(/\s+/);
  return ((bagian[0] || "?")[0] + (bagian[1] ? bagian[1][0] : "")).toUpperCase();
}

function cariTerpilih() {
  if (!data || !terpilih) return null;
  return data.karyawan.find((k) => k.id === terpilih) || null;
}

// ------------------------------------------------ pengambilan data

let timerStatus = null;

function jadwalkanStatus() {
  if (timerStatus) clearTimeout(timerStatus);
  const adaSibuk = data && data.karyawan.some((kar) => kar.status === "sibuk");
  timerStatus = setTimeout(muatStatus, adaSibuk ? 1000 : 2500);
}

async function muatStatus() {
  try {
    const balasan = await fetch("/api/status");
    data = await balasan.json();
    document.getElementById("chip-server").textContent = "Server aktif";
    isiPilihanDivisi();
    render();
  } catch (galat) {
    document.getElementById("chip-server").textContent = "Server terputus";
  }
  jadwalkanStatus();
}

function isiPilihanDivisi() {
  if (divisiSudahDiisi || !data) return;
  for (const kar of data.karyawan) {
    const sudah = Array.from($pilihDivisi.options).some((o) => o.value === kar.divisi);
    if (!sudah) {
      const opsi = document.createElement("option");
      opsi.value = kar.divisi;
      opsi.textContent = kar.divisi;
      $pilihDivisi.appendChild(opsi);
    }
  }
  divisiSudahDiisi = true;
}

async function kirimPerintah() {
  const teks = $input.value.trim();
  $barisPesan.textContent = "";
  if (!terpilih) {
    $barisPesan.textContent = "Pilih karyawan terlebih dahulu.";
    return;
  }
  if (!teks) return;

  mengirim = true;
  $tombolKirim.disabled = true;
  try {
    const balasan = await fetch("/api/perintah", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ karyawan_id: terpilih, teks }),
    });
    const isi = await balasan.json();
    if (!isi.ok) {
      $barisPesan.textContent = isi.pesan || "Perintah gagal dikirim.";
    } else {
      $input.value = "";
      await muatStatus();
    }
  } catch (galat) {
    $barisPesan.textContent = "Gagal menghubungi server.";
  } finally {
    mengirim = false;
    $tombolKirim.disabled = false;
    $input.focus();
  }
}

async function kirimParalel() {
  const teks = $inputParalel.value.trim();
  $barisPesan.textContent = "";
  if (!teks) {
    $barisPesan.textContent = "Tulis dulu perintah proyek paralelnya.";
    return;
  }

  $tombolParalel.disabled = true;
  try {
    const balasan = await fetch("/api/proyek-paralel", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ teks, divisi: $pilihDivisi.value }),
    });
    const isi = await balasan.json();
    if (!isi.ok) {
      $barisPesan.textContent = isi.pesan || "Proyek paralel gagal dimulai.";
    } else {
      $barisPesan.textContent = isi.pesan || "Proyek paralel dimulai.";
      $inputParalel.value = "";
      await muatStatus();
    }
  } catch (galat) {
    $barisPesan.textContent = "Gagal menghubungi server.";
  } finally {
    $tombolParalel.disabled = false;
    $inputParalel.focus();
  }
}

async function ubahStatus(id, aksi) {
  try {
    const balasan = await fetch(`/api/karyawan/${id}/status`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ aksi }),
    });
    const isi = await balasan.json();
    if (!isi.ok) $barisPesan.textContent = isi.pesan || "Aksi gagal.";
    await muatStatus();
  } catch (galat) {
    $barisPesan.textContent = "Gagal menghubungi server.";
  }
}

async function mintaPerbaikan(id) {
  // Minta karyawan memperbaiki hasil kerja terakhirnya (mode revisi).
  $barisPesan.textContent = "";
  try {
    const balasan = await fetch("/api/perbaiki", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ karyawan_id: id }),
    });
    const isi = await balasan.json();
    if (!isi.ok) {
      $barisPesan.textContent = isi.pesan || "Permintaan perbaikan gagal.";
    } else {
      const kar = data && data.karyawan.find((k) => k.id === id);
      $barisPesan.textContent = `${kar ? kar.panggilan : "Karyawan"} sedang memperbaiki hasil kerjanya (revisi v${isi.revisi}).`;
      await muatStatus();
    }
  } catch (galat) {
    $barisPesan.textContent = "Gagal menghubungi server.";
  }
}

// --------------------------------------------------- bagian render

function render() {
  renderMesin();
  renderKaryawan();
  renderKepalaObrolan();
  renderObrolan();
  renderLog();
  renderStatistik();
  bangunKantor3D();
  perbarui3D();
}

function renderMesin() {
  if (!data) return;
  $chipMesin.textContent = "Mesin: " + data.mesin.label;
}

function renderKaryawan() {
  if (!data) return;
  const kelompok = {};
  for (const kar of data.karyawan) {
    (kelompok[kar.divisi] = kelompok[kar.divisi] || []).push(kar);
  }
  const urutanDivisi = [];
  for (const kar of data.karyawan) {
    if (!urutanDivisi.includes(kar.divisi)) urutanDivisi.push(kar.divisi);
  }

  let html = "";
  for (const divisi of urutanDivisi) {
    html += `<div class="grup-divisi"><div class="nama-divisi">${divisi}</div>`;
    for (const kar of kelompok[divisi]) {
      const aktif = kar.id === terpilih ? " terpilih" : "";
      const sibuk = kar.status === "sibuk";
      const keahlian = escapeHtml("Keahlian: " + (kar.keahlian || []).join(", "));
      const blokProgres = sibuk
        ? `
            <div class="kerja-langsung">
              <div class="aktivitas">${escapeHtml(kar.aktivitas || "sedang bekerja")}</div>
              <div class="baris-progres">
                <div class="progres">
                  <div class="progres-isi" style="width:${kar.progres || 0}%"></div>
                </div>
                <span class="angka-progres">${kar.progres || 0}%</span>
              </div>
            </div>`
        : "";
      html += `
        <button class="kartu-karyawan${aktif}${sibuk ? " sibuk" : ""}" data-id="${kar.id}" title="${keahlian}">
          <div class="avatar" style="background:${warnaAvatar(kar.nama)}">${inisial(kar.nama)}</div>
          <div class="info-karyawan">
            <div class="nama">${kar.panggilan}</div>
            <div class="jabatan">${kar.jabatan}</div>
            ${blokProgres}
          </div>
          <span class="badan-status status-${kar.status}">${LABEL_STATUS[kar.status] || kar.status}</span>
        </button>`;
    }
    html += `</div>`;
  }
  $daftar.innerHTML = html;
  $daftar.querySelectorAll(".kartu-karyawan").forEach((tombol) => {
    tombol.addEventListener("click", () => {
      terpilih = tombol.dataset.id;
      $barisPesan.textContent = "";
      render();
      $input.focus();
    });
  });
}

function renderKepalaObrolan() {
  const kar = cariTerpilih();
  if (!kar) {
    $kepalaObrolan.innerHTML =
      `<div class="identitas"><span class="sub" style="font-size:13px">Belum ada karyawan dipilih</span></div>`;
    $areaPerintah.style.display = "none";
    return;
  }
  const tombol = kar.status === "istirahat"
    ? `<button class="tombol-kecil" id="tombol-kembali">Panggil Kembali</button>`
    : kar.status === "sibuk"
      ? ""
      : `<button class="tombol-kecil" id="tombol-istirahat">Kirim Istirahat</button>`;

  const infoMutu = kar.skor_mutu
    ? `<div class="sub sub-mutu">Skor mutu terakhir: ${kar.skor_mutu}/100${
        kar.revisi_ke ? ` - sudah diperbaiki ${kar.revisi_ke}x` : ""
      }</div>`
    : "";

  $kepalaObrolan.innerHTML = `
    <div class="identitas">
      <div class="avatar" style="background:${warnaAvatar(kar.nama)}">${inisial(kar.nama)}</div>
      <div>
        <div class="nama">${kar.nama} <span class="badan-status status-${kar.status}">${LABEL_STATUS[kar.status] || kar.status}</span></div>
        <div class="sub">${kar.jabatan} - ${kar.divisi} - ${kar.nip}</div>
        ${kar.tugas_saat_ini ? `<div class="sub">${kar.tugas_saat_ini}</div>` : ""}
        ${kar.status === "sibuk"
          ? `<div class="sub sub-progres">Progres ${kar.progres || 0}% - ${kar.aktivitas || "sedang bekerja"}</div>`
          : ""}
        ${infoMutu}
      </div>
    </div>
    <div class="aksi-status">${tombol}</div>`;

  const $ist = document.getElementById("tombol-istirahat");
  if ($ist) $ist.addEventListener("click", () => ubahStatus(kar.id, "istirahat"));
  const $kmbl = document.getElementById("tombol-kembali");
  if ($kmbl) $kmbl.addEventListener("click", () => ubahStatus(kar.id, "kembali"));

  $areaPerintah.style.display = "flex";
  $input.placeholder = `Tulis perintah untuk ${kar.panggilan}...`;
  $tombolKirim.disabled = kar.status === "sibuk";
}

function renderObrolan() {
  const kar = cariTerpilih();
  if (!kar) return;
  if (!kar.riwayat.length) {
    $obrolan.innerHTML = `
      <div class="kosong-obrolan">
        <p class="judul-kosong">${kar.panggilan} siap menerima perintah</p>
        <p>Tulis perintah kerja di bawah, contoh:</p>
        <p class="contoh">${contohPerintah(kar.jabatan)}</p>
      </div>`;
    return;
  }
  // Cari posisi hasil kerja terakhir untuk menaruh tombol Minta Perbaikan.
  let indeksHasilTerakhir = -1;
  kar.riwayat.forEach((pesan, i) => {
    if (pesan.peran === "karyawan" && pesan.hasil) indeksHasilTerakhir = i;
  });

  let html = "";
  kar.riwayat.forEach((pesan, i) => {
    if (pesan.peran === "anda") {
      html += `
        <div class="gelembung anda">
          <div class="label-pengirim">Anda - ${pesan.waktu}</div>
          ${escapeHtml(pesan.teks)}
        </div>`;
    } else {
      const labelSkor = pesan.skor
        ? ` <span class="label-skor">skor mutu ${pesan.skor}/100</span>`
        : "";
      const badgeRevisi = pesan.revisi
        ? `<span class="label-revisi">Perbaikan v${pesan.revisi}</span>`
        : "";
      const tombolPerbaiki = i === indeksHasilTerakhir && kar.status !== "sibuk"
        ? `<button class="tombol-perbaiki" data-id="${kar.id}" title="Minta karyawan memperbaiki hasil ini (maksimal 3 kali)">Minta Perbaikan Hasil</button>`
        : "";
      html += `
        <div class="gelembung karyawan">
          <div class="label-pengirim">${kar.panggilan} - ${pesan.waktu}${labelSkor} ${badgeRevisi}</div>
          ${pesan.teks ? escapeHtml(pesan.teks) : ""}
          ${pesan.hasil ? `<div class="hasil-kerja">${escapeHtml(pesan.hasil)}</div>` : ""}
          ${pesan.penutup ? escapeHtml(pesan.penutup) : ""}
          ${pesan.mesin ? `<div class="label-mesin">dikerjakan oleh: ${escapeHtml(pesan.mesin)}</div>` : ""}
          ${tombolPerbaiki}
        </div>`;
    }
  });
  $obrolan.innerHTML = html;
  const $tombolPerbaiki = $obrolan.querySelector(".tombol-perbaiki");
  if ($tombolPerbaiki) {
    $tombolPerbaiki.addEventListener("click", () =>
      mintaPerbaikan($tombolPerbaiki.dataset.id)
    );
  }
  $obrolan.scrollTop = $obrolan.scrollHeight;
}

function contohPerintah(jabatan) {
  const contoh = {
    "Direktur Utama": '"tentukan strategi kuartal depan"',
    "Sekretaris Direksi": '"bagikan tugas hari ini sesuai keahlian dan kebutuhan"',
    "Manajer TI": '"laporkan progres divisi TI"',
    "Programmer Senior": '"buat kode fungsi hitung diskon"',
    "Programmer Junior": '"perbaiki bug di laporan bulanan"',
    "Desainer Grafis": '"desain logo produk baru"',
    "Kepala Divisi Desain": '"susun panduan merek kantor"',
    "Desainer UI/UX": '"desain wireframe halaman checkout"',
    "Ilustrator": '"buat ilustrasi maskot kantor"',
    "Editor Video & Motion": '"edit video profil kantor 60 detik"',
    "IT Support": '"wifi di lantai satu lambat"',
    "Manajer Keuangan": '"buat laporan keuangan hari ini"',
    "Staf Keuangan": '"buat faktur untuk klien baru"',
    "Manajer HRD": '"rekrut kandidat programmer junior"',
    "Staf HRD": '"laporkan absensi hari ini"',
    "Manajer Marketing": '"susun kampanye instagram bulan depan"',
    "Staf Marketing": '"buat konten caption produk"',
    "Petugas Keamanan": '"lapor hasil patroli malam"',
  };
  return contoh[jabatan] || '"kerjakan tugas ini"';
}

function renderLog() {
  if (!data) return;
  const baris = data.log.slice().reverse();
  $log.innerHTML = baris
    .map(
      (item) =>
        `<li><span class="waktu-log">${item.waktu}</span>${escapeHtml(item.teks)}</li>`
    )
    .join("");
}

function renderStatistik() {
  if (!data) return;
  const s = data.statistik;
  $statistik.innerHTML = `
    <div><div class="angka">${data.karyawan.length}</div><div class="label-stat">Karyawan</div></div>
    <div><div class="angka">${s.tugas_selesai}</div><div class="label-stat">Tugas Selesai</div></div>
    <div><div class="angka">${s.perbaikan || 0}</div><div class="label-stat">Perbaikan</div></div>
    <div><div class="angka">${s.proyek_paralel || 0}</div><div class="label-stat">Proyek Paralel</div></div>`;
}

function escapeHtml(teks) {
  return String(teks)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

// ----------------------------------------------------------- mulai

$tombolKirim.addEventListener("click", kirimPerintah);
$input.addEventListener("keydown", (kejadian) => {
  if (kejadian.key === "Enter") kirimPerintah();
});

$tombolParalel.addEventListener("click", kirimParalel);
$inputParalel.addEventListener("keydown", (kejadian) => {
  if (kejadian.key === "Enter") kirimParalel();
});

muatStatus();

setInterval(() => {
  document.getElementById("jam").textContent = new Date().toLocaleTimeString("id-ID");
}, 1000);

// ================================================== TAMPILAN KANTOR 3D
// Denah kantor dimensi tiga: setiap karyawan punya meja kerja di zona
// divisinya masing-masing, dengan kartu melayang yang selalu menghadap
// kamera dan berisi status, aktivitas, serta progres kerja langsung.
// Dibangun murni dengan CSS 3D (tanpa pustaka eksternal) agar tetap
// berjalan tanpa internet.

const WARNA_DIVISI = {
  "Manajemen": "#c084fc",
  "Teknologi Informasi": "#38bdf8",
  "Desain": "#f472b6",
  "Keuangan": "#a3e635",
  "SDM": "#34d399",
  "Marketing": "#fbbf24",
  "Keamanan": "#fb923c",
};

// Singkatan divisi untuk watermark karpet tiap zona.
const SINGKATAN_DIVISI = {
  "Manajemen": "MNJ",
  "Teknologi Informasi": "TI",
  "Desain": "DSN",
  "Keuangan": "KEU",
  "SDM": "SDM",
  "Marketing": "MKT",
  "Keamanan": "KAM",
};

// Susunan sel denah 4x2: 7 divisi + 1 lobi.
const TATA_SEL = [
  "Manajemen", "Teknologi Informasi", "Desain", "Keamanan",
  "Keuangan", "SDM", "Marketing", "__lobi",
];

let modeTampilan = "dashboard";
let kantorTerbangun = false;
let sudutRot = -32;   // putaran lantai (derajat)
let sudutTilt = 58;   // kemiringan kamera (derajat)
// Denah utuh terlihat tanpa digulir; layar sempit (HP) mulai lebih kecil.
let skalaZum = window.innerWidth < 700 ? 0.42 : 0.68;
let jarakSeret = 0;

const $tampilan3d = document.getElementById("tampilan-3d");
const $panggung3d = document.getElementById("panggung-3d");
const $lantai3d = document.getElementById("lantai-3d");
const $barPilih3d = document.getElementById("bar-pilih-3d");

const batasiNilai = (nilai, terkecil, terbesar) =>
  Math.max(terkecil, Math.min(terbesar, nilai));

function terapkanSudut3d() {
  if (!$lantai3d) return;
  $lantai3d.style.setProperty("--rot", sudutRot.toFixed(1) + "deg");
  $lantai3d.style.setProperty("--tilt", sudutTilt.toFixed(1) + "deg");
  $lantai3d.style.setProperty("--zum", skalaZum.toFixed(3));
}

function gantiMode(mode) {
  modeTampilan = mode;
  const mode3d = mode === "3d";
  document.body.classList.toggle("mode-3d", mode3d);
  document.getElementById("tab-dashboard").classList.toggle("aktif", !mode3d);
  document.getElementById("tab-3d").classList.toggle("aktif", mode3d);
  if (mode3d) terapkanSudut3d();
  render();
}

// ------------------------------------------------- wajah karyawan 3D
// Tampilan unik tiap karyawan: warna kulit, model rambut, baju, dan
// aksesori berbeda, ditata sesuai jabatan dan kepribadiannya.
const TAMPILAN_3D = {
  budi:   { kulit: "#eec39a", rambut: "#2b2b2b", model: "r-cepak",       baju: "#1e3a5f", celana: "#1f2937", aksesori: ["a-dasi"],      tinggi: 1.06 },
  sari:   { kulit: "#f2cba5", rambut: "#4a2c1a", model: "r-kuncir",      baju: "#6d28d9", aksesori: ["a-tas"],                          tinggi: 0.98 },
  andi:   { kulit: "#e8b88a", rambut: "#1f2937", model: "r-cepak",       baju: "#2563eb", aksesori: ["a-kacamata", "a-dasi"],           tinggi: 1.03 },
  rizky:  { kulit: "#f0c8a0", rambut: "#111827", model: "r-lurus",       baju: "#0ea5e9", aksesori: ["a-headset"],                      tinggi: 1.0 },
  dewi:   { kulit: "#f3cfab", rambut: "#6b3410", model: "r-ikal",        baju: "#38bdf8", aksesori: [],                                 tinggi: 0.94 },
  joko:   { kulit: "#d9a06b", rambut: "#3b3b3b", model: "r-bergelombang",baju: "#0891b2", aksesori: ["a-tas"],                          tinggi: 1.0 },
  fajar:  { kulit: "#eec39a", rambut: "#2f2f2f", model: "r-ikal",        baju: "#ec4899", aksesori: ["a-kacamata"],                     tinggi: 0.99 },
  gita:   { kulit: "#f2cba5", rambut: "#3d2314", model: "r-kuncir",      baju: "#be185d", aksesori: ["a-dasi"],                         tinggi: 1.01 },
  raka:   { kulit: "#e8b88a", rambut: "#262626", model: "r-cepak",       baju: "#db2777", aksesori: ["a-kacamata"],                     tinggi: 0.97 },
  melati: { kulit: "#f3cfab", rambut: "#8a4b20", model: "r-panjang",     baju: "#f472b6", aksesori: [],                                 tinggi: 0.95 },
  danu:   { kulit: "#d19c6c", rambut: "#44403c", model: "r-bergelombang",baju: "#9d174d", aksesori: ["a-headset"],                      tinggi: 1.02 },
  lina:   { kulit: "#eec39a", rambut: "#2a1a10", model: "r-kuncir",      baju: "#65a30d", aksesori: ["a-kacamata"],                     tinggi: 0.99 },
  tono:   { kulit: "#e0ac7e", rambut: "#1f1f1f", model: "r-cepak",       baju: "#84cc16", aksesori: [],                                 tinggi: 1.0 },
  maya:   { kulit: "#f2cba5", rambut: "#40251a", model: "r-ikal",        baju: "#10b981", aksesori: ["a-dasi"],                         tinggi: 0.98 },
  agus:   { kulit: "#d9a06b", rambut: "#33261d", model: "r-lurus",       baju: "#34d399", aksesori: ["a-tas"],                          tinggi: 1.02 },
  rina:   { kulit: "#f0c8a0", rambut: "#7a2d1e", model: "r-panjang",     baju: "#f59e0b", aksesori: ["a-hp"],                           tinggi: 1.0 },
  sinta:  { kulit: "#f3cfab", rambut: "#5b3421", model: "r-kuncir",      baju: "#fbbf24", aksesori: ["a-hp"],                           tinggi: 0.95 },
  udan:   { kulit: "#d19c6c", rambut: "#191919", model: "r-cepak",       baju: "#ea580c", celana: "#27272a", aksesori: ["a-topi"],      tinggi: 1.05 },
};

function bangunKarakter3d(kar, warna) {
  const t = TAMPILAN_3D[kar.id] || {
    kulit: "#eec39a", rambut: "#2b2b2b", model: "r-cepak",
    baju: warna, aksesori: [], tinggi: 1,
  };
  const baju = t.baju || warna;
  const celana = t.celana || "#26344d";
  const aksesori = (t.aksesori || [])
    .map((a) => `<div class="k-aksesori ${a}"></div>`)
    .join("");
  return `
    <div class="kar3d ${t.model}"
         style="--kulit:${t.kulit};--rambut:${t.rambut};--baju:${baju};--celana:${celana};--tinggi:${t.tinggi || 1};--warna-divisi:${warna}"
         data-id="${kar.id}" title="${escapeHtml(kar.nama)} - ${escapeHtml(kar.jabatan)}">
      <div class="k-bayangan"></div>
      <div class="k-tubuh">
        <div class="k-arah">
          <div class="k-grafis">
            <div class="k-kaki kiri"></div>
            <div class="k-kaki kanan"></div>
            <div class="k-badan"></div>
            <div class="k-lengan kiri"></div>
            <div class="k-lengan kanan"></div>
            <div class="k-kepala"></div>
            <div class="k-rambut"></div>
            ${aksesori}
          </div>
        </div>
        <!-- gelembung dan label di luar k-arah agar tidak ikut tercermin saat
             karakter menghadap kiri (scaleX(-1)) -->
        <div class="k-bubble"></div>
        <div class="k-label">
          <span class="k-nama">${escapeHtml(kar.nama)}</span>
          <span class="k-role">${escapeHtml(kar.jabatan)}</span>
        </div>
      </div>
    </div>`;
}

function bangunMeja3d(kar, x, y, warna) {
  return `
    <div class="meja" data-id="${kar.id}" data-status="tersedia"
         style="left:${x}px;top:${y}px;--warna-divisi:${warna}">
      <div class="m-kesan"></div>
      <div class="m-atas"></div>
      <div class="m-depan"></div>
      <div class="m-samping"></div>
      <div class="m-layar"></div>
      <div class="m-kursi"></div>
      <div class="m-sandaran"></div>
      ${bangunKarakter3d(kar, warna)}
      <div class="m-kartu">
        <div class="mk-judul">
          <span class="mk-avatar" style="background:${warna}">${escapeHtml(inisial(kar.nama))}</span>
          <span class="mk-nama">${escapeHtml(kar.panggilan)}</span>
          <span class="mk-status">Tersedia</span>
        </div>
        <div class="mk-aktivitas">siap menerima perintah</div>
        <div class="mk-baris-progres">
          <div class="mk-progres"><div class="mk-progres-isi"></div></div>
          <span class="mk-persen">0%</span>
        </div>
      </div>
    </div>`;
}

function bangunKantor3D() {
  if (kantorTerbangun || !data || !$lantai3d) return;
  kantorTerbangun = true;

  const LANTAI_L = 1320;
  const LANTAI_T = 860;
  const KOLOM = 4;
  const BARIS = 2;
  const lebarSel = LANTAI_L / KOLOM;
  const tinggiSel = LANTAI_T / BARIS;

  const perDivisi = {};
  for (const kar of data.karyawan) {
    (perDivisi[kar.divisi] = perDivisi[kar.divisi] || []).push(kar);
  }

  let htmlZona = "";
  let htmlMeja = "";
  let htmlDekor = "";
  let htmlLampu = "";
  TATA_SEL.forEach((nama, indeks) => {
    const kiri = (indeks % KOLOM) * lebarSel;
    const atas = Math.floor(indeks / KOLOM) * tinggiSel;
    const zx = kiri + 12;
    const zy = atas + 12;
    const zw = lebarSel - 24;
    const zh = tinggiSel - 24;

    if (nama === "__lobi") {
      htmlZona += `
        <div class="zona-3d zona-lobi" style="left:${zx}px;top:${zy}px;width:${zw}px;height:${zh}px">
          <div class="zona-label lobi">Lobi &amp; Resepsionis</div>
          <div class="papan-logo"><span class="pl-teks">PT. AI SENTOSA</span><span class="pl-sub">Kantor Pusat</span></div>
          <div class="bangku-lobi"><div class="bl-atas"></div><div class="bl-depan"></div></div>
          <div class="karpet-lobi"></div>
          <div class="meja-rapat"><div class="mr-kaki"></div><div class="mr-atas"></div><div class="mr-kursi k1"></div><div class="mr-kursi k2"></div><div class="mr-kursi k3"></div><div class="mr-kursi k4"></div></div>
          <div class="sudut-kopi"><div class="sk-depan"></div><div class="sk-meja"></div><div class="sk-mesin"></div><div class="sk-cangkir c1"></div><div class="sk-cangkir c2"></div></div>
          <div class="pintu-masuk"><span>PINTU MASUK</span></div>
        </div>`;
      htmlLampu += `
        <div class="lampu-gantung" style="left:${zx + 153}px;top:${zy + 210}px;--warna-zona:#7dd3fc"><i class="lg-kabel"></i></div>`;
      // Titik rapat: empat kursi di sekeliling meja rapat bundar lobi.
      titikRapat = [
        { x: zx + 153, y: zy + 201 },
        { x: zx + 92, y: zy + 246 },
        { x: zx + 214, y: zy + 246 },
        { x: zx + 153, y: zy + 291 },
      ];
      // Titik santai: karpet, depan resepsionis, sudut kopi, tepi karpet.
      titikSantai = [
        { x: zx + 240, y: zy + 124 },
        { x: zx + 100, y: zy + 186 },
        { x: zx + 66, y: zy + 344 },
        { x: zx + 255, y: zy + 180 },
      ];
      return;
    }

    const warna = WARNA_DIVISI[nama] || "#94a3b8";
    const daftar = perDivisi[nama] || [];
    batasZona[nama] = {
      x0: kiri + 24,
      y0: atas + 250,
      x1: kiri + lebarSel - 24,
      y1: atas + tinggiSel - 40,
    };
    const singkatan = SINGKATAN_DIVISI[nama] || nama.slice(0, 3).toUpperCase();
    htmlZona += `
      <div class="zona-3d" style="left:${zx}px;top:${zy}px;width:${zw}px;height:${zh}px;--warna-zona:${warna};background:${warna}14;border-color:${warna}77">
        <div class="karpet-zona" style="--warna-zona:${warna}"><span>${singkatan}</span></div>
        <div class="zona-label" style="color:${warna};border-color:${warna}66">
          ${escapeHtml(nama)}<span class="zona-jumlah">${daftar.length} orang</span>
        </div>
      </div>`;
    htmlLampu += `
      <div class="lampu-gantung" style="left:${kiri + lebarSel / 2}px;top:${atas + tinggiSel / 2}px;--warna-zona:${warna}"><i class="lg-kabel"></i></div>`;

    daftar.forEach((kar, urut) => {
      const mx = kiri + 58 + (urut % 2) * 150;
      const my = atas + 96 + Math.floor(urut / 2) * 112;
      posisiMeja[kar.id] = { x: mx, y: my };
      htmlMeja += bangunMeja3d(kar, mx, my, warna);
    });
  });

  // Tanaman hias di celah antar zona dan sudut ruangan agar kantor
  // terasa hidup; koridor tengah menjadi jalan melintang utama.
  const posisiTanaman = [
    { x: 330, y: 40 }, { x: 660, y: 40 }, { x: 990, y: 40 },
    { x: 330, y: 826 }, { x: 660, y: 826 }, { x: 990, y: 826 },
    { x: 20, y: 300 }, { x: 20, y: 620 },
    { x: 1300, y: 300 }, { x: 1300, y: 620 },
    { x: 1030, y: 494 }, { x: 1280, y: 810 },
  ];
  for (const p of posisiTanaman) {
    htmlDekor += `
      <div class="tanaman" style="left:${p.x}px;top:${p.y}px">
        <div class="tn-bayangan"></div>
        <div class="tn-gambar"><div class="tn-pot"></div><div class="tn-daun d1"></div><div class="tn-daun d2"></div><div class="tn-daun d3"></div></div>
      </div>`;
  }
  htmlDekor += `<div class="koridor-3d"></div>`;

  $lantai3d.innerHTML = `
    <div class="dinding d-utara"></div>
    <div class="dinding d-selatan"></div>
    <div class="dinding d-timur"></div>
    <div class="dinding d-barat"></div>
    ${htmlZona}
    ${htmlMeja}
    ${htmlDekor}
    ${htmlLampu}`;

  // Kumpulkan elemen karakter dan siapkan keadaan perilaku awal:
  // semua berdiri di kursi masing-masing sebelum mulai bergerak bebas.
  for (const kar of data.karyawan) {
    karakterEl[kar.id] = $lantai3d.querySelector(`.kar3d[data-id="${kar.id}"]`);
    const m = posisiMeja[kar.id];
    if (!m) continue;
    const kursi = { x: m.x, y: m.y + 56 };
    negara3d[kar.id] = {
      pos: { ...kursi },
      anchor: m,
      target: { ...kursi },
      fase: "santai",
      faseTiba: "santai",
      tahan: 20,
      tahanTiba: 20,
      pasangan: null,
      sudahNgomong: false,
      bubbleHingga: 0,
      statusSinkron: "",
      kecepatan: 1,
      buru: false,
      rame: 0.14,
      profil: null,
      patroliUrut: 0,
    };
    gambarPosisi(kar.id);
  }
  jalurPatroli = [
    { x: 90, y: 90 },
    { x: 1230, y: 90 },
    { x: 1230, y: 770 },
    { x: 90, y: 770 },
  ];
  perbarui3D();
  mulaiMesinKarakter();
}

function perbarui3D() {
  if (!kantorTerbangun || !data || !$lantai3d) return;
  for (const kar of data.karyawan) {
    const meja = $lantai3d.querySelector(`.meja[data-id="${kar.id}"]`);
    if (!meja) continue;
    meja.dataset.status = kar.status;
    meja.classList.toggle("terpilih-3d", kar.id === terpilih);
    meja.querySelector(".mk-status").textContent =
      LABEL_STATUS[kar.status] || kar.status;
    const $akt = meja.querySelector(".mk-aktivitas");
    const $baris = meja.querySelector(".mk-baris-progres");
    if (kar.status === "sibuk") {
      $akt.textContent = kar.aktivitas || "sedang bekerja";
      $baris.style.display = "flex";
      meja.querySelector(".mk-progres-isi").style.width =
        (kar.progres || 0) + "%";
      meja.querySelector(".mk-persen").textContent = (kar.progres || 0) + "%";
    } else {
      $baris.style.display = "none";
      $akt.textContent =
        kar.status === "tersedia"
          ? "siap menerima perintah"
          : kar.status === "rapat"
            ? "sedang rapat"
            : "sedang istirahat";
    }
  }
  if ($barPilih3d) tampilkanBarPilih3d();
  sinkronKarakter3d();
}

function tampilkanBarPilih3d() {
  const kar = cariTerpilih();
  if (!kar || modeTampilan !== "3d") {
    $barPilih3d.style.display = "none";
    return;
  }
  $barPilih3d.style.display = "flex";
  $barPilih3d.innerHTML = `
    <span class="avatar" style="background:${warnaAvatar(kar.nama)}">${escapeHtml(inisial(kar.nama))}</span>
    <div class="bp-info">
      <div class="bp-nama">${escapeHtml(kar.nama)}</div>
      <div class="bp-sub">${escapeHtml(kar.jabatan)} - ${escapeHtml(kar.divisi)}</div>
      <div class="bp-sub bp-karakter">Karakter bebas: ${escapeHtml(kar.karakter || "standar")}</div>
    </div>
    <button id="tombol-beri-perintah-3d" class="tombol-kecil">Beri Perintah</button>
    <button id="tombol-batal-3d" class="tombol-kecil">Batal Pilih</button>`;
  document.getElementById("tombol-beri-perintah-3d").addEventListener("click", () => {
    gantiMode("dashboard");
    $input.focus();
  });
  document.getElementById("tombol-batal-3d").addEventListener("click", () => {
    terpilih = null;
    render();
  });
}

function pasangKontrol3d() {
  document.getElementById("tab-dashboard").addEventListener("click", () =>
    gantiMode("dashboard")
  );
  document.getElementById("tab-3d").addEventListener("click", () =>
    gantiMode("3d")
  );

  document.getElementById("btn-3d-putar-kiri").addEventListener("click", () => {
    sudutRot -= 15;
    terapkanSudut3d();
  });
  document.getElementById("btn-3d-putar-kanan").addEventListener("click", () => {
    sudutRot += 15;
    terapkanSudut3d();
  });
  document.getElementById("btn-3d-miring-naik").addEventListener("click", () => {
    sudutTilt = batasiNilai(sudutTilt + 8, 28, 84);
    terapkanSudut3d();
  });
  document.getElementById("btn-3d-miring-turun").addEventListener("click", () => {
    sudutTilt = batasiNilai(sudutTilt - 8, 28, 84);
    terapkanSudut3d();
  });
  document.getElementById("btn-3d-zum-plus").addEventListener("click", () => {
    skalaZum = batasiNilai(skalaZum * 1.18, 0.35, 2.2);
    terapkanSudut3d();
  });
  document.getElementById("btn-3d-zum-minus").addEventListener("click", () => {
    skalaZum = batasiNilai(skalaZum / 1.18, 0.35, 2.2);
    terapkanSudut3d();
  });
  document.getElementById("btn-3d-reset").addEventListener("click", () => {
    sudutRot = -32;
    sudutTilt = 58;
    skalaZum = 0.68;
    terapkanSudut3d();
  });

  const $btnAnimasi = document.getElementById("btn-3d-animasi");
  if ($btnAnimasi) {
    $btnAnimasi.addEventListener("click", () => {
      animasi3dAktif = !animasi3dAktif;
      $btnAnimasi.textContent = animasi3dAktif ? "Animasi: Hidup" : "Animasi: Mati";
    });
  }

  let seretAktif = false;
  let seretX = 0;
  let seretY = 0;
  // Dukungan layar sentuh (HP): satu jari memutar lantai, dua jari
  // untuk zum (pinch). Semua lewat Pointer Events, tanpa pustaka.
  const titikSentuh = new Map(); // pointerId -> {x, y}
  let jarakPinch = 0;

  const jarakDuaTitik = () => {
    const nilai = Array.from(titikSentuh.values());
    return nilai.length < 2
      ? 0
      : Math.hypot(nilai[0].x - nilai[1].x, nilai[0].y - nilai[1].y);
  };

  $panggung3d.addEventListener("pointerdown", (kejadian) => {
    titikSentuh.set(kejadian.pointerId, { x: kejadian.clientX, y: kejadian.clientY });
    if (titikSentuh.size > 1) {
      // Dua jari turun: hentikan putaran seret, masuk mode pinch zum.
      seretAktif = false;
      $panggung3d.classList.remove("menyeret");
      jarakPinch = jarakDuaTitik();
      return;
    }
    seretAktif = true;
    jarakSeret = 0;
    seretX = kejadian.clientX;
    seretY = kejadian.clientY;
    try {
      $panggung3d.setPointerCapture(kejadian.pointerId);
    } catch (galat) {
      /* abaikan */
    }
    $panggung3d.classList.add("menyeret");
  });
  $panggung3d.addEventListener("pointermove", (kejadian) => {
    if (titikSentuh.has(kejadian.pointerId)) {
      titikSentuh.set(kejadian.pointerId, { x: kejadian.clientX, y: kejadian.clientY });
    }
    if (titikSentuh.size >= 2) {
      // Pinch: besarkan/kecilkan mengikuti perubahan jarak dua jari.
      const jarakBaru = jarakDuaTitik();
      if (jarakPinch > 0 && jarakBaru > 0) {
        skalaZum = batasiNilai((skalaZum * jarakBaru) / jarakPinch, 0.35, 2.2);
        terapkanSudut3d();
      }
      jarakPinch = jarakBaru;
      return;
    }
    if (!seretAktif) return;
    const dx = kejadian.clientX - seretX;
    const dy = kejadian.clientY - seretY;
    seretX = kejadian.clientX;
    seretY = kejadian.clientY;
    jarakSeret += Math.abs(dx) + Math.abs(dy);
    sudutRot += dx * 0.3;
    sudutTilt = batasiNilai(sudutTilt - dy * 0.25, 28, 84);
    terapkanSudut3d();
  });
  const selesaiSeret = (kejadian) => {
    if (kejadian && typeof kejadian.pointerId === "number") {
      titikSentuh.delete(kejadian.pointerId);
    }
    if (titikSentuh.size < 2) jarakPinch = 0;
    seretAktif = false;
    $panggung3d.classList.remove("menyeret");
  };
  $panggung3d.addEventListener("pointerup", selesaiSeret);
  $panggung3d.addEventListener("pointercancel", selesaiSeret);

  $panggung3d.addEventListener("wheel", (kejadian) => {
    kejadian.preventDefault();
    skalaZum = batasiNilai(
      skalaZum * (kejadian.deltaY < 0 ? 1.12 : 1 / 1.12),
      0.35,
      2.2
    );
    terapkanSudut3d();
  }, { passive: false });

  // Klik meja -> pilih karyawan (diabaikan bila baru saja menyeret lantai).
  $lantai3d.addEventListener("click", (kejadian) => {
    const meja = kejadian.target.closest(".meja");
    if (!meja || jarakSeret > 8) return;
    terpilih = meja.dataset.id;
    render();
  });
}

// ================================================== KARAKTER BEBAS 3D
// Setiap karyawan digambarkan sebagai figur 3D kecil dengan karakter
// bebas: saat tidak diberi tugas mereka bergerak sendiri sesuai watak
// masing-masing (keliling, mengobrol dengan rekan, minum kopi di lobi,
// patroli keliling kantor, atau betah di meja). Watak datang dari
// field "karakter" di kantor/data_karyawan.py lewat /api/status.

const negara3d = {};      // id -> keadaan perilaku karakter
const karakterEl = {};    // id -> elemen .kar3d
let mesinKarakterAktif = false;
let animasi3dAktif = true;
let penunjukRapat = 0;
let batasZona = {};       // divisi -> kotak area jelajah
let posisiMeja = {};      // id -> titik meja di lantai
let titikRapat = [];      // sekitar bangku lobi
let titikSantai = [];     // karpet & resepsionis lobi
let jalurPatroli = [];    // rute patroli mengikuti dinding

const OMONGAN_3D = {
  budi: ["Ayo eksekusi cepat!", "Fokus ke hasil, tim.", "Keputusan jangan ditunda."],
  sari: ["Jadwal hari ini sudah rapi.", "Catatan lengkap selalu bawa.", "Cek dulu kebutuhan tiap divisi."],
  andi: ["Progres TI harus terukur.", "Tenggat itu nyata, ayo gerak.", "Hasil bicara lebih keras."],
  rizky: ["Kode bersih dulu, baru push.", "Jangan lupa unit test.", "Refactor kecil hari ini."],
  dewi: ["Wah, ada trik baru nih!", "Tulis dulu di catatanku.", "Boleh aku ikut belajar?"],
  fajar: ["Komposisinya belum pas...", "Aksen ini lebih heroik.", "Grid-nya harus rapi."],
  gita: ["Cek moodboard ini dulu.", "Visi visual kita konsisten ya.", "Tim desain, semangat!"],
  raka: ["Tombol ini harus gampang diklik.", "Data pengguna tak pernah bohong.", "Alurnya bisa lebih pendek."],
  melati: ["Maskotnya lucu banget kan?", "Sketsa dulu, warna menyusul.", "Ada cerita di tiap goresan."],
  danu: ["Transisi 24 frame pas.", "Santai, timing-nya kubereskan.", "Render dulu, kopi dulu."],
  joko: ["Coba restart dulu.", "Kabelnya kucek ulang.", "Wi-Fi lantai ini kuperbaiki ya."],
  lina: ["Angkanya harus balance.", "Budget-nya dicek dulu.", "Tidak ada biaya tak terencana."],
  tono: ["Faktur hari ini tuntas.", "Rekonsiliasi rapi selalu.", "Catat transaksi tepat hari."],
  maya: ["Disiplin ya, jam sembilan mulai.", "Kandidat barunya menjanjikan.", "Budaya kerja kita jaga."],
  agus: ["Kontraknya kusiapkan.", "Karyawan baru? Kubantu adaptasi.", "Absensi hari ini rapi."],
  rina: ["Kampanye ini harus naik daun!", "Target pasar muda lagi naik.", "Ide besar butuh eksekusi cepat."],
  sinta: ["Caption ini bikin berhenti scroll.", "DM klien sudah kubalas.", "Kontennya kuantar sore ini."],
  udan: ["Patroli area timur aman.", "Semua terkendali.", "CCTV aktif, kondisi aman."],
};

const OMONGAN_RAPAT = [
  "Ide bagus, kita coba!",
  "Setuju dari saya.",
  "Catat poin itu ya.",
  "Kita putuskan sekarang.",
];

// Ucapan saat tugas masuk (bergegas balik ke kursi) dan saat mulai bekerja.
const OMONGAN_TUGAS = [
  "Ada tugas! Kembali ke meja.",
  "Tugas masuk, langsung ke meja!",
  "Oke, kerja dulu - nanti lanjut keliling.",
];
const OMONGAN_MULAI_KERJA = [
  "Oke, dikerjakan sekarang!",
  "Siap, langsung fokus.",
  "Progres ini kukejar hari ini.",
];

// Profil perilaku dari watak: bobot pilihan aktivitas + kecepatan jalan
// + kecerewetan (rame). Kata kunci diurutkan dari yang paling khusus.
function profilKarakter(teks) {
  const t = (teks || "").toLowerCase();
  if (t.includes("patroli"))
    return { jalan: 0, obrol: 0, kopi: 0, meja: 0, patroli: true, kecepatan: 1.05, rame: 0.1 };
  if (t.includes("cepat") || t.includes("energik"))
    return { jalan: 5, obrol: 2, kopi: 1, meja: 1, kecepatan: 1.35, rame: 0.22 };
  if (t.includes("santai"))
    return { jalan: 2, obrol: 1, kopi: 3, meja: 3, kecepatan: 0.72, rame: 0.12 };
  if (t.includes("mengecek"))
    return { jalan: 5, obrol: 1, kopi: 0, meja: 2, kecepatan: 1.0, rame: 0.12 };
  if (t.includes("mengobrol") || t.includes("bergaul") || t.includes("menyapa") ||
      t.includes("ramah") || t.includes("bertanya") || t.includes("imaginatif"))
    return { jalan: 3, obrol: 4, kopi: 1, meja: 1, kecepatan: 1.0, rame: 0.26 };
  if (t.includes("keliling"))
    return { jalan: 5, obrol: 2, kopi: 1, meja: 1, kecepatan: 1.05, rame: 0.15 };
  if (t.includes("fokus") || t.includes("pendiam") || t.includes("teliti") ||
      t.includes("perfeksionis") || t.includes("betah") || t.includes("rajin") || t.includes("tepat"))
    return { jalan: 1, obrol: 1, kopi: 1, meja: 5, kecepatan: 0.9, rame: 0.08 };
  return { jalan: 3, obrol: 2, kopi: 1, meja: 2, kecepatan: 1.0, rame: 0.14 };
}

function pilihAcak(daftar) {
  return daftar.length
    ? daftar[Math.floor(Math.random() * daftar.length)]
    : null;
}

function bobotAcak(profil) {
  const entri = [
    ["jalan", profil.jalan],
    ["obrol", profil.obrol],
    ["kopi", profil.kopi],
    ["meja", profil.meja],
  ].filter((e) => e[1] > 0);
  let undi = Math.random() * entri.reduce((a, e) => a + e[1], 0);
  for (const [nama, bobot] of entri) {
    undi -= bobot;
    if (undi <= 0) return nama;
  }
  return "jalan";
}

function pasangKelasKarakter(id, fase) {
  const el = karakterEl[id];
  if (!el) return;
  el.classList.remove("jalan", "kerja", "ngobrol", "santai", "duduk");
  if (fase) el.classList.add(fase);
}

function gambarPosisi(id) {
  const n = negara3d[id];
  const el = karakterEl[id];
  if (!n || !el) return;
  el.style.left = (n.pos.x - n.anchor.x).toFixed(1) + "px";
  el.style.top = (n.pos.y - n.anchor.y).toFixed(1) + "px";
}

function tampilkanBubble(id, teks, durasi) {
  const el = karakterEl[id];
  if (!el || !teks) return;
  const b = el.querySelector(".k-bubble");
  if (!b) return;
  b.textContent = teks;
  b.classList.add("muncul");
  if (negara3d[id]) negara3d[id].bubbleHingga = Date.now() + (durasi || 3400);
}

function sembunyikanBubble(id) {
  const el = karakterEl[id];
  if (el) {
    const b = el.querySelector(".k-bubble");
    if (b) b.classList.remove("muncul");
  }
  if (negara3d[id]) negara3d[id].bubbleHingga = 0;
}

function lepasPasangan(id) {
  const n = negara3d[id];
  if (!n || !n.pasangan) return;
  const lain = negara3d[n.pasangan];
  if (lain && lain.pasangan === id) {
    lain.pasangan = null;
    lain.sudahNgomong = false;
  }
  n.pasangan = null;
  n.sudahNgomong = false;
}

function titikJalan(divisi) {
  const zon = batasZona[divisi];
  const pilihan = [];
  if (zon) {
    pilihan.push({
      x: zon.x0 + Math.random() * (zon.x1 - zon.x0),
      y: zon.y0 + Math.random() * (zon.y1 - zon.y0),
    });
  }
  if (titikSantai.length && Math.random() < 0.3) {
    pilihan.push(pilihAcak(titikSantai));
  }
  // koridor tengah antar zona
  pilihan.push({ x: 200 + Math.random() * 920, y: 640 + Math.random() * 180 });
  // koridor melintang di antara dua baris zona
  pilihan.push({ x: 140 + Math.random() * 1040, y: 428 + Math.random() * 36 });
  return pilihAcak(pilihan) || { x: 660, y: 700 };
}

function pilihPasangan(kar) {
  const kandidat = data.karyawan.filter(
    (k) =>
      k.id !== kar.id &&
      k.status === "tersedia" &&
      negara3d[k.id] &&
      !negara3d[k.id].pasangan &&
      negara3d[k.id].fase !== "jalan"
  );
  return kandidat.length ? pilihAcak(kandidat) : null;
}

// Pilih aktivitas bebas berikutnya sesuai watak karyawan.
function putuskanPerilaku(kar) {
  const n = negara3d[kar.id];
  if (!n) return;
  if (n.pasangan) return; // sedang mengobrol, biarkan selesai
  if (!n.profil) {
    n.profil = profilKarakter(kar.karakter);
    n.kecepatan = n.profil.kecepatan;
    n.rame = n.profil.rame;
  }

  // watak patroli: mengikuti rute mengelilingi kantor
  if (n.profil.patroli && jalurPatroli.length) {
    const urut = n.patroliUrut % jalurPatroli.length;
    n.patroliUrut = urut + 1;
    n.target = jalurPatroli[urut];
    n.fase = "jalan";
    n.faseTiba = "santai";
    n.tahanTiba = 6;
    pasangKelasKarakter(kar.id, "jalan");
    return;
  }

  const pilihan = bobotAcak(n.profil);

  if (pilihan === "obrol") {
    const rekan = pilihPasangan(kar);
    if (rekan) {
      const nr = negara3d[rekan.id];
      n.pasangan = rekan.id;
      nr.pasangan = kar.id;
      n.target = { x: nr.pos.x - 22, y: nr.pos.y + 10 };
      nr.target = { x: n.pos.x + 22, y: n.pos.y - 10 };
      n.fase = "jalan";
      n.faseTiba = "ngobrol";
      n.tahanTiba = 18;
      nr.fase = "jalan";
      nr.faseTiba = "ngobrol";
      nr.tahanTiba = 18;
      pasangKelasKarakter(kar.id, "jalan");
      pasangKelasKarakter(rekan.id, "jalan");
      return;
    }
    // tidak ada rekan kosong: lanjut jalan-jalan
  }

  if (pilihan === "kopi" && titikSantai.length) {
    n.target = { ...pilihAcak(titikSantai) };
    n.fase = "jalan";
    n.faseTiba = "santai";
    n.tahanTiba = 40 + Math.floor(Math.random() * 40);
    pasangKelasKarakter(kar.id, "jalan");
    return;
  }

  if (pilihan === "meja") {
    n.target = { x: n.anchor.x, y: n.anchor.y + 56 };
    n.fase = "jalan";
    n.faseTiba = "santai";
    n.tahanTiba = 40 + Math.floor(Math.random() * 50);
    pasangKelasKarakter(kar.id, "jalan");
    return;
  }

  // default: keliling di zonanya
  n.target = titikJalan(kar.divisi);
  n.fase = "jalan";
  n.faseTiba = "santai";
  n.tahanTiba = 25 + Math.floor(Math.random() * 45);
  pasangKelasKarakter(kar.id, "jalan");
}

// Matikan mode bergegas: kecepatan kembali ke watak normal.
function hentikanBuru(id) {
  const n = negara3d[id];
  if (!n) return;
  n.buru = false;
  n.kecepatan = n.profil ? n.profil.kecepatan : 1;
  const el = karakterEl[id];
  if (el) el.classList.remove("cepat");
}

// Karakter tiba di tujuan: pasang pose sesuai fase yang dijanjikan.
function tibaDiTarget(kar) {
  const n = negara3d[kar.id];
  if (!n) return;
  n.fase = n.faseTiba || "santai";
  pasangKelasKarakter(kar.id, n.fase);
  n.tahan = n.tahanTiba || 30;

  if (n.fase === "kerja") {
    // tiba di kursi: matikan mode bergegas dan mulai mengetik
    hentikanBuru(kar.id);
    if (Math.random() < 0.55) {
      tampilkanBubble(kar.id, pilihAcak(OMONGAN_MULAI_KERJA), 2600);
    }
    return;
  }

  if (n.fase === "ngobrol") {
    const nr = n.pasangan ? negara3d[n.pasangan] : null;
    if (nr && nr.fase === "ngobrol" && !n.sudahNgomong) {
      // keduanya sudah berhadapan: mulai percakapan
      tampilkanBubble(kar.id, pilihAcak(OMONGAN_3D[kar.id] || OMONGAN_RAPAT), 3800);
      tampilkanBubble(n.pasangan, pilihAcak(OMONGAN_3D[n.pasangan] || OMONGAN_RAPAT), 3800);
      n.tahan = 42;
      nr.tahan = 42;
      n.sudahNgomong = true;
      nr.sudahNgomong = true;
    } else if (!nr) {
      n.tahan = 20 + Math.floor(Math.random() * 20);
    }
  }

  if (n.fase === "duduk" && Math.random() < 0.5) {
    tampilkanBubble(kar.id, pilihAcak(OMONGAN_3D[kar.id] || OMONGAN_RAPAT), 3200);
  }
}

// Sinkronkan status kerja karyawan (dari /api/status) ke perilaku
// karakter: sibuk -> bergegas balik ke kursi lalu mengetik,
// rapat -> ke meja rapat lobi, istirahat -> duduk santai,
// tersedia -> perilaku bebas sesuai watak.
function sinkronKarakter3d() {
  if (!data || !kantorTerbangun) return;
  for (const kar of data.karyawan) {
    const n = negara3d[kar.id];
    if (!n || !karakterEl[kar.id]) continue;
    if (n.statusSinkron === kar.status) continue;
    n.statusSinkron = kar.status;
    sembunyikanBubble(kar.id);
    lepasPasangan(kar.id);
    n.profil = profilKarakter(kar.karakter);
    n.kecepatan = n.profil.kecepatan;
    n.rame = n.profil.rame;

    if (kar.status === "sibuk") {
      // Ada tugas: tinggalkan aktivitas bebas dan bergegas balik ke kursi.
      n.buru = true;
      n.kecepatan = Math.max(n.profil.kecepatan, 2.1);
      n.target = { x: n.anchor.x, y: n.anchor.y + 56 };
      n.fase = "jalan";
      n.faseTiba = "kerja";
      n.tahanTiba = 0;
      pasangKelasKarakter(kar.id, "jalan");
      if (karakterEl[kar.id]) karakterEl[kar.id].classList.add("cepat");
      tampilkanBubble(kar.id, pilihAcak(OMONGAN_TUGAS), 2400);
    } else if (kar.status === "rapat") {
      hentikanBuru(kar.id);
      n.target = { ...(titikRapat[penunjukRapat++ % Math.max(1, titikRapat.length)] || { x: 1150, y: 700 }) };
      n.fase = "jalan";
      n.faseTiba = "ngobrol";
      n.tahanTiba = 0;
      pasangKelasKarakter(kar.id, "jalan");
    } else if (kar.status === "istirahat") {
      hentikanBuru(kar.id);
      n.target = { ...(pilihAcak(titikSantai) || { x: 1240, y: 620 }) };
      n.fase = "jalan";
      n.faseTiba = "duduk";
      n.tahanTiba = 0;
      pasangKelasKarakter(kar.id, "jalan");
    } else {
      // tersedia: kembali ke perilaku bebas sesuai watak
      hentikanBuru(kar.id);
      putuskanPerilaku(kar);
    }
  }
}

// Satu langkah simulasi (dipanggil tiap 110 ms).
function langkahKarakter3d() {
  if (!animasi3dAktif || !kantorTerbangun || !data) return;
  const kini = Date.now();
  for (const kar of data.karyawan) {
    const n = negara3d[kar.id];
    const el = karakterEl[kar.id];
    if (!n || !el) continue;
    if (n.bubbleHingga && kini > n.bubbleHingga) sembunyikanBubble(kar.id);

    if (n.fase === "jalan") {
      const dx = n.target.x - n.pos.x;
      const dy = n.target.y - n.pos.y;
      const jarak = Math.hypot(dx, dy);
      const langkah = 7 * (n.kecepatan || 1);
      if (jarak <= langkah) {
        n.pos = { x: n.target.x, y: n.target.y };
        gambarPosisi(kar.id);
        tibaDiTarget(kar);
      } else {
        n.pos.x += (dx / jarak) * langkah;
        n.pos.y += (dy / jarak) * langkah;
        if (Math.abs(dx) > 3) el.classList.toggle("hadap-kiri", dx < 0);
        gambarPosisi(kar.id);
      }
      continue;
    }

    // fase diam: kerja / ngobrol / santai / duduk
    if (n.tahan > 0) n.tahan--;
    if (n.fase === "kerja") continue; // tetap bekerja sampai status berubah
    if (n.tahan <= 0) {
      lepasPasangan(kar.id);
      if (n.statusSinkron === "tersedia") putuskanPerilaku(kar);
      else n.tahan = 40; // rapat / istirahat tetap di tempat
      continue;
    }
    if (n.fase === "ngobrol" && !n.pasangan && Math.random() < 0.02) {
      tampilkanBubble(kar.id, pilihAcak(OMONGAN_RAPAT), 3000);
    }
    if (
      (n.fase === "santai" || n.fase === "duduk") &&
      Math.random() < (n.rame || 0.14) * 0.02
    ) {
      tampilkanBubble(kar.id, pilihAcak(OMONGAN_3D[kar.id] || OMONGAN_RAPAT), 3200);
    }
  }
}

function mulaiMesinKarakter() {
  if (mesinKarakterAktif) return;
  mesinKarakterAktif = true;
  // Catatan: mesin karakter selalu jalan agar karyawan tetap bergerak bebas.
  // Pengguna tetap bisa mematikan animasi manual lewat tombol "Animasi".
  setInterval(langkahKarakter3d, 110);
}

pasangKontrol3d();
