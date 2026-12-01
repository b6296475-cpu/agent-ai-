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

// Susunan sel denah 4x2: 7 divisi + 1 lobi.
const TATA_SEL = [
  "Manajemen", "Teknologi Informasi", "Desain", "Keamanan",
  "Keuangan", "SDM", "Marketing", "__lobi",
];

let modeTampilan = "dashboard";
let kantorTerbangun = false;
let sudutRot = -32;   // putaran lantai (derajat)
let sudutTilt = 58;   // kemiringan kamera (derajat)
let skalaZum = 0.68;  // denah utuh terlihat tanpa digulir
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
          <div class="bangku-lobi"><div class="bl-atas"></div><div class="bl-depan"></div></div>
          <div class="karpet-lobi"></div>
        </div>`;
      return;
    }

    const warna = WARNA_DIVISI[nama] || "#94a3b8";
    const daftar = perDivisi[nama] || [];
    htmlZona += `
      <div class="zona-3d" style="left:${zx}px;top:${zy}px;width:${zw}px;height:${zh}px;background:${warna}12;border-color:${warna}44">
        <div class="zona-label" style="color:${warna};border-color:${warna}66">
          ${escapeHtml(nama)}<span class="zona-jumlah">${daftar.length} orang</span>
        </div>
      </div>`;

    daftar.forEach((kar, urut) => {
      const mx = kiri + 58 + (urut % 2) * 150;
      const my = atas + 96 + Math.floor(urut / 2) * 112;
      htmlMeja += bangunMeja3d(kar, mx, my, warna);
    });
  });

  $lantai3d.innerHTML = `
    <div class="dinding d-utara"></div>
    <div class="dinding d-selatan"></div>
    <div class="dinding d-timur"></div>
    <div class="dinding d-barat"></div>
    ${htmlZona}
    ${htmlMeja}`;
  perbarui3D();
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
    skalaZum = batasiNilai(skalaZum * 1.18, 0.55, 2.2);
    terapkanSudut3d();
  });
  document.getElementById("btn-3d-zum-minus").addEventListener("click", () => {
    skalaZum = batasiNilai(skalaZum / 1.18, 0.55, 2.2);
    terapkanSudut3d();
  });
  document.getElementById("btn-3d-reset").addEventListener("click", () => {
    sudutRot = -32;
    sudutTilt = 58;
    skalaZum = 0.68;
    terapkanSudut3d();
  });

  let seretAktif = false;
  let seretX = 0;
  let seretY = 0;

  $panggung3d.addEventListener("pointerdown", (kejadian) => {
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
  const selesaiSeret = () => {
    seretAktif = false;
    $panggung3d.classList.remove("menyeret");
  };
  $panggung3d.addEventListener("pointerup", selesaiSeret);
  $panggung3d.addEventListener("pointercancel", selesaiSeret);

  $panggung3d.addEventListener("wheel", (kejadian) => {
    kejadian.preventDefault();
    skalaZum = batasiNilai(
      skalaZum * (kejadian.deltaY < 0 ? 1.12 : 1 / 1.12),
      0.55,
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

pasangKontrol3d();
