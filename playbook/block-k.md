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

## K.3 Tata kelola akun cloud (Google Cloud Console dan sejenis) (BARU 1.5.0, fakta dicek ke dokumentasi Google Cloud 17 Des 2026)
Semua langkah di konsol dikerjakan User lewat blok "UNTUK USER" (nama menu, tanpa nilai rahasia); agent memverifikasi
hasilnya dari luar. Biaya: `AGENTS.md` 17; rahasia: 19C.
1. **Pemilik:** organisasi/akun milik BISNIS, bukan akun pribadi developer. Lebih dari satu pemilik (mis. pemilik
   bisnis + cadangan) agar akses tidak hilang; hak diberikan lewat grup bila tersedia. Isi "Essential Contacts"
   (Billing, Security, Technical) dengan alamat grup/tim.
2. **MFA** (2-Step Verification) wajib di setiap akun yang punya hak di konsol; untuk pemilik dan billing pakai
   passkey/kunci keamanan (H).
3. **Project per environment** (K.2) dan **peran minimum**: peran bawaan "Owner"/"Editor" tidak untuk pemakaian
   harian; beri peran spesifik per tugas.
4. **Service account tanpa kunci JSON.** Google menyarankan menghindari kunci service account buatan pengguna. Pakai
   service account yang terpasang di resource, impersonation, atau Workload Identity Federation (CI: OIDC, I.5).
   Organisasi baru (sejak 3 Mei 2024) memblokir pembuatan kunci secara bawaan ("Disable service account key
   creation"); jangan dimatikan tanpa alasan tertulis. Bila kunci JSON terpaksa dipakai: disimpan di LUAR folder
   proyek, tidak pernah dikomit (pemindai isi rahasia kit menangkap blok private key), dirotasi oleh User.
5. **Kunci API:** satu kunci per aplikasi/layanan, dibatasi "Application restrictions" (referrer/IP/aplikasi) dan
   "API restrictions" (hanya API yang dipakai). Kunci untuk browser dianggap publik: batasan inilah pengamannya.
6. **OAuth consent screen** (sekarang "Google Auth Platform": Branding, Audience, Clients, Data access): mode
   "Testing" memberi refresh token yang kedaluwarsa 7 hari, jadi aplikasi publik wajib "In production". Scope
   sensitif/terbatas butuh verifikasi Google yang bisa lama (scope terbatas bisa butuh penilaian keamanan):
   rencanakan di Sprint 0, minta scope sesedikit mungkin.
7. **Budget dan kuota:** lihat Z.2.

---

