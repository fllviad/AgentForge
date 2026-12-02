<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK AD — DOCUMENTATION ARCHITECTURE, LIVING DOCUMENTS & FEATURE CATALOG

## AD.1 Struktur dokumentasi standar (AgentForge Standard)
Dokumentasi proyek dibagi tegas ke dalam 2 kelompok:
1. **Dokumen Spesifikasi Fondasi (4 File di Root Proyek):**
   - `PRD.md`: Visi produk, persona, MVP features, non-goals.
   - `APP_FLOW.md`: Alur navigasi layar, interaksi, states (Loading/Empty/Error/Success), rincian fitur rumit.
   - `DESIGN_SYSTEM.md`: Standar visual, token warna, tipografi, komponen UI, aksesibilitas.
   - `ARCHITECTURE.md`: Tech stack, skema data, integrasi, checklist security, Decision Log (ADR).
2. **Dokumen Pelacak Aktif (3 File Living Documents di `docs/`):**
   - `PROJECT.md`: Overview proyek, tabel platform AI, dan **FEATURE CATALOG**.
   - `TASKS.md`: Sumber kebenaran status task, Sprint Calendar, dan bagian **TECH DEBT**.
   - `SPRINT_LOG.md`: Riwayat resmi evaluasi sprint periodik.
3. **Dokumen Tata Kelola AI Agent:**
   - `README.md` (Root): Navigator utama proyek.
   - `.agents/HANDOVER_PROTOCOL.md`: SOP serah terima & platform continuity.
   - `.agents/init_prompt.txt`: Panduan pembuka sesi AI agent.
   - `docs/agent-operations/HANDOVER.md` & `sessions/`: Snapshot kondisi operasional aktif & log sesi.
4. **Tambahan ver.claude (bukan dokumen inti baru, tidak mengubah "7 dokumen inti"):**
   - `docs/standards/SOFTWARE_ENGINEERING_PLAYBOOK_ver.claude.md`: salinan playbook ini sebagai rujukan, dibaca per blok.
   - `CLAUDE.md` (root): adapter tipis Claude Code berisi `@AGENTS.md`; wajib karena Claude Code tidak membaca `AGENTS.md` otomatis.
   - `.claude/` : konfigurasi teknis Claude Code (izin, hook, subagen bernama, skill). Konfigurasi, bukan dokumen kebijakan.
   - `OPERATIONS.md` (root, **opsional**, dibuat di Sprint Hardening bila ada deployment produksi): runbook operasional (Block S.3). Template ada di `templates/OPERATIONS.md` kit.
   - Ancaman (STRIDE ringkas), DPIA, dan transfer lintas negara dicatat di `ARCHITECTURE.md` bagian 4–5 dan ADR, **bukan** di berkas `SECURITY.md`/`THREAT_MODEL.md` terpisah, supaya tidak menambah dokumen yang harus disinkronkan (koreksi atas saran Block I.2 v3.5; berkas terpisah boleh bila proyek besar dan User memutuskan).

## AD.2 Feature catalog (Dokumentasi fitur adaptif)
Setiap fitur yang berstatus `DONE` WAJIB didata di tabel **FEATURE CATALOG** pada `docs/PROJECT.md` dengan kolom: `Nama Fitur | Status | Deskripsi Singkat | Cara Kerja / Pemicu | Lokasi UI / Tombol | Rujukan Detail`. Fitur berlogika rumit diuraikan lebih dalam di `APP_FLOW.md`.

## AD.3 Padanan "dokumen wajib vibe coding" populer dengan dokumen kit (BARU 24 Nov 2026)
*Dipindah dari `RESOURCES.md` BLOK F (Fase 1) dan digabung dengan unggahan (IG #86, #102, #117, #154). Struktur kit dipertahankan (AD.1) karena lebih lengkap dan melarang status ganda; tabel ini hanya memetakan nama populer ke berkas kit supaya tidak membuat dokumen tandingan.*

| Dokumen populer | Padanan di kit |
|---|---|
| PRD (Product Requirement) | `PRD.md` (wajib memuat daftar "won't build" / non-goals agar agen tidak menambah fitur liar) |
| TRD (Technical Requirement), ARCHITECTURE.md | `ARCHITECTURE.md` (stack, integrasi, ADR) |
| AFD (App Flow), UX_FLOWS.md | `APP_FLOW.md` |
| DBD (Design Brief), DESIGN_SYSTEM.md | `DESIGN_SYSTEM.md` |
| BSD (Backend Schema), DATABASE.md | `docs/DATABASE.md` (sejak AgentForge 1.3.0: konvensi, kamus data, invarian; Block AQ) + ringkasan entitas di `ARCHITECTURE.md` bagian 2 |
| API.md, API_GUIDE.md | `ARCHITECTURE.md` bagian kontrak API |
| SECURITY.md | `ARCHITECTURE.md` bagian 4 sampai 5 (ancaman, kontrol) + checklist I.7 |
| CODE_STYLE.md, CODING_STANDARDS.md | `docs/CODE.md` (sejak AgentForge 1.3.0: lapisan, pola galat, validasi, pola tes; Block AR) + konfigurasi linter/formatter |
| LESSONS.md, LEARNINGS.md, catatan masalah dan solusi | `docs/LESSONS.md` (sejak AgentForge 1.3.0; modul dokumentasi-dan-laporan B3) |
| TESTING.md | `ARCHITECTURE.md` bagian strategi tes + blok O |
| IPD (Implementation Plan) | `docs/TASKS.md` + Sprint Calendar |
| AGENTS.md / CLAUDE.md / GEMINI.md | `AGENTS.md` + adapter tipis per platform |

**Alasan PRD dulu (#86, #117)**: tanpa batas tertulis, agen menambah fitur, merombak kode lama, dan menghabiskan konteks. PRD menjadi sumber kebenaran batas proyek; sertakan daftar fitur yang TIDAK dibangun.

---

