<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK AE — PROJECT-SPECIFIC CONFIGURATION TEMPLATE & PERMISSION MATRIX

## AE.1 Project identity template
Project name, Description, Project owner, Default branch (`main` / `master`), Production URL, Platform Utama AI Agent (Claude Code atau Antigravity/Gemini).

## AE.2 Agent permission matrix (Guardrails)
- Read repository & docs: **ALLOWED** (Mandiri)
- Edit files dalam scope task: **ALLOWED** (Mandiri untuk LOW, MEDIUM, dan HIGH; HIGH wajib review independen)
- Run tests, linter & build lokal: **ALLOWED** (Mandiri)
- Install dependensi di folder proyek dan upgrade minor/patch: **ALLOWED** setelah lolos cek rantai pasok (`AGENTS.md` 14 dan 46D), lalu dilaporkan
- Pemasangan global, upgrade mayor, atau mengganti library inti: **APPROVAL REQUIRED** (Wajib izin User)
- Access network eksternal: **RESTRICTED** (Hanya domain yang diizinkan)
- Access secrets produksi: **PROHIBITED** (Dilarang keras)
- Staging massal (`git add .`): **PROHIBITED** (Wajib pathspec spesifik)
- Local commit pada task branch / worktree: **ALLOWED** (Mandiri dengan pesan terstruktur)
- Push ke remote repository: **APPROVAL REQUIRED** (HANYA saat User mengetik "push" dan 9 quality gates lolos)
- Direct commit / push ke default branch: **PROHIBITED** (Hanya via PR oleh User)
- Eksekusi database migration produksi: **APPROVAL REQUIRED** (Wajib izin User)
- Operasi destruktif (delete, reset hard, force push): **PROHIBITED unless explicitly authorized**
- *Tambahan ver.claude:*
- Membaca isi `.env` dan berkas di daftar rahasia `AGENTS.md` 19C: **PROHIBITED** (kecuali ACC User per kejadian; nilai tetap tidak ditampilkan)
- `git stash` di repositori dengan worktree paralel: **PROHIBITED**
- `--no-verify` (melewati git hook): **PROHIBITED**
- Membuat / me-merge / menutup PR lewat API atau CLI (`gh pr create/merge/close`): **PROHIBITED** (User yang menekan tombol di forge)
- Memasang server MCP, plugin, skill, atau hook di luar `ESSENTIAL_STACK.md`: **APPROVAL REQUIRED** + `ASAL-PEMASANGAN.txt`
- Mengubah `.claude/settings.json`, hook, atau aturan izin agent: **APPROVAL REQUIRED** (risiko HIGH; diuji dengan `test_guards.py`)
- Mode izin `bypassPermissions` / `--dangerously-skip-permissions`: **PROHIBITED** di mesin kerja; hanya di kontainer sekali pakai tanpa kredensial asli
- Mengirim data ke layanan eksternal / API berbayar: **APPROVAL REQUIRED** per layanan dan per panggilan berbayar (`AGENTS.md` 17, 19C)

---

