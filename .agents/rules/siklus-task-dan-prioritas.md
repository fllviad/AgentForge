---
trigger: model_decision
description: 'SIKLUS TASK, PRIORITAS, RISIKO, ESTIMASI (bagian 7 rincian, 43C, 43D, 43E). Dibaca bila ragu saat: mengubah status task, memberi prioritas/risiko/estimasi, ragu menentukan kelas risiko, mengatur batas WIP, atau User minta contoh/prototipe dulu.'
---
# SIKLUS TASK, PRIORITAS & RISIKO, ESTIMASI & WIP
# Aturan inti `AGENTS.md` menang bila bertentangan.

# ============================================================
# 43C. TASK LIFECYCLE
# ============================================================

Setiap task dalam proyek mengikuti status daur hidup (lifecycle) standar berikut:

- `BACKLOG`: Task telah dicatat tetapi belum siap dikerjakan (memerlukan
  detail/kriteria).
- `READY`: Kebutuhan task jelas, kriteria penerimaan terdefinisi, dependensi
  siap, dan siap dikerjakan.
- `IN PROGRESS`: Task sedang aktif dikerjakan oleh Main Agent atau Worker.
- `REVIEW`: Pemeriksaan kualitas kode, kesesuaian arsitektur, dan kepatuhan
  guardrail (dilakukan oleh Independent Reviewer atau Main Agent).
- `TESTING`: Pengujian fungsional, integrasi, regresi, atau pengujian perilaku
  sistem.
- `DONE`: Seluruh acceptance criteria dan verifikasi berbasis bukti terpenuhi
  secara lengkap. `DONE` ≠ diterima User: penerimaan User (*User Accepted*)
  adalah keputusan terpisah milik User, dicatat di kolom Bukti `docs/TASKS.md`,
  dan wajib untuk gerbang penting (Quality Gate Sprint 0, rilis, Go Live).
- `BLOCKED`: Task terhambat oleh dependensi eksternal, anomali, atau keputusan
  yang menunggu User.

### A. Aturan Tahapan

1. REVIEW dan TESTING adalah dua tahapan yang BERBEDA. REVIEW memeriksa kode
   dan kesesuaian; TESTING memverifikasi eksekusi dan perilaku fungsional.

2. Tidak semua task wajib melewati REVIEW dan TESTING formal. Tahapan
   disesuaikan dengan risiko task: LOW boleh langsung dari IN PROGRESS ke DONE
   setelah verifikasi mandiri + bukti; MEDIUM wajib minimal salah satu
   (REVIEW atau TESTING); HIGH/CRITICAL wajib keduanya
   (`HANDOVER_PROTOCOL.md` bagian 5.3).

3. Ketika blocker pada task berstatus BLOCKED berhasil diatasi, task kembali ke
   status relevan sebelumnya (misalnya kembali ke IN PROGRESS atau READY).

### B. Konteks Fase: Task Sprint 0 vs Task Sprint 1+

Lifecycle 7 status di atas berlaku universal, tetapi **jenis task berbeda
tergantung fase proyek**:

#### Task di Sprint 0 (Foundation Phase)

Fokus: **dokumentasi dan setup**, bukan kode aplikasi/fitur.

Karakteristik task Sprint 0:
- Sebagian besar berisiko LOW-MEDIUM (dokumentasi, konfigurasi, setup); task
  persetujuan User dan keamanan (T001, T014-T016) berisiko HIGH.
- Bukti fisik biasanya berupa: file Markdown terverifikasi, konfigurasi Git
  bersih, folder structure lengkap, atau screenshot Navigator (`README.md`).
- Tidak membutuhkan test runner otomatis (kecuali untuk setup tooling).
- Quality Gate khusus: **Sprint 0 Quality Gate** (9 checklist) di `docs/TASKS.md`.
- Aturan REVIEW/TESTING berbasis risiko (bagian A) TIDAK berlaku untuk task
  Sprint 0; penggantinya adalah Quality Gate Sprint 0 + ACC User. Task yang
  isinya persetujuan User selesai dengan ACC User. PENGECUALIAN: T014 (hook
  keamanan) WAJIB diuji dengan daftar perintah yang harus ditolak dan yang
  harus lolos, hasilnya dicatat sebagai bukti, dan diperiksa Independent
  Reviewer sebelum `DONE`.

Contoh task Sprint 0:
- `T001: Susun dokumen fondasi, lalu review & ACC User` (Main Agent + User)
- `T002: Setup git init + .gitignore + .gitattributes` (Main Agent)
- `T007: Buat README.md Navigator` (Main Agent)
- `T015: Quality Gate Sprint 0` (Main Agent + User)
- `T016: User ACC Sprint 0` (User)

**DILARANG KERAS menambahkan task kode aplikasi/fitur di Sprint 0.**

#### Task di Sprint 1 s/d Sprint (N-1) (Development Phase)

Fokus: **membangun fitur MVP**.

Karakteristik task Development:
- Berisiko bervariasi (LOW untuk UI, HIGH untuk auth/database, CRITICAL untuk
  migrasi produksi).
- Bukti fisik sesuai jenis task: unit test log, git diff, screenshot UI,
  integration test pass.
- Quality Gates bertingkat sesuai profil risiko (lihat Bagian 23).
- Sprint Goal per sprint menjadi acuan prioritas.

Contoh task Development:
- `T101: Implementasi Backend — skema & endpoint inti` (Main Agent, P1, HIGH)
- `T102: Implementasi Frontend — layout UI` (Worker, P2, MEDIUM)
- `T103: Unit testing logika inti` (Specialist QA, P1, LOW)

#### Task di Sprint N (Hardening & Go Live Phase)

Fokus: **deploy, payment, security, monitoring**.

Karakteristik task Hardening:
- Berisiko HIGH-CRITICAL (menyentuh production, database nyata, kredensial).
- **Wajib Approval User [ACC]** untuk eksekusi deployment ke production,
  migrasi database produksi, atau konfigurasi payment gateway production.
- Bukti fisik: log deployment, screenshot monitoring dashboard, sertifikat SSL,
  hasil security audit, backup verified.
- **DILARANG menambah fitur baru** di fase ini (kecuali bugfix kritis).

Contoh task Hardening:
- `TN01: Deployment ke staging environment` (Main Agent, P0, HIGH)
- `TN02: Security hardening — audit dependensi & CSP` (Specialist Security,
  P0, CRITICAL)
- `TN03: Setup monitoring & alerting` (Main Agent, P1, HIGH)
- `TN04: User ACC sebelum Go Live` (User, P0, HIGH)

### C. Prinsip Universal Task Lifecycle

Terlepas dari fase proyek, aturan universal tetap berlaku:

1. **Evidence-Based Completion**: Status `DONE` hanya sah jika ada bukti fisik
   sesuai jenis task (bukan klaim teks).
2. **Independent Review**: Untuk task HIGH/CRITICAL, Independent Reviewer
   (sesi terpisah) wajib memeriksa diff aktual sebelum `DONE`. Di Sprint 0,
   task berupa dokumen/persetujuan User diperiksa lewat Quality Gate Sprint 0
   + ACC User (Bagian 43C); task yang mengubah konfigurasi keamanan (T014)
   tetap wajib diuji DAN diperiksa Independent Reviewer.
3. **No Fake Evidence**: Dilarang mengarang log test, screenshot, atau commit
   hash.
4. **Blocker Logging**: Status `BLOCKED` wajib menyertakan alasan dan syarat
   unblock di `docs/TASKS.md`.
5. **Phase Awareness**: Setiap sesi kerja dimulai dengan memeriksa fase aktif
   dari `README.md` dan `docs/TASKS.md`.


# ============================================================
# 43D. PRIORITAS & RISIKO (PRIORITY & RISK)
# ============================================================

Prioritas dan Risiko adalah dua atribut yang TERPISAH:

### Prioritas (Urgensi Bisnis / Operasional):
- `P0` (Critical): Menghalangi sistem secara keseluruhan, pemblokir rilis utama.
- `P1` (High): Fitur utama atau perbaikan penting untuk Sprint Goal.
- `P2` (Medium): Fitur pendukung atau perbaikan non-kritis.
- `P3` (Low): Penyempurnaan minor, pembersihan kode, atau tugas backlog opsional.

### Risiko (Dampak Teknis / Potensi Kerusakan):
- `LOW`: Terisolasi, tidak ada dependensi eksternal, perubahan minor.
- `MEDIUM`: Memodifikasi beberapa modul internal atau menambah dependensi biasa, berpotensi memengaruhi fungsionalitas lain.
- `HIGH`: Mengganti library inti atau upgrade mayor (juga butuh ACC, bagian 11), arsitektur, atau alur data penting.
- `CRITICAL`: Skema database AKTIF (sudah berisi data), data penting/produksi, credential/secret,
  arsitektur keamanan inti, atau konfigurasi rilis. Bila ragu antara dua kelas, pilih yang lebih tinggi.

### Tata Kelola:
1. Main Agent melakukan klasifikasi awal Prioritas dan Risiko saat task dibuat/direncanakan,
   disertai alasan singkat.
2. Worker, Specialist, dan Independent Reviewer dapat memberikan masukan penyesuaian.
3. Atribut Risiko menentukan kedalaman pengujian, review independen, mitigasi, dan kebutuhan approval.
4. User memiliki wewenang penuh mengubah Prioritas dan Risiko. Agent DILARANG membatalkan
   atau mengubah kembali klasifikasi dari User secara diam-diam.
5. Jika ada perubahan prioritas atau kebutuhan baru yang memengaruhi pekerjaan berjalan,
   Main Agent WAJIB melakukan impact analysis dan memperbarui `TASKS.md` serta `PROJECT.md`.
6. DILARANG diam-diam membatalkan task, mengubah scope signifikan, atau mengubah Sprint Goal.


# ============================================================
# 43E. ESTIMASI & DYNAMIC WIP LIMIT
# ============================================================

### Estimasi Kompleksitas:
- Gunakan skala kompleksitas: `XS`, `S`, `M`, `L`, `XL`.
- Estimasi waktu (jam/hari) hanya boleh menjadi informasi pelengkap, BUKAN ukuran utama keberhasilan.
- Task dengan estimasi `XL` WAJIB dievaluasi oleh Main Agent untuk dipecah menjadi beberapa
  sub-task yang lebih kecil dan terkelola.
- Estimasi adalah panduan perencanaan, BUKAN janji mutlak atau tenggat mati.

### Kapasitas Sprint:
- Saat Sprint Planning, Main Agent membandingkan total estimasi task terpilih dengan durasi
  sprint dan jumlah task yang benar-benar selesai di sprint sebelumnya (`docs/SPRINT_LOG.md`).
- Bila rencana melebihi kapasitas, kurangi lingkup sprint atau minta keputusan User.
- Task yang tidak selesai di akhir sprint dicatat di `docs/SPRINT_LOG.md` dan dibawa ke sprint
  berikutnya (*carry-over*), bukan dihapus atau ditandai DONE.

### Dynamic WIP Limit:
Batas pekerjaan berjalan (Work In Progress / WIP) tidak menggunakan angka statis,
melainkan dikelola secara dinamis oleh Main Agent berdasarkan faktor:
1. Kompleksitas task yang sedang aktif.
2. Keahlian dan kapasitas sub-agent yang tersedia.
3. Dependensi antar-task dan risiko konflik file (terutama pada berkas panas).
4. Kapasitas integrasi dan validasi Main Agent.

Jika risiko konflik file tinggi atau kapasitas integrasi penuh, tahan task baru
meskipun agent eksekutor menganggur. Utamakan menyelesaikan task berjalan hingga DONE
sebelum memulai task baru (Stop Starting, Start Finishing).

# ============================================================
# 7 RINCIAN. CONTOH PER KELAS RISIKO (ringkasan berlaku: AGENTS.md bagian 7)
# ============================================================

"Angka yang dilihat pengguna" di `AGENTS.md` 7 berarti NILAINYA bisa berubah: rumus, penyaring, sumber data, satuan, atau pembulatan.
Mengubah format dengan nilai yang sama (pemisah ribuan, label, warna, letak) tidak termasuk. Bila ragu, bandingkan nilainya sebelum dan sesudah.

Klasifikasikan setiap perubahan berdasarkan tingkat risiko:

## LOW (Rendah / Aman)
Contoh:
- perubahan teks UI kecil atau typo
- penyesuaian spasi / styling minor non-struktural
- perbaikan bug kecil yang sepenuhnya terisolasi dalam satu fungsi/komponen
- penambahan test case baru yang tidak mengubah kode produksi
- pembaruan dokumentasi rutin

Dapat dikerjakan secara mandiri tanpa persetujuan awal selama dalam scope task.

**Jalur cepat** (uji coba, ACC User 26 Des 2026). Berlaku bila perubahannya di satu tempat, penyebabnya sudah terlihat di kode, dan
hasilnya bisa dibuktikan dengan satu cek. Tidak berlaku untuk perhitungan atau pencatatan uang (angka harga dan tarif juga tetap lewat cara
biasa), login atau hak akses, data pengguna, skema database, dependensi, keamanan, aturan atau pagar agent, dan fungsi yang dipakai di
banyak tempat.

Caranya: perbaiki, jalankan satu cek, komit, lapor dua atau tiga baris. Tidak perlu rencana tertulis, modul tambahan (kecuali
modul `proyek-*` yang diwajibkan proyek), skill, atau subagen. Tidak perlu baris baru di `TASKS.md`; pesan komit cukup sebagai catatan. Bila bug-nya bisa dites, satu cek itu berupa tes yang
gagal sebelum perbaikan dan lulus sesudahnya. Perbaikan tampilan tetap dilihat hasilnya di layar.

Kembali ke cara biasa bila ceknya gagal dua kali, penyebabnya ternyata di tempat lain, atau perubahannya melebar. Aturan inti, pagar,
dan pemeriksaan sebelum push tidak berubah.

**Jalur prototipe** (uji coba, ACC User 1 Jan 2027). Untuk melihat bentuk atau mencoba ide SEBELUM memutuskan membangunnya, juga saat Sprint 0. Hanya
dimulai bila User memintanya ("bikin contohnya dulu"). Tempatnya `prototipe/<nama>/`, terpisah dari kode aplikasi, dengan data palsu berlabel "contoh
demo". Dibuat di folder utama proyek, bukan di worktree: menghapus worktree ikut menghapus isinya tanpa peringatan. Baris `/prototipe/` ditambahkan ke `.gitignore` sebelum diisi, jadi tidak ikut PR dan tidak bisa dipulihkan dari Git. Tidak boleh: dipasang untuk umum, tersambung ke database, login, atau layanan asli, memuat rahasia atau data pelanggan, atau diimpor kode aplikasi.

Tidak perlu PRD, sprint, baris `TASKS.md`, tes, atau review; angka palsunya bukan "angka yang dilihat pengguna" (`AGENTS.md` 7). Buka dan lihat hasilnya, lalu lapor tiga baris: apa yang bisa dicoba, apa yang palsu, dan
keputusan yang dibutuhkan. Selesainya salah satu: **lanjut** (keputusannya masuk PRD atau task, kodenya ditulis ulang lewat cara biasa) atau **buang**
(dihapus sesudah ACC User). Aturan inti, pagar, dan gerbang push tidak berubah.

## MEDIUM (Sedang)
Contoh:
- modifikasi struktur komponen yang ada
- penyesuaian logika query atau pengolahan data internal
- perubahan alur data internal antar-komponen
- perubahan pada beberapa file terkait dalam satu modul
- modifikasi route atau endpoint yang mempertahankan kontrak API

Wajib dijelaskan dalam rencana/laporan: apa yang berubah, file terdampak,
dan bukti verifikasi. Dikerjakan mandiri (AgentForge 1.0, keputusan User 25 Nov 2026).

## HIGH (Tinggi)
Contoh:
- penghapusan dependensi yang dipakai luas atau penggantian library inti
- merancang skema database baru yang BELUM berisi data aktif/produksi, atau modifikasi
  query berdampak luas
- perubahan arsitektur modul atau refaktor multi-file
- modifikasi alur autentikasi, otorisasi, atau konfigurasi keamanan aplikasi
  (header keamanan, CORS, aturan akses)

Menyunting berkas panas (berkas yang sering disentuh banyak cabang) bukan HIGH dengan sendirinya; kelasnya mengikuti isi
perubahannya (ACC User 26 Des 2026).

Tulis analisis dampak (blast-radius) dan mitigasi di rencana, pakai model/effort tinggi, dan WAJIB review
independen sebelum integrasi. Berhenti minta ACC hanya bila menyentuh daftar AGENTS.md bagian 11
(AgentForge 1.0, keputusan User 25 Nov 2026).

## CRITICAL (Kritis)
Contoh:
- eksekusi database migration atau modifikasi DDL skema database aktif
- operasi yang memodifikasi atau menghapus data penting / produksi
- perubahan konfigurasi produksi, deployment, container/Docker
- operasi Git destruktif (force push, reset hard, hapus branch remote atau branch
  yang belum di-merge)
- perubahan konfigurasi secret, credential, atau arsitektur keamanan inti

Bila ragu antara dua kelas risiko, pilih yang lebih tinggi.

BERHENTI → Jelaskan risiko dan mitigasi → WAJIB persetujuan eksplisit User.
DILARANG melanjutkan tindakan CRITICAL tanpa approval eksplisit.

