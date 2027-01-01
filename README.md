# [NAMA PROYEK] - Navigator Dokumentasi

Selamat datang di proyek **[NAMA PROYEK]**. File ini adalah **peta navigasi utama** untuk seluruh dokumentasi proyek. Gunakan tabel di bawah untuk menemukan dokumen yang kamu butuhkan.

---

## STATUS PROYEK SAAT INI

| Item | Status |
|---|---|
| **Fase** | [Sprint 0 / Sprint 1 / Sprint 2 / ... / Hardening & Go Live / LIVE - Maintenance (siklus M-YYYY-MM)] |
| **Sprint Aktif** | [Sprint X: Nama Sprint] |
| **Sprint Goal** | [Tujuan utama sprint saat ini, 1-2 kalimat] |
| **Durasi Sprint** | [YYYY-MM-DD] sampai [YYYY-MM-DD] |
| **Overall Progress** | [X% selesai / X dari Y sprint selesai] |
| **Target Go Live** | [YYYY-MM-DD] |
| **Versi AgentForge** | [mis. 1.1 — sama dengan `.agentforge-version` dan `docs/PROJECT.md`] |

---

## NAVIGATOR: DI MANA MENCARI APA

### Dokumen Fondasi (Spesifikasi Produk & Teknis)

| Jika Kamu Mencari... | Buka File... | Lokasi |
|---|---|---|
| Visi produk, masalah, persona, fitur MVP | `PRD.md` | Root |
| Alur layar, navigasi UI, validasi, states | `APP_FLOW.md` | Root |
| Warna, tipografi, komponen UI, aksesibilitas | `DESIGN_SYSTEM.md` | Root |
| Tech stack, schema database, integrasi, security | `ARCHITECTURE.md` | Root |

### Dokumen Operasional (Tracking & Historis)

| Jika Kamu Mencari... | Buka File... | Lokasi |
|---|---|---|
| Overview proyek, tech stack, kondisi terkini | `PROJECT.md` | `docs/` |
| **Fitur apa saja, cara kerjanya, letak tombolnya** | `PROJECT.md` (bagian Feature Catalog) | `docs/` |
| Task apa yang sedang dikerjakan, prioritas, bukti | `TASKS.md` | `docs/` |
| Siklus maintenance bulanan setelah Go Live (AgentForge 1.0) | `TASKS.md` (bagian Fase FM) | `docs/` |
| Utang teknis yang harus dibayar | `TASKS.md` (bagian Tech Debt) | `docs/` |
| Alasan keputusan teknis & trade-off | `ARCHITECTURE.md` (bagian 7, Decision Log / ADR) | Root |
| Riwayat sprint & evaluasi periodik | `SPRINT_LOG.md` | `docs/` |

### Dokumen Tata Kelola Agent

| Jika Kamu Mencari... | Buka File... | Lokasi |
|---|---|---|
| Aturan master untuk AI Agent (inti; sama di semua proyek) | `AGENTS.md` | Root |
| Identitas proyek + daftar modul aturan khusus proyek (milik proyek, tidak pernah ditimpa kit) | `proyek-identitas.md`, `proyek-*.md` | `.agents/rules/` |
| Modul aturan (dipindah dari inti; nomor bagian tetap; dibaca sesuai tabel indeks di `AGENTS.md`) | `git-dan-push.md`, `sprint-dan-siklus-task.md`, `delegasi-dan-subagen.md`, `dokumentasi-dan-laporan.md`, `ui-desain-dan-visual.md`, `bootstrap-dan-kit.md` | `.agents/rules/` |
| Adapter platform (hanya merujuk ke `AGENTS.md`; hanya untuk platform yang tidak membacanya otomatis) | `CLAUDE.md` (Claude Code), `GEMINI.md` (Antigravity) | Root |
| Platform yang dipakai, adapter, kunci rahasia, pemetaan model | `PROJECT.md` (tabel Platform) | `docs/` |
| Dokumen lama hasil konsolidasi | `ARSIP.md` (daftar isinya); berkasnya di `<repo>-workspace/arsip/dokumen/` | `docs/` (dibuat saat pertama kali ada arsip; riwayat Git juga menyimpan berkasnya) |
| SOP serah terima & platform continuity | `HANDOVER_PROTOCOL.md` | `.agents/` |
| Prompt pembuka sesi baru | `init_prompt.txt` | `.agents/` |
| Snapshot kondisi operasional terkini | `HANDOVER.md` | `docs/agent-operations/` |
| Riwayat aktivitas per sesi | `sessions/` | `docs/agent-operations/sessions/` |
| Modul tambahan AgentForge 1.1: standar rekayasa, keamanan agent & konteks, platform Claude Code, fitur AI, siklus hidup & maintenance | `standar-rekayasa.md`, `keamanan-agent-dan-konteks.md`, `platform-claude-code.md`, `fitur-ai-dalam-produk.md`, `siklus-hidup-proyek.md` | `.agents/rules/` |
| Templat blok salin (delegasi, review, serah terima platform) | `*.md` | `.agents/prompts/` |
| Adapter Claude Code (wajib bila memakai Claude Code: import `@AGENTS.md`) | `CLAUDE.md` | Root |
| Konfigurasi Claude Code: izin, pagar hook, subagen bernama, skill `/mulai-sesi` dll. | `settings.json`, `hooks/`, `agents/`, `skills/` | `.claude/` |
| Konfigurasi Antigravity (Gemini): pagar hook, subagen, skill (salinan otomatis dari `.claude/` lewat `tools/sinkron_adapter.py`) | `hooks.json`, `hooks/`, `agents/`, `skills/` | `.agents/` |
| Bagian INTI 14-19D, 19F dan 22B-23, 24-45 (19E dan 23B di `standar-rekayasa.md`) (status sama dengan `AGENTS.md`, selalu dibaca) | `inti-keamanan-dan-operasional.md`, `inti-verifikasi-git-dan-perilaku.md` | `.agents/rules/` |
| Prompt aplikasi kecil (jalur ringkas, modul `jalur-ringkas.md` 52) | `PROMPT_PROYEK_KECIL.txt` | tetap di folder kit |
| Prompt pembaruan proyek berjalan (pemicu: `<jalur kit> baca semua dan implementasikan`) | `PROMPT_PERBARUI_PROYEK.txt` | tetap di folder kit |
| Jalur pembaruan proyek berjalan ke versi kit baru + daftar kepemilikan berkas (TIMPA / BANDING / PROYEK) | `KIT_UPDATE.md` | `docs/standards/` (di kit: root) |
| Skill, plugin, MCP, dan alat wajib inti + bersyarat (cara pasang dipatok, cara terpanggil, aturan bentrok) | `ESSENTIAL_STACK.md` | `docs/standards/` (di kit: root) |
| Pemeriksa gerbang push, pindai rahasia, akhir baris, bukti review; git hook lintas platform | `*.py`, `git-hooks/` | `tools/` |

### Standar Rekayasa (Rujukan, Dibaca per Blok)

| Jika Kamu Mencari... | Buka File... | Lokasi |
|---|---|---|
| Standar mutu: keamanan, data, API, tes, operasi, UU PDP, keamanan agent | `playbook/INDEKS.md` + berkas per bagian | `docs/standards/playbook/` (di kit: `playbook/`) |
| Runbook operasional (opsional, Sprint Hardening) | `OPERATIONS.md` | Root (templat di `templates/` kit) |

### Referensi Pendukung

| Jika Kamu Mencari... | Buka File... | Lokasi |
|---|---|---|
| Definisi istilah teknis | `GLOSSARY.md` | Root |

---

## SPRINT CALENDAR

Kalender sprint direncanakan di Sprint 0 dan berlaku sampai Go Live. Perubahan hanya boleh terjadi dengan persetujuan User. Tabel ini adalah **salinan ringkas**; sumber utamanya ada di `docs/TASKS.md` dan keduanya wajib sama.

| Sprint | Periode | Durasi | Fokus Utama | Status |
|---|---|---|---|---|
| **Sprint 0** | [YYYY-MM-DD] s/d [YYYY-MM-DD] | [X hari] | Foundation & Setup (PRD, APP_FLOW, DESIGN, ARCHITECTURE, TASKS) | [BELUM MULAI / AKTIF / SELESAI] |
| **Sprint 1** | [YYYY-MM-DD] s/d [YYYY-MM-DD] | [X hari] | [Core Features Part 1] | [BELUM MULAI / AKTIF / SELESAI] |
| **Sprint 2** | [YYYY-MM-DD] s/d [YYYY-MM-DD] | [X hari] | [Core Features Part 2] | [BELUM MULAI / AKTIF / SELESAI] |
| **Sprint 3** | [YYYY-MM-DD] s/d [YYYY-MM-DD] | [X hari] | [Polish & Support] | [BELUM MULAI / AKTIF / SELESAI] |
| **Sprint N** | [YYYY-MM-DD] s/d [YYYY-MM-DD] | [X hari] | **Hardening & Go Live** (deploy, payment, security, monitoring) | [BELUM MULAI / AKTIF / SELESAI] |

**Aturan Sprint Calendar:**
- Sprint terakhir WAJIB dialokasikan untuk Hardening & Go Live (minimal 1 minggu / 5 hari kerja, disarankan 2 minggu).
- Sprint Goal setiap sprint direncanakan di Sprint 0 sebagai draft, disempurnakan saat Sprint Planning.
- Detail task per sprint disusun incremental saat Sprint Planning (bukan di Sprint 0).

---

## MENJALANKAN APLIKASI

Setiap perintah di bawah sudah dicoba dari salinan repo yang bersih. Belum ada kode = tulis "Belum ada aplikasi per <tanggal>".

| Langkah | Perintah |
|---|---|
| Prasyarat | [mis. Node 22, Python 3.12, PostgreSQL 17] |
| Instal | [mis. `npm ci`] |
| Jalankan | [mis. `npm run dev`, lalu buka http://localhost:3000] |
| Tes | [mis. `npm test`] |
| Build | [mis. `npm run build`] |

---

## QUICK START: MEMULAI SESI KERJA BARU

### Jika Kamu Baru Bergabung atau Baru Bangun Tidur

1. Baca file ini (`README.md`) untuk melihat status terkini.
2. Buka `docs/TASKS.md` dan cari task berstatus `IN PROGRESS` atau `READY`.
3. Buka `docs/agent-operations/HANDOVER.md` untuk konteks sesi terakhir.
4. Paste isi `.agents/init_prompt.txt` ke AI agent untuk membuka sesi (jalur setelah bootstrap; di folder kit berkas ada di akar).

### Jika Kamu Ingin Mengetahui Apa yang Sedang Dikerjakan

Buka `docs/TASKS.md`, cari baris dengan status `IN PROGRESS`. Kolom "Bukti" akan menunjukkan progress terakhir.

### Jika Kamu Ingin Mengetahui Riwayat Proyek

- **High-level**: `docs/SPRINT_LOG.md`
- **Detail per sesi**: `docs/agent-operations/sessions/<platform>/`
- **Keputusan arsitektur penting**: `ARCHITECTURE.md` (bagian ADR)

### Jika Kamu Lupa Istilah Teknis

Buka `GLOSSARY.md`. Semua istilah dijelaskan dengan analogi sederhana.

---

## STRUKTUR FOLDER PROYEK

```
[NAMA PROYEK]/
├── README.md                  <- Kamu di sini (Navigator)
├── AGENTS.md                  <- Master rulebook agent (inti + tabel indeks modul)
├── PRD.md                     <- Spesifikasi produk
├── APP_FLOW.md                <- Alur antarmuka
├── DESIGN_SYSTEM.md           <- Standar visual
├── ARCHITECTURE.md            <- Arsitektur teknis
├── GLOSSARY.md                <- Glosarium istilah
├── ESSENTIAL_STACK.md         <- (AgentForge 1.0) daftar alat wajib inti + bersyarat (di proyek: docs/standards/)
├── KIT_UPDATE.md              <- (AgentForge 1.0) jalur pembaruan proyek berjalan + daftar kepemilikan berkas
├── CARA_PAKAI.md              <- (AgentForge 1.1) contekan satu halaman untuk User (di proyek: docs/standards/)
├── playbook/                  <- (AgentForge 1.1) playbook terpecah per bagian + INDEKS (SATU-SATUNYA salinan di kit; master utuh disimpan User di luar kit)
├── .agentforge-version        <- (AgentForge 1.1) penanda versi kit
├── .github/workflows/         <- (AgentForge 1.1) uji otomatis repo kit (tidak disalin ke proyek)
├── CLAUDE.md / GEMINI.md ...  <- Adapter tipis, hanya bila platform tidak membaca AGENTS.md (Claude Code: wajib)
├── OPERATIONS.md              <- (opsional, AgentForge 1.1) runbook produksi, dibuat di Sprint Hardening
├── .gitignore / .gitattributes / .env.example
│
├── .claude/                   <- (AgentForge 1.0) konfigurasi Claude Code: settings.json, hooks/, agents/, skills/
│
├── .agents/                   <- SOP operasional agent
│   ├── HANDOVER_PROTOCOL.md
│   ├── init_prompt.txt
│   ├── rules/                 <- 2 berkas INTI + modul aturan (frontmatter trigger untuk Antigravity; maks 24 KB per berkas)
│   ├── hooks.json, hooks/     <- (AgentForge 1.0) pagar Antigravity (memakai mesin pagar .claude/hooks/)
│   ├── skills/, agents/       <- (AgentForge 1.0) skill & subagen Antigravity (dibuat tools/sinkron_adapter.py)
│   └── prompts/               <- (AgentForge 1.0) templat blok salin
│
├── docs/                      <- Dokumentasi operasional aktif
│   ├── PROJECT.md             <- Versi kit, default branch, tabel Platform, Feature Catalog
│   ├── TASKS.md               <- Status task + Sprint Calendar + Tech Debt
│   ├── SPRINT_LOG.md
│   ├── standards/             <- (AgentForge 1.0) playbook rekayasa terpecah (rujukan, dibaca per blok)
│   └── agent-operations/
│       ├── HANDOVER.md
│       └── sessions/<platform>/
│
├── tools/                     <- (AgentForge 1.0) skrip pemeriksa tanpa dependensi + git-hooks/
│
└── (kode aplikasi dan tes)    <- Mengikuti teknologi proyek; susunannya di docs/CODE.md bagian 2
```

---

## KONTAK & KEPEMILIKAN

| Peran | Nama | Tanggung Jawab |
|---|---|---|
| **Owner / Decision Maker** | [NAMA USER] | Approval akhir, keputusan bisnis |
| **Main Developer** | [NAMA USER] | Development & koordinasi agent |
| **Platform Utama** *(pengaturan, bukan peran)* | [misal: Claude Code — sama dengan `docs/PROJECT.md`] | Platform default Main Agent & Reviewer; menjalankan Audit Kembali setelah digantikan |
| **Main Agent** | [Platform utama, misal: Claude Code] | Orkestrasi task, eksekusi kode |
| **Independent Reviewer** | [Platform yang SAMA dengan Main Agent, sesi terpisah] | Review independen read-only, audit bukti |

---

## CATATAN TERAKHIR

File ini adalah **template**. Placeholder `[...]` diisi otomatis oleh Main Agent di Sprint 0 (Fase Fondasi). Jika ada placeholder yang masih kosong setelah Sprint 0 selesai, berarti ada item yang perlu diselesaikan sebelum masuk Sprint 1.

**Jangan hapus file ini.** Ini adalah satu-satunya peta yang menyatukan seluruh dokumentasi proyek. Kalau kamu tersesat di dokumen, kembali ke sini.