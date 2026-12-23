# APP_FLOW.md (App Flow Document / Alur Aplikasi)

Dokumen ini memetakan seluruh alur interaksi aplikasi dari sudut pandang pengguna dan respons sistem sebelum kode mulai dibangun. Tujuannya adalah memastikan alur perpindahan layar, interaksi, validasi, dan penanganan kondisi data telah disepakati bersama oleh tim (Frontend, Backend, dan AI Agent) agar implementasi berjalan selaras tanpa kebingungan alur.

---

### Prinsip Utama Pengisian Dokumen:
- **Turunan dari PRD**: Seluruh alur diturunkan secara langsung dari kebutuhan produk di `PRD.md` dan panduan antarmuka di `DESIGN_SYSTEM.md`. **Dilarang menambahkan fitur baru** yang tidak tercantum di `PRD.md`.
- **Hierarki Kebenaran**: Jika terjadi pertentangan antara alur aplikasi dan kebutuhan produk, maka **`PRD.md` adalah acuan utama** dan `APP_FLOW.md` harus disesuaikan.
- **Pemisahan Tanggung Jawab Dokumen**: `APP_FLOW.md` mendokumentasikan *bagaimana pengguna dan sistem menjalankan alur*; arsitektur teknis dan skema database dikelola di `ARCHITECTURE.md`, aturan desain visual di `DESIGN_SYSTEM.md`, dan pelacakan pekerjaan teknis di `TASKS.md`.
- **Transparansi Ketidakpastian**: Jika ada langkah alur atau percabangan yang belum diputuskan, jangan berasumsi sendiri; catat secara transparan di bagian **5. PERTANYAAN**. Istilah teknis dapat merujuk ke `GLOSSARY.md`.
- **Bagian yang Tidak Relevan**: Semua bagian wajib diisi. Bila suatu bagian memang tidak berlaku (mis. proyek tanpa antarmuka), tulis "Tidak berlaku: <alasan>"; jangan dikosongkan atau dihapus.

---

## 0. PETA DOKUMEN PROYEK

Gunakan pemetaan dokumen standar AI Starter Kit berikut untuk memahami pembagian tanggung jawab:

| Nama Dokumen | Nama Berkas | Fokus & Tanggung Jawab Utama |
|---|---|---|
| **Product Requirements Document (PRD)** | `PRD.md` | Mendefinisikan visi, masalah, kebutuhan pengguna, dan batasan ruang lingkup (*apa yang dibutuhkan dan mengapa*). |
| **App Flow Document (AFD)** | `APP_FLOW.md` | Mendokumentasikan daftar layar, peta navigasi, interaksi pengguna, dan respons sistem (*bagaimana alur berjalan*). |
| **Design Brief & System (DBS)** | `DESIGN_SYSTEM.md` | Mengatur identitas visual, komponen antarmuka, warna, tipografi, dan standar tata letak (*bagaimana tampilan dirancang*). |
| **Technical Architecture Document (TAD)** | `ARCHITECTURE.md` | Menetapkan arsitektur teknis, pilihan teknologi (*tech stack*), skema data mendalam, dan keamanan (*bagaimana sistem dibangun secara teknis*). |
| **Tasks & Sprint Management** | `TASKS.md` | Melacak rincian pekerjaan teknis, siklus hidup tugas, prioritas, risiko, dan kriteria penyelesaian (*apa yang sedang dan akan dikerjakan*). |

---

## 1. DAFTAR LAYAR

Daftar seluruh layar atau tampilan yang tersedia di dalam aplikasi. Setiap layar wajib memiliki alasan keberadaan yang dapat ditelusuri ke kebutuhan di `PRD.md`:

| Nama Layar | Cara Masuk (Akses) | Hak Akses (Siapa yang Boleh) | Tujuan Layar | Referensi PRD |
|---|---|---|---|:---:|
| *[Contoh: Halaman Masuk]* | *[Buka URL utama saat belum login]* | *[Semua pengunjung]* | *[Autentikasi akun pengguna]* | *[PRD Bagian 5]* |
| *[Contoh: Dasbor Utama]* | *[Otomatis setelah login berhasil]* | *[Pengguna terdaftar]* | *[Melihat ringkasan tugas & navigasi]* | *[PRD Bagian 5]* |
| *[Contoh: Detail Catatan]* | *[Klik salah satu kartu di Dasbor]* | *[Pemilik catatan]* | *[Melihat dan mengedit isi catatan]* | *[PRD Bagian 5]* |

*(Catatan: Sesuaikan daftar layar dengan karakteristik dan kompleksitas produk Anda. Jangan membuat layar baru hanya berdasarkan asumsi tanpa ada kebutuhan nyata di PRD).*

---

## 2. PETA NAVIGASI

Gambarkan hubungan perpindahan antar-layar menggunakan diagram teks sederhana yang mudah dibaca. Tunjukkan tindakan pengguna yang memicu perpindahan dan arah navigasi balik jika ada.

```text
[Halaman Masuk] ──── Login Berhasil ────► [Dasbor Utama] ──── Klik Item ────► [Detail Catatan]
       │                                         │                                   │
       ├──── Lupa Sandi ────► [Reset Sandi]      └──── Klik Pengaturan ──► [Pengaturan]  └─ Kembali ─► [Dasbor]
       │                            │
       └◄─── Kembali ke Masuk ──────┘
```

**Panduan Penyusunan Diagram Navigasi:**
- Tunjukkan jalur utama (alur sukses) dan jalur alternatif (batal, kembali, gagal).
- Jika alur aplikasi cukup luas, pisahkan diagram navigasi menjadi beberapa sub-diagram per modul atau fitur (misalnya: *Navigasi Autentikasi*, *Navigasi Transaksi*, *Navigasi Profil*).
- Hindari membuat satu diagram raksasa yang terlalu rumit dan sulit dipahami.

---

## 3. ALUR UTAMA (User Flow per Fitur Penting)

Jelaskan alur interaksi terperinci untuk setiap tugas penting yang dijalankan pengguna. Pastikan batas antara tindakan pengguna dan respons sistem terlihat jelas.

### Struktur Alur Standar:
Setiap alur sebaiknya mencakup 6 elemen berikut:
1. **Pemicu (Trigger)**: Tindakan awal pengguna yang memulai alur.
2. **Langkah Pengguna**: Tindakan berurutan yang dilakukan oleh pengguna di layar.
3. **Respons Sistem**: Tindakan atau proses yang dijalankan oleh aplikasi.
4. **Validasi**: Pemeriksaan kelayakan input (di sisi antarmuka maupun di sisi server).
5. **Hasil Berhasil**: Layar tujuan berikutnya, perubahan data, atau pesan sukses.
6. **Kondisi Gagal**: Penyebab kegagalan, pesan galat yang ditampilkan, dan arahan layar selanjutnya.

---

### F1. [Nama Alur, misal: Pembuatan Catatan Baru]
- **Pemicu**: Pengguna menekan tombol "+ Buat Baru" di Dasbor Utama.
- **Langkah Interaksi**:
  1. Sistem menampilkan formulir pembuatan catatan (modal/halaman baru).
  2. Pengguna mengisi kolom "Judul" dan "Isi Catatan".
  3. Pengguna menekan tombol "Simpan".
- **Validasi Sistem**:
  - *Sisi Klien (Frontend)*: Memastikan kolom "Judul" tidak kosong (minimal 3 karakter). Tombol dinonaktifkan sementara saat proses pengiriman untuk mencegah klik berulang (*anti-duplicate submit*).
  - *Sisi Server (Backend)*: Memverifikasi hak akses sesi pengguna dan membersihkan karakter berbahaya (*sanitasi input*).
- **Hasil Berhasil**:
  - Data catatan baru tersimpan ke database.
  - Sistem menampilkan notifikasi sukses (*toast*) berwarna hijau: *"Catatan berhasil disimpan"*.
  - Pengguna otomatis diarahkan kembali ke Dasbor Utama dengan daftar catatan yang telah diperbarui.
- **Kondisi Gagal**:
  - *Gagal Validasi*: Pesan kesalahan tampil tepat di bawah kolom input terkait (misal: *"Judul wajib diisi minimal 3 karakter"*), pengguna tetap berada di halaman formulir.
  - *Gagal Jaringan / Server*: Muncul pesan peringatan: *"Gagal menyimpan catatan. Periksa koneksi internet Anda dan coba lagi"*. Data yang telah diketik tidak dihapus dari formulir.

---

### F2. [Nama Alur, misal: Pencarian & Penyaringan Data]
- **Pemicu**: Pengguna mengetik kata kunci pada kotak pencarian di Dasbor Utama.
- **Langkah Interaksi**:
  1. Pengguna mengetik kata kunci pencarian.
  2. Sistem menjalankan pencarian dengan jeda otomatis (*debounce* 300ms) tanpa perlu menekan tombol Enter.
- **Validasi Sistem**: Mengabaikan karakter simbol liar yang tidak relevan.
- **Hasil Berhasil**: Daftar catatan di layar otomatis menyaring item yang sesuai dengan kata kunci secara seketika.
- **Kondisi Gagal / Tidak Ditemukan**: Jika tidak ada data yang cocok, layar menampilkan *Empty State*: *"Tidak ditemukan catatan dengan kata kunci tersebut"*.

*(Tambahkan F3, F4, dst. sesuai kebutuhan fitur MVP yang telah disepakati di PRD).*

---

## 3B. KEADAAN LANGGANAN (hanya produk berlangganan)

Selain produk berlangganan, tulis "Tidak berlaku: <alasan>". Kolom keputusan diisi User, bukan ditebak agent.

| Keadaan | Yang harus diputuskan | Keputusan |
|---|---|---|
| Coba | Lama, batas, kapan mulai, apa yang terjadi saat habis, cara mencegah akun coba berulang | *[OPEN]* |
| Menunggu bayar | Akses belum terbuka; kapan faktur kedaluwarsa | *[OPEN]* |
| Aktif | Akses dan kuota dibuka dari SATU sumber | *[OPEN]* |
| Lewat tempo | Lama tenggang, apa yang masih bisa dipakai, kapan diingatkan | *[OPEN]* |
| Berakhir | Baca-saja atau tertutup, nasib data, cara aktif lagi | *[OPEN]* |
| Berhenti sendiri | Berlaku langsung atau di akhir periode | *[OPEN]* |
| Naik/turun paket | Berlaku kapan, selisih harga, data yang melebihi batas baru | *[OPEN]* |
| Refund | Siapa menyetujui, kapan akses dicabut | *[OPEN]* |

Uji wajib: bayar sampai akses DAN kuota berubah; notifikasi ganda; jumlah salah; bayar terlambat; masa coba habis;
turun paket. Saran versi pertama: bayar di muka per periode, tanpa tagihan otomatis.

---

## 4. KEADAAN DATA DI SETIAP LAYAR (Data States)

Untuk mencegah tampilan yang rusak atau menggantung saat AI Agent mengimplementasikan antarmuka, tentukan bagaimana setiap layar merespons 4 kondisi data yang berbeda:

| Nama Layar | 1. Memuat (Loading) | 2. Kosong (Empty State) | 3. Galat (Error State) | 4. Berhasil (Success State) |
|---|---|---|---|---|
| *[Contoh: Dasbor Utama]* | *[Menampilkan skeleton loader abu-abu berbentuk kartu]* | *[Teks ramah: "Belum ada catatan. Klik tombol + untuk membuat catatan pertama" (Bukan angka 0 fiktif)]* | *[Pesan: "Gagal memuat catatan. [Coba Lagi]"]* | *[Menampilkan daftar kartu catatan lengkap dengan tombol aksi]* |
| *[Contoh: Detail Catatan]* | *[Spinner pemuat di tengah layar]* | *[Tidak relevan (jika ID data tidak ada, dialihkan ke Error 404)]* | *[Pesan: "Catatan tidak ditemukan atau telah dihapus"]* | *[Menampilkan isi judul, tanggal, dan konten catatan]* |
| *[Contoh: Halaman Masuk]* | *[Tombol "Masuk" menampilkan status loading & dinonaktifkan]* | *[Tidak relevan (halaman formulir statis)]* | *[Pesan: "Email atau kata sandi tidak cocok"]* | *[Pengalihan instan ke Dasbor]* |

### Prinsip Mutu Tampilan Data:
1. **Kejujuran Data Kosong (Empty State)**: Dilarang mengisi tampilan kosong dengan angka karangan atau grafik fiktif. Berikan teks panduan informatif yang ramah dan arahan tindakan pertama.
2. **Penandaan Data Demo**: Jika antarmuka membutuhkan data contoh untuk pratinjau desain (*mockup*), data tersebut wajib diberi label eksplisit `"contoh demo"`.
3. **Pesan Kesalahan Ramah & Aman**: Pesan galat harus mudah dimengerti manusia dan dilarang menampilkan data sensitif sistem (seperti cuplikan kode error, kata sandi, atau jalur berkas internal server).
4. **Pencegahan Aksi Berulang**: Selama status *Loading* berlangsung, tombol aksi wajib dinonaktifkan sementara agar pengguna tidak mengirim permintaan ganda secara tidak sengaja.
5. **Kesesuaian Karakter Layar**: Tidak semua layar wajib memiliki keempat keadaan data. Tentukan secara proporsional sesuai fungsi layar (misalnya halaman statis tidak membutuhkan *empty state*).

---

## 5. PERTANYAAN & KEPUTUSAN TERTUNDA

Catat seluruh hal yang belum diputuskan atau masih memerlukan kepastian terkait alur aplikasi:

| No | Alur / Skenario yang Belum Jelas | Mengapa Perlu Diputuskan? | Potensi Dampak terhadap Alur & UI | Pihak Pengambil Keputusan |
|:--:|---|---|---|---|
| 1 | *[Contoh: Apakah pengguna yang belum verifikasi email boleh membuat catatan?]* | *[Menentukan apakah perlu ada layar pembatas atau banner peringatan]* | *[Memengaruhi alur setelah login dan hak akses layar]* | *[Pengguna / Stakeholder]* |
| 2 | *[Tuliskan pertanyaan alur berikutnya]* | *...* | *...* | *...* |

*(Dilarang mengisi ketidaktahuan dengan asumsi sepihak yang dianggap sebagai kesepakatan final).*
