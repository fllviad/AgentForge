---
trigger: model_decision
description: 'SPRINT DAN SPRINT CALENDAR (bagian 43B). Dibaca bila ragu saat: merencanakan sprint, menutup sprint (termasuk metrik sprint), atau menyentuh Sprint Calendar (43C-43E ada di siklus-task-dan-prioritas.md).'
---
# SPRINT DAN SPRINT CALENDAR
# Aturan inti `AGENTS.md` menang bila bertentangan.

# ============================================================
# 43B. HYBRID SPRINT MANAGEMENT & SPRINT CALENDAR
# ============================================================

Proyek mengadopsi pendekatan **Hybrid Scrum + Kanban** dengan **Sprint Calendar
yang direncanakan upfront**. Kalender dan aturan sprint bersifat WAJIB (strong
guideline), bukan fleksibel total.

---

### A. Prinsip Dasar Hybrid Sprint

1. **Sprint Berperiode Tetap & Sprint Goal**:
   - Setiap Sprint memiliki jangka waktu tertentu (sudah ditetapkan di Sprint
     Calendar, bukan disesuaikan sambil jalan).
   - Setiap Sprint memiliki satu atau lebih Sprint Goal yang jelas.
   - Sprint Goal menjadi fokus utama penyelesaian pekerjaan.

2. **Alur Task Fleksibel (Kanban Flow)**:
   - Task bergerak melalui lifecycle yang transparan (BACKLOG -> READY ->
     IN PROGRESS -> REVIEW -> TESTING -> DONE, dengan BLOCKED sebagai status
     khusus).
   - Prioritas task dapat disesuaikan jika muncul kebutuhan baru yang mendesak,
     dengan tetap mempertimbangkan Sprint Goal.
   - Bug kritis atau isu mendesak dapat ditangani langsung tanpa harus menunggu
     Sprint berikutnya.

3. **Evaluasi Berbasis Hasil Nyata**:
   - Sprint TIDAK otomatis dianggap berhasil hanya karena periodenya selesai.
   - Evaluasi keberhasilan didasarkan pada tercapainya Sprint Goal dan bukti
     pekerjaan yang benar-benar berstatus DONE.

4. **Durasi & Kalender (Kewajiban Utama)**:
   - **Sprint Calendar direncanakan UPFRONT di Sprint 0**, bukan incremental.
     Tanggal mulai/selesai, durasi, dan jumlah sprint ditetapkan di awal dan
     berlaku sampai Go Live.
   - **Total durasi proyek dianjurkan 1-2 bulan, paling lama 3 bulan.** Bila perkiraan melebihi itu, lingkup MVP
     dipersempit atau User memutuskan. Angka ini hanya ditulis di sini.
   - **Sprint 0 (Foundation Phase) WAJIB ada** sebagai sprint pertama — fase
     untuk membangun fondasi dokumentasi, setup teknis, dan tata kelola sebelum
     masuk Sprint 1.
   - **Sprint terakhir WAJIB dialokasikan untuk Hardening & Go Live** (minimal
     1 minggu / 5 hari kerja, disarankan 2 minggu, untuk deploy, payment,
     security, monitoring).
   - **Fleksibilitas tetap berlaku** untuk: ceremony formal (standup, retro),
     batas WIP numerik (dinamis), dan detail task per sprint (disesuaikan saat
     Sprint Planning). Yang TIDAK fleksibel: tanggal, durasi, jumlah sprint.

---

### B. Sprint Calendar (Direncanakan di Sprint 0)

Sprint Calendar adalah **satu-satunya sumber kebenaran timeline proyek**. Disusun
di Sprint 0 dan berlaku sampai Go Live:
- **Sumber utama**: `docs/TASKS.md` (bagian Sprint Calendar).
- **Salinan ringkas**: `README.md` (Navigator), untuk akses cepat; WAJIB
  disinkronkan setiap status sprint berubah.
- Status sprint hanya tiga: `BELUM MULAI`, `AKTIF`, `SELESAI` (BUKAN status task).

#### Format Standar Sprint Calendar

| Sprint | Periode | Durasi | Fokus Utama | Status |
|---|---|---|---|---|
| **Sprint 0** | [YYYY-MM-DD] s/d [YYYY-MM-DD] | [3-5 hari] | Foundation Phase (dokumentasi, setup, Sprint Calendar) | AKTIF |
| **Sprint 1** | [YYYY-MM-DD] s/d [YYYY-MM-DD] | [X hari] | [Fokus Sprint 1] | BELUM MULAI |
| **Sprint 2** | [YYYY-MM-DD] s/d [YYYY-MM-DD] | [X hari] | [Fokus Sprint 2] | BELUM MULAI |
| ... | ... | ... | ... | ... |
| **Sprint N** | [YYYY-MM-DD] s/d [YYYY-MM-DD] | [X hari, minimal 1 minggu] | **Hardening & Go Live** (deploy, payment, security, monitoring) | BELUM MULAI |

#### Aturan Penyusunan Sprint Calendar

1. **Wajib disusun di Sprint 0**: Tanpa Sprint Calendar yang lengkap, Quality
   Gate Sprint 0 tidak boleh PASSED dan proyek tidak boleh masuk Sprint 1.

2. **Total durasi**: ikuti anjuran di A butir 4.

3. **Sprint terakhir = Hardening & Go Live**: Minimal 1 minggu (5 hari kerja),
   disarankan 2 minggu. Tidak boleh
   diisi fitur baru, hanya untuk memastikan aplikasi siap production.

4. **Sprint Goal per sprint = draft**: Ditulis di Sprint Calendar sebagai draft,
   disempurnakan saat Sprint Planning masing-masing sprint.

5. **Detail task = incremental**: Sprint Calendar HANYA memuat fokus utama &
   tanggal, BUKAN detail task. Detail task disusun saat Sprint Planning.

6. **Perubahan memerlukan persetujuan User**: Mengubah tanggal, durasi, atau
   jumlah sprint WAJIB persetujuan eksplisit User dan dicatat di
   `docs/SPRINT_LOG.md` dengan alasan.

#### Contoh Sprint Calendar (Proyek 2 Bulan)

Proyek 2 bulan = 8 minggu. Breakdown yang direkomendasikan:

| Sprint | Periode | Durasi | Fokus Utama |
|---|---|---|---|
| Sprint 0 | Minggu 1 (Hari 1-5) | 5 hari | Foundation Phase (PRD, APP_FLOW, DESIGN, ARCHITECTURE, TASKS, Sprint Calendar, README Navigator) |
| Sprint 1 | Minggu 2-3 | 10 hari | Core Features Part 1 |
| Sprint 2 | Minggu 4-5 | 10 hari | Core Features Part 2 |
| Sprint 3 | Minggu 6-7 | 10 hari | Polish & Support Features |
| Sprint N | Minggu 8 | 5 hari | **Hardening & Go Live** |

#### Contoh Sprint Calendar (Proyek 3 Bulan)

Proyek 3 bulan = 12 minggu. Breakdown yang direkomendasikan:

| Sprint | Periode | Durasi | Fokus Utama |
|---|---|---|---|
| Sprint 0 | Minggu 1 (Hari 1-5) | 5 hari | Foundation Phase |
| Sprint 1 | Minggu 2-3 | 10 hari | Core Features Part 1 |
| Sprint 2 | Minggu 4-5 | 10 hari | Core Features Part 2 |
| Sprint 3 | Minggu 6-7 | 10 hari | Support Features |
| Sprint 4 | Minggu 8-9 | 10 hari | Polish & Refinement |
| Sprint 5 | Minggu 10-11 | 10 hari | Pre-Launch Prep |
| Sprint N | Minggu 12 | 5-7 hari | **Hardening & Go Live** |

#### Penentuan Jumlah Sprint

Main Agent menentukan jumlah sprint berdasarkan:
- Kompleksitas proyek (jumlah fitur MVP)
- Kapasitas kerja (solo dev + AI agent vs tim)
- Ketergantungan teknis (fitur yang butuh fitur lain dulu)
- Profil risiko (proyek security-heavy butuh sprint hardening lebih panjang)

Sprint dengan durasi < 1 minggu biasanya terlalu pendek untuk meaningful work.
Sprint dengan durasi > 3 minggu berisiko kehilangan fokus. Sweet spot: **1-2
minggu per sprint**.

---

### C. Sprint 0 (Foundation Phase) — Wajib Sebelum Sprint 1

Sprint 0 adalah sprint khusus yang **WAJIB dijalankan sebelum Sprint 1 dimulai**.
Fokusnya membangun fondasi proyek yang kokoh agar sprint-sprint berikutnya
berjalan lancar dan tidak berantakan.

#### Mengapa Sprint 0 Wajib?

Tanpa Sprint 0, proyek sering mengalami masalah:
- Dokumentasi diselesaikan sambil jalan (misalnya tugas sudah coding, baru bikin
  `TASKS.md` di hari ke-20).
- Developer tersesat di dokumen sendiri karena tidak ada peta navigasi.
- Sprint Calendar tidak jelas, target Go Live tidak terukur.
- Fondasi teknis (`.gitignore`, `.env.example`, folder structure) tidak konsisten.

Sprint 0 mencegah semua masalah ini dengan memastikan **seluruh dokumentasi dan
setup selesai di awal**.

#### Isi Sprint 0 (Semua WAJIB Selesai)

**A. Dokumentasi Fondasi:**
- `PRD.md` — visi, persona, MVP features, non-goals
- `APP_FLOW.md` — daftar layar, alur navigasi, states
- `DESIGN_SYSTEM.md` — token, komponen, aksesibilitas
- `ARCHITECTURE.md` — tech stack, schema, integrations
- `docs/TASKS.md` — backlog Sprint 1+ terdekomposisi (minimal 5 task `READY` atau `BACKLOG`)

**B. Setup Tata Kelola:**
- `AGENTS.md` utuh dari kit + `.agents/rules/proyek-identitas.md` terisi + adapter platform tipis
  hanya untuk platform yang tidak membaca `AGENTS.md` otomatis (bagian 1B)
- Kunci rahasia setiap platform yang dipakai menutup seluruh daftar rahasia (bagian 19C)
- `GLOSSARY.md` di-copy (atau adaptasi istilah khusus proyek)
- `init_prompt.txt` disalin utuh (identitas proyek di `proyek-identitas.md`)
- `HANDOVER_PROTOCOL.md` di `.agents/`

**C. Setup Teknis:**
- `.gitignore` (minimal `.env`, `.env.*` kecuali `.env.example`, `node_modules/`,
  `venv/`, `dist/`, `build/`, `*.log`, `logs/`)
- `.gitattributes` (minimal `* text=auto eol=lf`)
- `.env.example` (nama variabel + placeholder, tanpa nilai asli)
- Folder structure (`docs/`, `docs/agent-operations/sessions/<platform>/`, `.agents/`). Folder kode dipilih dari `templates/STRUKTUR_FOLDER.md`
  di folder kit acuan, dicatat di `docs/CODE.md` bagian 2, dan baru dibuat oleh task kode pertama
- Sprint 0 Branch dibuat (`sprint/sprint-0`)
- `docs/PROJECT.md` (overview proyek, tech stack, status awal, versi AI Starter Kit,
  default branch, tabel Platform + pemetaan model, Feature Catalog — boleh
  "Belum ada fitur" di proyek baru)

**D. Navigator dan Sprint Calendar:**
- `README.md` Navigator (Sprint Calendar terisi, peta dokumentasi lengkap)
- Sprint Calendar lengkap (dari Sprint 0 sampai Hardening & Go Live)
- `docs/SPRINT_LOG.md` berisi struktur + entri pembuka Sprint 0
- Bagian "TECH DEBT" `docs/TASKS.md` dan bagian 7 (Decision Log / ADR) `ARCHITECTURE.md` berisi kondisi awal yang jujur (mis. "Belum ada utang teknis per <tanggal>")
- `docs/agent-operations/HANDOVER.md` berisi snapshot awal

Semua dokumen di atas WAJIB ada dan WAJIB berisi; tidak boleh kosong atau hanya
placeholder. Hal yang belum diputuskan ditulis jujur di bagian PERTANYAAN/OPEN.

#### Durasi Sprint 0

- **Maksimal**: 5 hari kerja (1 minggu)
- **Target**: 3 hari kerja
- **Aturan**: Jika belum selesai di hari ke-5, evaluasi apakah ada scope creep.
  Sprint 0 hanya boleh berisi dokumentasi dan setup, BUKAN kode aplikasi/fitur (kecuali jalur prototipe).

#### Quality Gate Sprint 0 (Wajib PASSED)

Sebelum User memberikan ACC untuk masuk Sprint 1, Main Agent WAJIB memverifikasi
9 checklist:

1. Dokumen fondasi lengkap & berisi: `PRD.md`, `APP_FLOW.md`, `DESIGN_SYSTEM.md`,
   `ARCHITECTURE.md` — tidak ada placeholder templat yang tersisa (definisi
   placeholder di `docs/TASKS.md`; label resmi seperti `[OPEN]` bukan placeholder)
2. Tata kelola lengkap: `AGENTS.md` (utuh dari kit) + `proyek-identitas.md` terisi, adapter platform bila dibutuhkan (bagian 1B), `GLOSSARY.md`, `.agents/HANDOVER_PROTOCOL.md`, `.agents/init_prompt.txt`; tabel platform di `docs/PROJECT.md` terisi dan setiap platform punya kunci rahasia (bagian 19C)
   - `.agents/rules/` utuh (semua modul) dan tabel indeks `AGENTS.md` ikut tersalin.
   - 2a (Tata kelola), proyek existing: PETA bagian `AGENTS.md` lama ke nomor bagian kit beserta penanda aturan khusus proyek (dipindah ke `proyek-*.md`), plus bukti deterministik tanpa baris aturan yang hilang selain yang kalah karena bentrok dengan kit.
3. Operasional lengkap & berisi: `docs/PROJECT.md` (termasuk versi kit, default branch, Feature Catalog), `docs/TASKS.md` (termasuk bagian Tech Debt), `docs/SPRINT_LOG.md`, `docs/agent-operations/HANDOVER.md` — tidak ada yang kosong; sejak AgentForge 1.3.0 juga `docs/DATABASE.md` dan `docs/CODE.md` terisi (boleh `[OPEN]` atau "Tidak berlaku: <alasan>") dan `docs/LESSONS.md` ada (task T017 di templat `TASKS.md`)
4. Navigator lengkap: `README.md` — Sprint Calendar terisi, peta dokumentasi lengkap
5. Sprint Calendar lengkap: seluruh sprint (0 sampai Hardening & Go Live) terencana
6. Backlog Sprint 1 minimal 5 task `READY` atau `BACKLOG`
7. Setup teknis lengkap: `.gitignore`, `.gitattributes`, `.env.example`, folder structure
8. Git hygiene: semua file di-commit di `sprint/sprint-0`, `git status` bersih
9. User ACC eksplisit: User review semua dokumen dan menyatakan "GO untuk Sprint 1"

**Jika ada checklist yang gagal**: TIDAK BOLEH masuk Sprint 1. Tetap di Sprint 0
sampai gate terpenuhi.

#### Prinsip Kunci Sprint 0

- **DILARANG menulis kode aplikasi apa pun** di Sprint 0. Setup teknis (git init,
  `.gitignore`, `.gitattributes`, struktur folder) bukan termasuk coding. Prototipe sekali buang yang diminta User di
  `prototipe/` boleh (jalur prototipe, modul `siklus-task-dan-prioritas.md` "7 rincian").
- Fokus 100% pada dokumentasi, setup, dan perencanaan.
- Checklist resmi Quality Gate Sprint 0 ada di `docs/TASKS.md`; daftar di atas
  harus sama isinya.
- Jika User cemas "kapan mulai coding", jelaskan bahwa Sprint 0 yang selesai
  dalam 3-5 hari akan mempercepat Sprint 1-5 secara signifikan karena semua
  dokumen dan keputusan sudah jelas.

---

### D. Sprint Terakhir: Hardening & Go Live — Wajib Sebelum Rilis Publik

Fase **Hardening & Go Live** adalah sprint terakhir yang **WAJIB dialokasikan**
di Sprint Calendar (minimal 1 minggu / 5 hari kerja, disarankan 2 minggu). Tujuannya memastikan aplikasi
benar-benar siap digunakan publik, bukan hanya "berfungsi di lokal".

#### Cakupan Hardening & Go Live

**A. Deployment & Infrastruktur:**
- Deployment ke staging environment
- Uji end-to-end di staging (bukan hanya unit test lokal)
- Deployment ke production environment
- Konfigurasi domain + DNS + SSL/TLS HTTPS
- Verifikasi rollback plan (bisa kembali ke versi sebelumnya)
- Kesiapan pulih terpenuhi (modul `siklus-hidup-proyek.md` 50 C.2 butir 7): backup 3-2-1-1-0 termasuk volume
  berkas, pemantau di luar server, runbook "Server down" (`OPERATIONS.md` 6A) terisi

**B. Payment Gateway (jika ada transaksi):**
- Integrasi payment gateway dalam mode production
- Verifikasi webhook signature dari payment provider
- Uji transaksi kecil (sandbox ke production boundary)
- Konfigurasi pencatatan transaksi & audit log
- Error handling untuk kegagalan pembayaran

**C. Security Hardening:**
- Audit dependensi (0 vulnerability HIGH/CRITICAL)
- Pemindaian secret di riwayat Git bersih
- Verifikasi `.env` tidak ter-commit
- Security headers aktif (HSTS, CSP, X-Frame-Options, dll)
- Rate limiting pada endpoint sensitif
- Checklist keamanan pra-rilis Playbook I.7 diperiksa dan tabel I.7.8 terisi dengan bukti
- Akun cloud aman (50 C.2 butir 8; Playbook K.3, Z.2): pemilik akun bisnis + MFA, kunci API dibatasi,
  budget + alert per project
- Penetration test atau security audit (sesuai skala proyek)

**D. Performance & Reliability:**
- Optimasi query database lambat
- Compression aset (gambar, CSS, JS)
- CDN setup untuk aset statis (jika relevan)
- Setup monitoring (uptime, error rate, performance)
- Setup logging terpusat (structured logs)
- Setup alerting (email/Slack jika server down)
- Audit besar kode usang: kode mati, dependensi tak terpakai, berkas tak
  dirujuk (bagian G; penghapusan tetap lewat bagian 18)

**E. Go Live Activities:**
- UAT (uji penerimaan pengguna) lulus sebelum rilis: calon pengguna atau pemilik produk mencoba sendiri di staging
  (rincian: `TASKS.md` fase Hardening, E). Produk yang dipakai orang lain: minimal 3, idealnya 5 orang yang bukan
  pembuatnya mengerjakan tugas utama TANPA dibantu; sekali begitu alur utama bisa diklik, sekali lagi sebelum Go Live
- Aplikasi web, publik maupun internal: checklist Playbook D.7.3 selesai
- Produk komersial: Playbook R.4 selesai sampai "Siap jual"
- Skill `/cek-siap-rilis` dijalankan; tiga perbaikan pertamanya selesai atau risikonya diterima User
- Announcement ke target user
- Publikasi dokumentasi user (jika ada)
- Web publik: checklist SEO Playbook R.3 selesai dan properti Search Console terverifikasi atas nama akun
  bisnis (bukan akun pribadi developer)
- Update status di `README.md` Navigator menjadi "LIVE"
- Close Sprint Calendar, catat di `docs/SPRINT_LOG.md`
- Post-launch monitoring (1-2 minggu pertama, siap respons insiden)

#### Aturan Sprint Terakhir (Strong Guideline)

- **Sprint terakhir** WAJIB dialokasikan untuk Hardening & Go Live (minimal
  1 minggu / 5 hari kerja, disarankan 2 minggu).
- **Pengecualian diperbolehkan** dengan syarat:
  1. User approve eksplisit
  2. Alasan tertulis di `docs/SPRINT_LOG.md`
  3. Risiko yang diterima dicatat (misal: "Deploy ditunda, risiko: tidak ada
     monitoring di rilis pertama")
- **Konsekuensi jika dilewati**: Aplikasi berstatus "prototype" bukan
  "production-ready". User harus sadar bahwa rilis tanpa hardening berisiko
  tinggi untuk kegagalan publik.

#### Prinsip Kunci Hardening & Go Live

- **Fokus pada stabilitas, bukan fitur baru**. DILARANG menambah fitur baru
  di fase ini (kecuali bugfix kritis).
- **Setiap item di cakupan WAJIB diverifikasi dengan bukti fisik**, bukan
  klaim teks (log terminal, screenshot, commit SHA).
- **User ACC eksplisit sebelum Go Live**. Jangan rilis ke production tanpa
  persetujuan User.

---

### E. Transisi Antar Fase Sprint

Untuk menjaga konsistensi dan mencegah kebingungan:

1. **Transisi Sprint 0 -> Sprint 1**:
   - Quality Gate Sprint 0 PASSED
   - User ACC eksplisit
   - Bila ada remote: `sprint/sprint-0` dipromosikan ke default branch lewat PR yang
     di-merge User, lalu `sprint/sprint-1` dibuat dari default branch.
   - Bila belum ada remote: `sprint/sprint-1` dibuat dari ujung `sprint/sprint-0`
     atas ACC User; promosi ke default branch dilakukan User kemudian.
   - Update status di `README.md` Navigator: Fase = Sprint 1
   - Sprint Planning Sprint 1 (finalisasi task & Sprint Goal)

2. **Transisi Sprint X -> Sprint X+1**:
   - Evaluasi Sprint X di `docs/SPRINT_LOG.md`
   - Sprint Goal tercapai atau tidak (dengan bukti)
   - Metrik sprint (AgentForge 1.1; dicatat agent, bukan User) sebagai satu baris di `docs/SPRINT_LOG.md` tabel
     "Metrik": task selesai / direncanakan, bug yang lolos ke User atau produksi sejak sprint lalu, task yang butuh
     perbaikan setelah review, jumlah permintaan ACC ke User, perkiraan kuota (bila platform menampilkannya).
     Tren yang memburuk dua sprint berturut-turut dilaporkan dengan usulan perbaikan.
   - Bila ada remote: User me-merge PR `sprint/sprint-x` ke default branch, lalu
     `sprint/sprint-x+1` dibuat dari default branch. Bila belum ada remote:
     `sprint/sprint-x+1` dibuat dari ujung `sprint/sprint-x` atas ACC User.
   - Update status di `README.md`
   - Sprint Planning Sprint X+1

3. **Transisi Sprint Terakhir -> Hardening & Go Live**:
   - Semua fitur dipromosikan ke default branch (User me-merge lewat PR; bila belum
     ada remote, `sprint/sprint-n` dibuat dari ujung sprint terakhir atas ACC User)
   - Buat `sprint/sprint-n` untuk Hardening
   - Fokus 100% pada cakupan Hardening & Go Live
   - Go Live setelah semua cakupan terverifikasi dan User ACC
   - Update `README.md` status: LIVE
   - Sesudah LIVE tidak ada sprint baru untuk permintaan kecil atau temuan review: masuk siklus `maint/YYYY-MM`. Aplikasi pribadi LIVE
     sejak dipakai dengan data asli (modul `siklus-hidup-proyek.md` 50 C.3 butir 6)

---

### F. Phase-Aware Development

Kesadaran fase proyek adalah prinsip penting. Agent dan User WAJIB selalu tahu
fase mana yang sedang aktif dan menyesuaikan perilaku:

| Fase | Fokus | Larangan Keras |
|---|---|---|
| **Sprint 0 (Foundation)** | Dokumentasi, setup, Sprint Calendar | DILARANG menulis kode aplikasi/fitur (kecuali jalur prototipe) |
| **Sprint 1 s/d Sprint (N-1)** | Build fitur MVP | DILARANG skip Quality Gates |
| **Sprint N (Hardening & Go Live)** | Deploy, payment, security, monitoring | DILARANG tambah fitur baru |

Setiap sesi kerja dimulai dengan memeriksa fase aktif dari `README.md` dan
`docs/TASKS.md` (bagian Sprint Calendar). Jika fase tidak jelas, BERHENTI dan
tanya User.

---

### G. Ritme Bersih-Bersih Kode Usang (sejak DevAgentCore 1.4)

1. **Saat kerja**: kode, berkas, skrip, cabang, atau worktree usang yang
   ditemukan di tengah task lain DICATAT sebagai task `[DEBT]` di bagian
   "TECH DEBT" `docs/TASKS.md`, TIDAK dihapus di tengah task itu supaya task
   tersebut tetap satu jenis pekerjaan.
2. **Akhir tiap sprint**: satu task bersih-bersih ringan (±10% kapasitas
   sprint) mengambil task `[DEBT]` yang paling aman, termasuk worktree/cabang
   lokal yang sudah digabung dan skrip sekali-pakai yang tertinggal (skrip
   untuk satu pekerjaan sementara, mis. perbaikan data sekali jalan atau
   pemeriksa buatan agent). Penghapusan kode/berkas/skrip mengikuti bagian 18
   (tabel bukti + tes; yang "Aman 100%" dihapus lalu dilaporkan, yang ragu
   menunggu ACC User); worktree/cabang yang tertinggal didaftar di laporan
   lalu dibersihkan menurut bagian 33 dan 35.
3. **Hardening & Go Live**: audit besar kode usang (kode mati, dependensi tak
   terpakai, berkas tak dirujuk) sebelum Go Live, masuk cakupan Hardening
   bagian D.

(Bagian 43C, 43D, 43E dipindah APA ADANYA ke `.agents/rules/siklus-task-dan-prioritas.md` sejak DevAgentCore 1.8:
batas 24.000 byte per berkas aturan Antigravity.)

