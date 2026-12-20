<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK Z — FINOPS, COST ENGINEERING & SUSTAINABILITY

## Z.1 FinOps principles
Hubungkan setiap keputusan arsitektur dengan biaya operasional. Konfigurasikan billing alerts dan anomaly detection pada cloud console dan API provider. Hapus resource yang sudah tidak digunakan (orphan EBS volumes, unattached static IPs, stale worktrees, dangling docker containers). Terapkan auto-scaling down pada lingkungan staging di luar jam kerja.

## Z.2 Budget, alert, dan batas biaya akun cloud (BARU 1.5.0, dicek ke dokumentasi Cloud Billing 17 Des 2026)
1. Budget + alert per project (Billing > Budgets & alerts), ambang mis. 50%, 90%, 100%, notifikasi ke User.
2. **Budget alert TIDAK menghentikan biaya.** Dokumentasi resmi: budget yang hanya memberi alert tidak membatasi
   pemakaian. Untuk batas keras: budget dengan spend cap pada layanan yang mendukung, atau notifikasi terprogram
   yang mematikan billing project (keputusan User: layanan ikut mati).
3. API berbayar (mis. model AI, Maps): pasang batas kuota per hari di halaman kuota API agar bug atau kunci bocor
   tidak menghabiskan anggaran; saklar fitur berbiaya bawaan MATI (19E butir 4).
4. Review tagihan dan kuota bulanan (modul 50 D).

---

