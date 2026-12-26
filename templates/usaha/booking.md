# Jasa dengan jadwal (booking)

Cocok untuk: salon, barbershop, spa, lapangan futsal/badminton, studio foto, klinik kecil. Belum teruji ke owner.

## Pesan 1: fitur

```
Halo [sapaan]! Aku mau bikinin sistem buat [nama usaha]. Ini daftar fiturnya, jawab "perlu" atau "tidak" per nomor ya. Dibuat bertahap, nggak langsung semua.

DILIHAT PELANGGAN
1. Daftar layanan + harga + lama pengerjaan
2. Lihat jadwal kosong dan booking sendiri
3. Pilih orang atau tempatnya (kapster, dokter, lapangan)
4. Bayar DP waktu booking
5. Ganti jadwal / batal sendiri
6. Pengingat sebelum jadwal

SISTEM USAHA (harus login)
7. Kalender jadwal semua orang / tempat
8. Input booking dari WhatsApp atau yang datang langsung
9. Atur jam kerja dan hari libur
10. Data pelanggan + riwayat kunjungan
11. Paket kunjungan (misalnya bayar 10 dapat 11)
12. Komisi karyawan
13. Jual produk sekalian
14. Laporan: pemasukan, jam paling ramai, yang batal

Dari yang "perlu", 3 mana yang paling kamu butuhin duluan?
Ada yang kamu butuh tapi belum ada di sini?
```

## Pesan 3: jadwal

```
Sekarang jadwalnya:
1. Layanannya apa aja, berapa lama, dan berapa harganya?
2. Ada berapa orang atau tempat yang bisa di-booking barengan?
3. Buka jam berapa sampai berapa? Tiap orang jam kerjanya sama?
4. Perlu jeda antar pelanggan? Berapa menit?
5. Yang datang langsung sama yang booking, siapa yang didahulukan?
6. Kalau pelanggan telat atau nggak datang, gimana?
7. DP-nya balik nggak kalau batal?
```

Menentukan: aturan bentrok jadwal, lama slot, DP, dan pembatalan.

## Sering lupa disebut owner

- Dua orang memesan jam yang sama pada saat bersamaan. Dicegah di database, bukan hanya di tampilan.
- Satu layanan bisa memakai dua hal sekaligus (dokter dan ruangan).
- Harga bisa berbeda di jam ramai, akhir pekan, atau hari libur.
- Karyawan mendadak izin: booking yang sudah masuk dipindah ke siapa?
- Booking yang belum bayar DP: ditahan berapa lama sebelum jamnya dibuka lagi?
- Klausul "DP hangus" yang sepihak bisa bermasalah (UU 8/1999 Pasal 18). Beri tahu User, dan minta owner menulis aturannya dengan jelas
  sebelum pelanggan membayar.
- Klinik: data kesehatan termasuk data pribadi spesifik (UU 27/2022 Pasal 4), dan rekam medis punya aturan sendiri. Versi 1 cukup jadwal,
  tanpa catatan medis.

## Saran tahap pertama

Kalender di sisi usaha, input booking oleh karyawan, dan pencegah bentrok. Booking sendiri oleh pelanggan menyusul sesudah aturannya
terbukti pas.
