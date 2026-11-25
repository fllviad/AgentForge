<!-- DIBUAT OTOMATIS dari `SOFTWARE_ENGINEERING_PLAYBOOK_ver.claude.md` oleh `tools/pecah_playbook.py`. Jangan diedit di sini. -->

# BLOCK AB — PRODUCT ANALYTICS & FEATURE FLAG LIFECYCLE

## AB.1 Feature flags governance
Gunakan feature flags untuk decoupling antara deployment kode dan perilisan fitur (*dark launching*). Setiap flag wajib memiliki nama jelas, pemilik (*owner*), tanggal kedaluwarsa (*expiry date*), dan nilai fallback default yang aman (*fail closed*). Hapus flag dan kode sementara setelah fitur berhasil dirilis penuh.

---

