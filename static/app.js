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
