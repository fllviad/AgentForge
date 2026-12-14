<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# PART 4 — RECOMMENDED ENGINEERING DOCUMENTATION & REPOSITORY STRUCTURE

## 1. Master Knowledge Base Repository Structure
Untuk organisasi atau pengembang yang memelihara standar engineering multi-proyek:
```text
engineering-knowledge-base/
├── README.md                                                 # Peta panduan utama
├── SOFTWARE_ENGINEERING_PLAYBOOK_ver.claude.md                  # Master Standard v4.0 (v3.5 ver.gemini disimpan utuh sebagai arsip)
├── policies/                                                 # Kebijakan wajib organisasi
│   ├── SECURITY_POLICY.md
│   ├── PRIVACY_DATA_PROTECTION_POLICY.md
│   └── AI_VIBECODING_GOVERNANCE_POLICY.md
├── standards/                                                # Petunjuk teknis mendalam
│   ├── THREAT_MODELING_GUIDE.md
│   ├── CRYPTOGRAPHY_AEAD_GUIDE.md
│   ├── API_DESIGN_SSE_REST_GUIDE.md
│   └── DATABASE_MIGRATION_SAFETY.md
└── templates/                                                # Template reusable
    ├── PRD_TEMPLATE.md
    ├── APP_FLOW_TEMPLATE.md
    ├── DESIGN_SYSTEM_TEMPLATE.md
    ├── ARCHITECTURE_TEMPLATE.md
    ├── TASKS_TEMPLATE.md
    └── AGENTS_TEMPLATE.md
```

## 2. Per-Project Target Repository Structure (AgentForge Standard)
Struktur wajib di setiap repositori aplikasi nyata:
```text
[NAMA PROYEK]/
├── README.md                  <- Navigator utama proyek (Status, Kalender Sprint, Peta Dokumen)
├── PRD.md                     <- Spesifikasi produk (Visi, persona, MVP scope, non-goals)
├── APP_FLOW.md                <- Alur navigasi layar, interaksi, states (Loading/Empty/Error/Success)
├── DESIGN_SYSTEM.md           <- Standar visual, token warna, tipografi, komponen UI, a11y
├── ARCHITECTURE.md            <- Arsitektur teknis, tech stack, skema data, integrasi, Decision Log (ADR)
├── GLOSSARY.md                <- Glosarium istilah teknis dengan analogi awam
├── .gitignore / .gitattributes / .env.example
│
├── .agents/                   <- SOP & Tata Kelola AI Agent
│   ├── HANDOVER_PROTOCOL.md   <- SOP koordinasi agent, kesinambungan sesi, multi-platform
│   ├── init_prompt.txt        <- Panduan prompt pembuka sesi AI agent
│   └── rules/                 <- Modul aturan mandiri (git, sprint, delegasi, ui, dok, bootstrap)
│
├── docs/                      <- Dokumen pelacak aktif (Living Documents)
│   ├── PROJECT.md             <- Overview proyek, tabel platform, dan FEATURE CATALOG lengkap
│   ├── TASKS.md               <- Sumber kebenaran status task, Sprint Calendar, & bagian TECH DEBT
│   ├── SPRINT_LOG.md          <- Riwayat resmi evaluasi sprint periodik
│   └── agent-operations/      <- Snapshot handover operasional & riwayat per sesi
│       ├── HANDOVER.md
│       └── sessions/<platform>/
│
├── src/                       <- Kode sumber aplikasi
└── tests/                     <- Pengujian otomatis
```

## 3. Tambahan struktur proyek target (ver.claude / AgentForge 1.0)
Hanya berkas yang **ditambahkan** ke struktur di atas; struktur lama tidak berubah.
```text
[NAMA PROYEK]/
├── CLAUDE.md                  <- Adapter Claude Code: @AGENTS.md + catatan khusus (wajib bila memakai Claude Code)
├── OPERATIONS.md              <- Opsional, dibuat di Sprint Hardening bila ada produksi (runbook)
├── .claude/                   <- Konfigurasi teknis Claude Code (di-commit kecuali settings.local.json)
│   ├── settings.json          <- Izin deny/ask + pendaftaran hook
│   ├── hooks/                 <- run_hook.sh, guard_bash.py, guard_files.py, test_guards.py
│   ├── agents/                <- independent-reviewer, worker-ringan, worker, worker-kuat, specialist-security, pencari
│   └── skills/                <- /mulai-sesi, /tutup-sesi, /gerbang-push, /review-independen, /delegasi, /audit-kembali
├── .agents/
│   ├── rules/                 <- + standar-rekayasa.md (46), keamanan-agent-dan-konteks.md (47),
│   │                             platform-claude-code.md (48), fitur-ai-dalam-produk.md (49),
│   │                             siklus-hidup-proyek.md (50)
│   └── prompts/               <- Templat blok salin: delegasi worker, review independen, serah terima platform
├── docs/
│   └── standards/             <- Salinan playbook ini (dibaca per blok)
└── tools/                     <- Skrip tanpa dependensi: gerbang push, pindai rahasia, akhir baris, bukti review
    └── git-hooks/             <- pre-commit, pre-push (paritas kunci untuk semua platform agent)
```

---

**END OF UNIFIED ENGINEERING KNOWLEDGE BASE v4.0 (ver.claude)**
