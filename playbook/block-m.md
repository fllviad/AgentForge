<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK M — DEVOPS, INFRASTRUCTURE AS CODE & HARDENED CONTAINERS

## M.1 Infrastructure as Code (IaC)
- Gunakan Terraform, OpenTofu, atau Pulumi untuk provisioning cloud.
- Simpan state file di remote backend aman (S3 dengan enkripsi SSE dan DynamoDB state locking).
- Review diff (`terraform plan`) sebelum apply. DILARANG melakukan perubahan manual via Cloud Web Console di production (*ClickOps antipattern*).

## M.2 Containerization standards (Docker)
- **Minimal & Trusted Base Images:** gunakan image resmi berbasis Alpine Linux atau Google Distroless.
- **Multi-Stage Builds:** pisahkan stage build dari stage runtime akhir.
- **Rootless Containers:** jalankan container sebagai non-root user (`USER node`, `USER appuser`).
- **Read-Only Root Filesystem:** jalankan container dengan root filesystem read-only (`--read-only`), gunakan temporary volume (`tmpfs`) untuk file sementara.
- **Drop Linux Capabilities:** batasi kernel capabilities (`--cap-drop=ALL` dan tambahkan hanya yang dibutuhkan).
- **Image Pinning:** pin image dependencies menggunakan tag versi spesifik atau SHA256 digest; DILARANG menggunakan tag `:latest` di production.
- DILARANG memanggang secrets/credentials ke dalam docker image layers.

## M.3 Hardening SSH di VPS (BARU 24 Nov 2026, dari IG #168)
Port 22 yang terbuka ke internet langsung dicoba bot setiap hari dengan tebakan username dan password.
1. Cek: `sudo sshd -T | grep -Ei "passwordauth|permitroot"`. Bila masih `yes`, server rawan. Bukti percobaan: `sudo journalctl -u ssh -S today | grep -c "Failed"`.
2. Di laptop: `ssh-keygen -t ed25519`, lalu `ssh-copy-id user@ip-server`.
3. Tes login dari terminal BARU. Tidak ditanya password = kunci jalan.
4. Baru matikan password di `/etc/ssh/sshd_config.d/00-kunci.conf`: `PasswordAuthentication no`, `KbdInteractiveAuthentication no`, `PermitRootLogin no`.
5. `sudo sshd -t && sudo systemctl restart ssh` (di RHEL/Rocky nama service-nya `sshd`).
6. JANGAN menutup sesi SSH yang sedang terbuka sampai login baru terbukti berhasil; sesi lama dipakai untuk memperbaiki bila gagal.
7. Wajib juga (sejak 1.5.0, kejadian Databeat 16 Des 2026): firewall hanya membuka port yang perlu, fail2ban atau sejenisnya (tanpanya banjir bot memenuhi antrean login, SSH menolak dengan "Exceeded MaxStartups" dan admin terkunci saat insiden), pembaruan keamanan otomatis, panel admin (Dokploy/Coolify) tidak dibuka publik (lihat AP.4 dan katalog `RESOURCES.md` BLOK D).
8. Coba sekali jalur konsol web/VNC penyedia sebelum Go Live. Saat MaxStartups, jangan mencoba SSH berulang (menambah antrean); masuk lewat konsol.

---

