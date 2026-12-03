"""Uji label nama + role di tiap karakter - Kantor AI (PT. AI Sentosa).

Cara pakai:
    1. Hidupkan server dulu (start_kantor_ai.bat, atau: python main.py).
    2. python scripts/uji_label.py           -> uji http://127.0.0.1:5000
       python scripts/uji_label.py http://URL -> uji alamat lain

Memeriksa rantai lengkap papan nama & jabatan yang mengambang di atas
kepala tiap karakter di tab Kantor 3D:
  a. /api/status  -> data nama + jabatan tersedia untuk 18 karyawan;
  b. static/app.js -> tiap karakter dirender dengan blok label k-label
     berisi k-nama (nama) dan k-role (jabatan), warna mengikuti divisi;
  c. static/style.css + style-3d.css + style-karakter.css -> aturan
     .k-label / .k-nama / .k-role ada (billboard selalu menghadap kamera);
  d. templates/dashboard.html -> tab Kantor 3D terpasang.

Hanya pakai pustaka standar Python, keluar 0 bila semua lulus.
"""

import json
import re
import sys
import urllib.request

BASIS = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000").rstrip("/")

hasil_uji = []


def cek(nama, lulus, rincian=""):
    hasil_uji.append((nama, bool(lulus), rincian))
    tanda = "LULUS " if lulus else "GAGAL "
    print(f"  [{tanda}] {nama}" + (f" - {rincian}" if rincian else ""))


def unduh(jalur):
    with urllib.request.urlopen(BASIS + jalur, timeout=15) as balasan:
        return balasan.read().decode("utf-8")


print("=" * 60)
print(f"UJI LABEL NAMA + ROLE TIAP KARAKTER - target: {BASIS}")
print("=" * 60)

# a) Data karyawan dari API
status = json.loads(unduh("/api/status"))
karyawan = status.get("karyawan", [])
ids_api = [kar["id"] for kar in karyawan]
label_lengkap = all(kar.get("nama") and kar.get("jabatan") for kar in karyawan)
cek(f"/api/status: 18 karyawan semua punya nama + jabatan",
    len(karyawan) == 18 and label_lengkap, f"jumlah {len(karyawan)}")
contoh = next((k for k in karyawan if k["id"] == "budi"), {})
cek("contoh label: nama='Budi Santoso', role='Direktur Utama'",
    contoh.get("nama") == "Budi Santoso" and contoh.get("jabatan") == "Direktur Utama",
    f"{contoh.get('nama')} / {contoh.get('jabatan')}")

app_js = unduh("/static/app.js")
# CSS dibagi tiga file agar ringan dimuat; aturan 3D tersebar di tiga file ini
style_css = "\n".join([
    unduh("/static/style.css"),
    unduh("/static/style-3d.css"),
    unduh("/static/style-karakter.css"),
])
html = unduh("/")

# b) app.js: template label k-label + k-nama + k-role untuk tiap karakter
ada_template = ('<div class="k-label">' in app_js
                and '<span class="k-nama">' in app_js
                and '<span class="k-role">' in app_js)
cek("app.js: tiap karakter dirender dengan blok k-label (k-nama + k-role)",
    ada_template)
blok_label = re.search(
    r"<div class=\"k-label\">.*?<span class=\"k-nama\">\$\{escapeHtml\(kar\.nama\)\}</span>"
    r".*?<span class=\"k-role\">\$\{escapeHtml\(kar\.jabatan\)\}</span>",
    app_js, re.S)
cek("app.js: label terisi dari field nama & jabatan karyawan", bool(blok_label))
label_di_luar_arah = ('<!-- gelembung dan label di luar k-arah' in app_js
                      and app_js.index('<div class="k-label">')
                      > app_js.index('<div class="k-arah">'))
cek("app.js: label di luar k-arah agar tidak ikut tercermin/miring",
    bool(label_di_luar_arah))

# Blok TAMPILAN_3D: pastikan SETIAP id karyawan punya definisi tampilan
blok = re.search(r"const TAMPILAN_3D = \{(.*?)\n\};", app_js, re.S)
keys = set(re.findall(r"^\s{2}(\w+):\s*\{", blok.group(1), re.M)) if blok else set()
hilang = [i for i in ids_api if i not in keys]
cek("TAMPILAN_3D: definisi tampilan ada untuk semua 18 karakter",
    bool(blok) and not hilang,
    f"{len(keys)} definisi" + (f", hilang: {hilang}" if hilang else ""))

# c) css gabungan (style.css + style-3d.css + style-karakter.css):
#    aturan billboard label
ada_css = (".k-label {" in style_css
           and ".k-label .k-nama {" in style_css
           and ".k-label .k-role {" in style_css)
cek("css gabungan: aturan .k-label + .k-nama + .k-role tersedia", ada_css)
ada_billboard = ("rotateZ(calc(var(--rot" in style_css
                 and "rotateX(calc(var(--tilt" in style_css)
cek("css gabungan: label selalu menghadap kamera (counter-rotasi billboard)",
    ada_billboard)
ada_warna = "color-mix(in srgb, var(--warna-divisi" in style_css
cek("css gabungan: warna label mengikuti warna divisi", ada_warna)

# d) dashboard.html: tab Kantor 3D
cek("dashboard.html: tab Kantor 3D terpasang",
    'id="tab-3d"' in html and "Denah Kantor 3D" in html)
cek("dashboard.html: petunjuk menyebut papan nama & jabatan",
    "papan nama" in html)

# ------------------------------------------------------------- ringkasan
gagal = [h for h in hasil_uji if not h[1]]
print("-" * 60)
print(f"HASIL: {len(hasil_uji) - len(gagal)} lulus, {len(gagal)} gagal "
      f"dari {len(hasil_uji)} pemeriksaan")
for nama, _, rincian in gagal:
    print(f"  GAGAL: {nama} {rincian}")
sys.exit(1 if gagal else 0)
