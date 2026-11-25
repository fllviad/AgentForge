<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK AN — INTEGRITAS DATA BISNIS — UANG, WAKTU, AUDIT TRAIL (BARU)

Blok ini menambal celah yang paling sering merusak aplikasi retail, HR/payroll, dan ERP, dan belum tercakup di v3.5.

## AN.1 Uang & angka
- DILARANG menyimpan atau menghitung uang dengan `float`/`double`. Gunakan `NUMERIC/DECIMAL` di database dan tipe desimal di kode (mis. `decimal.Decimal`, `BigDecimal`, `big.js`/`decimal.js`), atau integer satuan terkecil (sen).
- Tetapkan **aturan pembulatan tertulis** (mis. half-up ke rupiah terdekat, pembulatan dilakukan di langkah mana) dan tes yang menguncinya. Pembulatan pajak/BPJS/payroll mengikuti aturan resmi yang berlaku dan dicatat di ADR.
- Simpan **mata uang** bersama nilainya bila ada kemungkinan multi-mata-uang. Kurs yang dipakai disimpan bersama transaksi (nilai historis tidak boleh berubah saat kurs berubah).
- Total selalu dihitung dari rincian yang tersimpan; bila total disimpan (denormalisasi), sediakan pemeriksa konsistensi.

## AN.2 Waktu
- Lihat AA.1: kejadian lampau = UTC; jadwal masa depan = waktu lokal + zona IANA; tanggal murni = `DATE`.
- Batas periode (tutup buku, cut-off gaji, laporan harian) didefinisikan dalam zona waktu bisnis yang tertulis, bukan zona server.

## AN.3 Jejak audit
- Data bisnis penting (transaksi, stok, gaji, perubahan hak akses, persetujuan) memiliki jejak audit **append-only**: siapa, kapan (UTC), apa yang berubah (nilai lama → baru), dari mana (IP/perangkat bila relevan), dan alasan bila ada.
- Koreksi dilakukan dengan entri pembalik (*reversal*), bukan mengedit atau menghapus entri lama.
- Akun aplikasi tidak memiliki hak `UPDATE`/`DELETE` pada tabel audit.

## AN.4 Konsistensi operasi
- Operasi yang mengubah saldo/stok memakai transaksi + penguncian yang sesuai (G.3) dan kunci idempotensi (E.2).
- Impor data massal (CSV/Excel) berjalan dalam mode simulasi dulu (jumlah baris terdampak ditampilkan), lalu dijalankan dalam satu transaksi atau per batch dengan catatan yang bisa dilanjutkan.

---

