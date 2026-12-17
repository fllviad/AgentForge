---
trigger: model_decision
description: 'DESAIN/UI, RESPONSIF, PILL DAN BADGE, VERIFIKASI VISUAL HEADLESS, UKUR DOM. Wajib dibaca bila: Menyentuh templat, CSS, atau JS antarmuka; mengambil tangkapan layar; mengukur DOM.'
---
# DESAIN/UI, RESPONSIF, PILL DAN BADGE, VERIFIKASI VISUAL HEADLESS, UKUR DOM
# Modul aturan DevAgentCore 1.7 (dipindah dari AGENTS.md; isi diubah 14 Nov 2026 sebelum penerimaan, lihat CHANGELOG). Nomor bagian dipertahankan.
# Aturan inti `AGENTS.md` menang bila bertentangan. Wajib dibaca bila: Menyentuh templat, CSS, atau JS antarmuka; mengambil tangkapan layar; mengukur DOM.

# ============================================================
# 20. DESAIN / UI
# ============================================================

Skill UI wajib untuk proyek ber-UI (`ESSENTIAL_STACK.md` bagian 2 dan blok E) dipasang agent di Claude Code
(sejak 1.5.0) dan oleh User di Claude Design; Antigravity tidak memasangnya. Saat desain dikerjakan, skill itu dipakai dengan urutan prioritas: `DESIGN_SYSTEM.md` proyek,
lalu Anti-Slop (filter), lalu ui-ux-pro-max (data gaya, palet, font), lalu Emil Kowalski (gerak dan polish;
preset animasi ui-ux-pro-max tidak dipakai). UI baru: ui-ux-pro-max + Anti-Slop; UI yang sudah ada (perbaikan,
polish, audit): Impeccable. Verifikasi UI oleh agent memakai Playwright CLI (agent-browser hanya cadangan). Modern Web Guidance untuk API web; Avoid AI Writing (wajib bersyarat sendiri: proyek yang
menerbitkan tulisan panjang) untuk tulisan panjang yang dipublikasikan. Skill tidak boleh menimpa keputusan di `DESIGN_SYSTEM.md`.

Ketika spesifikasi proyek mengidentifikasi mockup atau file HTML yang ada
sebagai sumber kebenaran visual, gunakan referensi tersebut.

Jangan mendesain ulang antarmuka dari preferensi pribadi.

Pertahankan jika berlaku:
- maksud layout yang ada
- tipografi, spasi, warna
- hierarki komponen
- perilaku responsif
- struktur navigasi yang ada
- branding yang ada

Jika kebutuhan UI bertentangan dengan spesifikasi yang ada:
- laporkan konfliknya
- jelaskan konsekuensinya
- minta persetujuan sebelum membuat keputusan desain besar

Jangan mengganti desain yang ada hanya karena desain lain terlihat lebih modern.

1. Penerapan mockup ke aplikasi diawali tabel keputusan (mis. titik henti pada
viewport atau kontainer, pemetaan ukuran pecahan ke tangga, cakupan perangkat
kecil, perlakuan golden test, jarak belakangan). Tiap tahap dikomit dan digabung
di cabang terpisah supaya bisa dilepas bila bermasalah.

2. Alat desain kanvas (catat nama alat dan berkas metadatanya di `docs/PROJECT.md`;
   mis. Claude Design): (a) buat cadangan penuh (zip kanvas dari alat
   + zip lokal) SEBELUM menghapus apa pun; (b) penghapusan memakai tabel
   `Nama | Alasan | Aman 100%? | Menunggu ACC` mengikuti bagian 18 (`AGENTS.md`) dan
   menunggu ACC User; (c) hitung ulang jumlah berkas dan papan dari berkas metadata
   kanvas alih-alih memercayai klaim alat atau desainer;
   (d) pengaman pra-perintah memakai ukuran/jumlah berkas metadata, bukan nomor
   versi (versi bisa berubah tanpa isi berubah).


# ============================================================
# 21. DESAIN RESPONSIF
# ============================================================

Ketika mengimplementasikan UI responsif, verifikasi minimal:
- desktop, tablet, mobile

Cari: overflow horizontal, grid yang rusak, elemen yang tumpang tindih,
masalah navigasi, penskalaan gambar, tombol yang tidak bisa digunakan,
konten yang menghilang atau tidak bisa diakses.

Jangan hanya memverifikasi bahwa halaman secara teknis termuat.
Halaman yang berhasil termuat BUKAN berarti layout responsifnya sudah benar.


# ============================================================
# 22. STYLING UI GLOBAL: PILLS & BADGES
# ============================================================

Ketika membuat badge, pill, atau indikator teks berwarna, JANGAN menggunakan
warna latar belakang (background color). Biarkan latar belakang transparan dan
hanya warnai teks/ikon. Ini adalah aturan konsistensi desain ketat di seluruh aplikasi.


# ============================================================
# 26. ATURAN MUTLAK VERIFIKASI VISUAL HEADLESS
# ============================================================

(Contoh; sesuaikan dengan peramban/forge/platform proyek: nama Chrome, chrome.exe, taskkill, dan Stop-Process di bawah mengasumsikan Chrome di Windows.)

1. Setiap pemanggilan Chrome untuk verifikasi visual WAJIB melewati SATU
   pembungkus yang sudah memuat seluruh flag wajib. DILARANG memanggil
   chrome.exe langsung.
   Flag wajib: `--headless=new`; `--user-data-dir` unik SEKALI PAKAI
   per panggilan; `--no-first-run`; `--no-default-browser-check`;
   `--disable-extensions`; `--disable-background-networking`.

2. DILARANG KERAS mematikan proses browser berdasarkan NAMA proses
   (taskkill /IM, Stop-Process -Name). Tutup HANYA lewat PID milik
   proses yang dibuat sendiri.

3. Log stderr tiap pemanggilan WAJIB diperiksa untuk frasa yang
   menandakan Chrome menempel ke sesi yang sudah berjalan.

4. Halaman uji WAJIB dibersihkan dari tag analitik dan sumber daya
   pihak ketiga (Google Fonts asli, gtag.js, dll.) sebelum dibuka
   untuk verifikasi — untuk mencegah request nyata ke properti produksi.

5. JANGAN memakai `--window-size` untuk menguji lebar layar HP.
   Chrome headless punya lantai keras innerWidth sekitar 526px.
   Teknik yang benar: buat iframe berlebar TETAP di dalam halaman
   pembungkus yang dibuka pada window-size besar.

6. Pengukuran WAJIB dilakukan pada lebar yang dilaporkan User.
   Bila laporan menyebut HP, sertakan minimal 320, 360, dan 414px.


# ============================================================
# 27. ATURAN MUTLAK PENGUKURAN DOM
# ============================================================

1. Keluhan yang sifatnya kesan visual — perataan, "terasa sempit", warna,
   kontras — TIDAK BISA dibuktikan hanya dengan getBoundingClientRect /
   getComputedStyle. Screenshot sungguhan WAJIB diambil.

2. Screenshot untuk keluhan visual WAJIB disimpan dan path-nya disebutkan
   di laporan agar bisa diperiksa ulang.

3. Bentuk ringkas `padding:<satu nilai>` dalam media query berbahaya kalau
   hanya sisi horizontal yang ingin diubah — nilai tunggal ikut menyeret
   sisi vertikal. Tulis dua-nilai eksplisit (<vertikal> <horizontal>)
   pada properti padding yang menyentuh elemen sticky/fixed.

4. Perubahan CSS global, atau yang bergantung pada cascade/spesifisitas, WAJIB
   diukur di browser headless yang ditetapkan proyek (lewat pembungkus bagian 26) dengan CSS asli dan struktur
   halaman yang meniru aslinya (harness), bukan hanya tes statis. Pembanding
   sebelum/sesudah bisa dibuat di halaman yang sama dengan kelas penanda yang
   mematikan aturan baru. Tambahkan satu tes statis penjaga spesifisitas untuk
   aturan yang harus selalu menang. Alasan: aturan halaman yang dimuat sesudah
   CSS utama dengan spesifisitas sama menimpa aturan global dan lolos dari tes statis.

5. Penerapan massal nilai desain: pakai skrip pemetaan deterministik per
   deklarasi (bukan penyuntingan tangan ratusan baris). Skrip mengabaikan
   komentar saat mendeteksi blok `@media` (kata `@media` di komentar menyesatkan
   pencarian). Kecualikan blok yang di luar lingkup (HP, cetak, merek/logo) dan
   catat daftar pengecualiannya. Bukti kesamaan mengikuti AGENTS.md 23B butir 5.

6. Keluaran pembungkus: tempel ringkasan stderr pembungkus di laporan SEBELUM
   log dihapus. Screenshot bukti tidak ikut terhapus saat pembersihan sementara
   (simpan di luar folder yang dibersihkan).

7. Jebakan elemen `<details>` tertutup: kontennya disembunyikan oleh
   `::details-content` dengan `content-visibility:hidden`, sehingga lolos dari
   pengukuran DOM biasa (ukuran terbaca ada padahal tidak tampil). Buka
   elemennya (atribut `open`) atau ukur lewat screenshot sebelum menyimpulkan.
