<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK AP — SIKLUS HIDUP PROYEK, CI/CD & INFRA MINIMUM, MAINTENANCE (BARU)

## AP.1 Untuk siapa blok ini
Pemilik proyek yang memegang aplikasi **dari ide sampai bertahun-tahun setelah rilis** tanpa harus menjadi ahli setiap bidang (vibe software engineer). Agent wajib menerjemahkan blok-blok teknis playbook menjadi rekomendasi konkret, bawaan yang aman, dan pengingat perawatan; pemilik memutuskan. Implementasi operasionalnya ada di AgentForge modul `siklus-hidup-proyek.md` (bagian 50).

## AP.2 Peta fase
| Fase | Yang harus ada di akhir fase | Blok utama |
|---|---|---|
| Ide & Sprint 0 | Masalah & scope (PRD), alur (APP_FLOW), desain (DESIGN_SYSTEM), stack/arsitektur/database/hosting dipilih lewat matriks AH dan dicatat sebagai ADR, klasifikasi data pribadi, rencana backup kasar, rencana CI | A, B, C, AH, AI, V, W |
| Pembangunan (Sprint 1..N-1) | CI minimum aktif sebelum fitur pertama digabung; fitur dengan tes; migrasi berversi; dependensi terverifikasi | D–H, L, M, N, O, AN |
| Hardening & Go Live | Server/infra aman, CD ke staging & produksi, monitoring + alert, backup + restore drill pertama, header keamanan, audit dependensi, runbook | I, J, K, M, N, Q, R, S, T, W |
| Maintenance (LIVE) | Siklus bulanan + kalender perawatan + alur insiden & hotfix | S, T, U, W, Z |

## AP.3 CI minimum (berlaku untuk proyek sekecil apa pun)
Dipicu di PR ke default branch (ditambah tombol manual; pemicu push hanya untuk repo publik atau tim), checkout riwayat penuh (`fetch-depth: 0`): instal dari lockfile → lint/format → type check → tes → pindai rahasia → audit dependensi → build. Action dipatok SHA, `permissions` minimum, kredensial cloud lewat OIDC (I.5, N.3). CI merah = PR tidak di-merge; tegakkan di server dengan *required status checks* pada proteksi default branch (AM.3).

## AP.4 Infra minimum (Hardening)
Bawaan tim kecil: PaaS terkelola, atau satu VPS + Docker Compose + reverse proxy + backup otomatis + uptime alert (AH.4). Bila VPS: SSH kunci saja, tanpa login root, firewall minimal, pembaruan keamanan otomatis, waktu UTC, container non-root berversi terpatok, TLS otomatis + HSTS, database tidak terbuka ke internet (port yang di-publish Docker melewati UFW/iptables: jangan publish port database/Redis, bind `127.0.0.1` bila perlu, verifikasi dari luar dengan `nmap`), akun database runtime terpisah dari akun migrasi, rahasia di secret manager, monitoring uptime/error/latensi/disk/sertifikat/backup. Semua tindakan ke produksi = CRITICAL, atas ACC pemilik.

## AP.5 Kalender perawatan setelah LIVE
| Frekuensi | Butir |
|---|---|
| Mingguan | alert & log error, uptime, backup terakhir sukses |
| Bulanan | audit dependensi & patch (CRITICAL/HIGH ≤ 7x24 jam), kedaluwarsa sertifikat/domain/kuota, biaya cloud & API, review akun & hak akses, bersih-bersih cabang |
| Triwulanan | restore drill (ukur vs RTO), uji ulang pagar agent, cek End-of-Life runtime/framework/OS/database, review rotasi rahasia, cek kinerja |
| Semesteran | bandingkan versi playbook & AgentForge terbaru (0.7), perbarui ancaman & DPIA, tinjau runbook & rencana pemulihan bencana |
| Saat kejadian | CVE kritis, insiden (Block T), kebocoran data (3x24 jam, Block V), penghentian layanan/model penyedia, regulasi baru |

## AP.6 Insiden & hotfix
Pulihkan layanan dulu (rollback/maintenance mode) atas ACC pemilik, analisis akar masalah sesudahnya, post-mortem tanpa menyalahkan. Hotfix di cabang `hotfix/<id>` dari default branch: perubahan terkecil + tes reproduksi, gerbang push tetap penuh, PR di-merge pemilik, perbaikan dipastikan ikut di cabang kerja aktif.

## AP.7 Versi dan catatan rilis aplikasi (BARU, AgentForge 1.3.0)
- Versi aplikasi memakai SemVer (MAYOR.MINOR.PATCH) dan setiap rilis diberi tag git.
- `CHANGELOG.md` aplikasi ditulis untuk PENGGUNA, dalam bahasa pengguna, dengan kelompok Ditambahkan / Diubah / Diperbaiki / Keamanan; perubahan data atau migrasi yang terasa pengguna disebut.
- Catatan rilis disusun saat rilis dari task yang selesai, bukan direkonstruksi belakangan.

---

