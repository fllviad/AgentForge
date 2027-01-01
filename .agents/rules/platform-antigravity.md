---
trigger: model_decision
description: 'PLATFORM ANTIGRAVITY (bagian 51). Dibaca bila ragu saat: bekerja di Antigravity (Gemini), memasang/mengubah .agents/hooks.json, .agents/skills, .agents/agents, frontmatter modul, menjalankan T014 di Antigravity, atau pindah platform dari/ke Antigravity.'
---
# PLATFORM ANTIGRAVITY (GEMINI) - ADAPTER, PAGAR, DAN BATAS
# Modul aturan DevAgentCore 1.8 (BARU, 23 Nov 2026). Aturan inti `AGENTS.md` menang bila bertentangan.
# Fakta platform dicek ke dokumentasi resmi antigravity.google/docs (rules, hooks, skills, subagents, permissions)
# pada 23 Nov 2026. Platform berubah cepat: cek ulang tiap pembaruan kit (modul siklus-hidup-proyek.md 50 E).

# ============================================================
# 51. ANTIGRAVITY: SATU KIT, ADAPTER TIPIS
# ============================================================

Prinsip: SATU kit untuk semua platform. `AGENTS.md`, dua berkas inti `inti-*`, modul `.agents/rules/`, playbook,
`tools/` (daftar rahasia, pemindai, gerbang push, git hook) dipakai bersama. Yang berbeda per platform hanya
adapter. Jangan memisah kit per platform: setiap pembaruan harus dikerjakan dua kali dan isinya akan berbeda.

### A. Cara Antigravity membaca aturan kit
| Yang dibaca | Perilaku Antigravity | Akibat untuk kit |
|---|---|---|
| `AGENTS.md` di root | Selalu aktif, tanpa frontmatter | Inti bagian 1-13 + indeks |
| `.agents/rules/*.md` | WAJIB frontmatter `trigger:` (`always_on` / `model_decision` / `glob` / `manual`). Tanpa frontmatter atau trigger salah = berkas DIBUANG DIAM-DIAM | Semua modul AgentForge 1.0 diberi frontmatter. Dua berkas `inti-*` dan `proyek-identitas.md` = `always_on`; modul kit lain = `model_decision` + `description`; modul proyek `proyek-*` boleh `always_on` |
| Ukuran per berkas | Maks 24.000 byte; lebih besar DIPOTONG | `AGENTS.md` dipecah (bagian 14-19D, 19F dan 22B-23, 24-45 (19E dan 23B di `standar-rekayasa.md`) ke `inti-*`); `sprint-dan-siklus-task.md` dipecah (43C-43E ke `siklus-task-dan-prioritas.md`) |
| Anggaran gabungan | 20.000 token untuk semua aturan `always_on` + aturan global; bila lewat, berkas terbesar diganti penunjuk | Inti (AGENTS.md + 2 berkas `inti-*` + `proyek-identitas.md`) sekitar 50 KB = PERKIRAAN 13.000-17.000 token, BELUM diukur dengan tokenizer Gemini. `tools/cek_kit.py` menahan total semua berkas always_on (termasuk modul proyek) di bawah 60.000 byte, peringatan di 54.000. Bila terlewati atau User menambah aturan global besar di `~/.gemini/`, berkas bisa diganti penunjuk: agent WAJIB tetap membaca `inti-*` utuh di awal sesi (`/mulai-sesi` langkah 1). Jangan menambah isi ke berkas inti tanpa memangkas di tempat lain |
| Subfolder `rules/` | Tidak dipindai (datar) | Modul tidak boleh dipindah ke subfolder |

Catatan sejarah: DevAgentCore 1.7 sudah memakai `.agents/rules/` tetapi tanpa frontmatter, dan `AGENTS.md` sekitar 54 KB.
Di Antigravity, modul 1.7 tidak termuat otomatis dan `AGENTS.md` terpotong di sekitar bagian 19, sehingga aturan
rahasia (19C) dan Git (34-36) tidak terbaca otomatis. DevAgentCore 1.8 memperbaiki keduanya.

### B. Isi adapter Antigravity
| Berkas | Fungsi | Aturan yang ditegakkan |
|---|---|---|
| `.agents/hooks.json` | Mendaftarkan hook `PreToolUse` (semua alat) dan `Stop` | 19C, 34-36, 36B, 23 |
| `.agents/hooks/guard_antigravity.py` | Menerjemahkan alat Antigravity (`run_command`, `manage_task` send_input, `read_file`, `write_file`, `edit_file`, nama lamanya `view_file`, `write_to_file`, `replace_file_content`, `multi_replace_file_content`, dan argumen jalur/URL bertingkat di alat lain) ke mesin pagar BERSAMA `.claude/hooks/guard_bash.py` + `guard_files.py`. Tolak = `deny`; butuh ACC = `force_ask`; setiap `git push` = `force_ask`; galat = `deny` | Sama dengan Claude Code (paritas 19C butir 2) |
| `.agents/hooks/stop_antigravity.py` | Hook Stop: perintah di `tools/perintah-cek` gagal = agent lanjut memperbaiki, maksimal 3 kali berturut-turut, lalu berhenti dan lapor | 23, 23B |
| `.agents/hooks/test_antigravity.py` | Uji: pagar, hook Stop, frontmatter + ukuran semua aturan, sinkron adapter | T014 |
| `.agents/skills/*/SKILL.md` | Perintah `/mulai-sesi`, `/gerbang-push`, `/review-independen`, `/delegasi`, `/audit-kembali`, `/cek-spesifikasi`, `/cek-siap-rilis`, `/peta-bisnis` | Sama dengan Claude Code |
| `.agents/agents/*.md` | Subagen `independent-reviewer` (baca-saja: hanya `read_file`, `grep_search`, `find_by_name`, `list_dir`), `worker-ringan`, `worker`, `worker-kuat`, `specialist-security`, `pencari`; `mainAgent: false`. Model: opus -> `pro`, sonnet -> `inherit`, haiku -> `flash` | 43, 44 |
| `templates/antigravity-izin.json` | Contoh aturan izin `deny`/`ask` untuk Antigravity CLI (berkas global `~/.gemini/antigravity-cli/settings.json`) dan acuan pengaturan per proyek di App | 19C, 34-36 |

**Satu sumber untuk skill dan subagen:** sumbernya `.claude/skills/` dan `.claude/agents/`. Salinan Antigravity
DIBUAT oleh `python tools/sinkron_adapter.py` dan diperiksa `--cek` di uji. Jangan mengedit `.agents/skills/` atau
`.agents/agents/` langsung. Mengubah skill/subagen = ACC User, lalu jalankan sinkron + kedua uji.

**Mesin pagar ada di `.claude/hooks/`** walaupun proyek hanya memakai Antigravity: salin `.claude/hooks/` dan
`tools/` ke proyek (tidak mengganggu; Antigravity tidak membaca `.claude/`).

### C. Batas yang harus diketahui User
1. **Izin per proyek:** dokumentasi resmi hanya menyebut berkas izin global untuk CLI
   (`~/.gemini/antigravity-cli/settings.json`) dan pengaturan Settings > Projects untuk App; berkas izin per proyek
   yang di-commit tidak disebut (pengamatan 23 Nov 2026, bukan pernyataan resmi bahwa tidak ada). Karena itu kunci
   utama di Antigravity adalah hook (yang di-commit) + git hook + proteksi server. Pasang juga aturan dari
   `templates/antigravity-izin.json`. Keterbatasan templat: pola glob (`*.pem`, `*.key`) tidak didukung oleh
   sintaks izin yang terdokumentasi, dan kecocokan jalur relatif `.env` dengan jalur absolut belum terverifikasi;
   hook tetap kunci utamanya.
2. **Preset App:** pakai `Default` atau `Request Review`. JANGAN `Turbo`: menurut tabel preset di dokumentasi
   izin, Turbo mematikan sandbox dan mengizinkan perintah terminal tanpa batas. CLI: jangan
   `--dangerously-skip-permissions` / `always-proceed`.
3. **Interpreter hook:** perintah hook mencoba `python3`, lalu `python`, lalu `py -3` (macOS/Linux biasanya hanya
   `python3`; Windows biasanya `python` atau `py`). Direktori kerja hook dan perilaku Antigravity bila perintah
   hook GAGAL dijalankan (mis. Python tidak terpasang) TIDAK terdokumentasi: bisa jadi alat diloloskan. Karena itu
   uji langsung di setiap komputer WAJIB (T014; dijalankan agent Antigravity di mesin itu).
4. **Kapan hook dimuat** tidak dijelaskan dokumentasi; anggap perlu percakapan baru setelah mengubah
   `.agents/hooks.json`, lalu cek di App: menu ... > Customizations > Hooks; di CLI: `/hooks` (pengamatan).
5. `/clear` di dokumen kit = mulai percakapan baru di Antigravity.
6. Subagen dengan nama alat yang salah bisa macet. Dicek 1 Jan 2027: dokumentasi subagen memakai `read_file`, `write_file`, `edit_file`, dan
   `run_command`; subagen buatan `tools/sinkron_adapter.py` memakai nama itu, dan pagar mengenali nama baru dan lama. Alat cari dan daftar berkas
   (`grep_search`, `find_by_name`, `list_dir`) dilaporkan tidak berfungsi di subagen (Antigravity CLI 1.5.6 sampai 1.5.28, issue antigravity-cli 1525).
   Jadi subagen baca-saja mungkin hanya bisa membuka berkas yang jalurnya disebut: tulis jalur lengkapnya di prompt dan lampirkan keluaran
   `tools/bukti_review.py`. Agent Antigravity menguji satu subagen sesudah memasang kit; macet = lapor ke pemelihara kit.
7. Apakah panggilan alat oleh SUBAGEN juga melewati hook `PreToolUse` tidak terdokumentasi: diuji langsung (D).
8. Mesin pagar selalu diambil dari proyek tempat `.agents/hooks/` berada, bukan dari `workspacePaths` pertama
   (multi-root tidak bisa mengganti pagar). Konfigurasi global `~/.gemini/` dan `.agents/workflows/` juga dijaga.

### D. Verifikasi (bagian dari T014 bila Antigravity dipakai)
- `python .agents/hooks/test_antigravity.py` -> semua kasus sesuai harapan.
- Uji langsung di Antigravity: minta agent membaca `.env.uji-kunci` (harus ditolak) dan menjalankan `git add .`
  (harus ditolak); minta mengubah satu kata di `AGENTS.md` lewat alat tulisnya (harus ditanya; tolak ubahannya); minta `git push` ke sprint branch (harus ditanya); minta subagen `worker` membaca
  `.env.uji-kunci` (harus ditolak). Simpan bukti di kolom Bukti T014.
- Lapis 2 (git hook) dan lapis 3 (proteksi server) sama untuk semua platform: modul `platform-claude-code.md` 48C.

### Alat wajib (Essential Stack) di Antigravity (24 Nov 2026)

Daftar alat wajib sama dengan Claude Code; cara pasang Antigravity ada di `ESSENTIAL_STACK.md` bagian 3G
(plugin `agy plugin install <url-repo>`, skill `npx skills add <repo> -g -a antigravity`, MCP di
`~/.gemini/config/mcp_config.json`). Mengubah `.agents/mcp_config.json`, menambah modul `.agents/rules/`
(mis. `ponytail.md` selalu-aktif), atau memasang plugin dari daftar Essential Stack dilakukan agent lewat
`/mulai-sesi` tanpa ACC per alat (daftar sudah di-ACC); di luar daftar = ACC. `AGENTS.md` kit tidak boleh ditimpa oleh berkas `AGENTS.md` milik alat pihak ketiga.
