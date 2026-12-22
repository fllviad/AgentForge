# GLOSSARY.md

Kamus istilah teknis untuk pemula yang belum berpengalaman dalam pemrograman (coding). Setiap istilah dijelaskan dengan bahasa Indonesia sehari-hari yang mudah dipahami, disertai contoh analogi nyata, dan diurutkan secara alfabetis dari A sampai Z.

Dokumen ini berfungsi sebagai glosarium edukatif pendamping untuk seluruh dokumen AI Starter Kit (`AGENTS.md`, `HANDOVER_PROTOCOL.md`, `TASKS.md`, `RESOURCES.md`). Glosarium ini **bukan sumber kebijakan utama (*policy source*)**; aturan operasional resmi tetap merujuk pada dokumen panduan masing-masing.

**Catatan Riwayat Nama**: File ini sebelumnya bernama `KAMUS.md`. Nama diubah menjadi `GLOSSARY.md` untuk konsistensi internasional dan profesionalisme. Rujukan lama ke `KAMUS.md` di berkas lain sudah diganti (diperiksa ulang 2 November 2026, versi DevAgentCore 1.0).

---

### Cara Membaca Glosarium:
- **Label Kategori**: Tanda di dalam kurung siku menunjukkan konteks istilah:
  - `[Dasar]`: Istilah umum pemrograman dan teknologi.
  - `[AI]`: Kecerdasan buatan, model bahasa, dan sistem agen.
  - `[Keamanan]`: Proteksi data, pencegahan celah, dan izin akses.
  - `[Server & Deploy]`: Infrastruktur peladen, lingkungan komputasi, dan peluncuran.
  - `[Database]`: Penyimpanan, kueri, dan pengelolaan basis data.
  - `[Jaringan]`: Protokol web, komunikasi data, dan lalu lintas internet.
  - `[Pemantauan]`: Observabilitas, pencatatan log, performa, dan metrik sistem.
  - `[Desain]`: Tata letak antarmuka, pengalaman pengguna (UI/UX), dan estetika web.
  - `[Proses Kerja]`: Manajemen tugas, alur Git, pengujian, dan tata kelola proyek.
- **Contoh / Analogi**: Ilustrasi situasi sehari-hari agar konsep teknis mudah dibayangkan.
- **Tanda `(sistem besar)`**: Istilah yang umumnya hanya relevan untuk aplikasi berskala raksasa (perbankan, e-commerce besar, jutaan pengguna). Untuk proyek tahap awal atau berskala kecil-menengah, konsep ini biasanya belum diperlukan.

---

# ============================================================
# MULAI DI SINI: 15 Kata yang Paling Sering Muncul
# ============================================================

Jika Anda baru pertama kali berkolaborasi dengan AI untuk membangun proyek perangkat lunak, pahami terlebih dahulu 15 konsep fondasi ini:

1. **Kode (Code)**: Kumpulan instruksi tertulis yang dibaca dan dijalankan oleh komputer untuk membuat program bekerja.
2. **Repo (Repository)**: Folder khusus proyek yang menyimpan seluruh berkas beserta catatan riwayat perubahannya dari waktu ke waktu, umumnya disimpan di platform Git seperti GitHub.
3. **GitHub**: Layanan berbasis web untuk menyimpan, mencadangkan, mengelola, dan berkolaborasi pada repositori Git.
4. **AI Agent**: Sistem kecerdasan buatan yang tidak hanya merespons teks, tetapi memiliki otonomi untuk melakukan tindakan di lingkungan proyek: membaca berkas, merencanakan tugas, menulis kode, dan mengeksekusi perintah di bawah kendali pengguna. Dalam kit ini, **Main Agent** berperan sebagai satu-satunya orkestrator utama.
5. **Prompt**: Teks instruksi, pertanyaan, atau arahan kerja yang diberikan manusia kepada AI agar menghasilkan jawaban atau tindakan yang sesuai kebutuhan.
6. **Skill**: Berkas petunjuk atau prosedur kerja terstandarisasi yang mengajarkan AI Agent cara menyelesaikan jenis tugas tertentu secara konsisten.
7. **Plugin**: Paket modul tambahan yang memperluas kemampuan aplikasi atau sistem AI dengan peralatan dan integrasi baru.
8. **API (Application Programming Interface)**: "Pintu gerbang" resmi berstandar bagi dua aplikasi agar dapat saling bertukar data atau meminta layanan secara teratur.
9. **API Key**: "Kunci rahasia" berbentuk deretan karakter unik untuk menggunakan API pihak ketiga. Kunci ini merupakan rahasia milik pengguna; agen hanya boleh mengecek keterpasangannya (nama variabelnya ada), tanpa membaca atau menampilkan nilainya.
10. **Token**: Potongan kata atau suku kata terkecil yang diproses dan dihitung oleh model AI. Pemakaian dan biaya AI umumnya dihitung berdasarkan jumlah token masukan dan keluaran.
11. **Frontend**: Bagian aplikasi yang langsung terlihat di layar dan dapat diklik atau disentuh oleh pengguna (antarmuka visual).
12. **Backend**: Bagian aplikasi yang bekerja di balik layar (di server) untuk memproses logika bisnis, mengolah data, dan menjaga keamanan sistem.
13. **Database (Basis Data)**: Tempat penyimpanan data terstruktur secara aman dan rapi (diibaratkan lemari arsip digital berindeks cepat).
14. **Server (Peladen)**: Komputer khusus yang terus menyala dan terhubung ke internet untuk melayani permintaan dari pengunjung aplikasi kapan saja.
15. **Deploy**: Proses memindahkan aplikasi dari komputer lokal pengembang ke peladen agar dapat diakses secara publik di internet.

---

# ============================================================
# A
# ============================================================

### Acceptance Criteria (Kriteria Penerimaan) [Proses Kerja]
Daftar syarat spesifik, konkret, dan terukur yang harus dipenuhi oleh suatu tugas agar dapat dinyatakan selesai dan diterima oleh pengguna.  
*Contoh*: "Formulir pendaftaran harus menolak alamat email tanpa tanda '@' dan menampilkan pesan kesalahan berwarna merah."

### ADR (Architecture Decision Record) [Proses Kerja]
Catatan ringkas yang mendokumentasikan keputusan arsitektur penting beserta konteks, alternatif yang dipertimbangkan, dan konsekuensinya. Disimpan sebagai riwayat agar keputusan di masa lalu bisa dipahami kembali saat ini.  
*Contoh*: "ADR-003: Mengapa kita pilih PostgreSQL bukan MongoDB untuk modul user."

### Agent Monitoring [AI]
Kegiatan memantau aktivitas yang dilakukan oleh AI Agent secara berkelanjutan: perintah yang dijalankan, token yang dihabiskan, perkiraan biaya, durasi proses, hingga potensi pesan kesalahan.  
*Contoh*: Seperti memantau layar monitor kendali untuk melihat progres kerja seluruh staf secara transparan.

### AI Agent [AI]
Lihat penjelasan pada bagian **Mulai Di Sini** nomor 4.

### AI Starter Kit [Dasar]
Kumpulan referensi, panduan peran agen, aturan kerja arsitektur, checklist, dan alur kerja terkurasi yang dapat dipilih serta diadopsi secara bertahap sesuai kebutuhan proyek baru. Bukan cetak biru kaku yang wajib dipasang semuanya; pengecualiannya, dokumen inti proyek dan dokumen operasional agent wajib ada dan berisi di setiap proyek (`AGENTS.md` bagian 29).

### Akses Eksternal (External Access) [Keamanan]
Pengiriman data atau panggilan komunikasi dari lingkungan proyek lokal menuju layanan luar (internet). Demi keamanan, AI Agent wajib meminta persetujuan pengguna sebelum mengirimkan data sensitif atau menghubungkan sistem ke pihak luar.

### Alerts / Peringatan [Pemantauan]
Pesan pemberitahuan otomatis yang dikirimkan sistem saat terjadi kondisi tidak wajar (misalnya server mati mendadak, kuota API hampir habis, atau tingkat error melonjak tajam).

### Anti-Slop [AI] [Desain]
Pedoman evaluasi mutu untuk mencegah hasil kerja AI yang terasa murahan, generik, berulang, atau asal jadi (*slop*). Mencakup kebersihan tampilan UI, penulisan kode tanpa abstraksi berlebihan, dan copywriting yang membumi tanpa istilah klise.

### API [Dasar]
Lihat penjelasan pada bagian **Mulai Di Sini** nomor 8.

### API Gateway [Server & Deploy]
Satu pintu depan utama yang menerima seluruh permintaan dari pengunjung, memverifikasi izin masuk, lalu meneruskannya ke layanan yang tepat di server.  
*Contoh*: Resepsionis di lobi gedung perkantoran besar yang menyaring tamu sebelum mengarahkannya ke lantai ruangan yang dituju.

### API Key [Keamanan]
Lihat penjelasan pada bagian **Mulai Di Sini** nomor 9.

### API Versioning [Jaringan]
Pemberian nomor versi pada alamat API (misalnya `/api/v1/` dan `/api/v2/`) agar pembaruan fitur baru tidak langsung merusak aplikasi klien versi lama yang masih berjalan.

### Audit Kembali (Return Audit) [AI] [Proses Kerja]
Pemeriksaan wajib yang dilakukan Main Agent dan Independent Reviewer di **platform utama** proyek (mis. Claude Code) ketika mereka kembali aktif setelah sempat digantikan platform lain (mis. karena kuota habis). Seluruh pekerjaan platform pengganti diperiksa secara fisik (diff, commit, hasil tes) sebelum task baru diambil. Task yang belum selesai diperiksa dengan status `REVIEW`; task yang sudah `DONE` tetap `DONE` dan temuannya dijadikan task perbaikan baru. Ini bukan peran tambahan; platform utama hanyalah pengaturan proyek di `docs/PROJECT.md`.  
*Contoh*: Dokter jaga malam boleh menangani pasien, tetapi pagi harinya dokter penanggung jawab memeriksa ulang semua tindakan malam itu.

### Autoscaling (sistem besar) [Server & Deploy]
Mekanisme penambahan atau pengurangan kapasitas mesin peladen secara otomatis sesuai dengan lonjakan atau penurunan jumlah pengunjung saat itu.

---

# ============================================================
# B
# ============================================================

### Backpressure (sistem besar) [Server & Deploy]
Sinyal pemberitahuan dari penerima data yang sedang kewalahan kepada pengirim agar memperlambat laju pengiriman data.  
*Contoh*: Petugas kasir meminta antrean pengunjung berhenti melangkah sebentar sampai struk belanja pelanggan di depannya selesai dicetak.

### Backup / Cadangan [Server & Deploy] [Keamanan]
Salinan data cadangan yang disimpan secara terpisah untuk berjaga-jaga apabila terjadi kerusakan, serangan peretasan, atau kesalahan fatal. Backup wajib dipastikan berhasil sebelum melakukan tindakan berisiko tinggi seperti migrasi database.

### Blast-Radius (Radius Dampak) [Proses Kerja]
Istilah untuk menggambarkan seberapa luas dampak suatu perubahan terhadap sistem. Perubahan dengan blast-radius besar berpotensi memengaruhi banyak bagian lain yang terkait.  
*Contoh*: Mengubah fungsi login (blast-radius tinggi) vs mengubah teks tombol (blast-radius rendah).

### Blue-Green Deployment (sistem besar) [Server & Deploy]
Metode pembaruan aplikasi dengan menyediakan dua lingkungan server identik (Biru dan Hijau). Versi baru disiapkan di lingkungan Hijau secara tuntas, lalu lalu lintas pengunjung dialihkan serentak dari Biru ke Hijau. Jika ada masalah, pengunjung dapat langsung dibalikkan ke Biru.

### Bootstrap [Proses Kerja]
Proses inisialisasi awal proyek baru menggunakan standar AI Starter Kit melalui alur kerja terstruktur: **Analyze** (analisis kebutuhan) -> **Select** (pilih aturan/referensi tambahan yang relevan; dokumen inti tetap wajib) -> **Safe Apply** (terapkan secara aman) -> **Report** (laporkan hasil penyesuaian kepada pengguna).

### Branch / Cabang [Proses Kerja]
Jalur kerja mandiri di Git yang disalin dari jalur utama agar pengembang atau agen dapat mengerjakan fitur baru tanpa mengganggu kode yang sedang berjalan stabil. Dalam alur kit ini, cabang kerja utama dinamakan **Sprint Branch**.

### Brute Force [Keamanan]
Metode peretasan dengan mencoba menebak kata sandi atau kode token secara berulang ribuan kali menggunakan komputer otomatis. Dicegah dengan pembatasan frekuensi percobaan (*rate limiting*) dan penguncian akun sementara.

### Build Caching [Server & Deploy]
Penyimpanan hasil kompilasi atau perakitan aplikasi terdahulu yang tidak mengalami perubahan, sehingga proses perakitan berikutnya memakan waktu yang jauh lebih singkat.

---

# ============================================================
# C
# ============================================================

### Cabang Integrasi [Proses Kerja]
Cabang perantara tempat menyatukan berbagai hasil pekerjaan yang sudah diverifikasi sebelum digabungkan ke cabang utama. Dalam alur kerja *Hybrid Git* kit ini, peran cabang integrasi dijalankan langsung oleh **Sprint Branch**, tempat tugas serial diselesaikan dan tugas paralel digabungkan kembali.

### Cache / Caching [Server & Deploy]
Penyimpanan sementara hasil pengolahan data yang sering diakses di memori berkecepatan tinggi agar tidak perlu diambil ulang dari database.  
*Contoh*: Menghafal nomor telepon keluarga di kepala daripada harus selalu membuka buku telepon tebal setiap kali ingin menelepon.

### Cache Invalidation [Server & Deploy]
Aturan penentuan saat isi memori cache harus dihapus dan diperbarui karena data sumber aslinya telah berubah, agar pengguna tidak melihat data lama (usang).

### Canary Release (sistem besar) [Server & Deploy]
Strategi meluncurkan pembaruan perangkat lunak hanya kepada sebagian kecil pengguna (misalnya 5% pengunjung) terlebih dahulu untuk menguji stabilitas di dunia nyata sebelum dirilis ke seluruh pengguna.  
*Contoh*: Burung kenari yang dibawa penambang ke dalam gua untuk mendeteksi gas beracun lebih awal.

### CAP Theorem (sistem besar) [Database]
Teori ilmu komputer yang menyatakan bahwa saat terjadi gangguan jaringan antar-server, sistem terdistribusi hanya dapat memilih salah satu: memastikan data di semua server selalu seragam seketika (**Consistency**), ATAU sistem tetap bisa merespons permintaan pengunjung meski ada data yang tertunda sinkronisasinya (**Availability**).

### CDN (Content Delivery Network) [Jaringan]
Jaringan server perantara yang tersebar di berbagai wilayah geografis untuk menyimpan salinan aset statis (gambar, berkas CSS, video) agar lebih cepat diunduh oleh pengunjung terdekat.

### CI/CD [Server & Deploy]
Rangkaian otomasi pengujian dan peluncuran kode. **CI** (*Continuous Integration*) menguji dan menyatukan kode secara otomatis; **CD** (*Continuous Deployment / Delivery*) menyiapkan atau merilis aplikasi ke server tanpa intervensi manual yang rumit.

### Circuit Breaker (sistem besar) [Server & Deploy]
Pola perlindungan sistem yang otomatis menghentikan sementara panggilan ke layanan luar yang sedang mengalami kegagalan terus-menerus, demi mencegah sistem sendiri ikut macet.  
*Contoh*: Sekring listrik rumah yang otomatis anjlok saat terjadi arus pendek agar rumah tidak kebakaran.

### Clear Konteks (/clear) [AI]
Membersihkan isi percakapan dengan agent (di Claude Code lewat perintah `/clear`; di platform lain dengan membuka chat baru) supaya agent mulai lagi dengan konteks segar. Main Agent memperingatkan User kapan waktunya (kelompok tugas selesai, ganti topik, atau percakapan sudah diringkas otomatis), setelah handover dan memori diperbarui. Keputusan menjalankannya tetap di tangan User.

### Clock Skew (sistem besar) [Jaringan]
Perbedaan mikro pada jam internal antar-server fisik dalam satu jaringan, yang dapat menyebabkan urutan pencatatan peristiwa menjadi tidak akurat.

### cmp (Perbandingan Byte demi Byte) [Proses Kerja]
Perintah pembanding dua berkas byte demi byte; tidak menghasilkan keluaran bila keduanya identik. Dipakai membuktikan bahwa hasil sebuah skrip pengubah massal sama persis dengan berkas yang diharapkan (selisih hanya perubahan yang disengaja).  
*Contoh*: Membandingkan dua salinan dokumen dengan memeriksa tiap huruf satu per satu, bukan hanya "kelihatannya sama".

### Cold Start [Server & Deploy]
Waktu jeda awal yang terasa agak lambat ketika layanan berbasis *serverless* dijalankan pertama kali setelah lama berada dalam kondisi tidak aktif (tidur).

### Commit [Proses Kerja]
Perekaman catatan perubahan kode ke dalam riwayat repositori Git yang dilengkapi pesan ringkas mengenai apa yang diubah. Agen diperbolehkan membuat *local commit* pada titik pemeriksaan (*checkpoint*) yang terbukti lolos uji, sedangkan pengiriman (*push*) ke peladen repositori tetap berada di bawah kendali pengguna.

### Connection Pooling [Database]
Mekanisme penggunaan kembali sambungan koneksi ke basis data yang sudah terbuka sebelumnya, alih-alih membuka sambungan koneksi baru dari nol pada setiap permintaan data.

### Context Window [AI]
Batas maksimal volume teks (diukur dalam satuan token) yang sanggup dibaca dan diingat oleh model AI dalam satu kali percakapan interaktif. Jika batas ini terlampaui, AI akan mulai melupakan konteks percakapan di bagian awal. Karena itu Main Agent memperingatkan User kapan waktu yang baik untuk membersihkan konteks (lihat "Clear Konteks").

### Control Plane (Agent) [AI]
Lapisan sistematis instruksi dan aturan kerja yang mengatur perilaku AI Agent secara menyeluruh (mencakup instruksi sistem utama, aturan operasional, repositori kemampuan/skills, dan batasan eksekusi alat). Struktur ini bersifat universal lintas platform dan tidak terkunci pada folder tertentu.

### Core Web Vitals [Desain]
Standar metrik resmi dari Google untuk mengevaluasi kualitas performa halaman web, mencakup kecepatan muat visual pertama, kelancaran respons klik, dan kestabilan elemen tata letak saat dibuka.

### CORS (Cross-Origin Resource Sharing) [Keamanan]
Standar keamanan peramban (browser) yang mengatur apakah halaman web dari domain A diizinkan meminta data dari server API di domain B. Jika konfigurasinya terlalu longgar, situs jahat bisa menyalahgunakan data pengguna.

### Cost Optimization [Pemantauan]
Upaya terencana untuk memantau, menganalisis, dan menekan pengeluaran biaya infrastruktur komputasi awan, basis data, serta kuota token API model AI.

### Cron Job [Server & Deploy]
Tugas atau perintah komputer yang dijadwalkan untuk berjalan secara otomatis pada waktu-waktu berkala tertentu (misalnya membersihkan berkas sampah setiap hari pukul 02.00 pagi).

### CSP (Content Security Policy) [Keamanan]
Lapisan instruksi keamanan dari server kepada browser pengunjung yang membatasi sumber asal skrip dan aset yang boleh dimuat, sehingga mempersulit peretas menyisipkan kode berbahaya.

### CSRF (Cross-Site Request Forgery) [Keamanan]
Trik peretasan di mana situs jahat memperdaya peramban korban yang sedang aktif login untuk diam-diam mengirimkan perintah berbahaya ke aplikasi kita atas nama korban.

---

# ============================================================
# D
# ============================================================

### Database [Dasar]
Lihat penjelasan pada bagian **Mulai Di Sini** nomor 13.

### Database Indexing [Database]
Struktur data khusus menyerupai "indeks daftar isi buku" pada tabel basis data untuk mempercepat pencarian data secara drastis tanpa perlu memindai seluruh isi tabel dari awal.

### Database Migration [Database]
Pencatatan riwayat perubahan struktur basis data (seperti penambahan tabel baru atau perubahan nama kolom) secara terurut dalam berkas skrip. Agen boleh menganalisis dan menyiapkan berkas migrasi, namun **eksekusi migrasi ke database wajib mendapatkan persetujuan pengguna** dan diawali dengan pencadangan (backup).

### DDoS (Distributed Denial of Service) [Keamanan]
Serangan siber berupa banjir jutaan permintaan palsu dari ribuan perangkat komputer terinfeksi (botnet) secara serentak dengan tujuan melumpuhkan kapasitas server.

### Dead Code [Proses Kerja]
Bagian kode program yang sudah tidak pernah dipanggil, dijalankan, atau digunakan lagi oleh sistem, namun masih tertinggal di dalam repositori.

### Dead Letter Queue (sistem besar) [Server & Deploy]
Antrean penampung khusus untuk pesan atau tugas latar belakang yang gagal diproses berkali-kali oleh sistem, agar dapat diteliti penyebab masalahnya oleh manusia tanpa mengganggu antrean utama.

### Deadlock [Database]
Kondisi kebuntuan sistem di mana dua proses atau transaksi data saling mengunci sumber daya yang dibutuhkan oleh pihak lain, sehingga keduanya terhenti tanpa ada yang bisa selesai.  
*Contoh*: Dua mobil saling berhadapan di gang yang hanya muat satu mobil dan keduanya menolak untuk mundur.

### Definition of Done (DoD) [Proses Kerja]
Daftar kriteria mutu standar yang wajib dipenuhi sebelum suatu tugas dinyatakan tuntas sepenuhnya (status `DONE`), mencakup kode yang bersih, lolos verifikasi bukti kerja, dan pembaruan catatan dokumentasi.

### Dependency / Dependensi [Dasar]
Paket kode, pustaka (*library*), atau modul perangkat lunak buatan pihak luar yang dipasang ke dalam proyek untuk mempercepat proses pembuatan fitur.

### Dependency Hell [Proses Kerja]
Kondisi kekacauan proyek yang timbul akibat beberapa pustaka pihak ketiga saling membutuhkan versi paket lain yang berbeda dan tidak saling kompatibel satu sama lain.

### Deploy [Dasar]
Lihat penjelasan pada bagian **Mulai Di Sini** nomor 15.

### Design Token [Desain]
Nama variabel terstandarisasi untuk menyimpan nilai-nilai dasar desain visual (seperti warna merek, ketebalan sudut kartu, ukuran jarak teks) yang dipakai berulang di seluruh komponen agar antarmuka tampil seragam.

### Disaster Recovery [Server & Deploy]
Rencana darurat dan tata cara pemulihan sistem secara cepat apabila terjadi bencana besar yang merusak infrastruktur server fisik atau menghilangkan pusat data.

### Disk Write Latency [Server & Deploy]
Lama waktu tunda yang diperlukan oleh perangkat keras penyimpanan fisik (hard disk/SSD) untuk menuntaskan perekaman data ke piringan atau memori fisiknya.

### Distributed Lock (sistem besar) [Database]
Mekanisme penguncian hak akses yang berlaku serentak pada banyak server terpisah guna memastikan hanya ada satu server yang mengeksekusi tugas kritis pada momen yang sama.

### Distributed Tracing (sistem besar) [Pemantauan]
Metode pemantauan untuk melacak jejak perjalanan satu permintaan pengguna saat melintasi berbagai modul dan peladen mikro yang berbeda hingga jawaban dikembalikan.

### Distributed Transaction (sistem besar) [Database]
Rangkaian transaksi pengolahan data yang melibatkan beberapa server basis data terpisah; seluruh server harus berhasil memproses tugas secara serentak, atau jika satu gagal maka semuanya harus dibatalkan.

### DNS (Domain Name System) [Jaringan]
"Buku telepon" internet yang menerjemahkan nama domain web yang mudah diingat manusia (seperti `google.com`) menjadi alamat protokol IP numerik peladen tempat situs tersebut berada.

### Docker [Server & Deploy]
Alat untuk membungkus aplikasi beserta seluruh ketergantungannya ke dalam wadah mandiri yang disebut "kontainer", sehingga aplikasi dijamin dapat berjalan dengan perilaku yang sama persis di komputer mana pun.  
*Contoh*: Membawa bekal makanan di dalam kotak makan bersekat; susunan makanannya tetap sama di mana pun kotak itu dibuka.

---

# ============================================================
# E
# ============================================================

### E2E Test (End-to-End) [Proses Kerja]
Pengujian otomatis tingkat tinggi yang mensimulasikan skenario langkah pengguna nyata dari awal hingga selesai (misalnya membuka peramban, mengisi data login, memasukkan barang ke keranjang, dan menekan tombol checkout).

### Essential Stack [AI] [Proses Kerja]
Daftar skill, plugin, MCP, dan alat wajib (`ESSENTIAL_STACK.md`): wajib inti untuk semua proyek, dan wajib bersyarat yang berlaku sesuai jenis proyek (ber-UI, web/backend/deploy, proyek besar, perlu membaca web). Agen mengecek dan memasangnya sendiri di awal sesi setelah satu kali ACC User, lalu alat-alat itu terpanggil otomatis saat tugasnya cocok.

### Kit Update (Jalur Pembaruan Kit) [Proses Kerja]
Cara memperbarui proyek yang sudah berjalan ke versi AgentForge baru (`KIT_UPDATE.md`): agen membandingkan berkas proyek dengan kit (`tools/banding_kit.py`, baca-saja), melaporkan perbedaannya per kelas kepemilikan (TIMPA, BANDING, PROYEK), lalu menimpa atau menggabungkan hanya yang di-ACC User.

### Edge Caching [Jaringan]
Penyimpanan salinan cache konten pada server-server terluar di jaringan global yang letak fisiknya paling dekat dengan posisi geografis pengguna, guna memangkas latensi pengiriman data.

### Effort (Tingkat Penalaran) [AI]
Pengaturan seberapa dalam model AI berpikir sebelum menjawab (mis. medium, high). Makin tinggi, makin teliti tetapi makin lambat dan makin banyak kuota terpakai. Kit menulis pilihan model per TINGKAT (murah/sedang/kuat) beserta effort-nya untuk tiap peran; keamanan, database, payment, dan deploy tidak pernah di bawah high.

### Empty State / Keadaan Kosong [Desain]
Tampilan visual pada antarmuka aplikasi saat suatu halaman belum memiliki data (misalnya kotak masuk yang masih baru dibuat). Prinsip yang jujur: berikan panduan langkah awal yang ramah, bukan mengarang data fiktif.

### Encryption at Rest [Keamanan]
Teknik pengacakan data secara matematis saat data tersebut disimpan secara pasif di dalam hard disk peladen, sehingga data tidak dapat dibaca jika fisik hard disk tersebut dicuri orang.

### Encryption in Transit [Keamanan]
Teknik pengacakan data saat data sedang dikirimkan melalui saluran jaringan internet (misalnya menggunakan sambungan HTTPS) agar tidak dapat diintip di tengah jalan oleh pihak yang menyadap.

### Environment Variable / .env [Keamanan]
Tempat menyimpan pengaturan konfigurasi dan informasi sensitif (seperti kunci API dan kata sandi server) di luar kode program, biasanya di dalam berkas tersembunyi bernama `.env`. Berkas ini dilarang diunggah ke repositori publik; AI Agent hanya boleh memeriksa keberadaan berkas dan NAMA variabelnya; membaca isinya hanya dengan izin pengguna per kejadian, dan nilainya tidak boleh ditampilkan.

### Error Budget (sistem besar) [Pemantauan]
Batas toleransi maksimal terhadap kegagalan atau waktu gangguan (*downtime*) yang masih diizinkan dalam kurun waktu tertentu tanpa melanggar kesepakatan tingkat layanan dengan pelanggan.

### Event-Driven Architecture (sistem besar) [Server & Deploy]
Pola arsitektur perangkat lunak di mana berbagai modul sistem beroperasi dengan cara bereaksi terhadap pemberitahuan peristiwa tertentu (misalnya "pembayaran berhasil"), alih-alih saling memanggil fungsi secara langsung.

### Eventual Consistency (sistem besar) [Database]
Model konsistensi basis data terdistribusi di mana sinkronisasi data pada seluruh salinan server dijamin akan seragam setelah jeda waktu singkat tertentu, meski tidak terjadi secara serempak di detik yang sama.

### Evidence-Based Completion [Proses Kerja]
Prinsip pembuktian kerja di mana suatu tugas baru diakui selesai apabila agen menyertakan bukti nyata yang dapat diverifikasi (misalnya log tes otomatis yang hijau, cuplikan perubahan kode/diff, atau tangkapan layar tampilan). Bukan sekadar klaim lisan.

### Exponential Backoff [Server & Deploy]
Strategi mencoba ulang pengiriman permintaan yang gagal dengan menggandakan interval waktu jeda secara bertahap (1 detik, 2 detik, 4 detik, 8 detik...) untuk memberi waktu pemulihan bagi server yang sedang kewalahan.

---

# ============================================================
# F - G
# ============================================================

### Failover [Server & Deploy]
Mekanisme pengalihan tugas operasional secara otomatis ke server cadangan saat server utama mendadak mengalami gangguan fisik atau padam.

### Feature Catalog (Katalog Fitur) [Proses Kerja]
Tabel di `docs/PROJECT.md` yang mendata setiap fitur aplikasi: namanya, statusnya, cara kerjanya (otomatis atau dipicu tombol), dan letak tombol/menunya. Tujuannya agar pengguna, atasan, maupun AI agent bisa memahami fitur yang ada tanpa harus bertanya atau membaca kode. Fitur yang rumit diberi rincian tambahan di `APP_FLOW.md`; AI agent yang menilai perlu atau tidaknya.  
*Contoh*: Daftar menu di restoran yang menyebut nama hidangan, bahan utamanya, dan cara memesannya.

### Feature Flag [Proses Kerja]
"Saklar" konfigurasi di dalam kode program untuk mengaktifkan atau mematikan fitur tertentu secara langsung tanpa perlu melakukan proses *deploy* atau kompilasi ulang aplikasi.

### Garbage Collection [Server & Deploy]
Proses otomatis di dalam lingkungan pemrograman yang bertugas mengosongkan dan mengembalikan kapasitas memori RAM komputer yang sudah tidak lagi digunakan oleh variabel program.

### Git [Proses Kerja]
Perangkat lunak pengendali versi (*version control system*) yang mencatat setiap riwayat perubahan pada berkas kode, memungkinkan pemulihan ke versi lama dan kolaborasi banyak jalur kerja secara rapi.

### Golden Test [Proses Kerja]
Pengujian yang membandingkan keluaran sebuah proses dengan hasil acuan yang direkam sebelumnya (misalnya sidik jari/hash keluaran). Hasil acuan direkam ulang HANYA dengan bukti bahwa selisihnya memang perubahan yang disengaja, bukan sekadar supaya tes menjadi hijau.  
*Contoh*: Foto kunci jawaban; bila hasil kerja berbeda dari foto, tandanya ada yang berubah dan harus dijelaskan.

### gRPC (sistem besar) [Jaringan]
Protokol komunikasi antar-layanan berkinerja amat cepat yang mentransmisikan data dalam format biner ringkas, umumnya digunakan pada arsitektur layanan mikro berskala besar.

---

# ============================================================
# H - I
# ============================================================

### Hallucination / Halusinasi [AI]
Fenomena di mana model AI menghasilkan jawaban yang terdengar sangat meyakinkan dan percaya diri, namun secara fakta salah, mengada-ada, atau menciptakan kode yang sebenarnya tidak ada.

### Hardening & Go Live [Proses Kerja]
Fase terakhir dalam Sprint Calendar yang WAJIB dialokasikan di sprint terakhir (minimal 1 minggu / 5 hari kerja, disarankan 2 minggu). Mencakup:
- Deployment ke staging & production
- Integrasi payment gateway (production mode)
- Security hardening (audit, pentest, checklist keamanan)
- Performance optimization
- Setup monitoring, logging, alerting
- Backup & rollback plan teruji
- **Go Live**: rilis resmi ke user, announcement, publikasi dokumentasi
- Post-launch monitoring (1-2 minggu pertama)

Tujuan fase ini memastikan aplikasi benar-benar siap digunakan publik, bukan hanya "berfungsi di lokal".

### Harness (Pengukuran Browser) [Proses Kerja] [Desain]
Halaman uji kecil yang memuat CSS asli dan struktur halaman yang meniru aslinya, dibuka di browser sungguhan untuk mengukur tampilan (ukuran, spasi, urutan aturan CSS) sebelum dan sesudah perubahan. Dipakai bila tes statis tidak cukup membuktikan hasil visual.  
*Contoh*: Maket ruangan skala penuh untuk menguji letak perabot sebelum benar-benar memindahkannya.

### Health Check [Server & Deploy]
Pemeriksaan kesehatan berkala yang dikirimkan ke peladen aplikasi untuk memverifikasi apakah program masih merespons dengan normal atau sudah perlu dimulai ulang.

### Helm Chart (sistem besar) [Server & Deploy]
Kumpulan templat konfigurasi siap pakai untuk memudahkan instalasi dan manajemen aplikasi kompleks pada kluster server Kubernetes.

### Hook [AI]
Skrip otomasi khusus yang dipicu untuk berjalan secara mutlak pada momen tertentu (misalnya sesaat sebelum perintah terminal dieksekusi oleh agen) untuk menjamin aturan keamanan tidak terlompati.

### Horizontal Scaling [Server & Deploy]
Peningkatan kapasitas penanganan beban aplikasi dengan cara menambah **jumlah mesin peladen** yang bekerja secara bersamaan (diibaratkan menambah jumlah meja kasir di supermarket saat antrean memanjang).

### Hot Files (Berkas Panas) [Proses Kerja]
Berkas kode yang disentuh oleh hampir seluruh fitur aplikasi (misalnya main router, konfigurasi global, modul query utama). Perubahan pada berkas ini berisiko tinggi memicu konflik, sehingga dalam workflow paralel, hanya satu task/agent yang boleh memodifikasinya pada satu waktu (Hot Files Locking).

### HTTP/2 & HTTP/3 [Jaringan]
Generasi modern protokol transfer data web yang memungkinkan banyak data diminta dan dikirimkan sekaligus secara paralel melalui satu sambungan pipa jaringan tunggal untuk memangkas waktu muat.

### HTTPS / SSL / TLS [Keamanan]
Standar keamanan komunikasi web yang ditandai dengan ikon gembok pada bilah peramban, di mana seluruh pertukaran data diacak menggunakan enkripsi TLS agar terhindar dari penyadapan.

### IAM (Identity and Access Management) [Keamanan]
Sistem pengaturan terpusat untuk mendefinisikan identitas pengguna atau mesin, serta membatasi hak akses tindakan apa saja yang boleh dijalankannya pada infrastruktur sistem.

### Idempotency [Server & Deploy]
Karakteristik suatu operasi di mana eksekusi perintah yang sama berkali-kali akan menghasilkan status akhir yang sama persis seperti jika perintah tersebut hanya dijalankan satu kali. Sangat penting pada pemrosesan transaksi pembayaran agar tidak terjadi tagihan berulang.

### IDOR (Insecure Direct Object Reference) [Keamanan]
Celah keamanan di mana pengguna dapat mengintip atau mengubah data milik orang lain hanya dengan mengganti nomor ID pada alamat web (misalnya mengubah `/profil/10` menjadi `/profil/11`). Ditangkal dengan selalu memverifikasi hak milik data di sisi server.

### Independent Reviewer [AI]
Peran agen peninjau yang berada dalam sesi atau obrolan terpisah dari Main Agent. Bekerja secara independen, bersifat hanya-baca (*read-only*), tidak mengimplementasikan kode yang sedang diperiksanya, dan mengevaluasi hasil kerja berdasarkan bukti nyata untuk meminimalkan bias.

### Infrastructure as Code (IaC) [Server & Deploy]
Metode pengelolaan dan penyediaan server serta jaringan menggunakan berkas kode konfigurasi yang terstruktur, sehingga infrastruktur dapat dibangun ulang secara otomatis dan identik.

### Insiden Keamanan (Security Incident) [Keamanan]
Peristiwa terjadinya pelanggaran keamanan data atau eksploitasi celah nyata pada sistem. Protokol penanganannya mengikuti tahapan: **Contain** (hentikan proses milik agen sendiri yang mengekspos risiko) -> **Protect** (hanya tindakan lokal yang tidak merusak; backup atau mematikan layanan wajib izin pengguna) -> **Analyze** (analisis dampak) -> **Report** (laporkan temuan ke pengguna) -> **Remediate with Approval** (semua perbaikan, termasuk rotasi kunci, setelah disetujui pengguna).

---

# ============================================================
# J - L
# ============================================================

### JWT (JSON Web Token) [Keamanan]
Format token digital ringkas bertanda tangan elektronik yang disimpan oleh peramban pengguna untuk membuktikan status login saat menghubungi server tanpa perlu membebani memori peladen.

### JWT Rotation [Keamanan]
Praktik memperbarui kunci rahasia penandatangan token secara berkala guna membatasi masa berlaku token dan memperkecil risiko penyalahgunaan token yang telah kadaluwarsa atau terpapar.

### Konsolidasi Dokumen [Proses Kerja]
Menyatukan beberapa dokumen yang isinya tumpang-tindih menjadi SATU dokumen sumber kebenaran. Dokumen lama dipindah ke `docs/arsip/` apa adanya, rujukannya diarahkan ke dokumen baru, dan baru dihapus setelah terbukti tidak dirujuk lagi serta disetujui User.

### Kubernetes (sistem besar) [Server & Deploy]
Platform orkestrasi berskala besar untuk mengelola penyebaran, penyesuaian skala, dan pemeliharaan ribuan kontainer aplikasi secara otomatis di banyak peladen fisik.

### Layer 1 / Layer 2 / Layer 3 (Hierarki Instruksi) [AI]
Struktur tiga lapis instruksi agen:
- **Layer 1**: `AGENTS.md` di root - universal entry point yang selalu dibaca.
- **Layer 2**: `.agents/` - SOP operasional agent di proyek target (`HANDOVER_PROTOCOL.md`, `init_prompt.txt`, opsional `rules/` dan `skills/`); tidak boleh bertentangan dengan `AGENTS.md`.
- **Layer 3**: Konfigurasi native platform (`CLAUDE.md` untuk Claude Code, `GEMINI.md` untuk Antigravity) - adapter tipis yang merujuk ke Layer 1 & 2.

Jika terjadi perbedaan antar-layer, aturan di Layer 1 (`AGENTS.md`) selalu menang.

### Leader Election (sistem besar) [Database]
Proses musyawarah otomatis antar-peladen di dalam jaringan terdistribusi untuk memilih satu server utama (*leader*) yang memegang otoritas tunggal untuk mencatat pembaruan data.

### Liveness & Readiness Probe [Server & Deploy]
Dua jenis tes otomatis untuk kontainer peladen: *Liveness* memastikan apakah program masih hidup (atau butuh di-*restart*); *Readiness* memastikan apakah program sudah selesai bersiap untuk menerima kunjungan pengguna.

### LLM (Large Language Model) [AI]
Model kecerdasan buatan berbasis jaringan saraf tiruan berskala masif yang dilatih menggunakan miliaran teks agar memiliki kemampuan memahami konteks dan memproduksi bahasa manusia maupun kode komputer (misalnya Claude, GPT, Gemini).

### Load Balancing [Server & Deploy]
Alat atau teknik untuk membagikan limpahan pengunjung secara merata ke beberapa peladen berbeda agar tidak ada satu peladen pun yang tumbang karena kelebihan beban.  
*Contoh*: Petugas bandara yang mengarahkan antrean penumpang ke loket pemeriksaan imigrasi yang sedang kosong.

### Logging [Pemantauan]
Kegiatan mencatat rekaman kejadian, alur transaksi, dan riwayat pesan galat aplikasi ke dalam berkas log khusus. Data pribadi, sandi, dan kunci rahasia dilarang keras ikut tertulis ke dalam log.

### Long Polling [Jaringan]
Teknik komunikasi web di mana peramban mengajukan pertanyaan ke peladen, dan peladen menahan sambungan tetap terbuka sampai data baru benar-benar muncul sebelum memberikan jawaban.

---

# ============================================================
# M - N
# ============================================================

### Main Agent [AI]
Satu-satunya agen orkestrator utama dan pusat koordinasi proyek yang berinteraksi langsung dengan pengguna. Main Agent mengelola prioritas tugas, menganalisis risiko, mengatur integrasi kode, dan dapat menyelesaikan pekerjaan secara mandiri atau menugaskan sub-agent sementara jika diperlukan.

### Mass Assignment [Keamanan]
Celah keamanan di mana masukan formulir dari pengguna langsung disimpan mentah-mentah ke dalam database tanpa penyaringan, memungkinkan penyerang menyisipkan kolom berbahaya (misalnya diam-diam menyertakan `role: admin`).

### MCP (Model Context Protocol) [AI]
Standar protokol komunikasi terbuka yang menghubungkan model AI dengan sumber konteks eksternal (seperti berkas lokal di laptop, basis data, atau alat eksternal) melalui antarmuka yang terstandarisasi.

### Memory Leak [Server & Deploy]
Kutu (*bug*) pada program di mana memori komputer terus dialokasikan namun lupa dibersihkan setelah selesai digunakan, mengakibatkan pemakaian RAM peladen membengkak hingga akhirnya sistem mati mendadak.  
*Contoh*: Keran air bak mandi yang dibiarkan menetes terus hingga akhirnya air meluap membanjiri seluruh ruangan.

### Merge [Proses Kerja]
Proses menyatukan riwayat perubahan berkas kode dari satu cabang Git ke cabang Git lainnya.

### Merge-tree [Proses Kerja]
Perintah Git tingkat lanjut (`git merge-tree`) untuk mensimulasikan apakah dua cabang kode dapat digabungkan secara mulus tanpa bentrokan (*conflict*), tanpa benar-benar menyentuh berkas fisik di laptop.

### Message Queue [Server & Deploy]
Komponen antrean perantara untuk menampung tugas-tugas komputasi yang berat agar dapat dikerjakan secara bergiliran di latar belakang tanpa membuat pengunjung web menunggu lama.  
*Contoh*: Mesin nomor antrean di kantor bank.

### Metrics [Pemantauan]
Kumpulan angka terukur yang mencerminkan kesehatan dan kinerja sistem (misalnya persentase beban prosesor, waktu respons rata-rata, atau jumlah kunjungan per menit).

### Monitoring [Pemantauan]
Pengawasan sistem secara terus-menerus terhadap metrik performa, catatan log, dan ketersediaan layanan guna mengidentifikasi kejanggalan sebelum dirasakan oleh pengguna akhir.

### Multi-Region Deployment (sistem besar) [Server & Deploy]
Penyebaran infrastruktur aplikasi ke pusat data di berbagai belahan benua sekaligus guna meminimalkan jeda waktu respons serta menjamin kelangsungan hidup sistem jika salah satu kawasan mengalami pemadaman total.

### N+1 Query Problem [Database]
Masalah ketidakefisienan kueri di mana program mengambil 1 daftar data induk, lalu menjalankan kueri tambahan terpisah untuk *setiap baris rinciannya* (jika ada 100 baris, program mengirimkan total 101 kueri), sehingga halaman menjadi sangat lambat dibuka. Solusi: ambil seluruh data sekaligus menggunakan teknik *join* atau kueri terpadu.

### Network Partition (sistem besar) [Jaringan]
Kondisi di mana saluran kabel atau jalur jaringan komunikasi antar-kelompok server di dalam kluster terputus mendadak, membagi kluster menjadi bagian-bagian yang tidak bisa saling berbicara.

### npx / npm / pip [Dasar]
Perintah terminal untuk mengunduh, mengeksekusi, atau memasang paket pustaka kode buatan pengembang lain. Hanya boleh dijalankan setelah memeriksa reputasi dan keaslian sumber paket tersebut.

---

# ============================================================
# O - P
# ============================================================

### Observability [Pemantauan]
Tingkat kemampuan pengembang untuk memahami penyebab masalah yang terjadi di dalam sistem hanya dengan menganalisis keluaran data luarnya (catatan log, data metrik, dan jejak alur *trace*).

### On-Call [Pemantauan]
Jadwal piket siaga bagi anggota tim rekayasa untuk siap siaga merespons dan menanggulangi gangguan darurat sistem yang terjadi di luar jam operasional kerja biasa.

### Optimistic Locking [Database]
Strategi penguncian transaksi data dengan asumsi bentrokan perubahan data sangat jarang terjadi; sistem akan memeriksa apakah ada orang lain yang mengubah data tersebut sesaat sebelum penyimpanan final dilakukan.

### OWASP / OWASP Top 10 [Keamanan]
OWASP (*Open Web Application Security Project*) adalah organisasi nirlaba global di bidang keamanan web. "Top 10" adalah daftar konsensus sepuluh jenis celah kerentanan aplikasi web yang paling berbahaya dan paling sering terjadi di dunia.

### P99 Latency [Pemantauan]
Angka durasi waktu respons yang dialami oleh 1% kelompok pengguna paling lambat. Jauh lebih jujur untuk mengukur performa sistem dibandingkan rata-rata umum (*average*).

### Paritas Kunci Rahasia [Keamanan]
Aturan bahwa SETIAP platform AI yang dipakai proyek punya "kunci" teknis (hook, ignore file, atau aturan izin baca) yang menutup daftar berkas rahasia yang SAMA, walau bentuk kuncinya berbeda per platform. Tujuannya: pindah platform tidak membuka celah agent membaca berkas rahasia.

### Partitioning [Database]
Teknik memecah tabel data berukuran sangat besar menjadi potongan-potongan logis yang lebih ringkas (misalnya membagi data transaksi berdasarkan kelompok tahun) di dalam database yang sama.

### PAT (Personal Access Token) [Keamanan]
Kunci rahasia pengganti kata sandi akun (misalnya akun GitHub) yang digunakan oleh aplikasi atau alat kerja untuk berinteraksi dengan API. Agen dilarang keras mencatat atau menampilkan nilai mentah token ini.  
*Contoh*: Kunci cadangan rumah khusus yang hak putarnya hanya dibatasi untuk membuka pintu pagar depan (hanya baca).

### Path Traversal [Keamanan]
Celah keamanan di mana masukan nama berkas dari pengguna (misalnya mengetik `../../rahasia.txt`) berhasil mengecoh server untuk membuka berkas penting di luar direktori yang diizinkan.

### Penetration Testing / Pentest [Keamanan]
Kegiatan simulasi penyerangan terhadap sistem sendiri yang dilakukan secara terukur dan berizin untuk menemukan titik-titik celah keamanan sebelum ditemukan oleh pihak peretas jahat.

### Peran Agen (Agent Roles) [AI] [Proses Kerja]
Struktur pembagian peran kerja dinamis dalam AI Starter Kit yang terdiri dari:
1. **Main Agent**: Orkestrator utama, perencana tugas, dan pusat interaksi dengan pengguna.
2. **Worker**: Sub-agent sementara untuk menyelesaikan tugas dengan ruang lingkup spesifik.
3. **Specialist**: Sub-agent atau kemampuan sementara untuk menangani bidang keahlian khusus (Keamanan, UI/UX, QA, Optimasi Kinerja).
4. **Independent Reviewer**: Peninjau kode di sesi terpisah yang bersifat baca-saja (*read-only*).  
*Catatan*: Arsitektur ini tidak menggunakan susunan 8 kursi agen permanen yang kaku. Main Agent dapat mengerjakan tugas secara mandiri tanpa harus selalu memanggil sub-agent.

### Pessimistic Locking [Database]
Strategi penguncian data secara ketat di mana baris data langsung dikunci sejak pertama kali dibaca hingga selesai diperbarui, guna mencegah pihak lain mengubah data tersebut pada saat bersamaan.

### Postmortem [Pemantauan]
Sesi analisis dan penyusunan laporan evaluasi setelah terjadinya insiden gangguan sistem untuk merumuskan akar masalah dan langkah pencegahan tanpa budaya saling menyalahkan individu (*blameless*).

### PR (Pull Request) [Proses Kerja]
Permohonan resmi untuk menggabungkan sekumpulan perubahan kode dari suatu cabang tugas ke cabang utama, memberi kesempatan dilakukannya peninjauan kode dan verifikasi pengujian sebelum disatukan. Dalam kit ini, penggabungan dan pengiriman ke cabang *default* selalu berada di bawah kendali pengguna.

### PRD (Product Requirements Document) [Proses Kerja]
Dokumen rencana produk yang merangkum latar belakang masalah, profil pengguna yang dituju, daftar fitur yang akan dibangun, batasan proyek, serta tolok ukur kesuksesan produk.

### Prioritas vs Risiko (Priority & Risk) [Proses Kerja]
Dua atribut penting manajemen tugas yang berbeda secara fundamental:
- **Prioritas (P0-P3)**: Menunjukkan urutan urgensi pengerjaan (P0 adalah darurat/pemblokir utama, P3 adalah penyempurnaan opsional).
- **Risiko (LOW-CRITICAL)**: Menunjukkan tingkat potensi keparahan dampak kerusakan pada sistem apabila terjadi kesalahan dalam pengerjaannya.

### Production Incident [Pemantauan]
Gangguan fungsi atau pemadaman total pada aplikasi yang sedang aktif digunakan oleh pengguna di lingkungan produksi nyata.

### Prompt [AI]
Lihat penjelasan pada bagian **Mulai Di Sini** nomor 5.

### Prompt Injection [AI] [Keamanan]
Upaya memanipulasi keluaran AI dengan menyisipkan instruksi tersembunyi (di dalam halaman web, dokumen, atau berkas masukan) yang memerintahkan AI untuk mengabaikan aturan dasarnya atau membocorkan data rahasia.

### Pub/Sub (Publish/Subscribe) (sistem besar) [Server & Deploy]
Pola arsitektur komunikasi di mana satu pengirim (*publisher*) memancarkan pesan ke topik tertentu, dan banyak penerima (*subscriber*) yang berminat akan menerimanya secara otomatis tanpa saling bergantung satu sama lain.

---

# ============================================================
# Q - R
# ============================================================

### Quality Gates [Proses Kerja]
Titik-titik kendali mutu bertingkat (seperti lulus format penulisan, lolos tes otomatis, review, dan bukti verifikasi) sebelum perubahan diizinkan melangkah ke tahapan berikutnya. Jumlah gerbang yang dipakai disesuaikan dengan tingkat risiko perubahan (*adaptive*): perubahan kecil berisiko rendah cukup verifikasi mandiri + bukti, risiko sedang wajib minimal review atau pengujian, perubahan berisiko tinggi wajib melewati semuanya.

### Query [Database]
Perintah instruksi terstruktur untuk meminta, menyaring, memperbarui, atau menghapus data pada sistem basis data.

### Query Optimization [Database]
Upaya menulis ulang kueri atau menata struktur indeks basis data agar eksekusi pengambilan data berlangsung dalam waktu sesingkat mungkin.

### Race Condition [Server & Deploy]
Kondisi anomali sistem di mana dua proses komputasi memanipulasi data yang sama secara hampir serentak, sehingga hasil akhirnya menjadi kacau tergantung pada siapa yang lebih cepat menyelesaikan proses.  
*Contoh*: Dua pengguna menekan tombol beli untuk satu sisa tiket pesawat terakhir pada detik yang sama; tanpa penguncian yang benar, keduanya tercatat berhasil padahal kursinya hanya ada satu.

### RAG (Retrieval-Augmented Generation) [AI]
Teknik meningkatkan kecerdasan AI di mana model mencari dan membaca kutipan dokumen relevan dari sumber data terpercaya terlebih dahulu, baru kemudian menyusun jawaban berdasarkan fakta dokumen tersebut guna meminimalkan halusinasi.

### Rate Limiting [Keamanan]
Aturan pembatasan kuota panggilan API atau kunjungan per pengguna/alamat IP dalam jangka waktu tertentu (misalnya maksimal 30 permintaan per menit). Permintaan yang melebihi kuota akan ditolak sementara untuk mencegah serangan tebak sandi dan tagihan bengkak.

### Read Replica [Database]
Salinan duplikat basis data yang dikhususkan hanya untuk melayani permintaan pembacaan data, guna meringankan beban kerja basis data utama yang fokus mencatat data baru.

### Regresi Penuh [Proses Kerja]
Pelaksanaan pengujian menyeluruh terhadap seluruh modul sistem untuk memastikan bahwa fitur lama yang sudah stabil tidak ikut rusak akibat penambahan kode baru. Luas dan kedalaman pengujian ditentukan secara proporsional berdasarkan jenis tugas, kompleksitas, risiko, serta batas Quality Gates, bukan kewajiban mutlak pada setiap perubahan kecil.

### Replication [Database]
Proses menduplikasi data dari satu peladen basis data ke peladen basis data lainnya secara terus-menerus untuk keperluan pencadangan dan ketersediaan tinggi.

### Retries [Server & Deploy]
Mekanisme pengulangan otomatis terhadap pengiriman permintaan yang sempat gagal karena gangguan sesaat pada saluran jaringan. Hanya aman dijalankan pada operasi yang bersifat *idempotent*.

### Reverse Proxy [Server & Deploy]
Peladen perantara (seperti Nginx) yang berdiri di garis terdepan untuk menerima koneksi pengunjung luar, menyaring keamanan, mengelola sertifikat HTTPS, lalu meneruskannya ke peladen aplikasi internal.

### Review [Proses Kerja]
Tahapan pemeriksaan independen terhadap hasil pekerjaan kode, arsitektur, atau bukti penyelesaian tugas (misalnya oleh Independent Reviewer atau pengguna). Tahapan ini berbeda dari tahapan *Testing* (pengujian fungsional).

### Rollback [Server & Deploy] [Proses Kerja]
Tindakan membatalkan perubahan dan mengembalikan kondisi kode aplikasi atau konfigurasi server ke versi stabil sebelumnya (*checkpoint* / commit stabil) ketika versi terbaru terbukti menimbulkan masalah.

### Rolling Deployment [Server & Deploy]
Metode pembaruan aplikasi peladen secara bergiliran satu demi satu instans, sehingga aplikasi tetap menyala dan tidak pernah mati total saat proses pembaruan berlangsung.

### Row Level Security (RLS) [Keamanan]
Fitur keamanan langsung pada tabel basis data yang memastikan setiap pengguna hanya memiliki izin untuk membaca atau mengubah baris data miliknya sendiri.

---

# ============================================================
# S
# ============================================================

### Saga Pattern (sistem besar) [Database]
Pola penanganan alur transaksi panjang antar-layanan di mana proses dibagi menjadi serangkaian transaksi kecil bertahap, lengkap dengan prosedur transaksi pembatalan (*compensating action*) apabila salah satu tahapan mengalami kegagalan.

### SAST (Static Application Security Testing) [Keamanan]
Metode pemeriksaan keamanan kode sumber secara statis tanpa perlu menjalankan aplikasinya (seperti seorang editor yang membaca naskah buku untuk mencari kesalahan logika atau celah keamanan).  
*Contoh alat*: Semgrep.

### Schema / Skema [Database]
Rancangan cetak biru struktural pada basis data yang mendefinisikan nama tabel, jenis kolom, tipe data, aturan validasi, dan hubungan relasi antar-tabel.

### Schema Versioning [Database]
Pemberian nomor riwayat versi pada struktur skema basis data agar setiap tahapan evolusi data tercatat dan dapat direplikasi secara teratur di peladen lain.

### Secret Rotation [Keamanan]
Praktik penggantian berkala atau peremajaan segera terhadap kunci rahasia, token akses, atau kata sandi sistem, terutama jika dicurigai pernah terpapar atau bocor. Kunci yang pernah bocor wajib diganti baru, bukan sekadar dihapus dari riwayat.

### Secrets Management [Keamanan]
Prosedur dan sistem penyimpanan aman bagi data sensitif (seperti kredensial database dan kunci API). Agen hanya diperbolehkan memeriksa keberadaan NAMA variabel pengaturannya; membaca isi rahasia hanya dengan izin pengguna per kejadian, dan nilainya tidak boleh ditampilkan.

### Security Headers [Keamanan]
Instruksi tambahan di dalam header balasan peladen kepada peramban pengunjung untuk mengaktifkan perlindungan ekstra (misalnya memaksa browser selalu memakai enkripsi HTTPS dan menolak halaman ditampilkan di dalam bingkai situs lain).

### Semantic Versioning [Proses Kerja]
Standar penomoran versi aplikasi menggunakan pola tiga angka: `MAYOR.MINOR.PATCH` (misalnya `v2.4.1`). Angka mayor naik jika ada perubahan besar yang tidak kompatibel; minor naik jika ada penambahan fitur baru yang aman; patch naik jika ada perbaikan kutu kecil.

### Server-Sent Events (SSE) [Jaringan]
Jalur komunikasi web di mana server dapat memancarkan aliran pembaruan data satu arah secara terus-menerus ke peramban pengunjung melalui sambungan HTTP biasa (misalnya aliran teks ketikan AI atau skor pertandingan langsung).

### Serverless Limits [Server & Deploy]
Batasan teknis yang ditetapkan oleh penyedia komputasi awan nir-peladen (seperti batasan durasi eksekusi per proses atau batasan alokasi memori RAM).

### Service Discovery (sistem besar) [Server & Deploy]
Mekanisme otomatis di mana layanan-layanan mikro di dalam kluster dapat saling menemukan alamat IP dan nomor porta satu sama lain tanpa konfigurasi manual.

### Session / Sesi [Keamanan]
Catatan status interaksi yang menandakan bahwa pengguna sedang aktif login ke dalam aplikasi, disimpan melalui token pengenal aman (*cookie*) yang terlindung dari akses skrip berbahaya.

### Sharding (sistem besar) [Database]
Teknik memecah kumpulan data yang teramat besar ke dalam beberapa mesin basis data fisik yang berbeda berdasarkan kunci pemecah tertentu (misalnya membagi data pengguna per wilayah geografis).

### Skeleton Loader [Desain]
Tampilan kerangka tiruan berwarna abu-abu yang membentuk blok-blok konten saat data sedang diunduh, memberi kepastian visual kepada pengguna mengenai bentuk tata letak yang akan muncul di layar.

### Skill [AI]
Lihat penjelasan pada bagian **Mulai Di Sini** nomor 6.

### SLI / SLO (sistem besar) [Pemantauan]
**SLO** (*Service Level Objective*) adalah target keterandalan kinerja sistem yang disepakati (misalnya 99,9% permintaan harus sukses); **SLI** (*Service Level Indicator*) adalah metrik riil yang diukur di lapangan untuk menilai pencapaian target tersebut.

### Slot Database Tes [Database] [Proses Kerja]
Salah satu dari beberapa database tes terpisah yang dipakai bergantian atau bersamaan agar tes berjalan paralel tanpa saling mengotori data. Skema semua slot HARUS identik dengan slot referensi sebelum dipakai (buktikan dengan sidik jari skema); slot yang tertinggal dari migrasi menghasilkan kegagalan palsu.  
*Contoh*: Beberapa meja ujian dengan soal yang sama persis, sehingga banyak peserta bisa ujian bersamaan.

### Specialist [AI]
Peran sub-agent atau kapabilitas kerja sementara yang dipanggil oleh Main Agent untuk menangani bidang keahlian khusus yang memerlukan perhatian mendalam (seperti Spesialis Keamanan, QA/Testing, Desain UI, atau Optimasi Database). Bersifat sementara sesuai kebutuhan task.

### Sprint [Proses Kerja]
Siklus pengerjaan terencana dalam kurun waktu tertentu untuk menuntaskan sekumpulan tugas terdefinisi dari backlog, dengan menggunakan satu cabang kerja utama (**Sprint Branch**).

### Sprint 0 (Foundation Phase) [Proses Kerja]
Sprint khusus yang dijalankan **sebelum Sprint 1 dimulai**. Fokusnya adalah membangun fondasi proyek yang kokoh agar sprint-sprint berikutnya berjalan lancar dan tidak berantakan.

**Isi Sprint 0 (WAJIB selesai semua sebelum masuk Sprint 1)**:
- Menyusun seluruh dokumen fondasi (PRD.md, APP_FLOW.md, DESIGN_SYSTEM.md, ARCHITECTURE.md, TASKS.md)
- Setup teknis (.gitignore, .gitattributes, .env.example, struktur folder)
- Setup tata kelola (AGENTS.md dan init_prompt.txt disalin utuh, proyek-identitas.md diisi, GLOSSARY.md di-copy)
- Menyusun Sprint Calendar (dari Sprint 0 sampai Hardening & Go Live)
- Membuat Navigator (`README.md`) yang memetakan seluruh dokumentasi
- Quality Gate: seluruh dokumen selesai dan di-ACC User sebelum masuk Sprint 1

**Durasi**: Maksimal 1 minggu (target 3 hari).

**Tujuan**: Mencegah masalah umum di mana proyek berjalan setengah matang karena dokumentasi diselesaikan sambil jalan (misalnya tugas sudah coding duluan, baru bikin TASKS.md di hari ke-20). Sprint 0 memastikan semua dokumen selesai di awal.

### Sprint Branch [Proses Kerja]
Cabang kerja utama di Git untuk menampung seluruh aktivitas pengembangan selama satu siklus sprint. Tugas yang bersifat serial dapat dikerjakan langsung di cabang ini, sedangkan tugas paralel yang independen digabungkan kembali ke sini setelah lolos verifikasi.

### Sprint Calendar [Proses Kerja]
Kalender perencanaan sprint yang **disusun di Sprint 0** dan berlaku dari Sprint 0 sampai Hardening & Go Live. Berisi daftar semua sprint dengan periode, durasi, fokus utama, dan status.

**Karakteristik Sprint Calendar**:
- Direncanakan upfront di Sprint 0 (bukan incremental)
- Mencakup tanggal mulai/selesai setiap sprint
- Total durasi proyek maksimal 3 bulan (ideal 1-2 bulan)
- Sprint terakhir WAJIB dialokasikan untuk Hardening & Go Live
- Sprint Goal per sprint ditetapkan sebagai draft di Sprint 0, disempurnakan saat Sprint Planning
- Detail task per sprint disusun incremental (bukan di Sprint Calendar)
- Perubahan hanya boleh dengan persetujuan User

**Lokasi**: Sumber utama di `docs/TASKS.md`; `README.md` (Navigator) hanya salinan ringkas yang wajib disinkronkan.

### SQL Injection [Keamanan]
Bentuk serangan siber berbahaya di mana peretas menyisipkan perintah kueri SQL jahat ke dalam kolom isian formulir web untuk mencuri atau menghapus isi basis data. Dicegah dengan selalu menggunakan teknik kueri berparameter (*parameterized queries*).

### SSRF (Server-Side Request Forgery) [Keamanan]
Celah keamanan di mana peladen aplikasi dapat diperdaya oleh masukan alamat tautan (URL) dari pengunjung untuk diam-diam mengakses jaringan atau layanan internal yang seharusnya tersembunyi dari publik.

### Status Tugas (Task Status) [Proses Kerja]
Label tahapan siklus hidup pengerjaan suatu tugas di dalam proyek:
- `BACKLOG`: Tugas sudah tercatat, namun belum siap dikerjakan.
- `READY`: Tugas sudah jelas syarat dan penerimaannya, siap dimulai.
- `IN PROGRESS`: Tugas sedang aktif dikerjakan.
- `REVIEW`: Kode atau hasil implementasi sedang diperiksa kelayakannya.
- `TESTING`: Hasil kerja sedang diuji fungsi dan verifikasinya.
- `DONE`: Tugas tuntas sepenuhnya dan dibuktikan dengan bukti nyata.
- `BLOCKED`: Tugas tertahan oleh kendala atau dependensi lain.  
*Catatan*: Tahap REVIEW dan TESTING adalah tahapan terpisah; tidak semua tugas wajib melewati keduanya.

### Subagent / Sub-agent [AI]
Agen AI tambahan sementara (berupa Worker atau Specialist) yang didelegasikan tugas spesifik oleh Main Agent dengan jendela ingatan percakapan tersendiri, agar Main Agent tetap fokus mengoordinasikan proyek secara keseluruhan.

---

# ============================================================
# T - Z
# ============================================================

### Tail Latency [Pemantauan]
Waktu keterlambatan respons terburuk yang dialami oleh sebagian kecil pengguna di ujung sebaran distribusi performa sistem.

### TCP vs UDP [Jaringan]
Dua protokol dasar pengiriman paket data di internet:
- **TCP**: Mengutamakan keandalan dan keterurutan data tanpa boleh ada yang hilang (digunakan untuk situs web, transfer berkas, dan email).
- **UDP**: Mengutamakan kecepatan transmisi tanpa menunggu kepastian paket sampai (digunakan untuk siaran langsung video dan panggilan suara).

### TDD (Test-Driven Development) [Proses Kerja]
Disiplin penulisan kode di mana pengembang menuliskan berkas pengujian otomatisnya terlebih dahulu (yang pasti gagal di awal), baru kemudian menuliskan kode fitur secukupnya sampai seluruh pengujian tersebut lolos hijau.

### Tech Debt (Utang Teknis) [Proses Kerja]
Perbaikan kualitas yang sengaja ditunda demi kecepatan, yang suatu saat harus "dibayar". Di kit ini, pekerjaannya dicatat sebagai task berlabel `[DEBT]` di bagian "TECH DEBT" `docs/TASKS.md`, sedangkan alasan mengambil jalan pintas itu dicatat di `ARCHITECTURE.md` bagian 7 (Decision Log / ADR).  
*Contoh*: Menambal ban dengan lem darurat agar bisa sampai rumah; tambalan itu tetap harus diganti ban baru nanti.

### Terraform [Server & Deploy]
Perangkat lunak pengelola infrastruktur awan populer berbasis kode (*Infrastructure as Code*) yang memungkinkan perancangan server dan basis data melalui deklarasi berkas teks.

### Tes Pengunci [Proses Kerja]
Pengujian regresi yang sengaja mengunci format keluaran secara ketat (misalnya format teks log, struktur cuplikan tampilan, atau nilai konfigurasi) agar perubahan yang tidak disengaja dapat langsung terdeteksi. Disebut juga *locked test* atau "pengunci"; sebelum mengubah teks atau markup, cari dulu semua pengunci yang mengunci bagian itu.

### Testing [Proses Kerja]
Tahapan eksekusi pengujian fungsional dan teknis terhadap aplikasi untuk memastikan kode bekerja sesuai kebutuhan tanpa menimbulkan kerusakan sampingan.

### Thin Adapter (Adapter Tipis) [AI]
Berkas konfigurasi native platform (`CLAUDE.md` untuk Claude Code, `GEMINI.md` untuk Antigravity) yang hanya berfungsi sebagai jembatan tipis untuk merujuk ke `AGENTS.md` dan `.agents/`. Tidak boleh memuat aturan kebijakan utama secara duplikat, karena sumber kebijakan sejati tetap di Layer 1 dan Layer 2. Sejak DevAgentCore 1.4, adapter hanya dibuat untuk platform yang tidak membaca `AGENTS.md` secara otomatis.

### Thread Safety [Server & Deploy]
Karakteristik kode program yang menjamin kebenaran pengolahan data ketika fungsi dijalankan oleh beberapa alur kerja (*threads*) komputasi secara bersamaan di dalam prosesor.

### Throughput [Pemantauan]
Kapasitas volume olah data sistem yang menunjukkan seberapa banyak transaksi atau permintaan yang mampu diselesaikan secara tuntas dalam satu satuan detik.

### Timeout [Server & Deploy]
Batas waktu maksimal yang ditetapkan bagi suatu proses untuk menunggu balasan dari layanan lain sebelum memutuskan untuk berhenti dan menandai proses tersebut gagal, demi mencegah aplikasi menggantung tanpa henti.

### Token [AI]
Lihat penjelasan pada bagian **Mulai Di Sini** nomor 10.

### Uji Mutasi [Proses Kerja]
Metode pengujian untuk menilai seberapa andal berkas tes otomatis kita dalam mendeteksi kesalahan: kode program sengaja dirusak sedikit ("mutan"), lalu rangkaian tes otomatis dijalankan. Jika seluruh tes tetap lolos hijau, berarti pengujian tersebut belum efektif menjaga keamanan kode.  
*Contoh*: Menguji sensor alarm rumah dengan sengaja membuka jendela secara paksa.

### Vertical Scaling [Server & Deploy]
Peningkatan kapasitas penanganan beban aplikasi dengan cara memperbesar spesifikasi **satu mesin peladen yang sama** (misalnya meningkatkan memori RAM dari 16 GB menjadi 64 GB atau menambah inti CPU).

### Vibe Coding [AI]
Paradigma pengembangan aplikasi modern di mana pembuat program mengarahkan alur pembangunan perangkat lunak dengan cara berkolaborasi intensif dan meminta AI Agent menulis serta menguji kode melalui percakapan alami yang terarah.

### WAF (Web Application Firewall) [Keamanan]
Tembok penyaring lalu lintas data di depan aplikasi web yang bertugas memindai dan memblokir serangan siber berbahaya (seperti serangan SQL Injection atau XSS) sebelum mencapai peladen aplikasi.

### Webhook [Jaringan]
Mekanisme pengiriman notifikasi otomatis satu arah dari aplikasi A ke aplikasi B saat suatu peristiwa terjadi (misalnya aplikasi pembayaran mengirim kabar "tagihan sudah dibayar" ke server toko online kita).

### WebSocket [Jaringan]
Saluran komunikasi dua arah (*full-duplex*) yang terus terbuka antara peramban pengunjung dan peladen, memungkinkan keduanya saling bertukar data seketika tanpa jeda waktu (misalnya untuk fitur obrolan langsung dan notifikasi seketika).

### Worker [AI]
Sub-agent sementara yang didelegasikan oleh Main Agent untuk mengerjakan suatu tugas teknis dengan ruang lingkup yang terbatas dan jelas. Worker bukan jabatan agen permanen.

### Worktree [Proses Kerja]
Fitur Git yang memungkinkan repositori yang sama dibuka di beberapa folder kerja fisik berbeda secara paralel, sehingga beberapa tugas mandiri dapat dikerjakan pada saat bersamaan tanpa risiko saling menimpa berkas kerja.

### XSS (Cross-Site Scripting) [Keamanan]
Bentuk serangan siber di mana penyerang menyisipkan skrip kode jahat ke dalam kolom isian publik (seperti kolom komentar), sehingga skrip tersebut otomatis dijalankan di peramban pengguna lain yang mengunjungi halaman tersebut. Dicegah dengan membersihkan (*escaping*) karakter masukan sebelum ditampilkan ke layar.

---

# ============================================================
# TAMBAHAN AGENTFORGE 1.0 (VER.CLAUDE)
# ============================================================

Istilah baru dari modul 46-50 dan playbook ver.claude. Ditaruh di bagian terpisah supaya entri lama tidak bergeser; boleh dipindah ke urutan alfabetis saat AgentForge 1.1 diterima User.

### Context Engineering [AI]
Seni memilih apa yang masuk ke "ingatan kerja" (context window) agent, kapan, dan dalam bentuk apa: aturan inti kecil, modul dibuka saat perlu, bukti disimpan sebagai berkas.  
*Contoh*: Membawa satu map berisi dokumen yang dibutuhkan rapat hari ini, bukan seluruh lemari arsip.

### Data Pribadi Spesifik [Keamanan]
Kelompok data pribadi yang paling sensitif menurut UU PDP (Pasal 4 ayat 2): data kesehatan, biometrik, genetika, catatan kejahatan, data anak, data keuangan pribadi, dan data lain sesuai peraturan. Perlindungannya harus paling ketat.

### DPIA (Penilaian Dampak Pelindungan Data Pribadi) [Keamanan] [Proses Kerja]
Kajian tertulis sebelum membangun fitur yang memproses data pribadi berisiko tinggi: data apa, untuk apa, risikonya bagi orang yang datanya diproses, dan cara menguranginya.

### Eval (Evaluasi Fitur AI) [AI] [Proses Kerja]
Kumpulan contoh soal beserta kriteria jawaban benar untuk menguji fitur AI setiap kali prompt atau model diganti, seperti tes otomatis untuk kode biasa.

### Git Hook [Proses Kerja] [Keamanan]
Skrip kecil yang otomatis dijalankan Git sebelum commit atau push. Di AgentForge 1.1 dipakai untuk menahan rahasia dan push ke default branch, siapa pun yang menjalankan Git (agent mana pun maupun manusia).

### Jejak Audit Append-Only [Database] [Keamanan]
Catatan perubahan data yang hanya boleh ditambah, tidak boleh diedit atau dihapus. Koreksi dilakukan dengan menambah entri pembalik.  
*Contoh*: Buku kas yang salah tulis tidak dihapus pakai tip-ex, tetapi dicoret dan ditulis koreksi di baris baru.

### Pagar (Guard Hook) [AI] [Keamanan]
Sebutan kit untuk skrip hook yang memeriksa perintah agent sebelum dijalankan, lalu menolak, menanyakan ke User, atau meloloskannya. Pagar menangkap kelalaian, tetapi tidak menggantikan aturan.

### Plan Mode [AI]
Mode di Claude Code ketika agent hanya menyusun rencana tanpa mengubah berkas. Dipakai untuk task CRITICAL atau yang menyentuh daftar ACC (`AGENTS.md` 11), sebelum User memberi persetujuan.

### Progressive Disclosure [AI]
Prinsip membuka informasi bertahap sesuai kebutuhan, bukan sekaligus di awal. Kit memakainya untuk modul aturan dan blok playbook.

### Slopsquatting [Keamanan] [AI]
Serangan rantai pasok yang memanfaatkan nama paket karangan AI: model menyarankan paket yang tidak ada, lalu penyerang mendaftarkan nama itu berisi kode jahat. Dicegah dengan memverifikasi paket di registry resmi sebelum dipasang.

### Subagen Bernama [AI]
Subagen dengan definisi tetap di berkas konfigurasi (di Claude Code: `.claude/agents/<nama>.md`) yang mengunci alat, model, dan tingkat berpikirnya, mis. reviewer yang hanya bisa membaca.

### Trifecta Mematikan (Lethal Trifecta) [AI] [Keamanan]
Kombinasi tiga hal yang membuat agent bisa dibobol untuk membocorkan data: akses ke data privat, paparan konten tak tepercaya, dan saluran untuk mengirim data keluar. Satu sesi tidak boleh memegang ketiganya tanpa pengawasan.

### Hotfix [Proses Kerja]
Perbaikan darurat untuk masalah di aplikasi yang sudah LIVE, dikerjakan di cabang `hotfix/<id>` dari default branch dengan perubahan sekecil mungkin, tetapi tetap melewati gerbang push dan Pull Request yang di-merge User.

### Kalender Perawatan [Proses Kerja] [Server & Deploy]
Daftar pekerjaan rutin setelah aplikasi LIVE (mingguan, bulanan, triwulanan, semesteran) seperti cek backup, patch keamanan, restore drill, dan cek sertifikat kedaluwarsa, supaya aplikasi tetap sehat bertahun-tahun.  
*Contoh*: Jadwal servis berkala mobil: ganti oli tiap 5.000 km, cek rem tiap 6 bulan.

### Mode Maintenance [Proses Kerja]
Fase setelah Go Live. Pekerjaan diatur per siklus bulanan (`M-YYYY-MM`) di `docs/TASKS.md` bagian Fase FM, dengan aturan task, Git, dan push yang sama seperti sprint.

### Antigravity [Platform]
Aplikasi/IDE agent AI dari Google yang memakai model Gemini. Membaca `AGENTS.md` dan modul di `.agents/rules/` otomatis, dengan syarat tiap modul punya frontmatter `trigger:` dan ukurannya tidak lebih dari 24.000 byte.  
*Contoh*: Seperti karyawan baru yang hanya membaca map berlabel; map tanpa label diabaikan, dan halaman setelah halaman ke-24 tidak dibaca.

### Berkas INTI (`inti-*`) [Tata Kelola]
Dua berkas di `.agents/rules/` berisi bagian 14-19D, 19F dan 22B-23, 24-45 (19E dan 23B di `standar-rekayasa.md`) `AGENTS.md`. Statusnya sama dengan `AGENTS.md`: selalu berlaku dan selalu dibaca di awal sesi. Dipisah hanya karena batas ukuran berkas di Antigravity.  
*Contoh*: Buku aturan yang dijilid menjadi tiga jilid; isinya tetap satu buku.

### Sinkron Adapter [Alat]
Skrip `tools/sinkron_adapter.py` yang menyalin skill dan subagen dari format Claude Code (`.claude/`) ke format Antigravity (`.agents/`). Salinan tidak boleh diedit langsung, supaya kedua platform selalu memakai isi yang sama.  
*Contoh*: Satu naskah asli yang difotokopi untuk dua kantor; yang diperbaiki selalu naskah aslinya.
