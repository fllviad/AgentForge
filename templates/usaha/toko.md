# Toko dan penjualan barang

Cocok untuk: kelontong, baju, kosmetik, bahan bangunan, grosir, toko online. Belum teruji ke owner.

## Pesan 1: fitur

```
Halo [sapaan]! Aku mau bikinin sistem buat [nama usaha]. Ini daftar fiturnya, jawab "perlu" atau "tidak" per nomor ya. Dibuat bertahap, nggak langsung semua.

DILIHAT PELANGGAN
1. Katalog barang online
2. Pesan lewat WhatsApp dari katalog
3. Belanja dan bayar langsung di web

SISTEM TOKO (harus login)
4. Kasir + cetak struk
5. Scan barcode
6. Stok barang + peringatan mau habis
7. Catat barang masuk dari supplier
8. Harga grosir / harga khusus langganan
9. Catat utang pelanggan + pengingat jatuh tempo
10. Catat utang kita ke supplier
11. Retur dan tukar barang
12. Hitung stok fisik (stok opname)
13. Laporan penjualan, barang paling laku, dan untung
14. Stok nyambung ke marketplace (tahap lanjut)

Dari yang "perlu", 3 mana yang paling kamu butuhin duluan?
Ada yang kamu butuh tapi belum ada di sini?
```

## Pesan 3: barang

```
Sekarang barangnya:
1. Kira-kira ada berapa macam barang?
2. Kirim contoh 5 barang: nama, harga beli, harga jual (foto rak atau nota juga boleh)
3. Ada ukuran, warna, atau varian?
4. Ada yang dibeli per dus tapi dijual satuan?
5. Harganya sama buat semua pembeli, atau ada harga grosir?
6. Ada barang yang punya tanggal kedaluwarsa?
7. Jualan di mana aja? (toko, WhatsApp, marketplace apa)
```

Menentukan: bentuk data barang, varian, satuan, tingkat harga, dan dari mana stok berkurang.

## Sering lupa disebut owner

- Stok di sistem dan di rak pasti pernah berbeda. Harus ada cara menyesuaikan beserta alasannya (rusak, hilang, salah hitung).
- Harga beli berubah. Untung dihitung dari harga beli saat itu, bukan harga terbaru.
- Berjualan saat internet putus: kasir berhenti, atau tetap jalan lalu datanya disamakan?
- Barang terakhir terjual di dua tempat sekaligus (toko dan marketplace).
- Sambungan ke marketplace bergantung pada izin dan perubahan dari marketplace. Jangan dijanjikan di versi 1.
- Diskon: siapa yang boleh memberi, dan sampai berapa?

## Saran tahap pertama

Daftar barang, barang masuk, dan penjualan yang mengurangi stok. Utang pelanggan ikut tahap pertama bila owner mencatatnya di buku setiap
hari.
