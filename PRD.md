# PRD.md (Product Requirements Document)

Dokumen ini mendefinisikan visi produk, kebutuhan pengguna, dan batasan ruang lingkup dari sisi bisnis sebelum perancangan teknis dan penulisan kode dimulai. Dokumen ini dirancang agar mudah digunakan oleh pemula bersama AI Agent.

---

### Panduan Interaksi AI & Pengisian Dokumen:
- **Klarifikasi Terarah**: Saat membantu menyusun atau mempertajam PRD, AI Agent boleh mengajukan maksimal **5 pertanyaan klarifikasi** berprioritas tinggi dalam satu putaran awal untuk memahami masalah utama dan batasan ruang lingkup.
- **Kejujuran Data (Tanpa Asumsi Liar)**: Jangan mengarang kebutuhan, persona, angka metrik, atau keputusan bisnis. Jika suatu informasi belum tersedia atau belum diputuskan, catat secara transparan di bagian **10. OPEN QUESTIONS**.
- **Rekomendasi vs Keputusan**: AI Agent boleh memberikan usulan atau rekomendasi solusi, tetapi harus membedakan usulan tersebut dari keputusan yang telah disetujui oleh pengguna atau pemangku kepentingan (*stakeholder*).
- **Pemisahan Peran Dokumen**: PRD berfokus pada *apa yang dibutuhkan dan mengapa*; detail teknis dan skema database ditulis di `ARCHITECTURE.md`, alur interaksi layar di `APP_FLOW.md`, dan rincian pekerjaan teknis dipecah di `TASKS.md`. Istilah teknis dapat merujuk ke `GLOSSARY.md`.
- **Bagian yang Tidak Relevan**: Semua bagian wajib diisi. Bila suatu bagian memang tidak berlaku untuk proyek ini, tulis "Tidak berlaku: <alasan>"; jangan dikosongkan atau dihapus.

---

## 1. VISION & PROBLEM STATEMENT

**Masalah Utama (Problem Statement):**
- Apa masalah nyata yang dihadapi dan ingin diselesaikan?
- Siapa yang mengalami masalah tersebut dan apa dampak negatifnya bagi mereka?
> *[Tuliskan deskripsi masalah utama secara jelas dan konkret di sini...]*

**Solusi & Nilai Utama (Elevator Pitch):**
- Apa solusi ringkas yang ditawarkan oleh produk ini?
- Apa manfaat utama (*value proposition*) yang membuat solusi ini berguna bagi pengguna?
> *[Tuliskan solusi ringkas dan nilai utama produk di sini...]*

---

## 2. TARGET AUDIENCE

Siapa saja yang akan menggunakan produk ini?  
*(Sesuaikan jumlah persona dengan karakteristik produk Anda. Tidak wajib membuat minimal 2 persona jika produk memang sederhana dan hanya menyasar satu kelompok pengguna utama).*

- **Persona Utama (User A)**:
  - **Profil Singkat**: *[Siapa mereka, peran, profesi, atau karakteristik umumnya]*
  - **Tujuan Utama**: *[Apa hasil atau kemudahan yang ingin mereka capai saat memakai produk]*
  - **Kendala Saat Ini**: *[Kesulitan atau hambatan yang sering mereka alami]*
  - **Kebiasaan**: *[Perangkat yang sering digunakan, waktu pemakaian, tingkat kemahiran teknologi]*

- **Persona Tambahan (User B - Opsional)**:
  - *[Hanya diisi jika produk memiliki kelompok pengguna sekunder yang berbeda peran, misalnya: Admin, Manajer, atau Penjual]*

---

## 3. GOALS & NON-GOALS

- **Goals (Tujuan yang Ingin Dicapai)**:
  - Hasil nyata yang menjadi target produk dari sisi pengguna dan bisnis.
  - *[Contoh: Mempersingkat waktu pencatatan keuangan harian dari 15 menit menjadi kurang dari 2 menit]*
  - *[Contoh: Membantu pengguna memantau status pesanan secara mandiri tanpa harus bertanya ke admin]*

- **Non-Goals (Hal yang Sengaja TIDAK Menjadi Tujuan)**:
  - Hal-hal yang secara sadar diputuskan untuk tidak dikerjakan pada versi ini guna mencegah pelebaran cakupan (*scope creep*).
  - *[Contoh: Tidak membuat aplikasi mobile native pada tahap awal; fokus sepenuhnya pada web responsif]*
  - *[Contoh: Tidak menyediakan sistem pembayaran otomatis; transaksi manual sudah mencukupi untuk rilis awal]*

- **Batas Anggaran**: *[biaya sekali bayar maksimal Rp..., biaya bulanan maksimal Rp... (server, domain, API, layanan AI); belum diketahui = tulis di Open Questions]*

- **Biaya dan harga per paket** (hanya produk komersial; selain itu tulis "Tidak berlaku: <alasan>"):

| Paket | Harga per bulan | Biaya pelanggan, pemakaian BIASA | Biaya pelanggan, kuota PENUH | Sisa saat penuh |
|---|---|---|---|---|
| *[nama paket]* | *[Rp]* | *[Rp]* | *[Rp]* | *[Rp]* |

  Biaya tetap bersama per bulan: *[server, domain, langganan alat: Rp]*

  Harga dan kuota tidak ditetapkan sebelum kolom PENUH terisi. Paket yang rugi saat penuh harus keputusan sadar
  User. Setiap hal yang biayanya naik bersama pemakaian punya batas per paket, dan biayanya dicatat per pelanggan
  (perkiraan boleh).

---

## 4. USER STORIES & ACCEPTANCE CRITERIA

Kebutuhan fitur yang dinarasikan dari sudut pandang pengguna.  
Format standar: *"Sebagai [peran pengguna], saya ingin [kemampuan/aksi], supaya [manfaat/tujuan]."*

- **Story 1: [Nama Kebutuhan / Fitur Utama]**
  - **Narasi**: Sebagai [pengguna], saya ingin [aksi yang ingin dilakukan], supaya [manfaat yang didapatkan].
  - **Acceptance Criteria (Syarat Keberhasilan)**:
    - [ ] [Syarat terukur 1, misal: Tombol simpan dinonaktifkan jika kolom wajib belum diisi]
    - [ ] [Syarat terukur 2, misal: Muncul notifikasi sukses berwarna hijau setelah data tersimpan]

- **Story 2: [Nama Kebutuhan]**
  - **Narasi**: Sebagai [pengguna], saya ingin [aksi], supaya [manfaat].
  - **Acceptance Criteria**:
    - [ ] [Syarat terukur 1]
    - [ ] [Syarat terukur 2]

*(Catatan: Kebutuhan operasional atau sistem yang sulit diformat ke dalam narasi user story dapat dituliskan dalam bentuk daftar butir kebutuhan fungsional yang lugas dan terukur).*

---

## 5. MVP FEATURES (Core Loop & Prioritas Produk)

Fitur-fitur yang diperlukan agar produk dapat menjalankan alur utamanya (*Core Loop*).  
Gunakan kategori prioritas produk berikut sebagai panduan ruang lingkup:

- **Must Have (Wajib Ada untuk Rilis Awal / MVP)**:
  Fitur inti tanpa fitur ini produk tidak dapat menjalankan fungsi utamanya.
  1. *[Fitur Inti 1: Deskripsi singkat fungsi dan alurnya]*
  2. *[Fitur Inti 2: Deskripsi singkat fungsi dan alurnya]*

- **Should Have (Penting & Dianjurkan Ada)**:
  Fitur pendukung yang sangat bernilai bagi pengguna, namun produk masih bisa berjalan dasar tanpanya jika waktu mendesak.
  1. *[Fitur Pendukung 1: Deskripsi singkat]*

- **Could Have (Pelengkap / Nilai Tambah)**:
  Fitur pemanis atau penyempurnaan yang dapat ditunda jika ada kendala sumber daya.
  1. *[Fitur Pelengkap 1: Deskripsi singkat]*

> **PENTING**: Kategori prioritas kebutuhan produk (Must/Should/Could Have) di atas digunakan untuk membatasi ruang lingkup rilis produk, dan **TIDAK SAMA** dengan Prioritas Tugas Teknis (P0–P3) di `TASKS.md`. Setiap fitur Must Have nantinya akan dipecah menjadi beberapa task teknis yang memiliki prioritas dan risiko masing-masing.

---

## 6. OUT OF SCOPE (Fitur yang Ditunda)

Daftar fitur, integrasi, atau ide menarik yang disepakati untuk **TIDAK dikerjakan pada versi saat ini** agar tim tetap fokus menyelesaikan MVP tepat waktu:
- **Rencana Rilis Berikutnya (Versi 2 / v2)**:
  - *[Fitur yang sudah jelas konsepnya tetapi sengaja ditunda sampai versi awal terbukti stabil]*
- **Ide Jangka Panjang (Masa Depan)**:
  - *[Ide eksploratif yang masih membutuhkan validasi minat pengguna atau riset lebih lanjut]*

---

## 7. SKETSA DATA MODEL

Gambaran konseptual mengenai entitas data pokok yang dibutuhkan produk dari kacamata bisnis dan fungsional.  
*(Cukup catat nama entitas dan informasi utamanya. Detail teknis relasi, tipe data kolom, dan optimasi query didefinisikan secara mendalam di `ARCHITECTURE.md`).*

- **Entitas 1: [Misal: Pengguna / Pelanggan]**
  - Informasi pokok: *[misal: nama lengkap, alamat email, nomor kontak, peran]*
- **Entitas 2: [Misal: Tugas / Pesanan / Catatan]**
  - Informasi pokok: *[misal: judul, deskripsi, tanggal dibuat, status pengerjaan]*

*(Jika kebutuhan struktur data untuk suatu fitur masih belum pasti, catat keraguan tersebut di Open Questions, jangan mengarang struktur database).*

---

## 8. EDGE CASE & FAILURE STATE

Identifikasi skenario tidak wajar, kondisi batas, atau potensi kegagalan agar sistem dapat merespons secara ramah dan aman:
- **Data Kosong (Empty State)**:
  - Tampilan ketika pengguna baru membuka aplikasi dan belum memiliki data. Berikan teks panduan langkah awal yang jelas (hindari menampilkan layar putih polos atau angka nol tanpa konteks).
- **Masukan Tidak Valid (Invalid Input)**:
  - Penanganan ketika pengguna memasukkan format data yang salah (misal: format email keliru, angka bernilai negatif, atau teks melebihi batas).
- **Gangguan Jaringan atau Layanan Eksternal**:
  - Penanganan jika koneksi internet terputus atau API pihak ketiga lambat/gagal merespons. Sediakan pesan peringatan yang mudah dipahami manusia.
- **Aksi Ganda / Klik Berulang (Duplikasi)**:
  - Penanganan agar penekanan tombol berulang kali tidak mengakibatkan duplikasi data transaksi.
- **Kondisi Batas (Boundary Limits)**:
  - Batasan ukuran berkas unggahan, batas karakter teks, atau batas jumlah item per halaman.

---

## 9. SUCCESS METRICS

Tolok ukur untuk mengevaluasi apakah produk berhasil memecahkan masalah pengguna setelah dirilis. Bedakan metrik keberhasilan produk (perilaku pengguna dan dampak bisnis) dari metrik performa teknis:

- **Metrik Keberhasilan Produk (Bisnis & Pengguna)**:
  - *[Contoh: Tingkat penyelesaian proses pencatatan oleh pengguna baru mencapai > 75%]*
  - *[Contoh: Pengurangan keluhan pelanggan terkait status pesanan hingga 50% dalam bulan pertama]*
  - *[Contoh: Jumlah pengguna aktif mingguan yang kembali menggunakan fitur utama]*

- **Metrik Teknis Pendukung (Opsional - Dikelola di ARCHITECTURE.md)**:
  - *[Contoh: Waktu muat halaman antarmuka rata-rata di bawah 2 detik]*
  - *[Contoh: Tingkat ketersediaan sistem (uptime) minimal 99%]*

*(Catatan: Jangan mencantumkan target angka spekulatif tanpa dasar. Jika target kuantitatif belum diketahui, tuliskan target sebagai usulan awal atau diskusikan di Open Questions).*

---

## 10. OPEN QUESTIONS

Tempat mencatat ketidakpastian, asumsi yang belum terbukti, atau keputusan bisnis/desain yang masih membutuhkan kepastian dari pengguna, klien, atau pemangku kepentingan:

| No | Pertanyaan / Keputusan yang Belum Pasti | Mengapa Perlu Diputuskan? | Potensi Dampak jika Tertunda | Pihak Pengambil Keputusan |
|:--:|---|---|---|---|
| 1 | *[Tuliskan pertanyaan atau isu yang belum jelas]* | *[Alasan urgensi bagi produk]* | *[Pengaruhnya ke alur/fitur]* | *[Pengguna / Klien / Stakeholder]* |
| 2 | *[Tuliskan pertanyaan berikutnya]* | *...* | *...* | *...* |

*(Dilarang mengisi ketidaktahuan dengan asumsi sepihak yang disajikan seolah-olah sudah menjadi fakta atau kesepakatan final).*
