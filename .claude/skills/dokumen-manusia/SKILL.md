---
name: dokumen-manusia
description: Susun atau perbarui dokumen untuk developer/engineer (Engineering Overview, Technical Design, Release Notes, Onboarding Developer, plus PRD dan Alur Aplikasi) dari dokumen proyek, lalu ekspor ke PDF di workspace rilis/v<versi>/. Dipakai saat rilis aplikasi atau saat User meminta (modul dokumentasi-dan-laporan bagian 29 F).
disable-model-invocation: false
argument-hint: "[rilis | overview | design <fitur> | onboarding | semua]"
---

Baca modul `.agents/rules/dokumentasi-dan-laporan.md` bagian 29 F dan 29 G, serta
`.agents/rules/siklus-hidup-proyek.md` 50 D3 lebih dulu.

1. Versi: ambil `Versi aplikasi:` dari `docs/PROJECT.md`. Tidak ada = BERHENTI dan tanya User versi yang benar.
2. Tentukan dokumen yang diperbarui dari `$ARGUMENTS` (kosong = `rilis`):
   - `rilis`: Release Notes versi ini WAJIB; Engineering Overview dan Onboarding bila versi ini minor/mayor.
   - `overview`, `onboarding`, `design <fitur>`, `semua`: sesuai nama.
3. Salin templat dari `docs/standards/templat-manusia/` bila berkas di `docs/manusia/` belum ada. Isi dari sumber
   (`docs/PROJECT.md`, `ARCHITECTURE.md`, `docs/DATABASE.md`, `docs/CODE.md`, `APP_FLOW.md`, `PRD.md`,
   `CHANGELOG.md` aplikasi, task selesai di `docs/TASKS.md`, dan kode). Jangan mengarang: yang tidak ada di sumber
   ditulis "[belum tercatat]". Bahasa Indonesia. Diagram dengan Mermaid. Tanpa nilai rahasia atau data pengguna.
4. Komit markdown `docs/manusia/*.md` dengan pathspec (34).
5. Ekspor: `python tools/buat_pdf.py docs/manusia/<berkas>.md [PRD.md APP_FLOW.md] --arsipkan-lama`
   (PDF ke `../<repo>-workspace/rilis/v<versi>/`; versi lama pindah ke `arsip/rilis/`). Workspace belum ada:
   jalankan `python tools/siapkan_workspace.py` dan minta ACC User untuk `--buat`.
6. Laporkan dalam SATU blok kode (baris pertama `UNTUK USER`): dokumen yang diperbarui, jalur PDF, versi yang
   diarsipkan, dan bagian yang masih "[belum tercatat]".
