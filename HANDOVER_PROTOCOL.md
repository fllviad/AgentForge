# HANDOVER PROTOCOL (SOP OPERASIONAL AGENT & KESINAMBUNGAN KERJA)

Dokumen ini mengatur standar operasional prosedur (SOP) koordinasi antar-agent
AI, tata kelola serah terima (handover), kesinambungan pekerjaan lintas sesi
dan platform, alur Git dan pengujian, serta hierarki pemeliharaan AI Starter Kit.

Dokumen ini berfungsi sebagai SOP operasional, BUKAN pengganti `AGENTS.md`
(yang merupakan master kebijakan universal / Layer 1; sebagian bagiannya dipindah
apa adanya ke modul `.agents/rules/`, nomor bagian tetap, aturan inti menang bila bertentangan), dan BUKAN sumber
kebenaran alternatif untuk status task.

---

# ============================================================
# 1. ARSITEKTUR AGENT & PERAN OPERASIONAL
# ============================================================

Sistem mengadopsi formasi peran dinamis untuk memastikan efisiensi,
akuntabilitas, dan keamanan pekerjaan:

### 1.1 Main Agent (Orchestrator Utama Tunggal)
- Satu-satunya orchestrator utama dan pusat koordinasi pekerjaan dalam sesi aktif.
- Mengelola task, prioritas, risiko, dependensi, kapasitas, dan integrasi teknis.
- Menentukan strategi eksekusi: menangani pekerjaan sederhana langsung secara
  serial, atau mendistribusikan task kepada Worker atau Specialist jika diperlukan.
- Memeriksa hasil pekerjaan sub-agent dan memverifikasi bukti implementasi aktual.
- Mengelola dokumentasi proyek (`PROJECT.md` termasuk Feature Catalog, `TASKS.md`
  termasuk bagian Tech Debt, `SPRINT_LOG.md`) serta dokumentasi operasional
  handover.
- Mengintegrasikan hasil pekerjaan task branch kembali ke Sprint Branch dan
  memvalidasi hasil penggabungan.
- Melaporkan perkembangan, hasil pengujian, dan blocker kepada User.

### 1.2 Independent Reviewer (Pemeriksa Independen Read-Only)
- Berada dalam chat/sesi terpisah dari Main Agent untuk menjaga independensi
  evaluasi.
- Memiliki konteks review yang mandiri dan tidak terpolusi oleh riwayat eksekusi
  Main Agent.
- Mendapatkan akses langsung terhadap bukti aktual: `git diff`, file kode,
  commit log, dan log hasil test runner — bukan hanya membaca laporan Main Agent.
- Bersifat **READ-ONLY**: DILARANG mengimplementasikan atau mengubah kode
  pekerjaan yang sedang diperiksanya.
- Memeriksa kesesuaian implementasi terhadap kriteria penerimaan (acceptance
  criteria), kualitas kode, risiko regresi, pemenuhan Quality Gates, dan
  Adaptive DoD.
- **Verifikasi Berbasis Bukti Git**: Memeriksa laporan bukan dari klaim teks
  semata, melainkan dari Git fisik: induk commit adalah basis yang ditugaskan
  (`git merge-base`), daftar file yang disentuh persis sesuai penugasan,
  `git merge-tree` bersih, dan 0 byte karakter kontrol/CR yang tidak diinginkan.
  Hitung CR/LF pada level byte dengan alat deterministik (mis. Python); `grep -c $'\r'` lewat shell tidak andal
  (dapat mencocokkan semua baris).
- Memberikan temuan, catatan risiko, dan rekomendasi kepada Main Agent.
- Main Agent mencatat hasil review tersebut dalam dokumentasi yang relevan.

### 1.3 Worker & Specialist (Sub-Agent Sementara)
- Bersifat sementara (*ephemeral*), dibentuk saat dibutuhkan dan dibubarkan
  setelah selesai. Bukan kursi permanen.
- **Worker**: Mengerjakan task dengan scope spesifik dan daftar file terbatas
  di task branch atau worktree terpisah. Wajib commit lokal terverifikasi,
  dilarang push, dilarang staging massal (`git add .`, `-A`, `-u`, `-f`, `git commit -a`).
- **Specialist**: Menangani domain keahlian tertentu bila dibutuhkan:
  - *Specialist Security*: audit dependensi, pemindaian credential, konfigurasi
    sandbox.
  - *Specialist QA / Testing*: penyusunan test case, mutation testing, analisis
    cakupan regresi.
  - *Specialist UI/UX*: verifikasi layout responsif, aksesibilitas, visual
    headless, DOM measurement.
  - *Specialist Performance*: profiling beban, optimasi query, pemeriksaan
    memory leak.
- Main Agent tetap bertanggung jawab penuh atas koordinasi dan integrasi
  pekerjaan sub-agent.
- Tidak semua task membutuhkan sub-agent; pekerjaan serial sederhana langsung
  diselesaikan Main Agent.

### 1.4 Prinsip Koordinasi & Skalabilitas
- Hanya ada **SATU Main Agent** dan **SATU Independent Reviewer** yang aktif
  pada satu waktu.
- Beberapa task READY yang tidak bentrok dikerjakan PARALEL sebagai bawaan
  (syarat tidak bentrok dan batas jumlahnya: modul `delegasi-dan-subagen.md` 43).
- Task yang saling bergantung atau berkasnya beririsan dikerjakan berurutan.
- Jangan memecah satu task kecil hanya karena beberapa agent tersedia.

---

# ============================================================
# 2. AGENT HANDOVER & PLATFORM CONTINUITY
# ============================================================

Sistem harus mendukung perpindahan platform AI secara mulus tanpa mengubah
arsitektur peran, batasan keamanan, maupun kebijakan universal.

Contoh skenario operasional:
- Main Agent dan Independent Reviewer sedang bekerja di platform Claude Code.
- Kuota penggunaan platform habis atau terjadi kendala koneksi.
- User berpindah ke platform Antigravity.
- Main Agent dan Independent Reviewer sama-sama dibuat dan diaktifkan di
  platform baru.
- Ketika kuota Claude Code tersedia kembali, kedua peran dapat berpindah
  kembali ke Claude Code, lalu WAJIB menjalankan **Audit Kembali** (bagian 2.4)
  atas pekerjaan yang dibuat selama di platform pengganti.

### 2.1 Prinsip Perpindahan Platform
1. **Mobilitas Bersama**: Main Agent dan Independent Reviewer WAJIB berpindah
   platform bersama. DILARANG membagi Main Agent di satu platform dan
   Independent Reviewer di platform lain.
2. **Ketetapan Tanggung Jawab**: Platform atau model AI boleh berganti, tetapi
   tanggung jawab, kewenangan, batasan approval, dan kebijakan peran tetap
   konsisten mengikuti `AGENTS.md`.
3. **Koordinasi Sub-Agent**: Worker dan Specialist tetap berada di bawah kendali
   Main Agent di platform yang sedang aktif.
4. **Verifikasi Mandiri Sesi Baru**: Sesi baru WAJIB membaca dokumentasi
   handover dan memverifikasi kondisi aktual repository sebelum melanjutkan
   pekerjaan.
5. **Siapkan Platform Tujuan SEBELUM Pindah** (sejak DevAgentCore 1.4): agent LAMA
   (yang sudah membaca `AGENTS.md`) memeriksa dokumentasi resmi platform
   tujuan, lalu:
   - bila platform tujuan tidak membaca `AGENTS.md` otomatis, menyiapkan
     adapter tipis (`AGENTS.md` 1B; ragu = buat adapter);
   - memastikan platform tujuan punya kunci rahasia yang menutup seluruh
     daftar `AGENTS.md` 19C. Belum ada kunci = platform belum boleh diberi
     akses repositori; lapor ke User (transisi bootstrap: `AGENTS.md` 19C
     Daftar Rahasia butir 4);
   - memperbarui tabel platform di `docs/PROJECT.md`.
   Sesi pertama di platform tujuan dibuka dengan `init_prompt.txt`. Untuk
   menguji kebutuhan adapter, User membuka sesi KEDUA tanpa menempel
   `init_prompt.txt` dan, sebagai pesan pertama, menanyakan isi aturan
   tertentu tanpa agent membuka berkas; gagal menjawab = adapter dibutuhkan
   (`AGENTS.md` 1B butir c).

### 2.2 Prosedur Takeover Main Agent

Ketika Main Agent baru mengambil alih pekerjaan (sesi baru atau platform baru),
jalankan urutan verifikasi berikut:

0. **Sesi sebelumnya tertutup tiba-tiba?** Subagen latar dan proses latar (mis. regresi) bisa yatim dan tetap
   berjalan; tulisan "stopped" di sesi baru tidak berarti prosesnya mati. Sebelum menjalankan ulang, cek PID dan
   berkas keluaran terakhirnya (`tasklist`, isi `logs/`). Jangan menjalankan dua regresi bersamaan pada pohon yang
   sama. Tutup hanya PID yang terbukti milik sesi sebelumnya (AGENTS.md 19, 26 butir 2).

1. **Baca Navigator Proyek (`README.md`)**: Ini adalah file prioritas PERTAMA.
   Pahami status proyek, fase aktif, Sprint Calendar, dan peta dokumentasi.

2. **Deteksi Fase Proyek**: Dari `README.md` (bagian "Status Proyek Saat Ini")
   dan `docs/TASKS.md` (bagian "Sprint Calendar"), identifikasi:
   - Apakah proyek masih di **Sprint 0 (Foundation Phase)**?
     - Jika YA: Fokus HANYA pada dokumentasi dan setup.
       **DILARANG menulis kode aplikasi apa pun**.
       Cek Quality Gate Sprint 0 (9 checklist di `docs/TASKS.md` bagian
       "Quality Gate Sprint 0") — apakah sudah PASSED atau belum.
     - Jika TIDAK: Proyek sudah masuk Sprint 1+ (Development atau
       Hardening & Go Live). Lanjut normal.
   - Apakah proyek di **Sprint N (Hardening & Go Live)**?
     - Jika YA: Fokus pada deployment, payment, security, monitoring
       (lihat `docs/TASKS.md` Fase FN).
   - Apakah proyek sudah **LIVE (Mode Maintenance, AgentForge 1.1)**?
     - Jika YA: kerjakan siklus maintenance aktif (`docs/TASKS.md` Fase FM) dan
       perawatan yang jatuh tempo (modul `siklus-hidup-proyek.md` bagian 50).
   - Jika fase tidak jelas: BERHENTI dan tanya User.

3. **Baca Panduan Handover**: Baca `docs/agent-operations/HANDOVER.md` untuk
   memahami konteks transisi terkini.

4. **Baca Session Log Sebelumnya**: Baca session log yang relevan dari
   platform/sesi sebelumnya di folder
   `docs/agent-operations/sessions/<platform>/`.

5. **Periksa Kondisi Repository & Git**: Jalankan `git status` dan periksa
   kebersihan working tree.

6. **Periksa Branch, Worktree & Diff**: Periksa branch yang sedang aktif,
   daftar worktree (`git worktree list`), commit terakhir
   (`git log -n 5 --oneline`), perubahan yang belum di-commit, dan periksa
   diff aktual.

7. **Verifikasi Status Task**: Buka `docs/TASKS.md` (satu-satunya sumber
   kebenaran status task). Pastikan status task sesuai dengan kenyataan di
   repository.

8. **Periksa Sprint Goal & Log**: Periksa tujuan sprint aktif di `docs/TASKS.md`
   (bagian sprint aktif) dan riwayat di `docs/SPRINT_LOG.md`.

9. **Verifikasi Bukti Testing & Review**: Periksa artefak bukti testing dan
   catatan review yang ditinggalkan sesi sebelumnya.

10. **Identifikasi Status & Langkah Lanjutan**: Petakan task yang sedang
    berjalan (`IN PROGRESS`), task yang terhambat (`BLOCKED`), risiko teknis
    yang ada, dan langkah kerja berikutnya. Cek juga alat wajib di
    `ESSENTIAL_STACK.md` bagian 1-2 (inti + bersyarat sesuai jenis proyek); yang belum terpasang langsung dipasang
    (daftar sudah di-ACC User) dan dilaporkan di langkah 12. Mingguan: `python tools/cek_pembaruan.py
    --jika-jatuh-tempo` melaporkan alat yang punya versi baru (baca-saja; aturan memperbarui:
    `ESSENTIAL_STACK.md` 0B butir 2).

11. **Buka Session Log & Cek Audit Kembali**: Buat berkas session log baru
    untuk sesi ini (bagian 3.3). Jika sesi ini berjalan di platform utama yang
    baru kembali setelah digantikan, jalankan Audit Kembali (bagian 2.4) dulu.

12. **Konfirmasi Pemahaman**: Konfirmasikan pemahaman kondisi aktual kepada
    User sebelum melakukan modifikasi file atau melanjutkan coding.

> **PENTING: Repository adalah Kebenaran Fisik.**
> `HANDOVER.md` adalah panduan transisi, BUKAN sumber kebenaran fisik
> repository. Jika informasi di `HANDOVER.md` berbeda dengan kondisi aktual
> Git/file di repository, kondisi aktual repository yang WAJIB dijadikan
> acuan. DILARANG mempercayai laporan sesi sebelumnya tanpa verifikasi mandiri.

### 2.3 Prosedur Main Agent Saat Mengakhiri Sesi

Sebelum sesi Main Agent diakhiri atau sebelum berpindah platform, lakukan
12 langkah wajib:

1. **Amankan Kondisi Kerja**: Pastikan workspace berada dalam kondisi stabil
   dan aman.

2. **Tuntaskan / Catat Checkpoint**: Selesaikan perubahan yang sedang
   dikerjakan atau buat checkpoint commit lokal terverifikasi pada task branch
   / Sprint Branch.

3. **Periksa File & Git Status**: Jalankan `git status` untuk memastikan tidak
   ada file liar atau perubahan yang tertinggal tanpa kejelasan.

4. **Catat Branch & Commit**: Dokumentasikan nama branch yang aktif, worktree
   yang dipakai, dan SHA commit checkpoint terakhir.

5. **Catat Bukti Hasil Pengujian**: Catat hasil pengujian aktual yang benar-benar
   dijalankan beserta status lolos/gagalnya.

6. **Catat Temuan Independent Reviewer**: Rangkum hasil evaluasi dan rekomendasi
   dari Reviewer.

6B. **Catat Pelajaran (bila ada)**: Bila sesi ini menyelesaikan bug yang lolos ke data asli atau pengguna,
   insiden, review TIDAK LULUS, atau kesalahan yang terulang, tulis entri di `docs/LESSONS.md` (format di berkas
   itu; modul dokumentasi-dan-laporan B3).

7. **Perbarui `docs/TASKS.md`**: Perbarui status task di `docs/TASKS.md` jika
   ada perubahan status yang sah dan terverifikasi (jangan ubah ke DONE tanpa
   bukti!).

8. **Perbarui Sprint Calendar (jika ada perubahan status Sprint)**: Jika
   sprint aktif berubah status (misal: Sprint 0 selesai, Sprint 1 dimulai),
   update tabel Sprint Calendar di `README.md` dan `docs/TASKS.md`.

9. **Perbarui `docs/SPRINT_LOG.md`**: Catat progres penting atau perubahan
   kondisi Sprint yang relevan.

10. **Perbarui `docs/agent-operations/HANDOVER.md`**: Tuliskan ringkasan
    kondisi terkini ke file tersebut. Wajib mencantumkan fase aktif (Sprint 0
    / Sprint X / Hardening & Go Live).

11. **Tutup Session Log**: Tuliskan ringkasan penutup dan ubah status Session
    Log menjadi `CLOSED`.

12. **Lapor ke User**: Beritahukan kepada User bahwa sesi telah berakhir dengan
    aman dan berkas handover telah siap untuk sesi berikutnya.

> **Peringatan Integritas:**
> - Sesi berakhir BUKAN berarti seluruh pekerjaan selesai.
> - DILARANG mengubah task menjadi `DONE` hanya karena sesi akan berakhir.
>   Status `DONE` wajib memenuhi acceptance criteria dan bukti verifikasi
>   lengkap.

### 2.4 Independent Reviewer Handover & Audit Kembali

#### Kesinambungan Konteks Independent Reviewer:
- Setiap review memakai sesi/subagen Reviewer BARU (`AGENTS.md` 43, Pola
  Pakai Subagen); kesinambungan dijaga lewat dokumen, bukan lewat percakapan
  reviewer lama.
- Setiap Reviewer baru (termasuk saat platform berganti) wajib membaca
  `HANDOVER.md` dan session log terkait untuk memahami konteks dan lingkup
  review.
- Reviewer WAJIB memeriksa perubahan aktual (Git diff, commit log, file, dan
  test result), bukan sekadar membaca laporan klaim Main Agent.
- Reviewer bersifat read-only dan menyampaikan hasil temuannya kepada Main
  Agent untuk dicatat.
- Reviewer DILARANG memberikan persetujuan final berdasarkan asumsi atau
  laporan tanpa bukti.

#### Platform Utama & Platform Pengganti:
- Proyek boleh menetapkan **platform utama** (mis. Claude Code) di
  `docs/PROJECT.md`. Ini pengaturan proyek, BUKAN peran tambahan; peran tetap
  Main Agent dan Independent Reviewer (`AGENTS.md` bagian 43).
- Ketika platform utama tidak tersedia (mis. kuota habis), Main Agent dan
  Independent Reviewer di **platform pengganti** (Antigravity atau Claude Code)
  bekerja normal sesuai guardrail. Setiap task yang mereka kerjakan dicatat di
  kolom Bukti `docs/TASKS.md` dengan nama platform pengganti.
- Agen di platform pengganti DILARANG mengklaim pekerjaannya sudah diaudit
  oleh platform utama.

#### Audit Kembali (Return Audit):
1. Ketika platform utama kembali aktif, Main Agent dan Independent Reviewer di
   platform utama WAJIB mengaudit SELURUH pekerjaan yang dibuat di platform
   pengganti **sebelum mengambil task baru**.
2. Audit bersifat fisik: diff, commit, berkas, dan hasil tes aktual — BUKAN
   sekadar menyetujui laporan platform pengganti.
3. Tidak ada status tambahan seperti "PENDING". Task yang belum `DONE` diaudit
   dengan status `REVIEW`. Task yang sudah `DONE` tetap `DONE`; hasil auditnya
   dicatat di kolom Bukti `docs/TASKS.md`, dan setiap temuan dijadikan task
   perbaikan baru.
4. Hasil Audit Kembali dicatat di session log dan `docs/agent-operations/HANDOVER.md`,
   lalu dilaporkan ke User beserta temuannya.
5. Pekerjaan platform pengganti belum dianggap "diterima User" sebelum Audit
   Kembali selesai, kecuali User memutuskan lain secara eksplisit.

### 2.5 Peringatan Bersihkan Konteks (/clear) (sejak DevAgentCore 1.4)

Percakapan yang terlalu panjang membuat agent mulai melupakan atau meringkas
konteks awal. Main Agent memperingatkan User dengan satu baris jelas (mis.
"WAKTUNYA /clear") ketika:
- satu kelompok tugas selesai, ATAU
- topik pekerjaan berganti, ATAU
- platform sudah meringkas otomatis percakapan ini (tanda konteks mulai penuh).

Peringatan hanya diberikan bila SEMUA syarat ini terpenuhi (bila belum,
selesaikan dulu lalu baru memperingatkan):
1. Tidak ada tugas latar (proses, tes, subagen) yang masih berjalan.
2. `docs/agent-operations/HANDOVER.md` (atau catatan serah terima sesi yang
   setara) sudah diperbarui, sehingga sesi baru bisa melanjutkan.
3. Memori agent (bila platform punya) sudah diperbarui.
4. ACC atau pertanyaan untuk User yang masih menggantung sudah dicatat di
   handover.

Membersihkan konteks adalah keputusan User; agent tidak menjalankannya
sendiri. Sesi sesudahnya mengikuti Prosedur Takeover (bagian 2.2).

---

# ============================================================
# 3. STRUKTUR DOKUMENTASI OPERASIONAL & ARTEFAK HANDOVER
# ============================================================

### 3.1 Lokasi Standar Dokumentasi Operasional

Dokumentasi operasional handover dan riwayat sesi disimpan terpusat di folder (nama folder platform di bawah hanya contoh; sesuaikan dengan platform proyek):

```
docs/
+-- agent-operations/
    +-- HANDOVER.md
    +-- sessions/
        +-- antigravity/
        +-- claude/
```

### 3.2 Spesifikasi `HANDOVER.md`

File `docs/agent-operations/HANDOVER.md` adalah dokumen ringkasan kondisi
terkini (*current state*) yang diperbarui setiap kali terjadi pergantian Main
Agent atau perubahan kondisi penting.

Dokumen ini memuat minimal:
- **Platform & Sesi Aktif**: Platform AI yang sedang memegang Main Agent dan
  Reviewer.
- **Fase Proyek Aktif**: Sprint 0 (Foundation Phase) / Sprint X (Development)
  / Sprint N (Hardening & Go Live).
- **Sprint Aktif**: Cukup sebutkan sprint yang sedang `AKTIF`; status lengkap
  Sprint Calendar hanya ada di `docs/TASKS.md` (jangan disalin ke sini).
- **Kondisi Proyek & Sprint**: Sprint yang sedang aktif dan status capaian
  Sprint Goal.
- **Task yang Perlu Perhatian**: Cukup ID task yang sedang `IN PROGRESS`,
  `REVIEW`, atau `BLOCKED` beserta rujukan ke `docs/TASKS.md`. DILARANG
  menyalin tabel atau status lengkap task ke sini; status resmi hanya ada di
  `docs/TASKS.md`.
- **Branch & Worktree Aktif**: Cabang kerja dan worktree yang sedang digunakan.
- **Commit / Checkpoint Terakhir**: SHA dan ringkasan pesan commit terakhir.
- **Hasil Review & Testing**: Ringkasan verifikasi yang sudah dijalankan.
- **Keputusan Penting yang Berlaku**: Keputusan teknis atau arsitektur yang
  disepakati.
- **Risiko & Perhatian Khusus**: Isu teknis, dependensi rawan, atau berkas panas.
- **Langkah Kerja Berikutnya**: Tindakan prioritas yang harus diambil sesi
  berikutnya.

*Catatan: `HANDOVER.md` bukan tempat menyimpan riwayat panjang. Riwayat
aktivitas disimpan di Session Log.*

### 3.3 Spesifikasi Session Log

Session Log mencatat aktivitas riil sebuah sesi Main Agent dari mulai takeover
hingga ditutup.

- **Lokasi & Format Penamaan**:
  Disimpan di `docs/agent-operations/sessions/<nama-platform>/` (nama folder platform sesuai platform proyek) dengan format:
  `YYYY-MM-DD_platform_sequence.md` (`sequence` = nomor urut sesi platform itu pada tanggal itu, mulai 001)
  Contoh:
  - `2026-10-31_antigravity_001.md`
  - `2026-11-01_antigravity_001.md`
  - `2026-11-02_claude_001.md`
  - `2026-11-02_claude_002.md` (sesi kedua pada hari yang sama)

- **Metadata Minimal (Frontmatter)**:
  ```markdown
  ---
  Platform: <antigravity | claude>
  Role: Main Agent
  Session ID: <id-sesi-jika-ada>
  Started At: YYYY-MM-DD HH:MM:SS
  Ended At: YYYY-MM-DD HH:MM:SS (atau ACTIVE)
  Status: <ACTIVE | CLOSED>
  ---
  ```

- **Isi Session Log**:
  1. *Kondisi Awal*: Status repositori dan task saat sesi takeover dimulai.
  2. *Task yang Dikerjakan*: ID task dan deskripsi pekerjaan.
  3. *Perubahan File*: Daftar file yang dimodifikasi, dibuat, atau dihapus.
  4. *Commit & Branch*: Daftar commit lokal dan branch/worktree yang dipakai.
  5. *Test yang Dijalankan*: Perintah uji, cakupan file, dan hasil output nyata.
  6. *Temuan Independent Reviewer*: Catatan dan evaluasi dari Reviewer.
  7. *Keputusan & Perubahan Task*: Keputusan teknis kecil dan penyesuaian
     status task.
  8. *Perkembangan Sprint*: Dampak terhadap Sprint Goal.
  9. *Blocker & Risiko*: Hambatan yang muncul selama sesi.
  10. *Langkah Berikutnya*: Rekomendasi sebelum sesi ditutup.
  11. *Ringkasan Handover*: Rangkuman akhir saat sesi ditutup.

- **Aturan Tata Kelola Session Log**:
  - Dipelihara oleh Main Agent aktif. Independent Reviewer menyampaikan
    temuannya ke Main Agent.
  - Setiap sesi memiliki satu file log tersendiri; JANGAN mengosongkan atau
    menimpa log sesi lama.
  - File log sesi sebelumnya TIDAK BOLEH dihapus ketika platform tersebut
    digunakan kembali.
  - Session log ditutup (`Status: CLOSED`) ketika sesi takeover berakhir.
  - Status log `CLOSED` BUKAN berarti seluruh task berstatus `DONE`.

### 3.4 Atribusi & Hierarki Dokumen Proyek

Untuk menjaga akuntabilitas, setiap pembaruan dokumentasi wajib mencatat
atribusi:
- **Aktor**: Main Agent / User. (Independent Reviewer bersifat read-only;
  temuannya disampaikan ke Main Agent, yang mencatatnya.)
- **Platform / Sesi**: Platform yang digunakan (mis. Antigravity-001,
  Claude-002).
- **Alasan Perubahan**: Konteks atau justifikasi teknis modifikasi.
- **Waktu**: Timestamp pencatatan.

Hierarki Fungsi Dokumen:
- `docs/TASKS.md`: **Satu-satunya sumber kebenaran status task**
  (*single source of truth*).
- `docs/SPRINT_LOG.md`: Riwayat resmi perjalanan dan evaluasi Sprint.
- `docs/agent-operations/HANDOVER.md`: Ringkasan transisi kondisi saat ini
  (*current operational snapshot*).
- `Session Log`: Riwayat aktivitas detail dan atribusi per sesi.

*DILARANG menjadikan keempat dokumen di atas sebagai sumber status task yang
saling bersaing.*

---

# ============================================================
# 4. STANDAR OPERASIONAL GIT, COMMIT & INTEGRASI
# ============================================================

### 4.1 Hybrid Git Workflow

Proyek menerapkan alur kerja Git hibrida yang menyeimbangkan kecepatan dan
stabilitas:

1. **Sprint Branch sebagai Poros Utama**:
   - Seluruh task dalam satu Sprint berpusat pada sebuah Sprint Branch
     (mis. `sprint/sprint-0`, `sprint/sprint-1`, atau nama sprint branch yang
     disepakati).
2. **Pengerjaan Serial**:
   - Task serial yang dikerjakan langsung oleh Main Agent dapat dikerjakan
     langsung di Sprint Branch dengan checkpoint commit lokal yang terverifikasi, kecuali task HIGH/CRITICAL yang
     selalu memakai task branch (modul git-dan-push, 32).
3. **Pengerjaan Paralel**:
   - Task independen yang dikerjakan paralel oleh Worker/Specialist WAJIB
     menggunakan task branch (`task/<id>-<deskripsi-singkat>`) dan folder
     worktree terpisah:
     `git worktree add --no-track -b <task-branch> <folder-worktree> <basis-sprint>`
   - DILARANG menggunakan branch yang sama pada beberapa worktree secara
     bersamaan.
   - Jangan mewajibkan aturan satu task = satu branch untuk semua kasus;
     gunakan task branch sesuai kebutuhan pemisahan kerja paralel.
4. **Integrasi oleh Main Agent**:
   - Sub-agent DILARANG melakukan merge sendiri ke Sprint Branch.
   - Main Agent bertanggung jawab mengintegrasikan task branch ke Sprint Branch
     via `git merge --no-ff <task-branch>` setelah seluruh bukti verifikasi
     terpenuhi.
   - Main Agent wajib melakukan validasi menyeluruh pada Sprint Branch
     pasca-integrasi.
   - Setelah integrasi bersih, bersihkan worktree:
     `git worktree remove <folder-worktree>`.

### 4.2 Standar Commit & Disiplin Staging

- **Checkpoint Commit Lokal**: Agent DIPERBOLEHKAN membuat commit lokal pada
  checkpoint pekerjaan yang telah diverifikasi untuk mencegah kehilangan
  progres kerja.
- **Conventional Commits**: Pesan commit wajib menggunakan format standar:
  `type(scope): ringkasan perubahan`
  - *type*: `feat`, `fix`, `refactor`, `perf`, `docs`, `test`, `chore`, `style`,
    `build`, `ci`.
  - Body commit wajib menjelaskan *ALASAN (MENGAPA)* perubahan dilakukan.
  - Dilarang pesan samar seperti "update", "fix bug", "wip".
- **Satu Commit = Satu Perubahan Logis**: Jangan mencampur perbaikan bug,
  refaktor, dan fitur baru dalam satu commit.
- **Staging Berbasis Pathspec Spesifik**:
  - WAJIB memeriksa status staged sebelum commit: `git status` dan `git diff`.
  - Gunakan penambahan file spesifik: `git add <path/file>`.
  - Commit spesifik: `git commit -m "<type>(<scope>): <pesan>" -- <path>`.
  - Periksa hasil commit: `git show --stat HEAD` untuk memastikan tidak ada
    file yang bocor.
  - **DILARANG KERAS** menggunakan staging massal: `git add .`, `git add -A`,
    `git add -u`, `git add -f`, atau `git commit -a`.

### 4.3 Kendali Push, Merge & Aturan Kata "push"

- **TIDAK ADA Automatic Push**: Agent DILARANG melakukan push remote secara
  otomatis setelah coding atau commit.
- **Push Memerlukan Persetujuan User**: Push remote ke server HANYA dijalankan
  atas instruksi eksplisit dari User.
- **Merge Default Branch di Bawah Kontrol User**: Agent DILARANG me-merge
  ke default branch (nama yang tercatat di `docs/PROJECT.md`, mis. `main` /
  `master`), meski disetujui. Promosi ke default
  branch dilakukan via Pull Request oleh User.
- **Dilarang Operasi Destruktif**: DILARANG force push (`--force`,
  `--force-with-lease`) dan menghapus branch remote tanpa approval eksplisit
  User. Push langsung ke default branch DILARANG MUTLAK; promosi ke default
  branch selalu lewat Pull Request yang di-merge oleh User.
- **Penyelarasan Aturan Kata "push"**:
  1. Kata "push" yang diketik User adalah izin bagi Main Agent untuk mem-push
     Sprint Branch atau release branch yang telah disiapkan (BUKAN default
     branch).
  2. Kata "push" TIDAK BOLEH mengabaikan gerbang verifikasi (Quality Gates):
     cabang target bukan default branch, diff bersih, regresi relevan hijau,
     pindai rahasia, akhir baris, merge-tree bersih, default branch remote sesuai
     catatan, dan semua .md sinkron. Daftar lengkap dan rinciannya ada di satu
     tempat saja: modul `.agents/rules/git-dan-push.md`, Bagian 36B butir 2; jangan menyalinnya ke sini.
  3. Setelah push berhasil, Main Agent membuat file log `logs/buka_pr_<id>.html`
     berisi tautan compare PR GitHub yang terisi otomatis dan membukanya di
     browser User (contoh; sesuaikan dengan peramban/forge/platform proyek).
  4. User melakukan review dan merge PR di GitHub secara mandiri.

### 4.4 Pagar Pengaman Operasional (Hook PreToolUse & Proteksi Secret)

- Untuk platform yang mendukung hook (seperti Claude Code via `.claude/hooks/`),
  pasang hook keamanan sejak awal proyek untuk memblokir perintah berisiko:
  - Blokir perintah destruktif: `git reset --hard`, `git clean -f`,
    `git checkout --`, `git restore` tanpa staged, `git branch -D`, `rm -rf`
    di luar temporary dir.
  - Blokir eksekusi berbahaya: `curl | bash`, `wget | sh`.
  - Blokir operasi Git kotor: `git add .`, `git add -A`, `git add -u`,
    `git add -f`, `git commit -a` (termasuk bentuk panjang `--all`, `--update`,
    `--force`, `git add *`, `git commit -am`), push ke branch default.
  - Perintah yang ditolak hook JANGAN diakali (shell lain, alias, variabel,
    eval/base64, memecah perintah): berhenti dan lapor. Alternatif aman:
    `git add` per berkas dari `git diff --name-only` (bukan `git add -u/-A/.`),
    minta ACC untuk membuang perubahan (bukan `git checkout -- path`), hapus per
    berkas (bukan `rm -rf`).
  - Blokir akses ke secret: membaca atau menampilkan isi berkas di daftar
    rahasia `AGENTS.md` 19C (minimal `.env` dan variannya, kecuali
    `.env.example`) tanpa ACC User per kejadian.
- **Paritas kunci** (sejak DevAgentCore 1.4): SETIAP platform yang dipakai wajib punya
  kunci teknis yang menutup seluruh daftar rahasia `AGENTS.md` 19C (hook,
  ignore file, atau aturan izin baca; bentuk boleh beda, cakupan sama). Daftar
  berubah = kunci semua platform diperbarui dan diuji ulang. Platform tanpa
  kunci tidak boleh diberi akses repositori (transisi bootstrap: `AGENTS.md`
  19C Daftar Rahasia butir 4).
- Hook adalah perubahan konfigurasi agen; pembuatan atau modifikasi skrip hook
  memerlukan persetujuan User dan wajib diuji di branch terisolasi sebelum
  diterapkan ke repositori utama. Uji dengan daftar perintah yang harus
  DITOLAK dan perintah harian yang harus LOLOS; hasilnya dicatat sebagai bukti
  dan diperiksa Independent Reviewer. Pengecualian: kunci baca rahasia yang
  dipasang saat bootstrap proyek existing (`PROMPT_PROYEK_BARU.txt` Langkah 3B
  butir 0) cukup diuji singkat di tempat (satu pola rahasia ditolak, memakai
  nama yang cocok pola tetapi bukan berkas rahasia asli; satu berkas biasa
  lolos) supaya audit bisa dimulai; uji lengkap (untuk kunci berbentuk hook:
  di branch terisolasi) tetap dijalankan di T014.
- **Implementasi AgentForge 1.1** (rincian di modul `.agents/rules/platform-claude-code.md` bagian 48-48C):
  Claude Code memakai `.claude/settings.json` + `.claude/hooks/guard_bash.py` dan `guard_files.py`;
  semua platform dilindungi git hook `tools/git-hooks/pre-commit` dan `pre-push`. Daftar rahasia
  teknis bersama ada di `tools/daftar_rahasia.py`. Uji: `python .claude/hooks/test_guards.py` dan
  `python tools/git-hooks/test_git_hooks.py`. Antigravity memakai `.agents/hooks.json` yang memanggil mesin
  pagar yang sama (modul `platform-antigravity.md` bagian 51); uji: `python .agents/hooks/test_antigravity.py`.

### 4.5 Insiden Keamanan, Berkas Asing & Layanan Eksternal (ringkasan)

Aturan lengkap ada di `AGENTS.md` bagian 19C dan 19D; ringkasan di sini untuk
dipakai saat serah terima:
- **Insiden keamanan**: Contain (hentikan proses milik agent sendiri) ->
  Protect (hanya tindakan lokal yang tidak merusak) -> Analyze -> Report ke
  User -> Remediate with Approval. Cabut/rotasi kunci, mematikan layanan,
  backup data, dan menulis ulang riwayat Git WAJIB izin User. Insiden yang
  belum selesai dicatat di `HANDOVER.md` bagian Risiko agar sesi berikutnya tahu.
- **Langkah pemulihan** (berkas terhapus, salah push atau merge, cabang tertimpa,
  rahasia bocor): playbook P.5.
- **Berkas asing / tidak dikenal**: jangan diubah, dipindah, atau dihapus;
  laporkan ke User.
- **Layanan eksternal**: sebelum mengakses atau mengirim data, jelaskan nama
  layanan, tujuan, data yang dikirim, biaya, dan risiko; tunggu izin User.

---

# ============================================================
# 5. STANDAR REVIEW, TESTING & QUALITY GATES
# ============================================================

### 5.1 Pemisahan Tegas Review dan Testing

- **Review** dan **Testing** adalah dua aktivitas yang berbeda dengan tujuan
  yang berbeda:
  - *Review*: Pemeriksaan statis terhadap struktur kode, logika implementasi,
    kesesuaian arsitektur, kepatuhan design system, analisis keamanan, dan
    potensi regresi (dijalankan oleh Independent Reviewer).
  - *Testing*: Eksekusi dinamis untuk memverifikasi fungsionalitas, perilaku
    runtime, integrasi, dan performa kode terhadap spesifikasi (dijalankan
    oleh Main Agent, Worker, atau Specialist QA).
- Kebutuhan Review dan Testing mengikuti tingkat risiko task (lihat 5.3):
  task LOW boleh selesai dengan verifikasi mandiri + bukti; task MEDIUM wajib
  minimal salah satu (Review atau Testing); task HIGH/CRITICAL wajib keduanya.

### 5.2 Pengujian Bertahap: Task Branch vs Sprint Branch

1. **Pengujian di Tingkat Task Branch (Sub-Agent / Worker)**:
   - Worker HANYA menjalankan unit test file yang disentuh dan tes pengunci
     (*locked tests*) terkait.
   - DILARANG bagi Worker di task branch menjalankan regresi penuh sistem yang
     memonopoli resource atau mengunci database tes bersama.
   - Hasil pengujian di task branch adalah syarat awal sebelum melapor ke Main
     Agent.
2. **Validasi Pasca-Integrasi di Sprint Branch (Main Agent)**:
   - Pengujian di task branch TIDAK OTOMATIS menggantikan pengujian integrasi.
   - Setelah Main Agent menggabungkan task branch ke Sprint Branch, Main Agent
     WAJIB menjalankan validasi integrasi (tes yang relevan dengan berkas yang
     digabung) pada pohon kode gabungan. Regresi penuh sistem WAJIB sebelum
     push/rilis dan setelah menggabungkan task berisiko HIGH/CRITICAL.

### 5.3 Adaptive Definition of Done (DoD) & Quality Gates

Quality Gates berikut dipakai SESUAI TINGKAT RISIKO task (tidak semua gate
wajib untuk setiap task; lihat kriteria adaptif di bawah):
- **Gate 1 (Implementation Ready)**: Kode bersih, tanpa sisa debug console/log
  sementara, mengikuti konvensi proyek.
- **Gate 2 (Verification & Testing)**: Test runner dijalankan secara nyata,
  test pass (hijau), bukti log tersedia.
- **Gate 3 (Independent Review)**: Independent Reviewer memeriksa diff aktual
  dan menyatakan tidak ada pelanggaran guardrail atau regresi kritis.
- **Gate 4 (Documentation & State Sync)**: `docs/TASKS.md`, `docs/PROJECT.md`,
  dan dokumen terkait telah diperbarui sesuai kondisi faktual. Untuk task fitur:
  baris Feature Catalog di `docs/PROJECT.md` diperbarui (dan rincian di
  `APP_FLOW.md` bila fiturnya rumit; `AGENTS.md` bagian 29 B2).

Kriteria Definition of Done bersifat adaptif:
- Task berisiko **LOW** (mis. typo/UI text): Gate 1 + verifikasi mandiri +
  bukti (pengujian visual/unit terisolasi). REVIEW dan TESTING formal boleh
  dilewati.
- Task berisiko **MEDIUM** (beberapa modul internal): Gate 1 + minimal salah
  satu dari Gate 2 (Testing) atau Gate 3 (Review) + Gate 4.
- Task berisiko **HIGH / CRITICAL** (skema DB, auth, modul inti): wajib
  melewati seluruh Gate, analisis blast-radius, pengujian regresi penuh, dan
  review mendalam.
- Task **Sprint 0** (dokumentasi, setup, persetujuan User) tidak memakai
  tingkatan di atas; penggantinya Quality Gate Sprint 0 + ACC User.
  Pengecualian: hook keamanan (T014) tetap wajib diuji sesuai bagian 4.4
  (daftar perintah yang harus ditolak dan yang harus lolos, hasil dicatat) dan
  diperiksa Independent Reviewer.

**Quality Gate Khusus Sprint 0 (Foundation Phase)**:
Sebelum masuk Sprint 1, WAJIB lulus Quality Gate Sprint 0 dengan 9 checklist
(dokumen fondasi lengkap, tata kelola lengkap, operasional lengkap, Navigator
lengkap, Sprint Calendar terisi, backlog Sprint 1 minimal 5 task, setup teknis
lengkap, Git hygiene bersih, User ACC eksplisit). Detail checklist ada di
`docs/TASKS.md` bagian "Quality Gate Sprint 0".

### 5.4 Evidence-Based Completion & Format Pelaporan

- DILARANG menyatakan task berstatus `DONE` tanpa menyertakan **BUKTI AKTUAL**
  hasil pengujian.
- Bukti aktual mencakup: ringkasan output test runner, kode keluar (exit code),
  log verifikasi, atau screenshot visual untuk perubahan antarmuka.
- Bedakan secara tegas antara "kode sudah ditulis" vs "kode sudah diuji dan
  terbukti berfungsi".
- Jangan mengarang angka persentase kelulusan atau hasil test yang tidak pernah
  dijalankan.
- **Format Laporan Serah-Terima (Multi-Task Report)**:
  Laporan pekerjaan disajikan di dalam SATU blok kode Markdown tunggal (untuk
  kemudahan tombol "Copy") dengan pembatas terstruktur:
  `==================== TUGAS <ID> (i/n) ====================`
  dan penutup
  `==================== AKHIR LAPORAN (n tugas) ====================`
  Tugas yang terhenti karena anomali/merah atau tidak dikerjakan tetap diberi
  pembatas disertai keterangan status "TIDAK DIKERJAKAN: <alasan>".

---

# ============================================================
# 6. PEMELIHARAAN AI STARTER KIT & HIERARKI KEBIJAKAN
# ============================================================

### 6.1 Peran `RESOURCES.md` sebagai Katalog Referensi

Hierarki sumber kebenaran lama yang menempatkan `RESOURCES.md` sebagai acuan
mutlak telah diperbaiki:
- `RESOURCES.md` adalah **katalog referensi** skill, plugin, MCP, rules, dan
  alat untuk agent. Sejak 1.5.0 pustaka UI, alat keamanan, layanan, dan alat
  SEO ada di playbook D.8, I.11, L.4, dan R.3.7.
- Sejak 24 Nov 2026 `RESOURCES.md` murni katalog. Checklist, tips, konsep,
  istilah, dan prompt ada di folder `playbook/` (mulai `playbook/INDEKS.md`)
  (peta pindahan di awal `RESOURCES.md`).
- `RESOURCES.md` **BUKAN sumber utama seluruh kebijakan universal** dan BUKAN
  instruksi yang wajib diterapkan seluruhnya pada setiap proyek.

### 6.2 Evaluasi Referensi Sebelum Digunakan

Setiap referensi atau tools pihak ketiga yang tercantum di `RESOURCES.md`
WAJIB dievaluasi sebelum diadopsi ke dalam proyek:
1. **Relevansi**: Apakah benar-benar dibutuhkan oleh proyek saat ini?
2. **Keaslian & Reputasi**: Apakah berasal dari sumber resmi yang terpercaya?
3. **Lisensi**: Apakah kompatibel dengan lisensi proyek?
4. **Keamanan & Risiko**: Apakah bebas dari prompt injection, malware, atau
   potensi pembengkakan bundle?

### 6.3 Resolusi Konflik Kebijakan

Jika terjadi perbedaan antara isi `RESOURCES.md` dan kebijakan universal:
1. **Kebijakan Universal Menang**: Aturan universal tata kelola AI Agent
   berpedoman pada `AGENTS.md` (Layer 1) dan `.agents/` beserta modul `.agents/rules/` (Layer 2).
2. DILARANG secara otomatis mengubah kebijakan universal hanya karena isi
   katalog referensi berbeda atau menawarkan teknik baru.
3. Konfigurasi dan keputusan arsitektur khusus proyek yang telah disepakati
   User tetap dihormati.
4. Perubahan terhadap kebijakan universal AI Starter Kit WAJIB melalui proses
   evaluasi tata kelola dan persetujuan eksplisit dari User.

### 6.4 Alur Pemeliharaan & Pembaruan Kit

Ketika ditemukan skill, tools, atau referensi baru yang bermanfaat:
1. Catat usulan penambahan ke dalam `RESOURCES.md` beserta tautan resmi,
   lisensi, dan catatan risikonya. Bila temuannya berupa checklist, tips,
   konsep, prompt, pustaka, layanan, atau alat keamanan, catat di blok
   playbook yang sesuai, bukan di katalog.
2. Jika referensi tersebut menghasilkan pola atau standar universal baru,
   rumuskan usulan penyesuaian untuk `AGENTS.md` atau `HANDOVER_PROTOCOL.md`.
3. Terapkan perubahan pada file master kebijakan universal HANYA setelah
   mendapat konfirmasi dan persetujuan dari User.
4. Setiap perubahan kit dicatat di `CHANGELOG.md` kit dan diaudit oleh
   Independent Reviewer yang tidak ikut menulis perubahan itu. Perbaikan
   sebelum sebuah versi diterima User tetap masuk versi yang sama; setelah
   diterima, setiap perubahan menaikkan versi (`MINOR` untuk penyempurnaan,
   `MAYOR` untuk perubahan besar).