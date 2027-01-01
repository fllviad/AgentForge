# TASKS.md — Master Task Tracker & Implementation Plan

Dokumen ini adalah **satu-satunya sumber kebenaran (*single source of truth*)** untuk status, prioritas, risiko, dependensi, dan kriteria penyelesaian task proyek.

Dokumen ini berfungsi sebagai alat kerja praktis untuk mengelola pekerjaan dan memverifikasi penyelesaiannya berdasarkan bukti nyata — BUKAN sistem birokrasi yang membebani tim.

**Catatan Lokasi**: Di kit acuan AI_Starter_Kit, file ini berada di root. Saat bootstrap proyek target, file ini WAJIB ditempatkan di `docs/TASKS.md`.

---

# ============================================================
# SPRINT CALENDAR (Direncanakan di Sprint 0, Berlaku Sampai Go Live)
# ============================================================

Kalender sprint direncanakan **upfront di Sprint 0** dan berlaku dari Sprint 0 sampai Hardening & Go Live. Tabel ini WAJIB diisi sebelum User memberikan ACC pada Quality Gate Sprint 0.

| Sprint | Periode | Durasi | Fokus Utama | Status |
|---|---|---|---|---|
| **Sprint 0** | [YYYY-MM-DD] s/d [YYYY-MM-DD] | [3-5 hari] | Foundation Phase (PRD, APP_FLOW, DESIGN, ARCHITECTURE, TASKS, Navigator, Setup) | AKTIF |
| **Sprint 1** | [YYYY-MM-DD] s/d [YYYY-MM-DD] | [X hari] | [Core Features Part 1] | BELUM MULAI |
| **Sprint 2** | [YYYY-MM-DD] s/d [YYYY-MM-DD] | [X hari] | [Core Features Part 2] | BELUM MULAI |
| **Sprint 3** | [YYYY-MM-DD] s/d [YYYY-MM-DD] | [X hari] | [Polish & Support Features] | BELUM MULAI |
| **Sprint N** | [YYYY-MM-DD] s/d [YYYY-MM-DD] | [X hari, minimal 1 minggu / 5 hari kerja] | **Hardening & Go Live** (deploy, payment, security, monitoring) | BELUM MULAI |

**Aturan Sprint Calendar:**
- **Status sprint** hanya tiga: `BELUM MULAI`, `AKTIF`, `SELESAI`. Ini BUKAN status task (status task ada di bagian 2 di bawah).
- **Sumber utama** Sprint Calendar adalah tabel di file ini (`docs/TASKS.md`). `README.md` menampilkan salinan ringkas yang wajib disinkronkan setiap status sprint berubah.
- **Sprint terakhir** WAJIB dialokasikan untuk **Hardening & Go Live** (minimal 1 minggu / 5 hari kerja; disarankan 2 minggu).
- **Sprint Goal** setiap sprint ditetapkan sebagai draft di Sprint 0, disempurnakan saat Sprint Planning masing-masing sprint.
- **Detail task** per sprint disusun incremental saat Sprint Planning (BUKAN di Sprint 0).
- **Perubahan** tanggal, durasi, atau jumlah sprint memerlukan persetujuan eksplisit User dan dicatat di `docs/SPRINT_LOG.md`.

---

# ============================================================
# PANDUAN TATA KELOLA TASK & SPRINT
# ============================================================

### 1. Pembagian Dokumentasi Proyek
- `docs/PROJECT.md`: Gambaran proyek, stack teknologi, kondisi terkini, versi kit, default branch, dan Feature Catalog.
- `docs/TASKS.md`: Daftar task aktif, status, dependensi, kriteria penerimaan, dan bukti verifikasi. **(file ini)**
- `docs/SPRINT_LOG.md`: Riwayat perjalanan, evaluasi periodik, dan pencapaian Sprint Goal.
- **Tech Debt (utang teknis)**: dicatat sebagai task berlabel `[DEBT]` di bagian "TECH DEBT" file ini. Alasan/trade-off-nya dicatat di `ARCHITECTURE.md` bagian 7 (Decision Log / ADR). Tidak ada berkas `TECH_DEBT.md` terpisah (sejak DevAgentCore 1.2).
*(TASKS.md tidak boleh menduplikasi riwayat naratif SPRINT_LOG.md atau gambaran umum PROJECT.md).*

### 2. Daur Hidup & Status Task (Task Lifecycle)
Gunakan status resmi berikut:

| Status | Makna & Tindakan Operasional |
|---|---|
| `BACKLOG` | Task telah dicatat, tetapi belum siap dikerjakan (masih butuh rincian/spesifikasi). |
| `READY` | Task sudah jelas, kriteria penerimaan terdefinisi, dependensi siap, dan siap dikerjakan. |
| `IN PROGRESS` | Task sedang aktif dikerjakan oleh Assignee. |
| `REVIEW` | Menunggu atau sedang menjalani pemeriksaan hasil pekerjaan (kode, arsitektur, atau guardrail). |
| `TESTING` | Menjalani pengujian yang diperlukan (unit, integrasi, regresi, atau pengujian fungsional). |
| `DONE` | Acceptance criteria terpenuhi dan seluruh verifikasi wajib memiliki bukti (*evidence*) nyata. |
| `BLOCKED` | Task terhambat oleh dependensi, keputusan User, atau masalah luar. Wajib ada alasan dan syarat lanjut. |

**Aturan Siklus:**
- `REVIEW` dan `TESTING` adalah dua tahapan yang BERBEDA. Tidak semua task wajib melewati keduanya (sesuaikan dengan jenis dan risiko task).
- Task berstatus `BLOCKED` WAJIB mencantumkan penyebab blocker dan tindakan yang dibutuhkan untuk unblock. Tulis di kolom Bukti dengan format: `BLOCKED: <penyebab> → syarat lanjut: <...>; status sebelum: <...>`. Ketika blocker teratasi, task kembali ke status relevan sebelumnya (mis. `IN PROGRESS` atau `READY`).
- Dilarang membuat status buatan tambahan; gunakan checklist dan catatan evidence untuk pelacakan detail. Pemeriksaan oleh Independent Reviewer memakai status `REVIEW`, bukan status baru. Saat Audit Kembali oleh platform utama (`HANDOVER_PROTOCOL.md` 2.4), task yang belum `DONE` diaudit dengan status `REVIEW`; task yang sudah `DONE` tetap `DONE`, hasil auditnya dicatat di kolom Bukti, dan temuan dijadikan task perbaikan baru.
- **`DONE` ≠ diterima User.** `DONE` berarti acceptance criteria + bukti terpenuhi. Penerimaan User (*User Accepted*) adalah keputusan terpisah yang hanya bisa diberikan User, dicatat di kolom Bukti (mis. `ACC User <tanggal>`), dan wajib untuk gerbang penting (Quality Gate Sprint 0, rilis, Go Live).

### 3. Prioritas & Risiko (Priority & Risk)
Prioritas dan Risiko adalah dua atribut TERPISAH:

- **Priority (Urgensi Bisnis / Rilis):**
  - `P0` (Critical): Menghalangi sistem/rilis secara keseluruhan; harus diselesaikan segera.
  - `P1` (High): Fitur utama atau perbaikan penting untuk mencapai Sprint Goal.
  - `P2` (Medium): Fitur pendukung atau perbaikan non-kritis.
  - `P3` (Low): Penyempurnaan minor, pembersihan kode, atau tugas backlog opsional.
- **Risk (Dampak Teknis & Potensi Kerusakan):**
  - `LOW`: Terisolasi, tidak ada dependensi eksternal, perubahan minor, risiko regresi rendah.
  - `MEDIUM`: Memodifikasi beberapa modul internal atau menambah dependensi biasa, berpotensi memengaruhi fungsionalitas terkait.
  - `HIGH`: Mengganti library inti atau upgrade mayor (juga butuh ACC), arsitektur, atau alur data penting.
  - `CRITICAL`: Skema database aktif (sudah berisi data), data persisten/produksi, secret/credential atau arsitektur keamanan inti, atau rilis deployment.
  - Bila ragu antara dua kelas, pilih yang lebih tinggi. (Skema database baru yang belum berisi data dan konfigurasi keamanan aplikasi seperti header/CORS = `HIGH`.)

*Main Agent menentukan klasifikasi awal beserta alasan singkat. User berhak mengubah klasifikasi. Prioritas tidak otomatis menentukan urutan kerja; pertimbangkan dependensi, risiko, dan kesiapan berkas.*

### 4. Estimasi & Dynamic WIP Limit
- **Skala Kompleksitas:** `XS` (Sangat Kecil), `S` (Kecil), `M` (Sedang), `L` (Besar), `XL` (Sangat Besar).
- Estimasi waktu (jam/hari) hanya boleh menjadi informasi pendukung, bukan ukuran utama.
- Task dengan estimasi `XL` WAJIB dievaluasi oleh Main Agent untuk dipecah menjadi beberapa sub-task yang lebih kecil.
- **Dynamic WIP Limit:** Batas jumlah task yang berjalan bersamaan dikelola secara dinamis oleh Main Agent berdasarkan kompleksitas, ketersediaan agent, dependensi, potensi konflik berkas panas, dan kapasitas integrasi.
- *Prinsip: Selesaikan task yang berjalan sebelum memulai task baru (Stop Starting, Start Finishing).*
- **Kapasitas Sprint:** saat Sprint Planning, Main Agent membandingkan total estimasi task terpilih dengan durasi sprint dan jumlah task yang benar-benar selesai di sprint sebelumnya (dari `docs/SPRINT_LOG.md`). Bila melebihi, kurangi lingkup atau minta keputusan User. Task yang tidak selesai di akhir sprint dicatat di `docs/SPRINT_LOG.md` dan dibawa ke sprint berikutnya (*carry-over*), bukan dihapus atau ditandai DONE. Estimasi XS–XL dibandingkan secara kasar dengan durasi sprint berdasarkan pengalaman sprint sebelumnya, bukan dikonversi ke jam secara pasti.

### 5. Penanggung Jawab (Assignee Dinamis)
Kolom Assignee mendukung peran dinamis universal (bukan kursi permanen kaku):
- `Main Agent`: Orchestrator utama / eksekutor pekerjaan serial mandiri.
- `Worker`: Sub-agent sementara untuk task scope spesifik.
- `Specialist: <Domain>`: Sub-agent sementara untuk keahlian khusus (mis. `Specialist: Security`, `Specialist: QA`, `Specialist: UI/UX`, `Specialist: Perf`).
- `Independent Reviewer`: Pemeriksa independen read-only pada sesi terpisah.
- `User`: Pemilik proyek untuk keputusan final atau approval gerbang penting.

### 6. Hybrid Git Workflow & Cabang Kerja
- **Sprint Branch**: Satu Sprint Branch menjadi cabang utama pengerjaan Sprint (mis. `sprint/sprint-0`, `sprint/sprint-1`).
- **Task Serial**: Task LOW/MEDIUM dikerjakan langsung di Sprint Branch oleh Main Agent dengan checkpoint commit lokal terverifikasi. Task HIGH/CRITICAL selalu memakai task branch dan digabung sesudah review independen lulus, walau berjalan sendiri.
- **Task Paralel**: Task independen yang dikerjakan paralel oleh Worker/Specialist WAJIB menggunakan task branch (`task/<id>-<deskripsi>`) dan worktree terpisah, lalu diintegrasikan kembali ke Sprint Branch oleh Main Agent.
- **Commit & Push**: Checkpoint commit lokal diizinkan dengan pathspec spesifik. DILARANG staging massal: `git add .` / `git add -A` / `git add -u` / `git add -f` / `git commit -a`. TIDAK ADA automatic push ke remote. Push remote selalu atas approval User. Merge ke default branch hanya dilakukan User lewat Pull Request; agent tidak pernah me-merge.

### 7. Evidence-Based Completion (Standar Bukti Selesai)
Status `DONE` HANYA sah jika kolom **Bukti (Evidence)** memuat bukti verifikasi nyata sesuai jenis task:
- **Fitur / Bugfix Kode**: Commit SHA + exit code test runner 0 (lulus) + diff bersih. Untuk fitur baru/berubah: baris Feature Catalog di `docs/PROJECT.md` sudah diperbarui.
- **Refactoring**: Commit SHA + seluruh pengujian regresi hijau + bukti backward compatibility (blast-radius check).
- **Frontend / UI**: Bukti screenshot visual responsif (desktop, tablet, mobile) + verifikasi layout DOM.
- **Dokumentasi**: Path file Markdown terverifikasi + review konten akurat.
- **Testing / QA**: Test suite baru ditambahkan + log output pengujian sukses.
- **Security Improvement**: Hasil audit dependensi / pemindaian secret bersih / mitigasi risiko terverifikasi.
- **Research / Investigasi**: Dokumen ringkasan opsi + tautan sumber resmi + trade-off terverifikasi.
*(DILARANG menyatakan task DONE hanya berdasarkan klaim laporan agent tanpa bukti nyata).*
*(Daftar di atas adalah bukti LENGKAP untuk risiko MEDIUM ke atas. Untuk task berisiko LOW, bukti boleh proporsional asalkan nyata, mis. perbaikan teks UI cukup satu screenshot di ukuran terdampak + commit SHA. Lihat `HANDOVER_PROTOCOL.md` 5.3.)*

---

# ============================================================
# FASE F0 — SPRINT 0: FOUNDATION PHASE
# (WAJIB SELESAI SEBELUM SPRINT 1)
# ============================================================

**Sprint**: Sprint 0 — Foundation Phase
**Sprint Goal**: Membangun fondasi proyek yang kokoh (dokumentasi, setup teknis, tata kelola, Navigator, dan Sprint Calendar) sehingga Sprint 1 dan seterusnya berjalan lancar tanpa dokumen yang berantakan.
**Durasi**: Maksimal 5 hari kerja (target 3 hari)
**Sprint Branch**: `sprint/sprint-0`
**Prinsip**: Seluruh dokumentasi WAJIB selesai di Sprint 0 dan WAJIB berisi (tidak boleh kosong atau hanya placeholder). DILARANG menulis kode aplikasi/fitur apa pun di Sprint 0. Setup teknis (git init, `.gitignore`, struktur folder) bukan termasuk coding dan memang bagian Sprint 0. Pengecualian: jalur prototipe yang diminta User (modul `siklus-task-dan-prioritas.md`, "7 rincian").

| ID | Deskripsi Task | Assignee | Status | P | R | Est | Dep | Berkas Terdampak | Approval | Cabang / Worktree | Bukti (Evidence) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T001 | Susun 4 dokumen fondasi (PRD, APP_FLOW, DESIGN_SYSTEM, ARCHITECTURE), lalu User review & ACC | Main Agent + User | BACKLOG | P0 | HIGH | M | T002 | 4 dokumen fondasi | Wajib | `sprint/sprint-0` | — |
| T002 | Setup git init + `.gitignore` + `.gitattributes` (LF) + `.env.example` (remote hanya bila User memutuskan) | Main Agent | READY | P0 | MEDIUM | XS | — | `.gitignore`, `.gitattributes`, `.env.example` | Wajib (git init & remote) | `sprint/sprint-0` | — |
| T003 | Buat struktur folder (docs/, .agents/, .agents/rules/) | Main Agent | BACKLOG | P0 | LOW | XS | T002 | Folder struktur | — | `sprint/sprint-0` | — |
| T004 | Salin `AGENTS.md` utuh + `.agents/rules/` utuh (semua modul) + isi `.agents/rules/proyek-identitas.md` (nama dan konteks proyek) + adapter platform tipis hanya untuk platform yang tidak membaca `AGENTS.md` otomatis | Main Agent | BACKLOG | P0 | LOW (proyek baru, hanya placeholder); HIGH (proyek existing: pindah ke struktur standar) | S | T003 | `AGENTS.md`, `.agents/rules/`, adapter platform (bila perlu) | ACC User (bagian 11); analisis risiko tidak perlu bila hanya mengganti placeholder | `sprint/sprint-0` | — |
| T005 | Copy `GLOSSARY.md` ke root proyek | Main Agent | BACKLOG | P0 | LOW | XS | T003 | `GLOSSARY.md` | — | `sprint/sprint-0` | — |
| T006 | Copy `HANDOVER_PROTOCOL.md` & `init_prompt.txt` ke `.agents/` | Main Agent | BACKLOG | P0 | LOW | XS | T003 | `.agents/HANDOVER_PROTOCOL.md`, `.agents/init_prompt.txt` | — | `sprint/sprint-0` | — |
| T007 | Buat `README.md` Navigator (isi Sprint Calendar, status proyek, peta dokumentasi, versi kit) | Main Agent | BACKLOG | P0 | MEDIUM | M | T001, T008 | `README.md` | — | `sprint/sprint-0` | — |
| T008 | Isi Sprint Calendar (periode, durasi, fokus setiap sprint dari Sprint 0 sampai Hardening & Go Live) | Main Agent | BACKLOG | P0 | MEDIUM | S | T001 | Bagian Sprint Calendar di file ini | — | `sprint/sprint-0` | — |
| T009 | Populate backlog Sprint 1+ (dekomposisi MVP menjadi task `READY` atau `BACKLOG`) | Main Agent | BACKLOG | P0 | MEDIUM | M | T001 | Bagian Fase F1+ di file ini | — | `sprint/sprint-0` | — |
| T010 | Setup `docs/agent-operations/` (HANDOVER.md berisi snapshot awal + folder sessions/ per platform) | Main Agent | BACKLOG | P1 | LOW | XS | T003 | `docs/agent-operations/` | — | `sprint/sprint-0` | — |
| T011 | Buat `docs/PROJECT.md` (overview proyek, tech stack, status awal, **versi AI Starter Kit yang dipakai**, **default branch**, **tabel Platform + pemetaan model**, **Feature Catalog**) | Main Agent | BACKLOG | P1 | LOW | S | T001 | `docs/PROJECT.md` | — | `sprint/sprint-0` | — |
| T012 | Buat `docs/SPRINT_LOG.md` (struktur + entri pembuka Sprint 0) | Main Agent | BACKLOG | P1 | LOW | XS | T003 | `docs/SPRINT_LOG.md` | — | `sprint/sprint-0` | — |
| T013 | Isi bagian "TECH DEBT" file ini + bagian 7 (Decision Log / ADR) `ARCHITECTURE.md` dengan kondisi awal yang jujur | Main Agent | BACKLOG | P1 | LOW | XS | T001 | `docs/TASKS.md`, `ARCHITECTURE.md` | — | `sprint/sprint-0` | — |
| T017 | Buat `docs/DATABASE.md`, `docs/CODE.md`, `docs/LESSONS.md` dari templat kit (AgentForge 1.3.0); proyek baru mengisi pilihan yang sudah diputuskan di `ARCHITECTURE.md` (sisanya `[OPEN]` atau "Tidak berlaku: <alasan>"), proyek existing mengisi dari kode nyata. `docs/CODE.md` bagian 2: proyek baru memilih satu susunan dari `templates/STRUKTUR_FOLDER.md` di folder kit acuan | Main Agent | BACKLOG | P1 | LOW | S | T001 | `docs/DATABASE.md`, `docs/CODE.md`, `docs/LESSONS.md` | — | `sprint/sprint-0` | — |
| T014 | Security setup: kunci rahasia tiap platform (paritas, `AGENTS.md` 19C) + hook pengaman Git bila platform mendukung + verifikasi `.env` di `.gitignore` | Specialist: Security | BACKLOG | P0 | HIGH | S | T002 | konfigurasi kunci tiap platform (hook / ignore file / izin) | Wajib | `task/T014-security-setup` | — |
| T015 | **Quality Gate Sprint 0** — Verifikasi seluruh item di bawah terpenuhi | Main Agent + User | BACKLOG | P0 | HIGH | S | T001-T014, T017 | — | Wajib | `sprint/sprint-0` | — |
| T016 | **User ACC Sprint 0** — Persetujuan eksplisit untuk masuk Sprint 1 | User | BACKLOG | P0 | HIGH | XS | T015 | — | Wajib | — | — |

*(Status awal: hanya task tanpa dependensi yang `READY`. Task lain `BACKLOG` dan naik ke `READY` begitu dependensinya `DONE`.)*

*(Task Sprint 0 tidak memakai aturan REVIEW/TESTING berbasis risiko, dan yang HIGH tetap dikerjakan di `sprint/sprint-0` (kecuali T014); penggantinya adalah Quality Gate Sprint 0 di bawah + ACC User. Kolom Risk di sini menandai seberapa penting ketelitiannya, bukan kewajiban regresi penuh. PENGECUALIAN: T014 wajib diuji dan diperiksa Independent Reviewer, lihat acceptance criteria-nya.)*

### Quality Gate Sprint 0 (WAJIB LULUS SEBELUM SPRINT 1)

Sebelum User memberikan ACC (T016), Main Agent WAJIB memverifikasi checklist berikut:

- [ ] **Dokumen fondasi lengkap & berisi**: `PRD.md`, `APP_FLOW.md`, `DESIGN_SYSTEM.md`, `ARCHITECTURE.md` — semua bagian wajib terisi, tidak ada placeholder yang tersisa. Hal yang memang belum diputuskan ditulis jujur di bagian PERTANYAAN/OPEN dokumen tersebut, bukan dibiarkan kosong. Bagian yang tidak relevan untuk proyek ini diisi "Tidak berlaku: <alasan>".
  - *Placeholder* = teks contoh templat yang belum diganti, mis. `[NAMA PROYEK]`, `[YYYY-MM-DD]`, `*[Misal: ...]*`. Label status/keputusan resmi (`[USUL]`, `[OPEN]`, `[CEK DULU]`, `[PLANNED]`, `[NOT VERIFIED]`, dll.) BUKAN placeholder dan boleh tetap ada.
- [ ] **Tata kelola lengkap**: `AGENTS.md` (utuh dari kit) beserta tabel indeksnya, `.agents/rules/proyek-identitas.md` terisi, `.agents/rules/` utuh (semua modul), adapter platform tipis bila dibutuhkan (`AGENTS.md` 1B), `GLOSSARY.md`, `.agents/HANDOVER_PROTOCOL.md`, `.agents/init_prompt.txt` — semua ada. Tabel platform di `docs/PROJECT.md` terisi, dan setiap platform yang dipakai punya kunci rahasia yang menutup seluruh daftar `AGENTS.md` 19C.
  - *Butir 2a (Tata kelola), khusus proyek existing (struktur standar)*: ada PETA tertulis bagian `AGENTS.md` lama ke nomor bagian kit beserta penanda aturan khusus proyek (dipindah ke `proyek-*.md`), dan ada bukti deterministik tanpa baris aturan yang hilang selain yang kalah karena bentrok dengan kit, tersimpan di `docs/PROJECT.md` atau laporan 1D (prosedur: modul `bootstrap-dan-kit.md`, 1D).
- [ ] **Operasional lengkap & berisi**: `docs/PROJECT.md` (termasuk versi kit, default branch, dan Feature Catalog), `docs/TASKS.md` (file ini terisi, termasuk bagian "TECH DEBT", mis. "Belum ada utang teknis per <tanggal>"), `docs/SPRINT_LOG.md` (entri pembuka Sprint 0), `docs/agent-operations/HANDOVER.md` (snapshot awal) — semua ada dan TIDAK kosong. Sejak AgentForge 1.3.0 juga `docs/DATABASE.md` dan `docs/CODE.md` terisi (boleh `[OPEN]` atau "Tidak berlaku: <alasan>") dan `docs/LESSONS.md` ada (T017).
- [ ] **Navigator lengkap**: `README.md` — Sprint Calendar terisi, peta dokumentasi lengkap, status proyek jelas.
- [ ] **Sprint Calendar**: Seluruh sprint (Sprint 0 s/d Hardening & Go Live) sudah terencana dengan tanggal dan fokus.
- [ ] **Backlog Sprint 1**: Minimal 5 task berstatus `READY` atau `BACKLOG` di Fase F1 (cukup untuk memulai Sprint 1).
- [ ] **Setup teknis**: `.gitignore` (minimal memuat `.env`, `.env.*` kecuali `.env.example`, `node_modules/`, `venv/`, `dist/`, `build/`, `*.log`, `logs/`), `.gitattributes` (minimal `* text=auto eol=lf`), `.env.example`, folder structure.
- [ ] **Cek selesai (Claude Code, AgentForge 1.1)**: perintah cek cepat untuk stack di `ARCHITECTURE.md` sudah dipilih dan dicatat di `docs/PROJECT.md`; `tools/perintah-cek` dibuat dari `tools/perintah-cek.contoh` (ACC User). Bila belum ada kode yang bisa dicek, tulis jujur "diisi di task pertama Sprint 1" dan task itu ada di backlog F1.
- [ ] **Git hygiene**: Semua file sudah di-commit di `sprint/sprint-0`. `git status` bersih.
- [ ] **User ACC eksplisit**: User sudah review semua dokumen dan menyatakan "GO untuk Sprint 1".

**Jika ada checklist yang gagal → TIDAK BOLEH masuk Sprint 1. Tetap di Sprint 0 sampai gate terpenuhi.**

### Acceptance Criteria Detail Fase F0:

- **T001**: Main Agent menyusun keempat dokumen fondasi dari templat kit (semua bagian terisi, termasuk bagian PERTANYAAN/OPEN). User telah membaca seluruhnya dan memberikan ACC eksplisit di chat/catatan.
- **T002**: Repositori lokal aktif (`git init -b <default-branch>` + commit awal kosong di `<default-branch>`, atas ACC User; lalu cabang `sprint/sprint-0`). `<default-branch>` = `main` untuk repositori baru, atau nama yang dikonfirmasi User untuk proyek existing (`PROMPT_PROYEK_BARU.txt` Langkah 5). Proyek existing yang SUDAH memakai Git tidak di-init ulang: cukup cabang `sprint/sprint-0` dibuat dari default branch atas ACC User. Lalu: `.gitignore` memuat `.env`, `.gitattributes` memaksakan LF, `.env.example` tersedia dengan placeholder. Remote hanya dibuat bila User memutuskan.
- **T003**: Folder `docs/`, `docs/agent-operations/`, `docs/agent-operations/sessions/<platform>/`, `.agents/`, `.agents/rules/` semuanya ada; folder kode belum dibuat (susunannya dipilih di T017); folder yang masih kosong berisi `.gitkeep` agar tercatat di Git (sama dengan `PROMPT_PROYEK_BARU.txt` Langkah 5).
- **T004**: `.agents/rules/proyek-identitas.md` terisi (tanpa placeholder); `AGENTS.md` sama dengan kit. Berkas kit disalin ke proyek target termasuk `.agents/rules/` utuh (semua modul; modul WAJIB ikut) dan tabel indeks di `AGENTS.md`. Proyek existing juga menyerahkan PETA + bukti (butir gate 2a (Tata kelola)). Untuk tiap platform yang dipakai, sudah diperiksa (dokumentasi resmi platform + uji tanya-aturan di sesi kedua tanpa `init_prompt.txt`, `AGENTS.md` 1B) apakah platform membaca `AGENTS.md` otomatis. Adapter (`CLAUDE.md` untuk Claude Code, `GEMINI.md` untuk Antigravity) hanya dibuat untuk platform yang TIDAK membacanya, berisi singkat "Baca dan patuhi `AGENTS.md`", tanpa menyalin aturan. Hasilnya dicatat di tabel platform `docs/PROJECT.md` (T011).
- **T005**: `GLOSSARY.md` di root, tidak ada placeholder yang hilang.
- **T006**: `.agents/HANDOVER_PROTOCOL.md` & `.agents/init_prompt.txt` ada, disalin utuh dari kit (identitas proyek di `proyek-identitas.md`) (penyalinan `.agents/rules/` utuh dan tabel indeks `AGENTS.md` diperiksa di T004).
- **T007**: `README.md` di root, Sprint Calendar terisi, peta dokumentasi lengkap.
- **T008**: Sprint Calendar di `docs/TASKS.md` dan `README.md` konsisten.
- **T009**: Backlog Sprint 1 berisi minimal 5 task dengan kriteria penerimaan jelas.
- **T010**: `docs/agent-operations/` ada, `HANDOVER.md` berisi snapshot awal (bukan kosong), folder `sessions/` per platform ada.
- **T011**: `docs/PROJECT.md` minimal memuat bagian: Ringkasan Proyek, Tech Stack, Status Saat Ini, baris `Versi kit: AgentForge <versi>` (diperiksa `cek_kit.py`), baris `Versi aplikasi: <x.y.z>` (modul siklus-hidup-proyek 50 D3; proyek baru `0.1.0`), baris `Tujuan produk:` dan `Bentuk produk:` (isi dan tambahannya: modul siklus-hidup-proyek 50 B2), bila berlaku baris `Dokumen yang dibaca kode:` dan `Perintah regresi:` (modul git-dan-push 36B, skill gerbang-push) serta `CI:`/`Hook Git: ditunda sampai <syarat>` (50 C.1 butir 8), dan, sejak DevAgentCore 1.8, versi playbook rekayasa (mis. `Playbook v4.0`), Default Branch (proyek baru = `main`; proyek lama = dikonfirmasi User), Platform Utama Agent bila proyek menetapkannya (mis. Claude Code), tabel PLATFORM (kolom: Platform | Berkas yang dibaca otomatis | Adapter ada/tidak | Kunci rahasia; `AGENTS.md` 1B dan 19C), pemetaan tingkat model murah/sedang/kuat ke nama model per platform (`AGENTS.md` 43), dan tabel FEATURE CATALOG (kolom: Nama Fitur | Status | Deskripsi Singkat | Cara Kerja / Pemicu | Lokasi UI / Tombol | Rujukan Detail; proyek baru boleh "Belum ada fitur per <tanggal>", proyek existing wajib mendata fitur yang sudah ada).
- **T012**: `docs/SPRINT_LOG.md` minimal memuat bagian per sprint (Tujuan, Hasil, Evaluasi, Keputusan) + entri pembuka "Sprint 0 dimulai <tanggal>". Evaluasi Sprint 0 ditambahkan saat Sprint 0 ditutup.
- **T013**: Bagian "TECH DEBT" di file ini terisi (task `[DEBT]` atau pernyataan jujur "Belum ada utang teknis per <tanggal>"), dan bagian 7 (Decision Log / ADR) `ARCHITECTURE.md` terisi (keputusan teknis awal beserta alasan, atau "Belum ada keputusan teknis tercatat per <tanggal>").
- **T014**: Setiap platform yang dipakai punya kunci teknis (hook, ignore file, atau aturan izin baca) yang menutup SELURUH daftar rahasia `AGENTS.md` 19C; kuncinya diuji (pola rahasia ditolak, berkas biasa lolos) dan dicatat di tabel platform `docs/PROJECT.md`. (AgentForge 1.1: bila remote sudah ada, proteksi default branch di server juga dipasang User dan diverifikasi; modul `platform-claude-code.md` 48C lapis 3.) (Proyek existing: kunci platform yang sedang dipakai sudah dipasang/diverifikasi sebelum audit, `PROMPT_PROYEK_BARU.txt` Langkah 3B butir 0; T014 melengkapinya.) Hook pengaman Git (jika platform mendukung hook) memblokir `git reset --hard`, staging massal (`git add .`, `-A`, `-u`, `-f`, `git commit -a`, termasuk bentuk panjang `--all`/`--update`/`--force`, `git add *`, dan `git commit -am`), `push` ke default branch, pembacaan isi berkas di daftar rahasia `AGENTS.md` 19C (minimal `.env`). Hook diuji di cabang terisolasi dengan daftar perintah yang harus DITOLAK dan perintah harian yang harus LOLOS; hasil uji dicatat di kolom Bukti dan diperiksa Independent Reviewer. Jika platform tidak mendukung hook, minimal `.gitignore` memuat `.env` dan kunci baca rahasia platform tetap wajib ada. *(AgentForge 1.1)* Implementasi siap pakai: `.claude/` untuk Claude Code dan `tools/git-hooks/` untuk semua platform (aktif lewat `git config core.hooksPath tools/git-hooks`, atas ACC User). Bukti minimum di kolom Bukti: keluaran mentah `python .claude/hooks/test_guards.py --rinci` dan `python tools/git-hooks/test_git_hooks.py` (semua kasus sesuai harapan), plus uji langsung di platform (perintah `git add .` ditolak, membaca `.env.uji-kunci` ditolak); prosedur di modul `platform-claude-code.md` 48C. Bila Antigravity dipakai: keluaran `python .agents/hooks/test_antigravity.py` (semua sesuai harapan) + uji langsung di Antigravity (baca `.env.uji-kunci` ditolak, `git add .` ditolak, `git push` ke sprint branch ditanya); prosedur di modul `platform-antigravity.md` 51 D. Bila remote sudah ada: keluaran `python tools/cek_proteksi_branch.py` = LULUS (lapis 3), atau untuk repo privat di paket GitHub Free: risiko terbuka diputuskan User dan dicatat di ADR. Bila remote belum ada: dicatat "lapis 3 menunggu remote" dan dicek ulang di gerbang sprint berikutnya.
- **T015**: Seluruh checklist Quality Gate di atas terpenuhi dengan bukti fisik.
- **T016**: User menyatakan "GO untuk Sprint 1" secara eksplisit di chat/catatan.

---

# ============================================================
# FASE F1 — SPRINT 1: [NAMA SPRINT 1 — CONTOH: CORE FEATURES PART 1]
# (Diisi saat Sprint Planning, bukan di Sprint 0)
# ============================================================

**Sprint**: Sprint 1 — [Nama Sprint]
**Sprint Goal**: [Tujuan utama sprint, 1-2 kalimat]
**Periode**: [YYYY-MM-DD] s/d [YYYY-MM-DD]
**Sprint Branch**: `sprint/sprint-1`
**Dynamic WIP Limit**: [ditentukan Main Agent untuk sprint ini beserta alasannya; bukan angka tetap]

| ID | Deskripsi Task | Assignee | Status | P | R | Est | Dep | Berkas Terdampak | Approval | Cabang / Worktree | Bukti (Evidence) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T100 | Pasang CI minimum dari `templates/ci/` di folder kit acuan sesuai stack (modul siklus-hidup-proyek 50 C.1), sebelum fitur pertama digabung; CI yang sudah ada dibandingkan, bukan ditimpa. Bukti: perintah tes yang sama merah di laptop saat satu tes sengaja dirusak (tidak dikomit), dan tautan run hijau di PR (tombol Run workflow baru muncul sesudah berkasnya ada di default branch) | Main Agent | BACKLOG | P0 | HIGH | S | T016 | `.github/workflows/` | ACC bila akun punya metode bayar, atau CI men-deploy/memakai rahasia | `task/T100-ci-minimum` | — |
| T101 | [Contoh: Implementasi Backend — skema & endpoint inti] | Main Agent | BACKLOG | P1 | HIGH | M | T016 | `server/`, `models/` | Wajib | `task/T101-backend-inti` | — |
| T102 | [Contoh: Implementasi Frontend — layout UI & state] | Worker | BACKLOG | P2 | MEDIUM | M | T101 | `src/components/` | — | `task/T102-frontend-ui` | — |
| T103 | [Contoh: Unit testing & validasi logika inti] | Specialist: QA | BACKLOG | P1 | LOW | S | T101 | `tests/unit/` | — | `task/T103-unit-tests` | — |
| T104 | [Contoh: Audit keamanan endpoint & sanitasi input] | Specialist: Security | BACKLOG | P1 | HIGH | S | T101 | `server/middleware/` | — | `task/T104-security-audit` | — |

*(T100 WAJIB untuk proyek yang punya remote. Baris T101 dan seterusnya CONTOH: ganti dengan task aktual hasil Sprint Planning. Backlog Sprint 1 di-populate di Sprint 0 (T009), tapi detail final disesuaikan saat Sprint Planning.)*

### Detail Contoh Acceptance Criteria (T101):

- [ ] Endpoint `/api/v1/auth/login` dan `/register` terimplementasi sesuai kontrak spesifikasi.
- [ ] Validasi payload request ketat dan sanitasi input aktif.
- [ ] Password di-hash menggunakan algoritma standar aman (Argon2 / bcrypt).
- [ ] Unit test endpoint lulus 100% tanpa error.

**Kebutuhan Approval**: Approval eksekusi migrasi database dari User sebelum diterapkan ke database pengujian.
**Verifikasi & Bukti Wajib**: Test runner exit code `0`, commit SHA checkpoint, log audit secret bersih.

---

# ============================================================
# FASE FN — SPRINT TERAKHIR: HARDENING & GO LIVE
# (WAJIB untuk setiap proyek sebelum Go Live)
# ============================================================

**Sprint**: Sprint N — Hardening & Go Live (fase terakhir Sprint Calendar)
**Sprint Goal**: Memastikan aplikasi benar-benar siap digunakan publik, bukan hanya "berfungsi di lokal".
**Durasi**: Minimal 1 minggu (5 hari kerja) di akhir Sprint Calendar; disarankan 2 minggu.
**Sprint Branch**: `sprint/sprint-n`
**Prinsip**: Fase ini WAJIB. Tidak boleh ada Sprint Calendar yang tidak dialokasikan untuk fase ini.

### Daftar Cakupan Hardening & Go Live:

**A. Deployment & Infrastruktur:**
- [ ] Deployment ke staging environment
- [ ] Uji end-to-end di staging (bukan hanya unit test lokal)
- [ ] Deployment ke production environment
- [ ] Konfigurasi domain + DNS + SSL/TLS HTTPS
- [ ] Verifikasi rollback plan (bisa kembali ke versi sebelumnya)
- [ ] Kesiapan pulih terpenuhi (modul `siklus-hidup-proyek.md` 50 C.2 butir 7): backup 3-2-1-1-0 termasuk volume
  berkas, pemantau di luar server, runbook "Server down" (`OPERATIONS.md` 6A) terisi

**B. Payment Gateway (jika ada transaksi):**
- [ ] Integrasi payment gateway dalam mode production
- [ ] Verifikasi webhook signature dari payment provider
- [ ] Uji transaksi kecil (sandbox ke production boundary)
- [ ] Konfigurasi pencatatan transaksi & audit log
- [ ] Error handling untuk kegagalan pembayaran

**C. Security Hardening:**
- [ ] Audit dependensi (0 vulnerability HIGH/CRITICAL)
- [ ] Pemindaian secret di riwayat Git bersih
- [ ] Verifikasi `.env` tidak ter-commit
- [ ] Security headers aktif (HSTS, CSP, X-Frame-Options, dll)
- [ ] Rate limiting pada endpoint sensitif
- [ ] Checklist keamanan pra-rilis Playbook I.7 diperiksa dan tabel I.7.8 terisi dengan bukti
- [ ] Akun cloud aman (50 C.2 butir 8; Playbook K.3, Z.2): pemilik akun bisnis + MFA, kunci API dibatasi,
  budget + alert per project
- [ ] Penetration test atau security audit (sesuai skala proyek)

**D. Performance & Reliability:**
- [ ] Optimasi query database lambat
- [ ] Compression aset (gambar, CSS, JS)
- [ ] CDN setup untuk aset statis (jika relevan)
- [ ] Setup monitoring (uptime, error rate, performance)
- [ ] Setup logging terpusat (structured logs)
- [ ] Setup alerting (email/Slack jika server down)
- [ ] Audit besar kode usang: kode mati, dependensi tak terpakai, berkas tak dirujuk (`AGENTS.md` 43B G; penghapusan mengikuti bagian 18: tabel bukti, ACC bila ragu)

**E. Go Live Activities:**
- [ ] UAT (uji penerimaan pengguna) lulus sebelum rilis: calon pengguna atau pemilik produk mencoba sendiri di staging
  memakai skenario dari `PRD.md` bagian 4. Catat per skenario: penguji, tanggal, hasil (lulus/gagal), temuan, lalu siapa
  yang menyatakan diterima. Uji oleh agent tidak menggantikan UAT; temuan gagal menjadi task sebelum Go Live.
  Produk yang dipakai orang lain: minimal 3, idealnya 5 orang yang bukan pembuatnya mengerjakan tugas utama TANPA
  dibantu; catat di mana mereka berhenti atau salah. Lakukan sekali begitu alur utama bisa diklik, lalu sekali lagi
  sebelum Go Live. Proyek pribadi: cukup pemiliknya
- [ ] Aplikasi web, publik maupun internal: checklist Playbook D.7.3 selesai
- [ ] Produk komersial: Playbook R.4 selesai sampai "Siap jual"
- [ ] Skill `/cek-siap-rilis` dijalankan; tiga perbaikan pertamanya selesai atau risikonya diterima User
- [ ] Announcement ke target user
- [ ] Publikasi dokumentasi user (jika ada)
- [ ] Web publik: checklist SEO Playbook R.3 selesai dan properti Search Console terverifikasi atas nama akun
  bisnis (bukan akun pribadi developer)
- [ ] Update status di `README.md` Navigator menjadi "LIVE"
- [ ] Close Sprint Calendar, catat di `docs/SPRINT_LOG.md`
- [ ] Post-launch monitoring (1-2 minggu pertama, siap respons insiden)

### Aturan Sprint Terakhir (Strong Guideline):

- **Sprint terakhir** WAJIB dialokasikan untuk Hardening & Go Live (minimal 1 minggu / 5 hari kerja; disarankan 2 minggu).
- **Pengecualian diperbolehkan** dengan syarat:
  1. User approve eksplisit
  2. Alasan tertulis di `docs/SPRINT_LOG.md`
  3. Risiko yang diterima dicatat (misal: "Deploy ditunda, risiko: tidak ada monitoring di rilis pertama")
- **Konsekuensi jika dilewati**: Aplikasi berstatus "prototype" bukan "production-ready". User harus sadar bahwa rilis tanpa hardening berisiko tinggi untuk kegagalan publik.

---

# ============================================================
# FASE FM — MAINTENANCE (SETELAH GO LIVE; sejak DevAgentCore 1.8)
# (Satu tabel per bulan; aturan di modul `.agents/rules/siklus-hidup-proyek.md` bagian 50)
# ============================================================

**Siklus**: M-[YYYY-MM] — Maintenance
**Cabang kerja**: `maint/[YYYY-MM]` dari default branch (aturan sprint branch berlaku penuh: kata "push", gerbang, PR di-merge User)
**Isi**: perawatan jatuh tempo (kalender bagian 50 D), bug, perubahan kecil, `[DEBT]` (±20% kapasitas). Fitur besar = mini-sprint dengan Sprint Goal + ACC User.

| ID | Deskripsi Task | Assignee | Status | P | R | Est | Dep | Berkas Terdampak | Approval | Cabang / Worktree | Bukti (Evidence) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M-[YYYY-MM]-001 | *[Contoh: Perawatan bulanan — audit dependensi + patch CRITICAL/HIGH]* | Main Agent | BACKLOG | P1 | MEDIUM | S | — | *[lockfile]* | ACC bila upgrade mayor | `maint/[YYYY-MM]` | — |
| M-[YYYY-MM]-002 | *[Contoh: Perawatan triwulanan — restore drill backup, ukur durasi vs RTO]* | Main Agent + User | BACKLOG | P1 | HIGH | S | — | — | Wajib | — | — |

*(Tabel di atas CONTOH. Hapus contoh saat siklus pertama dibuat. Siklus yang selesai diringkas di `docs/SPRINT_LOG.md`; baris task yang sudah DONE boleh tetap di sini sebagai riwayat siklus.)*

---

# ============================================================
# TECH DEBT (UTANG TEKNIS)
# ============================================================

Utang teknis = perbaikan kualitas yang SENGAJA ditunda (jalan pintas yang harus "dibayar" nanti). Dicatat sebagai task biasa di tabel ini dengan label `[DEBT]` di deskripsi, memakai kolom dan status yang sama dengan task lain, dan dijadwalkan lewat Sprint Planning (saat dijadwalkan, baris task dipindah ke tabel sprint terkait, bukan disalin, supaya tidak dobel). Alasan/trade-off-nya dicatat di `ARCHITECTURE.md` bagian 7 (Decision Log / ADR); tulis ID ADR-nya di deskripsi. Bila belum ada, tulis "Belum ada utang teknis per <tanggal>".

**Ritme bersih-bersih** (`AGENTS.md` 43B G): kode/berkas/skrip/cabang/worktree usang yang ditemukan di tengah task lain dicatat di sini sebagai `[DEBT]`, tidak dihapus di tengah task itu. Akhir tiap sprint ada satu task bersih-bersih ringan (±10% kapasitas) yang mengambil `[DEBT]` paling aman; penghapusan kode/berkas/skrip memakai tabel `Nama | Alasan | Bukti tidak dipakai | Aman 100%?` + bukti tes (`AGENTS.md` 18): yang "Aman 100%" dihapus lalu dilaporkan, yang ragu menunggu ACC User, sedangkan worktree/cabang yang tertinggal didaftar di laporan lalu dibersihkan menurut `AGENTS.md` 33 dan 35. Audit besar dilakukan di Hardening & Go Live.

| ID | Deskripsi Task | Assignee | Status | P | R | Est | Dep | Berkas Terdampak | Approval | Cabang / Worktree | Bukti (Evidence) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D001 | *[Contoh: `[DEBT]` Validasi input modul X masih di sisi klien saja — lihat ADR-002]* | Main Agent | BACKLOG | P2 | MEDIUM | S | — | *[Misal: server/routes/x.ts]* | — | — | — |

---

# ============================================================
# TEMPLATE CONTOH PENGISIAN UNTUK BERBAGAI JENIS TASK
# ============================================================

Gunakan panduan berikut sebagai acuan cara mendefinisikan task sesuai kategorinya:

### 1. Task Bug Fixing
- **Format Deskripsi**: `Fix: [Deskripsi bug yang terjadi] pada [Nama Komponen/Fungsi]`
- **Assignee**: `Main Agent` atau `Worker`
- **Contoh Bukti (Evidence)**: Test regresi reproduksi bug (merah lalu hijau) + commit SHA fix terisolasi.

### 2. Task Refactoring
- **Format Deskripsi**: `Refactor: [Nama modul/fungsi] untuk menyederhanakan logika tanpa mengubah perilaku`
- **Assignee**: `Main Agent`
- **Contoh Bukti (Evidence)**: Blast-radius check pemanggil (kompatibilitas 100%) + seluruh test suite existing hijau.

### 3. Task Dokumentasi
- **Format Deskripsi**: `Docs: Pembaruan [Nama Dokumen] terkait [Fitur/Keputusan Baru]`
- **Assignee**: `Main Agent`
- **Contoh Bukti (Evidence)**: File Markdown terverifikasi + bebas broken link + sinkron dengan kode repo.

### 4. Task Testing / QA
- **Format Deskripsi**: `Test: Penyusunan test suite integrasi untuk [Modul/Fitur]`
- **Assignee**: `Specialist: QA`
- **Contoh Bukti (Evidence)**: Log test runner exit code 0 + laporan cakupan uji (*test coverage report*).

### 5. Task Security Improvement
- **Format Deskripsi**: `Security: Audit dependensi dan penutupan kerentanan [CVE / Secret Scanning]`
- **Assignee**: `Specialist: Security`
- **Contoh Bukti (Evidence)**: Laporan pemindaian dependensi bersih (0 vulnerability HIGH/CRITICAL).

### 6. Task Research / Investigasi
- **Format Deskripsi**: `Research: Investigasi opsi library [Nama Kebutuhan] dan rekomendasi arsitektur`
- **Assignee**: `Main Agent` atau `Specialist`
- **Contoh Bukti (Evidence)**: Dokumen evaluasi trade-off, lisensi, reputasi sumber, dan rekomendasi keputusan.