---
trigger: model_decision
description: 'JALUR RINGKAS UNTUK APLIKASI KECIL (52) DAN APLIKASI YANG DIJALANKAN DI LAPTOP PEMAKAI (53). Wajib dibaca bila: docs/PROJECT.md memuat `Jalur: ringkas`, memulai aplikasi kecil, atau aplikasi dipakai langsung di laptop pemakai.'
---
# JALUR RINGKAS DAN APLIKASI LAPTOP
# Aturan inti `AGENTS.md` menang bila bertentangan. Dasar: pilot laundry 1 Jan 2027 (ACC User 1 Jan 2027, uji coba).

# ============================================================
# 52. JALUR RINGKAS UNTUK APLIKASI KECIL
# ============================================================

### A. Syarat (semuanya terpenuhi)
1. Proyek baru, paling banyak sekitar enam fungsi, dipakai orang yang dikenal (bukan pendaftaran umum), dari satu laptop atau jaringan setempat.
2. Tidak dibuka ke internet, tidak memproses pembayaran (mencatat uang boleh), dan tidak menyimpan data pribadi spesifik (`standar-rekayasa.md` 46C),
   NIK, rekening, atau gaji. Nama dan nomor HP pelanggan boleh.
3. User setuju memakai jalur ini. Ragu salah satu syarat = jalur biasa. Catat `Jalur: ringkas (ACC User <tanggal>)` di `docs/PROJECT.md`.

### B. Yang diganti
| Jalur biasa | Jalur ringkas |
|---|---|
| PRD, APP_FLOW, DESIGN_SYSTEM, ARCHITECTURE, DATABASE, CODE | satu `docs/PROJECT.md`: kebutuhan dan hak akses, aturan hitung, layar, teknologi dan alasannya, tabel data, yang belum diputuskan |
| Sprint Calendar, tanggal, SPRINT_LOG, Quality Gate Sprint 0 | satu sprint tanpa kalender di `docs/TASKS.md` (daftar task, status, bukti). Gerbangnya: User menyetujui satu ringkasan, dan pagar lulus uji |
| Review per task HIGH dan review T014 | satu review independen atas seluruh diff, sesudah tes hijau dan sebelum User mencoba. Berkas pagar yang disalin utuh dari kit cukup lulus ujinya |
| Cabang dan worktree per task | satu cabang `sprint/sprint-1`, komit per bagian yang sudah dites |
| LESSONS, GLOSSARY proyek, HANDOVER, session log | dibuat saat ada isinya; HANDOVER wajib bila berhenti sebelum selesai |

Yang dibaca: inti, modul ini, `standar-rekayasa.md`, `ui-desain-dan-visual.md` (bila ada tampilan), dan playbook blok H bila ada login. Berkas kit lain
dibuka hanya untuk pertanyaan tertentu, di bagian yang diperlukan. Langkah `/mulai-sesi` yang menunjuk dokumen di kolom kiri dilewati, begitu juga pemasangan
Essential Stack dan Feature Catalog: daftar fungsinya cukup di `docs/PROJECT.md`. Alat yang sudah terpasang tetap dipakai; yang belum ada disebut di laporan akhir.

### C. Yang tidak berubah
Pagar, git hook, rahasia, daftar ACC, larangan push dan merge, tes untuk login, uang, dan hak akses, kejujuran laporan, serta gerbang push bila nanti di-push.

Review akhir memakai model menurut tabel `delegasi-dan-subagen.md` 43 (menyentuh login = kuat). Temuan pada keamanan, hak akses, uang, penghapusan data, atau
angka laporan: perbaiki, lalu satu review ulang yang hanya memeriksa perbaikannya. Temuan lain cukup dites. Peninjau ulang
diberi temuan lama dan diff perbaikan saja, dan hanya membuka berkas di diff itu serta pemanggil langsung fungsi yang diubah (cari dengan Grep); membaca
ulang seluruh aplikasi hampir sama mahalnya dengan review pertama.
**Sesudah review akhir**, mis. permintaan User sesudah mencoba: perubahan yang menyentuh hal-hal itu direview independen sebelum diserahkan, cukup atas perubahannya.

### D. Pindah ke jalur biasa
Sebelum aplikasinya dibuka ke internet, menerima pembayaran, menyimpan data di A butir 2, atau tumbuh melewati A butir 1: BERHENTI, beri tahu User, pecah
`docs/PROJECT.md` menjadi dokumen jalur biasa, rencanakan Sprint Hardening, lalu hapus baris `Jalur: ringkas`. Aplikasi jalur ringkas TIDAK di-deploy.

# ============================================================
# 53. APLIKASI YANG DIJALANKAN DI LAPTOP PEMAKAI
# ============================================================

Berlaku di semua jalur bila pemakai menyalakan aplikasinya sendiri di laptop. Tidak berlaku untuk aplikasi di server. Belum `DONE` sebelum semuanya terbukti:
1. **Nyala dengan klik dua kali.** Satu berkas (Windows `mulai.bat`, macOS `mulai.command`) memeriksa runtime, menyiapkan database saat pertama kali,
   menyalakan aplikasi, lalu membuka peramban. Runtime tidak ada, atau port terpakai: jendelanya tetap terbuka dan menyebut apa yang harus dilakukan.
   Akun pertama dibuat di layar aplikasi, bukan di terminal, dan hanya bisa dari laptop itu selama belum ada akun.
   `.bat` disimpan dengan akhir baris CRLF; `.command` harus bertanda bisa dijalankan, jadi dibuat, dikomit, dan dicoba di macOS.
2. **Bawaannya hanya untuk laptop itu** (`127.0.0.1`). Dibuka dari HP lewat berkas kedua, mis. `mulai-dengan-hp.bat`, yang menampilkan alamatnya dan
   mengingatkan: hanya di Wi-Fi yang dipercaya.
3. **Cadangan otomatis** saat menyala dan selama ada perubahan (paling lama tiap jam), dengan cara resmi database (SQLite: backup API, bukan menyalin
   berkas yang sedang dipakai). Simpan 30 terakhir, ditambah satu per hari selama 30 hari; yang dihapus hanya berkas cadangan buatan aplikasi sendiri.
   Cadangan gagal terlihat di layar pemilik. Layar itu juga menyebut waktu cadangan terakhir, dan bahwa cadangannya masih di laptop yang sama: salin rutin ke
   flashdisk. Folder database dan cadangan masuk `.gitignore`.
4. **Memulihkan sudah dicoba** sampai datanya kembali, dengan data uji dan aplikasi dimatikan, TIDAK dengan data yang sedang dipakai. Perintah pemulihannya
   menyalin keadaan sekarang dulu sebelum menimpa.
5. **Petunjuk setengah halaman** di awal `README.md` untuk orang awam: menyalakan, membuka dari HP, lupa sandi, memulihkan cadangan.
6. **Dicoba sebagai pemakai** dari salinan bersih: klik dua kali, buat akun, satu alur utama sampai selesai, lalu laporannya, di lebar laptop dan 375 piksel.
   Yang dijalankan lewat skrip, bukan diklik tangan, ditulis begitu di laporan.
