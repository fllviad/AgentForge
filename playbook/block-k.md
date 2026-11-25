<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK K — CLOUD ARCHITECTURE, SHARED RESPONSIBILITY & PLATFORM ENGINEERING

## K.1 Cloud models & Shared responsibility
- IaaS (kontrol OS & runtime, tanggung jawab patch OS di pengguna), PaaS (platform kelola OS/runtime, pengguna fokus pada aplikasi), Serverless (perhatikan cold start, concurrency limits, dan database connection pooling proxy).
- **Shared Responsibility:** Cloud provider mengamankan infrastruktur fisik (*Security of the Cloud*), customer bertanggung jawab penuh atas konfigurasi IAM, firewall rules, enkripsi data, dan integritas aplikasi (*Security in the Cloud*).

## K.2 Cloud design best practices
- Pisahkan AWS Account / GCP Project untuk setiap environment (Dev, Staging, Production).
- Multi-Availability Zone (Multi-AZ) untuk high availability database dan compute instances.
- Multi-Region HANYA bila tuntutan RTO/RPO dan regulasi data residency membenarkan biaya dan kompleksitas replikasi data.
- Resource Tagging wajib: `Environment`, `Owner`, `Project`, `CostCenter` untuk audit FinOps.

---

