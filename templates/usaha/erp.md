# ERP untuk usaha kecil (gabungan beberapa bagian)

Cocok untuk: usaha yang punya beberapa bagian dan datanya perlu tersambung. Belum teruji ke owner.
Usaha kecil jarang butuh ERP lengkap. Cari dulu satu bagian yang paling bermasalah; sering kali cukup satu berkas lain di folder ini.

## Pesan 1: bagian mana yang dibutuhkan

```
Halo [sapaan]! Buat sistem [nama usaha], aku mau tahu bagian mana yang paling perlu dibantu. Jawab per nomor: "lancar", "repot", atau "nggak ada" di usaha kamu.

1. Penjualan dan kasir
2. Pesanan dan pengiriman
3. Stok barang atau bahan
4. Beli barang ke supplier
5. Produksi
6. Tagihan dan piutang pelanggan
7. Utang ke supplier
8. Kas masuk dan keluar
9. Laporan untung rugi
10. Absensi dan gaji karyawan
11. Data pelanggan dan promo
12. Laporan gabungan beberapa cabang

Dari yang "repot", mana yang paling bikin rugi waktu atau uang?
Ada data yang sekarang diketik dua kali di tempat berbeda?
```

## Pesan 3: alur satu transaksi

```
Biar kebayang, ceritain satu transaksi dari awal sampai selesai ya:
1. Pelanggan pesan lewat mana, siapa yang nyatet?
2. Siapa yang ngecek barangnya ada atau nggak?
3. Siapa yang nyiapin dan ngirim?
4. Bayarnya gimana, siapa yang ngecek uangnya udah masuk?
5. Akhir bulan, laporannya dibuat siapa dan dari mana?
6. Kirim foto nota, faktur, atau laporan yang dipakai sekarang (nama dan nomornya ditutup aja)
```

Menentukan: bagian yang dibangun duluan, orang di tiap langkah, dan titik data diketik ulang.

## Isi tiap bagian

| Bagian | Berkas |
|---|---|
| Penjualan, stok, pembelian, utang piutang | `toko.md` |
| Pesanan jasa dan status | `pesanan-jasa.md` |
| Bahan dan produksi | `produksi.md` |
| Karyawan | `absensi.md` |
| Biaya dan laba rugi | `umum.md` Pesan 4 |

Kirim daftar fitur dari berkas itu hanya untuk bagian yang dipilih owner.

## Sering lupa disebut owner

- Barang, pelanggan, dan supplier hanya dicatat di satu tempat, lalu dipakai semua bagian.
- Siapa yang menyetujui pembelian, diskon, retur, dan perubahan harga?
- Bulan yang sudah ditutup tidak diubah, hanya dikoreksi.
- Kirim barang antar cabang: selama di jalan, stoknya dicatat di mana?
- Laporan keuangan resmi dan pajak punya aturan sendiri. Sistem ini membantu mencatat, bukan menggantikan akuntan.
- Untuk kebutuhan yang umum, aplikasi jadi bisa lebih murah. Bandingkan dulu.

## Saran tahap pertama

Satu bagian saja, yang paling repot, dipakai sungguhan minimal satu bulan. Bagian kedua dimulai sesudah yang pertama benar-benar dipakai.
