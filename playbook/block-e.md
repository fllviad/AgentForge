<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK E — BACKEND, APPLICATION ENGINEERING & RESILIENT WORKERS

## E.1 Pengertian
Backend menjalankan logika bisnis, memproses request, memvalidasi identitas dan otorisasi, mengelola persistensi data, menjalankan background work, dan berkomunikasi dengan external services.

## E.2 Backend rules
- Validasi seluruh input di server (schema, types, range, format).
- Terapkan otorisasi ketat di setiap endpoint dan operasi data.
- Tetapkan network timeouts dan socket timeouts pada setiap pemanggilan remote.
- Bungkus operasi multi-step yang membutuhkan konsistensi data dalam atomic database transaction.
- Kendalikan race conditions menggunakan locking atau optimistic concurrency control (version column).
- Batasi request payload size, pagination limit (max page size), dan memory consumption.
- Terapkan centralized error handling; jangan ekspos internal stack traces, database queries, atau server paths ke client.
- Gunakan Idempotency Keys pada alur pembayaran atau mutasi data sensitif untuk mencegah duplikasi akibat network retry.

## E.3 Background processing & Job queues
- Gunakan queue/worker (Redis BullMQ, Celery, Sidekiq, RabbitMQ) untuk tugas berat (>500ms).
- Desain setiap job agar bersifat **Idempotent** (*at-least-once delivery*).
- Konfigurasikan retry policy dengan Exponential Backoff dan Jitter.
- Terapkan Dead-Letter Queue (DLQ) untuk job gagal setelah batas retry habis; sediakan alerting dan replay tooling.

## E.4 Pola backend yang sering dibutuhkan (BARU 24 Nov 2026)
*Dari unggahan komunitas (IG #50, #68, #79) dan `RESOURCES.md` BLOK E 5 (ide alur otomasi).*
1. **Kelas error terpusat (#50)**: satu kelas seperti `HttpError(status, code, message, fieldErrors?)` dilempar dari mana saja dan dipetakan oleh SATU handler ke respons yang konsisten. Pesan ke pengguna aman (tanpa stack trace); detail teknis hanya ke log (I.7.1 butir 5).
2. **Webhook vs WebSocket (#68)**: webhook = server A mengirim HTTP POST ke URL B saat peristiwa terjadi (satu arah, asinkron; contoh notifikasi pembayaran berhasil); wajib verifikasi tanda tangan dan idempotensi. WebSocket = koneksi dua arah yang tetap terbuka untuk data waktu nyata (chat, kolaborasi). Bila hanya server ke browser, SSE lebih sederhana.
3. **Idempotensi pembayaran (#79)**: klik bayar dua kali atau retry jaringan tidak boleh menagih dua kali. Klien mengirim `Idempotency-Key` unik per maksud transaksi; server menyimpan kunci + hasil, dan request berikutnya dengan kunci sama mengembalikan hasil pertama tanpa efek baru. Webhook diproses berdasarkan ID event yang disimpan (lihat AN.4).
4. **Ide alur otomasi bisnis (n8n atau sejenisnya)**:
- **20 Ide Alur Otomasi Penjualan & Leads (n8n Workflow Inspiration)**:
  1. Sinkronisasi formulir prospek situs langsung ke CRM dan notifikasi pesan instan tim penjualan.
  2. Pengayaan data domain prospek secara otomatis dari sumber publik sebelum ditindaklanjuti.
  3. Pembersihan dan validasi alamat email pendaftar baru sebelum masuk ke antrean newsletter.
  4. Pengingat otomatis tindak lanjut prospek jika belum ada interaksi dalam 48 jam.
  5. Pengiriman ringkasan transaksi harian secara terjadwal ke channel komunikasi tim.
  6. Otomasi pembuatan invoice dan pengiriman kwitansi setelah webhook pembayaran terverifikasi.
  7. Penjadwalan onboarding email berseri berbasis status keaktifan akun pengguna.
  8. Notifikasi instan saat terjadi pembatalan langganan beserta formulir survei alasan.
  9. Pemantauan reputasi brand dan mention media sosial yang dirangkum mingguan.
  10. Ekstraksi otomatis lampiran PDF transaksi untuk pencatatan di spreadsheet internal.
  11. Rotasi penugasan prospek baru ke agen penjualan secara round-robin adil.
  12. Pengiriman kupon apresiasi otomatis untuk pelanggan yang mencapai batas transaksi tertentu.
  13. Sinkronisasi data kontak antara platform event daring dan basis data CRM.
  14. Peringatan dini saldo kuota API eksternal yang mendekati batas minimal.
  15. Pengarsipan otomatis tiket bantuan pelanggan yang telah berstatus selesai.
  16. Pembuatan draf proposal penawaran terstandarisasi berdasarkan input formulir survei.
  17. Notifikasi pembaruan status pengiriman barang dari logistik ke nomor WhatsApp pelanggan.
  18. Pemindaian ulasan baru di platform publik dan pengkategorian sentimen via AI.
  19. Otomasi pencatatan absensi atau log aktivitas tim ke repositori arsip.

---

