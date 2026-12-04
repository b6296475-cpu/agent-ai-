// Menu "Akun AI" - sambungkan karyawan ke akun AI (satu karyawan boleh
// punya beberapa akun). Berdiri sendiri: app.js tidak diubah. Hanya
// memakai fungsi bantu yang sudah ada di app.js (gantiMode, warnaAvatar,
// inisial). Kunci API tidak pernah dikirim balik oleh server; layar ini
// hanya menerima versi samaran (contoh "••••a1b2").

"use strict";

(function () {
  const $tab = document.getElementById("tab-akun");
  const $ringkas = document.getElementById("akun-ringkas");
  const $daftarKar = document.getElementById("akun-daftar-kar");
  const $detail = document.getElementById("akun-detail");
  if (!$tab || !$ringkas || !$daftarKar || !$detail) return;

  let karyawan = [];        // dari /api/status (sudah urut per divisi)
  let akun = {};            // {karyawan_id: [akun publik]}
  let penyedia = [];        // pilihan penyedia di formulir
  let batas = 10;           // maksimal akun per karyawan
  let dipilih = null;       // id karyawan yang sedang dibuka
  let form = null;          // null | {mode:"tambah"} | {mode:"ubah", id}
  let pesan = { teks: "", galat: false };
  let jsonTerakhir = "";
  let timer = null;
  const sedangTes = new Set();
  const hasilTes = {};      // id akun -> {ok, teks}

  const esc = (teks) =>
    String(teks)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");

  async function kirim(url, badan) {
    try {
      const balasan = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(badan || {}),
      });
      return await balasan.json();
    } catch (galat) {
      return { ok: false, pesan: "Gagal menghubungi server." };
    }
  }

  function setPesan(teks, galat) {
    pesan = { teks: teks || "", galat: !!galat };
    const el = document.getElementById("akun-pesan");
    if (el) {
      el.textContent = pesan.teks;
      el.classList.toggle("galat", pesan.galat);
    }
  }

  // ------------------------------------------------------ pengambilan data

  async function muat(termasukKaryawan, paksa) {
    try {
      if (termasukKaryawan || !karyawan.length) {
        const status = await (await fetch("/api/status")).json();
        karyawan = status.karyawan || [];
      }
      const isi = await (await fetch("/api/akun-ai")).json();
      const json = JSON.stringify(isi.akun || {});
      const berubah = json !== jsonTerakhir;
      jsonTerakhir = json;
      penyedia = isi.penyedia || [];
      batas = isi.batas || 10;
      akun = isi.akun || {};
      if (!dipilih && karyawan.length) dipilih = karyawan[0].id;
      if (berubah || termasukKaryawan || paksa) render();
    } catch (galat) {
      setPesan("Gagal memuat data akun AI.", true);
    }
  }

  // ---------------------------------------------------------------- render

  function render() {
    renderRingkas();
    renderDaftarKar();
    renderDetail();
  }

  function renderRingkas() {
    const jumlahAkun = Object.values(akun).reduce((n, d) => n + d.length, 0);
    const tersambung = karyawan.filter((k) =>
      (akun[k.id] || []).some((a) => a.aktif)
    ).length;
    $ringkas.innerHTML =
      `<span class="chip">${jumlahAkun} akun</span>` +
      `<span class="chip${tersambung ? " chip-hijau" : ""}">${tersambung} dari ${karyawan.length} karyawan tersambung</span>`;
  }

  function renderDaftarKar() {
    let html = "";
    let divisi = null;
    for (const k of karyawan) {
      if (k.divisi !== divisi) {
        divisi = k.divisi;
        html += `<div class="nama-divisi">${esc(divisi)}</div>`;
      }
      const n = (akun[k.id] || []).length;
      const terpilih = k.id === dipilih;
      html +=
        `<button type="button" class="akun-kar${terpilih ? " terpilih" : ""}" data-kar="${esc(k.id)}" aria-pressed="${terpilih}">` +
        `<div class="avatar" style="background:${warnaAvatar(k.nama)}">${esc(inisial(k.nama))}</div>` +
        `<div class="info-karyawan"><div class="nama">${esc(k.panggilan)}</div>` +
        `<div class="jabatan">${esc(k.jabatan)}</div></div>` +
        `<span class="akun-hitung${n ? " ada" : ""}">${n ? n + " akun" : "belum ada"}</span>` +
        `</button>`;
    }
    $daftarKar.innerHTML = html;
  }

  function simpanNilaiForm() {
    // Simpan isian formulir yang sedang terbuka agar tidak hilang saat
    // tampilan digambar ulang (misalnya setelah tes koneksi akun lain).
    const f = $detail.querySelector("form[data-form]");
    if (f && form) form.nilai = Object.fromEntries(new FormData(f));
  }

  function renderDetail() {
    simpanNilaiForm();
    const kar = karyawan.find((k) => k.id === dipilih);
    if (!kar) {
      $detail.innerHTML =
        '<div class="akun-kosong">Pilih karyawan di sebelah kiri.</div>';
      return;
    }
    const daftar = akun[kar.id] || [];
    const penuh = daftar.length >= batas;
    let html =
      `<div class="akun-detail-kepala">` +
      `<div class="avatar" style="background:${warnaAvatar(kar.nama)}">${esc(inisial(kar.nama))}</div>` +
      `<div class="info-karyawan"><div class="nama">${esc(kar.nama)}</div>` +
      `<div class="jabatan">${esc(kar.jabatan)} - ${esc(kar.divisi)}</div></div>` +
      `<button type="button" class="tombol-akun" data-aksi="tambah"${penuh ? " disabled" : ""}>+ Tambah Akun</button>` +
      `</div>` +
      `<div id="akun-pesan" class="akun-pesan${pesan.galat ? " galat" : ""}" role="status" aria-live="polite">${esc(pesan.teks)}</div>`;

    const formTambah = form && form.mode === "tambah";
    if (formTambah) html += formHtml(null);
    if (!daftar.length && !formTambah) {
      html += `<div class="akun-kosong">Belum ada akun. ${esc(kar.panggilan)} memakai mesin bawaan kantor.</div>`;
    }
    daftar.forEach((a, i) => {
      html +=
        form && form.mode === "ubah" && form.id === a.id
          ? formHtml(a)
          : kartuHtml(a, i + 1);
    });
    $detail.innerHTML = html;
  }

  function namaPenyedia(id) {
    const p = penyedia.find((x) => x.id === id);
    return p ? p.nama : id;
  }

  function kartuHtml(a, nomor) {
    const menguji = sedangTes.has(a.id);
    let status = "Belum diuji";
    let kelas = "";
    if (menguji) {
      status = "Menguji...";
    } else if (a.status === "ok") {
      status = "Tersambung";
      kelas = " ok";
    } else if (a.status === "gagal") {
      status = "Gagal";
      kelas = " gagal";
    }
    const tes = hasilTes[a.id];
    let html =
      `<article class="akun-kartu${a.utama ? " utama" : ""}${a.aktif ? "" : " mati"}" data-akun="${esc(a.id)}">` +
      `<div class="akun-baris-atas">` +
      `<div class="akun-nomor">${nomor}</div>` +
      `<div class="akun-info">` +
      `<div class="akun-nama">${esc(a.nama)}` +
      (a.utama ? `<span class="akun-lencana">UTAMA</span>` : "") +
      (a.aktif ? "" : `<span class="akun-lencana mati">NONAKTIF</span>`) +
      `</div>` +
      `<div class="akun-meta">${esc(namaPenyedia(a.penyedia))} - ${esc(a.model)} - ${esc(a.kunci_tampil)}</div>` +
      `</div>` +
      `<div class="akun-status${kelas}">${status}</div>` +
      `</div>` +
      `<div class="akun-statistik">Dipakai ${a.dipakai} kali - Gagal ${a.gagal} kali` +
      (a.terakhir ? ` - terakhir ${esc(a.terakhir)}` : "") +
      `</div>`;
    if (a.status === "gagal" && a.pesan) {
      html += `<div class="akun-galat-api" title="${esc(a.pesan)}">${esc(a.pesan)}</div>`;
    } else if (tes && tes.ok && a.status === "ok") {
      html += `<div class="akun-hasil-tes">${esc(tes.teks)}</div>`;
    }
    html +=
      `<div class="akun-aksi">` +
      `<button type="button" class="tombol-kecil" data-aksi="tes"${menguji ? " disabled" : ""}>Tes Koneksi</button>` +
      (a.utama
        ? ""
        : `<button type="button" class="tombol-kecil" data-aksi="utama">Jadikan Utama</button>`) +
      `<button type="button" class="tombol-kecil" data-aksi="aktif">${a.aktif ? "Nonaktifkan" : "Aktifkan"}</button>` +
      `<button type="button" class="tombol-kecil" data-aksi="ubah">Ubah</button>` +
      `<button type="button" class="tombol-kecil bahaya" data-aksi="hapus">Hapus</button>` +
      `</div></article>`;
    return html;
  }

  function formHtml(a) {
    const awal = penyedia[0] || { id: "kustom", api_base: "", model: "" };
    const nilai =
      (form && form.nilai) ||
      (a
        ? { nama: a.nama, penyedia: a.penyedia, api_base: a.api_base, model: a.model, api_key: "" }
        : { nama: "", penyedia: awal.id, api_base: awal.api_base, model: awal.model, api_key: "" });
    const opsi = penyedia
      .map(
        (p) =>
          `<option value="${esc(p.id)}"${p.id === nilai.penyedia ? " selected" : ""}>${esc(p.nama)}</option>`
      )
      .join("");
    return (
      `<form class="akun-form" data-form="${a ? "ubah" : "tambah"}" autocomplete="off" novalidate>` +
      `<div class="judul-form">${a ? "Ubah Akun" : "Tambah Akun"}</div>` +
      `<label>Nama akun<input name="nama" maxlength="40" value="${esc(nilai.nama)}" placeholder="Contoh: Akun Kerja 1"></label>` +
      `<label>Penyedia<select name="penyedia">${opsi}</select></label>` +
      `<label class="penuh">Alamat API<input name="api_base" value="${esc(nilai.api_base)}" placeholder="https://api.contoh.com/v1" inputmode="url"></label>` +
      `<label>Model<input name="model" value="${esc(nilai.model)}" placeholder="nama model"></label>` +
      `<label>Kunci API<input name="api_key" type="password" autocomplete="new-password" value="${esc(nilai.api_key || "")}" placeholder="${a ? "Kosongkan = pakai kunci lama (" + esc(a.kunci_tampil) + ")" : "Tempel kunci API"}"></label>` +
      `<div class="baris-tombol">` +
      `<button type="submit" class="tombol-akun">Simpan</button>` +
      `<button type="button" class="tombol-kecil" data-aksi="batal">Batal</button>` +
      `<div class="galat-form" role="alert"></div>` +
      `</div></form>`
    );
  }

  // ---------------------------------------------------------------- aksi

  async function jalankanAksi(aksi, akunId) {
    const kar = karyawan.find((k) => k.id === dipilih);
    const cari = () => (akun[dipilih] || []).find((a) => a.id === akunId);

    if (aksi === "tambah") {
      form = { mode: "tambah" };
      setPesan("", false);
      renderDetail();
      const kolom = $detail.querySelector('input[name="nama"]');
      if (kolom) kolom.focus();
    } else if (aksi === "batal") {
      form = null;
      renderDetail();
    } else if (aksi === "ubah") {
      form = { mode: "ubah", id: akunId };
      setPesan("", false);
      renderDetail();
    } else if (aksi === "hapus") {
      const a = cari();
      if (!a) return;
      if (!window.confirm(`Hapus akun "${a.nama}" dari ${kar ? kar.panggilan : "karyawan ini"}?`)) return;
      const res = await kirim(`/api/akun-ai/${akunId}/hapus`);
      if (form && form.id === akunId) form = null;
      setPesan(res.ok ? "Akun dihapus." : res.pesan, !res.ok);
      await muat(false, true);
    } else if (aksi === "utama") {
      const res = await kirim(`/api/akun-ai/${akunId}/utama`);
      setPesan(res.ok ? "Akun dijadikan utama." : res.pesan, !res.ok);
      await muat(false, true);
    } else if (aksi === "aktif") {
      const a = cari();
      if (!a) return;
      const res = await kirim(`/api/akun-ai/${akunId}/aktif`, { aktif: !a.aktif });
      setPesan(res.ok ? (a.aktif ? "Akun dinonaktifkan." : "Akun diaktifkan.") : res.pesan, !res.ok);
      await muat(false, true);
    } else if (aksi === "tes") {
      sedangTes.add(akunId);
      setPesan("", false);
      renderDetail();
      const res = await kirim(`/api/akun-ai/${akunId}/tes`);
      sedangTes.delete(akunId);
      if (res.ok) {
        hasilTes[akunId] = { ok: res.tersambung, teks: res.pesan };
        setPesan(res.tersambung ? "Koneksi berhasil." : "Koneksi gagal.", !res.tersambung);
      } else {
        setPesan(res.pesan, true);
      }
      await muat(false, true);
    }
  }

  async function simpanForm(f) {
    const nilai = Object.fromEntries(new FormData(f));
    const tombol = f.querySelector('button[type="submit"]');
    const $galat = f.querySelector(".galat-form");
    const tambah = form && form.mode === "tambah";
    tombol.disabled = true;
    $galat.textContent = "";
    const res = tambah
      ? await kirim("/api/akun-ai", { ...nilai, karyawan_id: dipilih })
      : await kirim(`/api/akun-ai/${form.id}/ubah`, nilai);
    if (!res.ok) {
      $galat.textContent = res.pesan || "Gagal menyimpan akun.";
      tombol.disabled = false;
      return;
    }
    form = null;
    setPesan(tambah ? "Akun ditambahkan." : "Akun diperbarui.", false);
    await muat(false, true);
  }

  // ------------------------------------------------------------ kejadian

  $daftarKar.addEventListener("click", (kejadian) => {
    const tombol = kejadian.target.closest("[data-kar]");
    if (!tombol || tombol.dataset.kar === dipilih) return;
    dipilih = tombol.dataset.kar;
    form = null;
    setPesan("", false);
    renderDaftarKar();
    renderDetail();
    // Layar sempit (HP): detail ada di bawah daftar, gulirkan ke sana.
    if (window.innerWidth <= 1000) {
      $detail.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  });

  $detail.addEventListener("click", (kejadian) => {
    const tombol = kejadian.target.closest("[data-aksi]");
    if (!tombol || tombol.disabled) return;
    const kartu = tombol.closest("[data-akun]");
    jalankanAksi(tombol.dataset.aksi, kartu ? kartu.dataset.akun : null);
  });

  $detail.addEventListener("submit", (kejadian) => {
    const f = kejadian.target.closest("form[data-form]");
    if (!f) return;
    kejadian.preventDefault();
    simpanForm(f);
  });

  $detail.addEventListener("change", (kejadian) => {
    // Ganti penyedia -> isi otomatis alamat API & model bawaannya.
    if (!kejadian.target.matches('select[name="penyedia"]')) return;
    const f = kejadian.target.closest("form");
    const p = penyedia.find((x) => x.id === kejadian.target.value);
    if (!f || !p || p.id === "kustom") return;
    f.elements["api_base"].value = p.api_base;
    f.elements["model"].value = p.model;
  });

  $detail.addEventListener("keydown", (kejadian) => {
    if (kejadian.key === "Escape" && form) {
      form = null;
      renderDetail();
    }
  });

  // --------------------------------------------------- buka / tutup menu

  function buka() {
    // gantiMode("dashboard") mematikan mode 3D; layar dashboard lalu
    // disembunyikan oleh kelas mode-akun (lihat style-akun.css).
    if (typeof gantiMode === "function") gantiMode("dashboard");
    document.body.classList.add("mode-akun");
    document.getElementById("tab-dashboard").classList.remove("aktif");
    document.getElementById("tab-3d").classList.remove("aktif");
    $tab.classList.add("aktif");
    muat(true);
    if (!timer) {
      timer = setInterval(() => {
        if (!form && !sedangTes.size) muat(false);
      }, 5000);
    }
  }

  function tutup() {
    document.body.classList.remove("mode-akun");
    $tab.classList.remove("aktif");
    if (timer) {
      clearInterval(timer);
      timer = null;
    }
  }

  $tab.addEventListener("click", buka);
  document.getElementById("tab-dashboard").addEventListener("click", tutup);
  document.getElementById("tab-3d").addEventListener("click", tutup);
})();
