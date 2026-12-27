# Templat pertanyaan per jenis usaha (UMKM)

Dipakai saat ada proyek untuk pemilik usaha yang belum punya brief. Agent menyodorkan daftar fitur dan pertanyaan, owner tinggal memilih.
Templat ini bahan bertanya, bukan spesifikasi: yang tidak dipilih owner tidak dibangun.

## Pilih berkas

| Berkas | Contoh usaha | Inti sistemnya |
|---|---|---|
| `umum.md` | Semua usaha, selalu dipakai | Kondisi sekarang, website, biaya, siapa yang memutuskan |
| `fnb.md` | Warung makan, kafe, minuman, katering | Menu, resep, modal per porsi |
| `toko.md` | Kelontong, baju, bahan bangunan, grosir, toko online | Barang, stok, kasir, utang pelanggan |
| `pesanan-jasa.md` | Laundry, bengkel, servis HP/AC, percetakan, jahit | Nota dan status pengerjaan |
| `proyek.md` | Kontraktor kecil, renovasi, interior, event organizer, agensi | Penawaran, bayar bertahap, biaya per proyek |
| `booking.md` | Salon, barbershop, lapangan, studio foto, klinik kecil | Jadwal yang tidak boleh bentrok |
| `sewa.md` | Kos, kontrakan, rental mobil/alat | Unit, masa sewa, tagihan, jaminan |
| `anggota.md` | Kursus, les, gym, sanggar | Anggota, iuran rutin, kehadiran |
| `produksi.md` | Konveksi, kue, makanan beku, mebel | Pesanan, bahan, tahap produksi |
| `absensi.md` | Usaha apa pun yang punya karyawan | Jam kerja, izin, lembur, rekap |
| `erp.md` | Usaha yang butuh beberapa bagian sekaligus | Menggabungkan berkas di atas secara bertahap |

Usaha campuran: pakai satu berkas utama, lalu ambil fitur yang perlu dari berkas lain (kafe yang punya karyawan = `fnb.md` + `absensi.md`).
Jenisnya tidak ada: mulai dari `umum.md`, lalu susun 10-15 fitur dengan bentuk yang sama.

## Cara pakai (agent)

1. Tanya User: jenis usaha, dan apa yang sudah diketahui. Jangan menanyakan ulang yang sudah terjawab.
2. Siapkan pesan dalam blok kode terpisah supaya bisa disalin User ke WhatsApp. Sesuaikan sapaan dan istilah dengan usahanya. Urutan:
   Pesan 1 fitur (berkas jenis), Pesan 2 kondisi (`umum.md`), Pesan 3 contoh data (berkas jenis), Pesan 4 biaya (`umum.md`, hanya bila
   fiturnya butuh), Pesan 5 penutup (`umum.md`).
3. Kirim satu, tunggu dijawab, baru berikutnya. Owner sibuk: Pesan 1 dan 3 dulu.
4. Hapus fitur yang jelas tidak cocok sebelum dikirim. Usahakan paling banyak 15 nomor.
5. Baca bagian "Sering lupa disebut owner", lalu tanyakan yang relevan sesudah fiturnya dipilih.
6. Ubah jawaban menjadi `PRD.md`: tiga fitur pilihan owner = versi 1, "perlu" lainnya = tahap berikut, "tidak" = di luar lingkup. Yang
   belum dijawab masuk PERTANYAAN/OPEN, tidak ditebak.
7. Kirim balik ringkasan satu layar ke owner untuk disetujui sebelum kode ditulis.

## Aturan

- Data asli pelanggan, gaji, dan nota tidak masuk repo atau contoh demo. Untuk demo pakai data karangan berlabel "contoh demo".
- Sebelum menawarkan membangun, bandingkan dengan aplikasi jadi. Bila aplikasi jadi sudah cukup, katakan itu ke User.
- Aturan hukum dan pajak di sini pengingat, bukan nasihat hukum. Cocokkan dengan sumber resmi saat proyek berjalan.
- Sesudah proyek selesai, fitur yang ditambahkan owner dan pertanyaan yang membingungkan diusulkan ke pemelihara kit, tanpa nama atau
  angka klien.
