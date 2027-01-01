---
trigger: model_decision
description: 'SIKLUS HIDUP PROYEK: PERAN USER, PETA FASE, CI/CD & INFRA MINIMUM, MODE MAINTENANCE, KALENDER PERAWATAN. Dibaca bila ragu saat: memulai proyek (Sprint 0), menyiapkan CI/CD, server, atau infrastruktur, masuk Sprint Hardening, proyek sudah LIVE (Mode Maintenance), atau ada jadwal perawatan yang jatuh tempo.'
---
# SIKLUS HIDUP PROYEK: PERAN USER, PETA FASE, CI/CD & INFRA MINIMUM, MODE MAINTENANCE, KALENDER PERAWATAN
# Bagian 50. Aturan inti `AGENTS.md` menang bila bertentangan.

# ============================================================
# 50. SIKLUS HIDUP PROYEK DARI AWAL SAMPAI MAINTENANCE
# ============================================================

Modul ini menyambungkan alur sprint (43B-43E) dengan playbook (`playbook/INDEKS.md`)
untuk SELURUH umur proyek: dari ide, arsitektur, database, server, keamanan, CI/CD, sampai perawatan
bertahun-tahun setelah Go Live. Alur sprint yang ada TIDAK diubah; modul ini menambah fase sesudah Go Live
dan kewajiban per fase.

### A. Peran User dan kewajiban agent terhadapnya

User adalah **vibe software engineer**: pemilik dan penanggung jawab proyek dari awal sampai maintenance,
pengambil keputusan, TANPA keharusan menguasai detail teknis mendalam. Karena itu agent WAJIB:

1. **Menerjemahkan standar menjadi pilihan konkret.** Jangan bertanya "mau pakai arsitektur apa?". Sajikan
   rekomendasi dari matriks keputusan playbook (Block AH) + alasan singkat + konsekuensi, lalu minta ACC.
   Satu keputusan per pertanyaan, dengan nilai bawaan yang disarankan.
2. **Memilih bawaan yang aman dan sederhana** (Playbook 0.3, AI.4): modular monolith, PostgreSQL, PaaS/VPS
   tunggal + backup + monitoring, sampai ada bukti kebutuhan lain. Kompleksitas tambahan butuh ADR.
3. **Menjelaskan dengan bahasa awam** (bagian 2, 40): apa yang terjadi, apa yang terdampak, aman atau
   berisiko. Istilah baru dijelaskan atau dirujuk ke `GLOSSARY.md`.
4. **Menolak jalan pintas berbahaya dengan sopan** (bagian 2): bila User meminta melewati keamanan,
   backup, atau gerbang, jelaskan risikonya; bila User tetap memutuskan, catat risiko yang diterima di
   `docs/SPRINT_LOG.md`/ADR sebelum dijalankan (Playbook 0.4).
5. **Mengingatkan kewajiban yang jatuh tempo** (bagian 50 C-D) tanpa menunggu ditanya: di awal sesi
   (`/mulai-sesi` langkah 10) dan di laporan akhir sesi.
6. **Tidak mengklaim kepatuhan** hukum/keamanan/standar sebagai fakta; yang bisa dinyatakan hanya kontrol
   yang sudah dipasang beserta buktinya.

### B. Peta fase -> keluaran wajib -> blok playbook

| Fase | Keluaran wajib (dicatat di dokumen proyek) | Blok playbook | Keputusan User |
|---|---|---|---|
| **Sprint 0** (43B C) | Stack + gaya arsitektur (AH.2), database (AH.1), topologi deploy (AH.4), klasifikasi data & data pribadi (46C), baseline keamanan (46B), rencana CI minimum (50 C.1), rencana backup (RPO/RTO kasar), ADR untuk tiap keputusan | A, B, C, AH, AI, V, W | Stack, hosting, anggaran, Sprint Calendar |
| **Sprint 1** | CI minimum AKTIF di repositori (50 C.1) sebelum fitur pertama digabung; proteksi default branch di server aktif begitu remote ada (48C lapis 3); `.env.example`; struktur modul | M, N, O, P | Penyedia CI/hosting; memasang proteksi branch di forge |
| **Sprint 1..N-1** | Fitur + tes + Feature Catalog; migrasi database lewat berkas berversi; dependensi lewat 46D | D-H, L, O, AN | Scope, prioritas |
| **Sprint N Hardening** (43B D) | Server/infra siap (50 C.2), CD ke staging & produksi, monitoring + alert, backup terjadwal + restore drill pertama, header keamanan, audit dependensi, `OPERATIONS.md` (templat), DPIA bila perlu | I, J, K, M, N, Q, R, S, T, W, AG.5 | ACC Go Live, deploy produksi |
| **LIVE - Maintenance** (50 C.3) | Siklus maintenance bulanan, kalender perawatan (50 D), insiden & hotfix (50 C.4) | T, U, W, Z, S | Prioritas perbaikan, upgrade mayor |

### B2. Kelompok produk: tujuan dan bentuk (sejak AgentForge 1.7.0)

Inti kit sama untuk semua proyek; kelompok hanya MENAMBAH. Naik kelompok (mis. pribadi menjadi dijual) = kerjakan
tambahan yang belum ada sebelum produk dibagikan. Dicatat di `docs/PROJECT.md`: `Tujuan produk:` dan `Bentuk produk:`
(masing-masing boleh lebih dari satu).

| Tujuan | Tambahannya |
|---|---|
| Pribadi | Tidak ada syarat jualan. Cadangan data tetap wajib |
| Internal kantor | Pemilik dan pemutus, hak akses per peran, serah terima, ukuran waktu yang dihemat |
| Pesanan klien | Kontrak, batas lingkup, uji terima, kepemilikan kode tertulis, masa dukungan |
| Komersial | Playbook R.4, tabel biaya per paket (`PRD.md` 3), keadaan langganan (`APP_FLOW.md` 3B) |

| Bentuk | Tambahannya |
|---|---|
| Web | Domain, server, SEO bila publik |
| PWA | Semua milik web, pemasangan, mode luring, uji di iPhone asli |
| Desktop | Installer, tanda tangan kode bila dibagikan, pembaruan, migrasi data di komputer pengguna |
| Aplikasi toko | Akun developer, masa uji, tinjauan toko, aturan pembayaran toko |

Bentuk PWA atau Aplikasi toko: baca `templates/PWA_DAN_TOKO.md` di folder kit acuan (tidak disalin ke proyek) sebelum merencanakannya.

### C. Standar minimum yang dipasang agent (rincian di playbook)

**C.1 CI minimum (paling lambat sebelum fitur pertama digabung di Sprint 1)** — Playbook N.1, N.3, I.5:
1. Dipicu pada Pull Request ke default branch, ditambah tombol jalankan manual. Push tanpa PR tidak memicu CI: regresi lokal di
   gerbang push (36B) sudah mengujinya, dan memicu keduanya menguji komit yang sama dua kali. Repo publik (gratis) atau proyek yang
   dikerjakan lebih dari satu orang boleh menambah pemicu push. Checkout dengan riwayat penuh (mis. `fetch-depth: 0` di GitHub
   Actions) supaya pemindai yang membandingkan dengan default branch bisa jalan.
2. Langkah: instal dari lockfile -> lint/format -> type check (bila bahasa mendukung) -> tes unit/integrasi ->
   pemindaian rahasia (`python tools/pindai_rahasia.py --range "origin/<default>..HEAD"`, tiap komit, atau alat setara) -> audit
   dependensi (mis. `npm audit --omit=dev`, `pip-audit`) -> build.
3. Action pihak ketiga dipatok SHA commit; `permissions:` minimum (`contents: read`); tanpa secret untuk PR
   dari fork. Kredensial cloud lewat OIDC, bukan kunci statis (Playbook I.5).
4. Memasang CI yang hanya menguji = dikerjakan agent tanpa ACC lalu dilaporkan (keputusan User 22 Des 2026; risiko HIGH,
   jadi review independen tetap wajib). ACC User tetap untuk CI yang men-deploy, memakai rahasia, berbayar,
   memakai `pull_request_target` atau `permissions` tulis, dan untuk action di luar `actions/*` (alat pihak ketiga, 14B).
5. Merah di CI = PR tidak di-merge User. Agent tidak melemahkan tes demi hijau (Playbook AJ 22).
   Dilarang melonggarkan konfigurasi linter, type checker, atau tes supaya lulus. Bila memang perlu diubah, jelaskan
   alasannya di laporan.
6. Mulai dari templat `templates/ci/` di folder kit acuan (tidak disalin ke proyek) sesuai stack. Templat hanya menguji: tidak men-deploy, tidak memakai rahasia, dan
   hanya memakai action resmi `actions/*`. CI yang sudah ada tidak ditimpa; bandingkan dengan butir 1 dan 2, lalu tambahkan
   yang kurang.
7. Repo privat memakai jatah gratis akun GitHub. Akun tanpa metode bayar: tidak perlu ACC, karena pemakaian berhenti
   saat jatah habis. Akun dengan metode bayar: agent menyebut perkiraan menit per bulan dan meminta ACC sekali.
8. CI atau hook Git yang belum bisa dipasang (mis. repo belum punya remote) boleh ditunda dengan syarat yang bisa dicek, ditulis di
   `docs/PROJECT.md`: `CI: ditunda sampai <syarat>` atau `Hook Git: ditunda sampai <syarat>`. `/mulai-sesi` memeriksa syaratnya; sudah
   terpenuhi = dipasang di sesi itu. Tanpa syarat = dianggap belum dipasang.

**C.2 Server / infrastruktur minimum (Sprint Hardening)** — Playbook K, M, J, W, S:
1. Bawaan disarankan untuk tim kecil: PaaS terkelola, ATAU satu VPS + Docker Compose + reverse proxy
   (Caddy/Nginx) + backup otomatis + uptime alert (AH.4). Kubernetes/multi-region hanya dengan ADR.
2. Bila VPS: login SSH hanya kunci (password dimatikan), tanpa login root langsung, firewall hanya port
   yang dipakai (mis. 22 dibatasi, 80/443), fail2ban (tanpanya banjir bot bisa memenuhi antrean SSH,
   "Exceeded MaxStartups", dan admin terkunci saat insiden), pembaruan keamanan otomatis, waktu server UTC, container
   non-root dengan image versi terpatok (M.2), TLS otomatis + HSTS. Jalur konsol web/VNC penyedia sudah pernah dicoba.
3. Database tidak terbuka ke internet. **Peringatan Docker:** port yang di-publish Docker (`ports: "5432:5432"`)
   MELEWATI firewall UFW/iptables host. Jangan publish port database/Redis/admin; bila perlu akses lokal pakai
   `127.0.0.1:5432:5432`; verifikasi dari luar server (mis. `nmap` dari mesin lain, atau `ss -tlnp` di server)
   bahwa hanya 80/443 (dan SSH terbatas) yang terbuka. Akun database runtime aplikasi terpisah dari akun
   migrasi: runtime tanpa hak DDL/superuser, migrasi dijalankan dengan akun migrasi atas ACC (bagian 15,
   19E butir 1). Backup memenuhi daftar Kesiapan pulih (butir 7) dan restore drill terbukti (W.2).
4. Rahasia produksi di secret manager / variabel lingkungan platform, BUKAN di repositori atau image (I.5).
5. Monitoring minimum: uptime, error rate, latensi, disk/CPU/memori, sertifikat kedaluwarsa, backup gagal;
   alert ke kanal yang dibaca User.
6. Semua langkah yang menyentuh server/produksi = CRITICAL (bagian 7, 11): agent menyiapkan perintah dan
   penjelasan; eksekusi atas ACC User per tindakan; konfigurasi dicatat di `OPERATIONS.md` + IaC/skrip bila ada.
7. **Kesiapan pulih** (syarat Sprint Hardening; dicatat di `OPERATIONS.md` bagian 5 dan 6A; sejak AgentForge 1.5.0,
   dari kejadian nyata: produksi mati lama, pemantau dan backup ikut di server yang sama; `python tools/cek_kit.py`
   memberi PERINGATAN PULIH bila bagian 5/6A masih templat atau proyek LIVE tanpa `OPERATIONS.md`):
   - RTO dan RPO tertulis (awal wajar usaha kecil: RTO 4 jam, RPO 24 jam).
   - Backup otomatis harian 3-2-1-1-0: 3 salinan, 2 media, 1 di LUAR penyedia server, 1 immutable/offline, 0 galat
     saat uji pulih. Volume berkas (unggahan, media) ikut dicadangkan. Retensi mis. 7 harian + 4 mingguan.
   - Kredensial backup terpisah dari produksi: server yang dibobol tidak bisa menghapus backup.
   - Pemantau uptime di LUAR server yang dipantau, notifikasi ke HP User.
   - DNS di luar penyedia server, TTL pendek (sekitar 5 menit) agar bisa pindah server cepat.
   - Bahan bangun ulang di repo: compose, skrip backup/pemantau, crontab; nama variabel `.env` di `OPERATIONS.md`,
     nilainya di password manager User. Tidak ada skrip operasional yang hanya hidup di server.
   - Tahan tumbang: restart policy container (`unless-stopped`), batas memori per container, swap, peringatan
     disk/memori.
   - Runbook "Server down" terisi (`OPERATIONS.md` 6A) dan gladi bangun ulang di server baru sekali, durasi dicatat
     sebagai RTO nyata. Server siaga/replika database hanya bila bisnis membutuhkan (biaya hampir 2x, AI.4).
8. **Akun cloud** (Google Cloud Console dan sejenis): pemilik, IAM, kunci API, service account, OAuth consent screen,
   budget dan kuota mengikuti Playbook K.3 dan Z.2. Langkah di konsol dikerjakan User lewat blok "UNTUK USER";
   biaya dan rahasia tetap di bawah `AGENTS.md` 17 dan 19C.

**C.3 Mode Maintenance (setelah README berstatus LIVE)** — melengkapi 43B (Sprint Calendar berakhir di Go Live):
1. Pekerjaan pasca Go Live diatur dalam **Siklus Maintenance bulanan** di `docs/TASKS.md` bagian
   "FASE FM — MAINTENANCE", satu tabel per bulan (`M-YYYY-MM`), memakai status, prioritas, risiko, dan bukti
   yang SAMA dengan task sprint (43C-43E).
2. Cabang kerja siklus: `maint/YYYY-MM` dari default branch. `maint/*` dan `hotfix/*` adalah "cabang rilis"
   dalam arti bagian 36B butir 1 dan diperlakukan seperti sprint branch di bagian 32-36B: kata "push", 9 gerbang,
   PR yang di-merge User, tanpa force push. Task paralel di dalamnya tetap memakai `task/*` + worktree (32).
3. Isi siklus: jadwal perawatan yang jatuh tempo (50 D), bug, permintaan perubahan kecil, tech debt (±20%
   kapasitas, Playbook U.2). Fitur besar baru = **mini-sprint** dengan Sprint Goal + ACC User, dicatat di
   `docs/SPRINT_LOG.md` (aturan Sprint 0 tidak diulang; dokumen fondasi diperbarui bila berubah).
4. Akhir siklus: catatan singkat di `docs/SPRINT_LOG.md` (apa yang selesai, perawatan yang dilakukan + bukti,
   yang tertunda), task yang belum selesai dibawa ke siklus berikutnya.
5. README status: `LIVE - Maintenance (siklus M-YYYY-MM)`.
6. **Aplikasi pribadi** (`Tujuan produk: pribadi`) dianggap LIVE sejak dipakai dengan data asli, walau tanpa rilis publik dan target Go Live belum
   ditentukan (ACC User 24 Des 2026). Agent menyebutkannya ke User dan memastikan data asli itu punya backup yang pernah dicoba pulih. Sprint yang
   sedang berjalan diselesaikan dulu, baru status README diubah. Sesudah itu permintaan kecil dan temuan review masuk siklus bulanan (butir 1-3), bukan sprint baru.

**C.4 Insiden & hotfix** — Playbook T, `AGENTS.md` 19D:
1. Insiden produksi: utamakan pemulihan (rollback/maintenance mode sesuai `OPERATIONS.md`; server down: urutan
   `OPERATIONS.md` 6A, data diselamatkan dulu hanya bila backup luar terbaru lebih tua dari RPO) atas ACC User;
   analisis akar masalah sesudah layanan pulih; post-mortem tanpa menyalahkan di `docs/SPRINT_LOG.md`.
2. Kebocoran data pribadi: User yang memutuskan dan mengirim pemberitahuan (UU PDP Pasal 46: paling lambat
   3 x 24 jam); agent menyiapkan kronologi dan data pendukung tanpa menyalin data pribadi.
3. Hotfix: cabang `hotfix/<id>` dari default branch, perbaikan terkecil + tes reproduksi (merah-lalu-hijau),
   gerbang push tetap penuh (gerbang tidak dilewati karena terburu-buru), PR di-merge User, lalu perbaikan yang
   sama dipastikan ada di cabang siklus/sprint aktif.

### D. Kalender perawatan (Mode Maintenance; mulai saat Go Live)

Agent menambahkan butir yang jatuh tempo ke siklus maintenance dan mengingatkan User. Butir yang tidak
relevan untuk proyek ditandai "Tidak berlaku: <alasan>" sekali di `OPERATIONS.md`, bukan dilewati diam-diam.

User dituntun lewat `OPERATIONS.md` bagian 0 (0A cek rutin, 0B sesudah deploy) dan 7A (perawatan server), satu butir per langkah, dengan angka
normal dan batas bertindaknya (sejak AgentForge 1.9.1). Agent mengisi tautannya sebelum Go Live; proyek LIVE yang belum punya bagian itu: salin dari
`templates/OPERATIONS.md` kit tanpa menimpa isi yang ada. Akses ke server tetap mengikuti C.2 butir 6.

| Frekuensi | Butir perawatan | Bukti minimum | Playbook |
|---|---|---|---|
| Setiap deploy | `OPERATIONS.md` 0B: 15 menit, 1 jam, besok paginya; minggu pertama sesudah Go Live atau rilis besar setiap hari | hasil tiap langkah dari User | R, S |
| Mingguan | Periksa alert & log error, uptime, disk & memori, backup terakhir sukses; `/cek-produksi` atas sinyal yang diekspor (D2) | catatan ringkas + tautan dashboard + usulan task | S, W |
| Bulanan | Audit dependensi & patch (CRITICAL/HIGH paling lambat 7x24 jam sejak patch resmi); server sendiri: pembaruan sistem, log, sisa Docker, akses (`OPERATIONS.md` 7A); cek kedaluwarsa sertifikat TLS, domain, kartu/kuota layanan; review biaya cloud & API; review akun dan hak akses (hapus yang tidak dipakai); web publik: Search Console (halaman terindeks, 404, Core Web Vitals lapangan); bersih-bersih cabang/worktree | keluaran audit, daftar tindakan | U.1, Z, H, R.3, 43B G |
| Triwulanan | Restore drill backup termasuk volume berkas (ukur waktu vs RTO, 0 galat); uji ulang pagar (`test_guards.py`, `test_git_hooks.py`); cek End-of-Life runtime, framework, OS, database; review rahasia yang perlu dirotasi (dirotasi User); cek kinerja query/latensi | log restore + durasi, keluaran uji, daftar EOL | W.2, U.1, Q, I.5 |
| Semesteran | Bandingkan versi AI Starter Kit & playbook proyek dengan rilis terbaru (1D) dan usulkan pembaruan selektif; perbarui ancaman (STRIDE ringkas) & DPIA; tinjau `OPERATIONS.md` dan rencana pemulihan bencana | laporan perbandingan + ACC User | 1D, I.2, V, T |
| Saat kejadian | CVE kritis pada dependensi; insiden; kebocoran data (3x24 jam); penyedia mengumumkan penghentian layanan/model; perubahan regulasi | task P0/P1 di siklus aktif | T, V, Y.4 |

### D2. Putaran umpan balik produksi (sejak AgentForge 1.4.0)

Praktik tim besar: masalah di produksi kembali menjadi pekerjaan secara teratur, bukan menunggu dilaporkan.
1. Sumber sinyal produksi (log error, crash, keluhan, kinerja) dicatat di bagian berjudul "Sinyal Produksi" di
   `OPERATIONS.md` (bagian 8 di templat; proyek lama bisa memakai nomor lain). Agent TIDAK
   mengakses server/dashboard produksi langsung: User mengekspor ke `logs/produksi/` (diabaikan Git; data pribadi
   pengguna disamarkan dulu, 19C) atau memberi tangkapan layar.
2. Mingguan saat Mode Maintenance, atau saat User meminta: jalankan `/cek-produksi`. Agent mengelompokkan sinyal
   per pola, memperkirakan dampak, dan MENGUSULKAN task di `docs/TASKS.md` (prioritas menurut bagian siklus task).
   Task baru masuk setelah User setuju.
3. Masalah yang berulang atau lolos ke pengguna berakhir dengan entri `docs/LESSONS.md` setelah diperbaiki
   (bila berlaku umum: kandidat `PITFALLS.md` kit).

### D3. Versi aplikasi (sejak AgentForge 1.4.0; Playbook AP.7)

1. `docs/PROJECT.md` memuat baris `Versi aplikasi: <x.y.z>` (sumber versi bagi `tools/buat_pdf.py` dan laporan).
   Versi juga ada di manifest proyek (mis. `package.json`, `tauri.conf.json`, `Cargo.toml`) dan keduanya sama.
2. Format `MAYOR.MINOR.PATCH`: PATCH = perbaikan bug, MINOR = fitur baru yang tidak merusak, MAYOR = perubahan yang
   memutus kecocokan. Dimulai `0.1.0` sejak awal pengembangan; `1.0.0` = rilis stabil pertama untuk pengguna.
3. Lingkungan (development, staging, production) BUKAN versi: versi yang sama naik dari staging ke production.
   Kandidat di staging diberi akhiran `-rc.N` (mis. `1.2.0-rc.1`); setelah lulus, rilis production `1.2.0`.
4. Saat rilis: naikkan versi di manifest dan PROJECT.md, tulis Release Notes (modul dokumentasi-dan-laporan bagian 29 F).
   Tag anotasi `v<x.y.z>` dibuat dan dikirim SESUDAH PR rilis di-merge, menurut 36B butir 3.

### D4. Saat model AI baru rilis (keputusan User 22 Des 2026)

1. Baca catatan rilis resmi: apa yang berubah, harga, dan versi alat minimum.
2. Pastikan Claude Code di terminal DAN di ekstensi editor memenuhi versi minimum itu, lalu perbarui baris
   `Versi minimum Claude Code: <x.y.z>` di `docs/PROJECT.md`. Nama keluarga model otomatis menunjuk versi baru.
3. Bandingkan pada 3-5 task yang sama dengan model lama dan baru: lulus tidaknya, jumlah langkah, biaya, waktu, dan
   berapa kali berhenti tanpa perlu. Task berbayar mengikuti inti 17. Hasilnya dicatat di `docs/PROJECT.md`.
4. Aturan yang dulu dibuat karena kelemahan model lama boleh diusulkan longgar, SATU aturan per percobaan, dengan ACC
   User. Tidak ikut dilonggarkan: rahasia, push dan merge, database, penghapusan data, deploy, pagar/hook, pemasangan
   alat, biaya/API berbayar (17), konten luar (19F), bukti tes, dan review independen HIGH/CRITICAL.

### E. Umur panjang kit & playbook di proyek

1. Proyek mencatat versi kit DAN versi playbook yang dipakai di `docs/PROJECT.md` (mis. "AgentForge 1.0,
   Playbook v4.0").
2. Pembaruan kit/playbook tidak otomatis (1D butir 3-4): dibandingkan tiap semester atau saat ada rilis baru,
   diterapkan selektif atas ACC User, dicatat di `docs/SPRINT_LOG.md`.
3. Fakta yang bergantung waktu (versi standar, regulasi, fitur platform AI) diverifikasi ulang ke sumber
   resmi sebelum dipakai untuk keputusan penting, walau tertulis di playbook (Playbook 0.7).
