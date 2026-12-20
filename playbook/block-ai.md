<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK AI — UNIVERSAL VS CONDITIONAL VS PROJECT-SPECIFIC RULE TIERS

## AI.1 Universal engineering principles (Berlaku untuk SEMUA proyek tanpa kecuali)
- Lindungi credentials dan secrets (dilarang hardcode).
- Validasi semua input eksternal; anggap seluruh input tidak tepercaya.
- Pertahankan integritas data dan tegakkan otorisasi di sisi server.
- Tulis pengujian otomatis untuk alur bisnis penting.
- Gunakan Git version control secara disiplin tanpa staging massal.
- Catat keputusan arsitektur penting dalam ADR.
- Terapkan prinsip Least Privilege.
- Verifikasi perubahan sebelum deklarasi selesai (*Evidence over claims*).

## AI.2 Conditional engineering practices (Diterapkan HANYA jika konteks menuntut)
- Kubernetes & Service Mesh.
- Microservices runtime separation.
- Distributed tracing lintas layanan.
- Redis caching layer & Message queues.
- Multi-region disaster recovery deployment.
- CQRS dan Event Sourcing.
- Infrastructure as Code (Terraform) berskala enterprise.

## AI.3 Project-specific configurations
Teknologi bahasa, framework, konfigurasi port, variabel lingkungan, serta detail skema yang bervariasi antar repositori. **DILARANG** melakukan hardcode pilihan spesifik proyek ke dalam playbook universal ini.

## AI.4 Mandat anti-kompleksitas
**DO NOT** mengimplementasikan teknologi atau infrastruktur kompleks hanya karena tercantum dalam dokumen ini. Pilihlah solusi paling sederhana yang memenuhi kebutuhan fungsional dan batasan risiko proyek.

**Pola over-engineering yang dihindari pada sistem skala awal** (dipindah dari `RESOURCES.md` BLOK D 3, 24 Nov 2026): pemecahan microservices sejak awal (utamakan modular monolith); orkestrasi multi-agen berlapis untuk tugas sederhana; Kubernetes bila satu server atau PaaS cukup; Kafka/event sourcing bila database relasional cukup; vector DB dan RAG kompleks bila full-text search cukup; panel deploy (Dokploy/Coolify) untuk SATU aplikasi Docker Compose di satu VPS, di mana Compose + reverse proxy sudah cukup dan permukaan serangan panel bisa dihindari. Banyak proyek melambat karena kompleksitas sebelum waktunya, bukan karena kurang teknologi.

**Panel deploy (Dokploy, Coolify, EasyPanel)** (dipindah dari `RESOURCES.md` BLOK D, 1.5.0): [BAHAYA] panel adalah halaman login yang menguasai server dan Docker. Dokploy dan Coolify punya riwayat advisory Critical (2026); Coolify: 1 Critical (IDOR) dan 6 High termasuk eksekusi kode jarak jauh sebagai root (25 Jun s/d 2 Jul 2026, diperiksa 9 Nov 2026). Dokploy hanya dipakai bila ketiga syarat terpenuhi (keputusan User 16 dan 18 Des 2026):
1. Lebih dari 2-3 aplikasi di satu server, atau deploy manual sudah berat.
2. Panel TIDAK dibuka ke internet (SSH tunnel atau Tailscale).
3. Versi minimal 0.31.1 (21 advisory, umumnya 12 Nov 2026) dan izin `/etc/dokploy` diperbaiki (`install.sh` membuatnya 0777).

Coolify, EasyPanel, dan panel lain: syarat 1 dan 2 berlaku sama, lalu baca skrip pasangnya sebelum dijalankan, patok versi, ikuti advisory, 2FA. Memasang panel = perubahan infrastruktur, ACC User (`AGENTS.md` 11).

---

