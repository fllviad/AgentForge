---
trigger: model_decision
description: 'DESAIN/UI, LARANGAN VISUAL, RESPONSIF, ATURAN MEREK PROYEK, VERIFIKASI VISUAL HEADLESS, UKUR DOM. Wajib dibaca bila: membuat halaman, komponen, gaya baru, atau perombakan. Bila ragu: ubahan kecil, tangkapan layar, mengukur DOM.'
---
# DESAIN/UI, LARANGAN VISUAL, RESPONSIF, ATURAN MEREK PROYEK, VERIFIKASI VISUAL HEADLESS, UKUR DOM
# Aturan inti `AGENTS.md` menang bila bertentangan.

# ============================================================
# 20. DESAIN / UI
# ============================================================

**Sebelum membuat atau merombak tampilan, panggil skill `antislop-ui`** (bila terpasang; ACC User 26 dan 27 Des 2026). Skill Anti-Slop lain
dipakai hanya bila tugasnya cocok, dan tidak di pekerjaan tanpa tampilan.

Takaran menurut besarnya perubahan (ACC User 27 Des 2026):
- **Halaman, komponen, gaya baru, atau perombakan** (termasuk mengubah token atau CSS yang dipakai banyak halaman): modul ini, `DESIGN_SYSTEM.md`, dan skill dipakai penuh; hasilnya difoto di desktop, tablet, dan HP
  (atau ukuran yang ditulis proyek di `DESIGN_SYSTEM.md` bagian 7, baris `Ukuran foto:`).
- **Ubahan teks atau satu dua baris (bukan token atau CSS bersama):** tanpa skill. Cukup pakai token yang ada, kontras terjaga, dan satu foto bila tampilannya berubah.
- **User meminta tampilan baru:** jalankan langkah kerja skill, bukan hanya daftar larangannya, dan tanyakan dulu apakah gaya lama boleh diganti.
- **Menambah gerak:** pilih dari playbook D.7.5. **Menambah halaman, gambar, font, atau pustaka antarmuka:** ukur waktu muat (playbook D.7.7) dan tulis
  angka sebelum dan sesudahnya di laporan.

Skill UI wajib untuk proyek ber-UI (`ESSENTIAL_STACK.md` bagian 2 dan blok E) dipasang agent di Claude Code
(sejak 1.5.0) dan oleh User di Claude Design; Antigravity tidak memasangnya. Saat desain dikerjakan, skill itu dipakai dengan urutan prioritas: `DESIGN_SYSTEM.md` proyek,
lalu Anti-Slop (filter), lalu ui-ux-pro-max (data gaya, palet, font), lalu Emil Kowalski (gerak dan polish;
preset animasi ui-ux-pro-max tidak dipakai). UI baru: ui-ux-pro-max + Anti-Slop; UI yang sudah ada (perbaikan,
polish, audit): Impeccable. Verifikasi UI oleh agent memakai Playwright CLI (agent-browser hanya cadangan). Modern Web Guidance untuk API web; Avoid AI Writing (wajib bersyarat sendiri: proyek yang
menerbitkan tulisan panjang) untuk tulisan panjang yang dipublikasikan. Skill tidak boleh menimpa keputusan di `DESIGN_SYSTEM.md`.
Laporan task yang membuat tampilan baru menyebut skill UI yang dipakai, atau alasan tidak dipakai (`templates/laporan.md`; di
proyek: `docs/standards/laporan.md`). Proyek yang mengecualikan skill UI di `docs/PROJECT.md` tidak perlu menyebutnya.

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
   bagian 18 (`AGENTS.md`) dan SELALU menunggu ACC User, lebih ketat dari kode, karena
   isi kanvas tidak ada di Git; (c) hitung ulang jumlah berkas dan papan dari berkas metadata
   kanvas alih-alih memercayai klaim alat atau desainer;
   (d) pengaman pra-perintah memakai ukuran/jumlah berkas metadata, bukan nomor
   versi (versi bisa berubah tanpa isi berubah).

### Larangan visual (sejak AgentForge 1.5.0)

Ciri tampilan "buatan AI generik" berikut TIDAK dipakai, kecuali `DESIGN_SYSTEM.md` proyek memutuskannya dengan sadar
dan mencatat alasannya (daftar evaluasi lengkap: playbook D.7.2; kejujuran data: `AGENTS.md` 22B):
1. Gradasi ungu ke biru, judul berteks gradasi, atau aksen neon tanpa alasan merek.
2. Warna bawaan framework (mis. biru `#2563EB`, shadcn tanpa tema) dipakai tanpa keputusan.
3. Satu font dan satu bobot untuk semua elemen (mis. Inter di mana-mana) tanpa hierarki tipografi.
4. Emoji sebagai ikon, di judul, atau di label; ikon sparkle untuk setiap fitur AI.
5. Glassmorphism tebal, bola gradasi buram di latar, glow, noise/grain, atau drop shadow hitam tebal sebagai hiasan.
6. Tiga kartu fitur identik berjejer atau bento grid yang dipaksakan sebagai tata letak bawaan.
7. Radius sudut yang sama besar di semua elemen dan jarak antar-seksi yang tidak mengikuti skala `DESIGN_SYSTEM.md`.
8. Kartu dengan border warna di sisi kiri dan lencana kecil mengambang di atas judul sebagai pola berulang.
9. Gerak tanpa fungsi: fade-in di setiap scroll, hover zoom di semua gambar, panah CTA bergerak sendiri, cahaya
   mengikuti kursor.
10. Layar kosong yang berkedip saat memuat; pakai skeleton atau keadaan muat yang jelas.
11. Teks pemasaran kosong, testimoni atau logo klien fiktif, footer tanpa kontak nyata (`AGENTS.md` 22B).
12. Mode gelap atau warna pastel yang kontrasnya di bawah WCAG AA.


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
# 22. ATURAN MEREK PROYEK (PILL, BADGE, DLL.) DI DESIGN_SYSTEM.md
# ============================================================

Sejak AgentForge 1.5.0 kit tidak memuat aturan gaya komponen milik satu merek. Aturan seperti "pill dan badge tanpa
warna latar, hanya teks/ikon berwarna" (dulu isi bagian ini, berasal dari satu proyek) ditulis di `DESIGN_SYSTEM.md`
proyek yang memakainya dan berlaku seketat aturan kit di proyek itu. Proyek yang merujuk "AGENTS.md 22" untuk aturan
pill memindahkan teksnya ke `DESIGN_SYSTEM.md` sebelum modul ini ditimpa (`KIT_UPDATE.md`, pembaruan ke 1.5.0).


# ============================================================
# 26. ATURAN MUTLAK VERIFIKASI VISUAL HEADLESS
# ============================================================

(Contoh; sesuaikan dengan peramban/forge/platform proyek: nama Chrome, chrome.exe, taskkill, dan Stop-Process di bawah mengasumsikan Chrome di Windows.)

Pengecualian Playwright (sejak AgentForge 1.5.0; library tes dan Playwright CLI, `ESSENTIAL_STACK.md`): Playwright
menjalankan browser miliknya sendiri dengan profil sementara, jadi dihitung sebagai pembungkus. Butir 1 dan 3 tidak
berlaku bila: headless, profil sementara (bukan `--persistent`/profil User), dan tidak `attach` ke browser yang sedang
berjalan. Butir 2, 4, dan 6 tetap berlaku. Butir 5 diganti: lebar HP diatur lewat viewport Playwright (bukan
`--window-size`). agent-browser (cadangan) mengikuti syarat yang sama, tanpa `--cdp`/`--auto-connect`.
Pengecualian aplikasi desktop (Tauri/Electron, WebView): menyambung lewat `attach` (Playwright CLI),
`connectOverCDP` (library Playwright), atau `--cdp` (agent-browser) ke `http://127.0.0.1:<port>` boleh HANYA ke aplikasi
uji yang diluncurkan agent sendiri, dengan identitas aplikasi dan folder data terpisah dari yang dipakai User,
setelah dipastikan PID pemilik port itu memang aplikasi uji, dan ditutup setelah selesai (per PID). Browser atau
aplikasi yang dipakai User, nama kanal (`chrome`/`msedge`), `--extension`, dan `--auto-connect` tetap terlarang.
Port debug dibuka hanya untuk proses aplikasi uji itu (argumen atau variabel lingkungan proses; BUKAN `setx` atau
pengaturan global, dan tidak ikut build rilis). Pakai akun dummy dan data contoh; layar
yang dibaca agent ikut terkirim ke layanan AI. Aplikasi lokal yang hanya bisa diuji dengan data asli: SALINAN database
di folder data terpisah, atas izin User per pengujian; database asli tidak disentuh, salinan dihapus sesudah uji.
Tidak pernah tersambung ke server produksi. Butir 2, 4, dan 6 tetap berlaku.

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
