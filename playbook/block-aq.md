<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK AQ — DESAIN DATABASE UNTUK SEMUA STACK (BARU, AgentForge 1.3.0)

Blok ini berlaku untuk database apa pun (PostgreSQL, MySQL, SQLite, dan lainnya). Sebagian besar aturannya lahir dari insiden nyata di proyek yang memakai kit (ditandai "Contoh nyata"); butir tanpa "Contoh nyata" adalah praktik umum yang sengaja diringkas. Aturan yang sudah ditangkap linter, kompiler, atau tes (gaya penamaan, ORM atau SQL mentah, normalisasi bentuk ke-N) tidak diwajibkan. Butir yang sudah ada di aturan inti hanya dirujuk, tidak diulang. Pilihan konkret proyek (konvensi, kamus data, invarian) dicatat di `docs/DATABASE.md`; berkas proyek boleh menambah aturan, tidak boleh melonggarkan blok ini. Rincian topik khusus: G (isolasi, pool, hapus), AN (uang, waktu, audit), R (expand/contract), V (data pribadi).

## AQ.1 Sebelum menulis query atau skema
- Baca skema NYATA lebih dulu (berkas skema/migrasi, atau `SELECT` ke database tes); dilarang menebak nama tabel atau kolom. Rujuk `docs/DATABASE.md` untuk konvensi dan arti kolom.
- Klaim tentang perilaku database (foreign key aktif atau tidak, zona waktu sesi, tingkat isolasi, perilaku driver) dibuktikan dengan satu tes atau `SELECT` sebelum dijadikan task atau dasar perbaikan. Contoh nyata: task prioritas tinggi dibuka karena "foreign key mati", padahal pustaka yang dipakai sudah menyalakannya secara bawaan.

## AQ.2 Penamaan dan kamus data
- Satu konvensi penamaan per proyek, ditulis di `docs/DATABASE.md`; proyek yang sudah punya konvensi tetap memakainya. Konvensi ganda lebih buruk daripada konvensi yang kurang ideal.
- Bahasa nama objek dipilih dan ditulis (mis. Inggris untuk nama tabel/kolom, bahasa pengguna untuk pesan); campuran tanpa aturan tidak boleh bertambah.
- Satu kolom satu makna. Dua kolom dengan arti sama (mis. harga lama desimal dan harga baru bilangan bulat yang disinkronkan manual) adalah cacat: satukan lewat migrasi expand/contract.
- Kamus data di `docs/DATABASE.md` mencatat arti tabel dan kolom yang tidak jelas dari namanya, satuan, dan siapa yang menulisnya.

## AQ.3 Tipe data
- Uang: bilangan bulat satuan terkecil atau `NUMERIC/DECIMAL`, tidak pernah float (AN.1); batas atas nilai divalidasi di server. Biaya yang dipakai untuk tagihan atau kuota tidak hanya disimpan di kolom JSON bebas.
- Waktu kejadian: tipe bertimezone atau UTC (AA.1). Tanggal kalender (tanggal transaksi, jatuh tempo): `DATE` atau teks ISO `YYYY-MM-DD` lokal.
- Zona waktu bisnis ditetapkan di SATU helper aplikasi dan dipakai semua pemfilteran serta pengelompokan per hari; dilarang bergantung pada zona waktu sesi database atau server. Contoh nyata: server UTC memotong hari bisnis pukul 00.00-07.00 WIB sehingga grafik harian dan "hari ini" salah di banyak tempat.
- Fungsi yang membutuhkan "sekarang" atau "hari ini" menerimanya sebagai parameter dari pemanggil, supaya bisa diuji.
- Nilai terbatas (status, jenis) dibatasi di database (`CHECK ... IN (...)` atau tipe enum), bukan hanya di kode.

## AQ.4 Integritas dijaga di database
- Pakai constraint: `NOT NULL`, `CHECK` (termasuk lintas kolom, mis. transfer wajib punya akun tujuan), `UNIQUE` pada kunci alami, dan foreign key dengan aturan hapus yang dipilih per relasi: `RESTRICT` untuk referensi utama, `CASCADE` hanya untuk anak murni, `SET NULL` untuk jejak.
- Invarian data proyek (mis. saldo = saldo awal + efek semua transaksi; total = jumlah rincian) ditulis di `docs/DATABASE.md` dan diuji setiap kali fitur menyentuh data itu. Contoh nyata: beberapa cacat lintas fitur (batal lunas, hapus massal, transfer antar kantong, impor) merusak saldo karena fitur baru tidak memeriksa invarian fitur lain.
- Nilai turunan sebaiknya dihitung; bila disimpan, sediakan pemeriksa konsistensi.

## AQ.5 Penghapusan dan catatan otomatis
- Kebijakan hapus diputuskan PER TABEL (hapus permanen, arsip/soft delete, atau disimpan selamanya) dan ditulis di `docs/DATABASE.md`; tidak ada satu kebijakan wajib untuk semua.
- Menghapus baris yang masih dirujuk ditolak dengan pesan yang menyebut perujuknya.
- Fitur yang MEMBUAT catatan otomatis (anggaran bulan baru, tagihan rutin, salinan periodik) wajib menulis kebijakan "dihapus pengguna berarti apa" (mis. tabel penanda hapus supaya tidak dibuat ulang) dan diuji pada periode yang terlewat dan periode yang baru sebagian terisi. Contoh nyata: pengisian otomatis menghidupkan lagi data yang sudah dihapus pengguna; tertangkap reviewer, bukan tes awal.

## AQ.6 Transaksi dan konkurensi
- Operasi yang terdiri atas beberapa langkah tulis = satu transaksi pada satu koneksi; dilarang membuka koneksi kedua di tengah operasi. Contoh nyata: simpan transaksi, lalu jam, lalu kantong di tiga koneksi terpisah; kegagalan di tengah meninggalkan data setengah jadi.
- Kuota, saldo, batas percobaan, dan penomoran yang bisa diakses bersamaan memakai penguncian atau klaim atomik (G.3), dengan tes pemanggilan bersamaan. Bila kondisi balapan sengaja diterima, catat di daftar risiko `docs/PROJECT.md`.

## AQ.7 Pemisahan baca dan tulis
- Fungsi bernama cek, status, get, ambil, atau gerbang TIDAK BOLEH mengubah data. Perintah tulis diberi nama yang menyatakan efeknya. Contoh nyata: fungsi "gerbang kuota" yang dipanggil hanya untuk membaca ternyata berisi `UPDATE` ke tabel pengguna di database utama.

## AQ.8 Satu sumber untuk aturan batas hak
- Batas hak akses data (paket/langganan, peran, tenant, batas riwayat) diwujudkan sebagai SATU fungsi atau klausa yang dipanggil semua query baru; dilarang menyalinnya per fitur. Contoh nyata: batas riwayat paket bocor di lima fitur berturut-turut karena tiap fitur menulis ulang batasnya.

## AQ.9 Migrasi
- Setiap perubahan skema = berkas migrasi bernomor berurutan; dilarang mengubah skema langsung di konsol. Migrasi yang sudah dijalankan di luar mesin lokal tidak boleh diubah; koreksi = migrasi baru.
- Migrasi hanya MENAMBAH; perubahan yang memutus (ganti nama, ubah tipe, hapus kolom) memakai expand/contract (R, G.5). Untuk aplikasi satu-pengguna yang memigrasi saat dibuka (mis. desktop dengan SQLite), membangun ulang tabel dalam satu langkah migrasi boleh, asal ada cadangan otomatis sebelumnya dan diuji dari skema lama berisi data.
- Satu langkah migrasi = satu transaksi bersama kenaikan versinya. Versi tercatat (mis. `user_version` yang naik di transaksi yang sama, atau tabel pelacak dengan checksum berkas). Bila migrasi bisa "ditandai sudah diterapkan" tanpa dijalankan (mis. untuk database yang dibuat dari skema dasar), penandaan itu wajib memeriksa bukti objek (tabel/kolom benar-benar ada), bukan tanda manual.
- Cadangan dibuat sebelum migrasi ke data asli; aplikasi menolak berjalan pada skema yang lebih baru dari yang dikenalnya tanpa menyentuh data.
- Galat `ALTER` tidak boleh dibuang diam-diam. Membangun ulang tabel yang punya foreign key mengikuti prosedur resmi database (mis. di SQLite mematikan foreign key di luar transaksi).
- Migrasi diuji dari skema lama yang BERISI DATA, bukan hanya dari database kosong.
- Skema dasar (berkas skema awal) dan hasil menjalankan semua migrasi harus sama: satu sumber, atau dibuktikan dengan sidik skema di setiap database tes.
- Tidak ada efek samping database saat modul diimpor (membuat tabel atau membuka koneksi saat import); lakukan saat fungsi dipanggil.
- Pipeline deploy menolak mengganti aplikasi bila ada migrasi tertunda.
- Agent boleh menulis berkas migrasi; menjalankannya ke database asli wajib ACC User (AGENTS.md 11).

## AQ.10 Database tes (bila proyek memakai database tes yang persisten)
- Penjaga koneksi tes di kode dan satu pintu menjalankan tes: aturan inti 16 butir 6 dan standar-rekayasa 23B butir 2-3 (tidak diulang di sini). Tambahan: seed manual atau skrip lain dilarang menulis ke database tes di luar pintu itu. Contoh nyata: seed untuk tangkapan layar di luar kunci tes mengotori regresi. Proyek yang memakai berkas database sementara per tes (mis. folder temp) cukup memastikan tes tidak pernah membuka database asli.
- Pembersih data tes menyaring menurut TARGET baris yang dibuat tes, bukan menurut jenis aksi; jejak bertipe lain yang dibuat tes ikut terhapus.
- Sebelum menyalahkan kode atas kegagalan tes massal, periksa dulu dengan `SELECT` apakah ada data asing di database tes.

## AQ.11 Operasi destruktif pada berkas data
- Memulihkan cadangan, mengimpor yang menimpa, atau mengganti berkas database: buat salinan pengaman dulu DAN sediakan jalan mundur otomatis yang diuji, termasuk saat gagal di tengah (disk penuh, migrasi pascapemulihan gagal).

## AQ.12 Kunci deduplikasi
- Kunci dedup (URL kanonik, nomor eksternal) diuji dengan data nyata yang berparameter. Contoh nyata: kunci URL yang membuang query string membuat semua artikel `read.php?id=N` dianggap satu.

## AQ.13 Performa (bila relevan)
- Indeks untuk foreign key dan kolom yang dipakai filter; jalur daftar tidak menjalankan query per baris (N+1); daftar panjang memakai pagination. Ukur sebelum mengoptimasi (Q). Untuk aplikasi lokal satu pengguna, ini prioritas rendah.

## AQ.14 Data pribadi di jejak audit
- Lihat Block V dan standar-rekayasa 46C butir 5 (masa simpan, minimisasi); tidak diulang di sini.

---

