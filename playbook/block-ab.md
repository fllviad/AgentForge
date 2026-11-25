<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK AB — PRODUCT ANALYTICS & FEATURE FLAG LIFECYCLE

## AB.1 Feature flags governance
Gunakan feature flags untuk decoupling antara deployment kode dan perilisan fitur (*dark launching*). Setiap flag wajib memiliki nama jelas, pemilik (*owner*), tanggal kedaluwarsa (*expiry date*), dan nilai fallback default yang aman (*fail closed*). Hapus flag dan kode sementara setelah fitur berhasil dirilis penuh.

---

