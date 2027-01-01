<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK AM — IMPLEMENTASI PLATFORM CLAUDE CODE (BARU)

## AM.1 Fakta platform (dicek ke dokumentasi resmi 2026-11-23)
- Claude Code membaca `CLAUDE.md`, **tidak** membaca `AGENTS.md` otomatis. Rekomendasi resmi: simpan aturan bersama di `AGENTS.md`, buat `CLAUDE.md` berisi `@AGENTS.md`, lalu tambah panduan khusus Claude di bawahnya. Import `@path` bisa bersarang sampai 4 lompatan.
- Konfigurasi proyek bersama: `.claude/settings.json` (di-commit). Konfigurasi pribadi: `.claude/settings.local.json` (tidak di-commit). Aturan `deny` dan `ask` langsung berlaku; aturan `allow` dari berkas proyek menunggu folder dipercaya (*workspace trust*).
- Hook `PreToolUse` menerima JSON di stdin (`tool_name`, `tool_input.command` / `tool_input.file_path`) dan **memblokir dengan exit code 2** (alasan ditulis ke stderr dan terlihat oleh model).
- Subagen bernama: berkas `.claude/agents/<nama>.md` dengan frontmatter `name`, `description`, `tools`, `disallowedTools`, `model`, `effort`, `maxTurns`, dan lainnya.
- Skill proyek: `.claude/skills/<nama>/SKILL.md`, menjadi perintah `/<nama>`; `disable-model-invocation: true` membuat skill hanya bisa dipanggil User.
- Hook `Stop` berjalan setiap agent hendak mengakhiri giliran; exit 2 mengirim agent kembali bekerja dengan isi stderr. Claude Code membatasi blokir berturut-turut (bawaan 8). Panduan resmi: instruksi di `CLAUDE.md` = pedoman yang boleh dinilai model; yang harus terjadi SETIAP kali = hook / aturan `deny` / branch protection. `CLAUDE.md` sebaiknya pendek (di bawah sekitar 200 baris), hanya berisi yang tidak bisa disimpulkan dari kode: perintah cek, jebakan, keputusan di luar repo, koreksi yang sudah diulang dua kali.

## AM.2 Lapisan yang dipasang AgentForge
| Lapisan | Berkas | Fungsi |
|---|---|---|
| Adapter | `CLAUDE.md` | `@AGENTS.md` + catatan khusus Claude Code (plan mode, subagen bernama, skill) |
| Izin | `.claude/settings.json` | `deny` baca berkas rahasia; `deny` force push / reset hard / staging massal / PR via CLI; push ke default branch ditolak oleh hook (sejak 1.3.2 push ke cabang lain tidak lagi ditanyakan per perintah; aturan "push hanya setelah User mengetik push" tetap berlaku). (Pemasangan global, unduh-lalu-jalankan seperti `npx`, migrasi, DDL, dan `sudo` ditanyakan oleh hook; `WebFetch` mengikuti izin bawaan Claude Code per domain.) |
| Kunci teknis | `.claude/hooks/guard_bash.py`, `guard_files.py`, peluncur `run_hook.sh` (pilih Python otomatis, tahan bila tidak ada) | Penegakan 19C, 34, 35, 36, 43F, HANDOVER_PROTOCOL 4.4 yang tidak bisa diungkapkan lewat pola izin saja |
| Cek selesai | `.claude/hooks/stop_check.py` + `tools/perintah-cek` (diisi proyek) | Agent tidak bisa mengakhiri giliran selama typecheck/lint/tes pengunci merah (bukti, bukan klaim) |
| Uji kunci | `.claude/hooks/test_guards.py` | Daftar perintah yang harus DITOLAK dan yang harus LOLOS (bukti T014) |
| Peran | `.claude/agents/*.md` | `independent-reviewer` (baca-saja, tanpa shell), `worker-ringan` (sub-task LOW, haiku, uji coba), `worker` (LOW/MEDIUM), `worker-kuat` (HIGH/CRITICAL, sonnet/high), `specialist-security`, `pencari` |
| Alur kerja | `.claude/skills/*/SKILL.md` | `/mulai-sesi`, `/gerbang-push`, `/review-independen`, `/delegasi`, `/audit-kembali`, `/cek-spesifikasi` (pola Spec-Driven Development: klarifikasi ambiguitas, konsistensi antar-dokumen, checklist mutu requirement) |
| Paritas lintas platform | `tools/git-hooks/pre-commit`, `pre-push` | Menahan rahasia, push ke default branch, dan force push di level Git, berlaku untuk agent apa pun (Claude Code dan Antigravity/Gemini) |

## AM.3 Batas
- Hook dan aturan izin adalah **pagar**, bukan jaminan. Kepatuhan pada `AGENTS.md` tetap wajib; pagar menangkap kelalaian.
- **Tiga lapis perlindungan default branch** (pelajaran tiga putaran review independen yang terus menemukan bentuk perintah baru): (1) pagar agent, (2) git hook lokal `pre-commit`/`pre-push`, (3) **proteksi di server yang dipasang pemilik begitu remote dibuat**: wajib Pull Request, blokir force push, larang hapus default branch, dan status CI wajib hijau. Hanya lapis 3 yang tidak bisa diakali dari mesin lokal; lapis 1–2 tetap dipasang karena menahan kesalahan lebih awal dan menjelaskan aturannya ke agent.
- Verifikasi lapis 3 dengan `tools/cek_proteksi_branch.py` (membaca aturan lewat API GitHub), bukan `git push --dry-run` (dry-run tidak menghubungi aturan server). Batas paket: ruleset/proteksi branch tersedia di repo publik pada GitHub Free, dan di repo privat hanya pada GitHub Pro/Team/Enterprise; repo privat di paket Free = risiko terbuka yang diputuskan pemilik dan dicatat di ADR.
- Mengubah lapisan ini = risiko HIGH, wajib ACC User dan uji ulang `test_guards.py`.

## AM.4 Antigravity (Gemini) — fakta platform dan adapter (dicek ke antigravity.google/docs 2026-11-23)
- Membaca `AGENTS.md` (selalu aktif) dan `.agents/rules/*.md`. Berkas di `.agents/rules/` **wajib** frontmatter `trigger:` (`always_on`, `model_decision`, `glob`, `manual`); tanpa itu berkas dibuang diam-diam.
- Batas: 24.000 byte per berkas aturan (lebih besar dipotong) dan 20.000 token gabungan untuk aturan yang selalu aktif (bila lewat, berkas terbesar diganti penunjuk). Karena itu AgentForge 1.0 memecah `AGENTS.md` (bagian 14–19F dan 22B–45 ke dua berkas `inti-*` berstatus inti) dan memecah modul sprint.
- Hook: `.agents/hooks.json` dengan event `PreToolUse`, `PostToolUse`, `Stop`, dll.; keputusan lewat JSON stdout (`deny`, `ask`, `force_ask`, `allow`, ...). Nama alat: `run_command`, `read_file`, `write_file`, `edit_file` (dicek 2026-12-31); nama lama: `view_file`, `write_to_file`, `replace_file_content`, `multi_replace_file_content`. Nama untuk mencari dan mendaftar berkas (`find_by_name`, `grep_search`, `list_dir`) ditinggalkan dan dilaporkan tidak berfungsi di subagen (dicek 2027-01-01).
- Skill `.agents/skills/<nama>/SKILL.md` (menjadi `/nama`); subagen `.agents/agents/<nama>.md` (`tools`, `model`: `inherit`/`flash`/`pro`).
- Izin `deny`/`ask` hanya di pengaturan global (CLI) atau Settings > Projects (App), **tidak** bisa di-commit per proyek; preset `Turbo` mematikan sandbox dan membebaskan terminal.
- Adapter kit: `.agents/hooks/guard_antigravity.py` memanggil mesin pagar yang **sama** dengan Claude Code (satu aturan, dua platform); skill dan subagen Antigravity dibuat otomatis dari `.claude/` oleh `tools/sinkron_adapter.py` dan diuji agar tidak berbeda. Rincian: modul `platform-antigravity.md` bagian 51.

---

