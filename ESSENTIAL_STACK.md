# ESSENTIAL STACK

Daftar skill, plugin, MCP, dan alat WAJIB untuk proyek AgentForge: wajib inti (semua proyek) dan wajib bersyarat
(wajib begitu syaratnya terpenuhi). Diputuskan User 24 Nov 2026 (ACC User; komposisi inti/bersyarat dari laporan
Pochi dan Databeat). Katalog lengkap dan alasan tiap alat ada di `RESOURCES.md` (di folder kit
acuan, tidak masuk repo proyek; tempat mencari alat di luar daftar wajib); berkas ini
hanya memuat yang wajib, cara memasang, cara terpanggil, dan aturan bila bentrok.

## 0. Sifat berkas dan prinsip

1. **Satu repo utuh per alat, untuk semua alat.** Tidak memilih sebagian skill dari sebuah repo. Skill di dalam
   repo yang bentrok dengan kit tetap terpasang, tetapi tidak dipakai, dan aturan kit menang (bagian 4);
   pagar teknis kit adalah lapis kedua.
2. **Dipanggil otomatis oleh agen.** User tidak perlu mengetik command. Command tetap boleh dipakai User.
3. **Dipasang langsung oleh agen, tanpa ACC per alat** (keputusan User 25 Nov 2026): daftar ini sendiri sudah
   di-ACC User. Agen tetap memindai SkillSpector, mematok versi, dan melaporkan apa yang dipasang. Alat DI LUAR
   daftar ini tetap butuh ACC (`AGENTS.md` 11 butir 8, 14B).
4. **Aturan kit menang** atas alur bawaan alat mana pun (push, PR, merge, verifikasi, ACC).
5. **Versi dipatok** (14B): setiap pemasangan mematok versi atau commit dan mencatat `ASAL-PEMASANGAN.txt`
   (bagian 0B).
6. Daftar ini satu-satunya daftar wajib. Di luar daftar ini berlaku playbook AF.6 butir 29: jangan menimbun
   skill/MCP.

## 0B. Pemasangan dipatok (14B)

1. Bentuk yang mematok dipakai bila alat mendukungnya: paket npm `nama@<versi>`, `pipx install nama==<versi>`,
   `uv tool install git+<url>@<commit>`, `npx skills add <pemilik>/<repo>` disusul pencatatan commit yang
   terpasang. Perintah di bagian 3 dan 3G ditulis tanpa nomor versi; agen MENGISI versi/commit terbaru yang
   sudah dicek saat pemasangan, bukan `@latest`.
2. Plugin marketplace yang memperbarui diri: catat commit terpasang; matikan pembaruan otomatis bila ada opsinya.
   Pembaruan berikutnya = perubahan konfigurasi agent (ACC).
3. `ASAL-PEMASANGAN.txt` berisi: nama alat, URL resmi, lisensi, versi/commit, tanggal, siapa yang ACC, lokasi
   terpasang. Untuk pemasangan global, catatannya disimpan di `docs/standards/ASAL-PEMASANGAN.txt` proyek yang
   memicu pemasangan, dan disebut di session log.
4. **Lokasi pasang (AgentForge 1.2):** alat yang dipasang ke folder (venv, salinan repo, biner) ditaruh di LUAR folder
   proyek dan worktree: `%USERPROFILE%\.agentforge\alat\<nama>` (Windows) atau `~/.agentforge/alat/<nama>`
   (macOS/Linux), satu subfolder per alat, dipakai bersama semua proyek. Alasan: folder proyek/worktree bisa
   dipindah atau dihapus, dan peluncur alat ikut rusak (kejadian Semgrep di Databeat). Yang PATH-nya perlu
   ditambah: tambahkan ke PATH User saja (jangan menyalin PATH sistem ke PATH User). Alat yang sudah terpasang di
   dalam folder proyek dipindah saat `KIT_UPDATE.md` langkah 8B.

## 1. Cara kerja otomatis

**Setiap platform mengurus dirinya sendiri.** Agent Claude Code hanya mengecek dan memasang bagian 3A-3F
(perintah `claude ...`, `~/.claude/`); ia TIDAK mengecek atau memasang apa pun untuk Antigravity (`agy`,
`~/.gemini/`, bagian 3G) dan tidak menjalankan `test_antigravity.py`. Semua yang khusus Antigravity dikerjakan
agent Antigravity (Gemini) saat User membuka proyek di Antigravity. Berkas kit untuk Antigravity di repo
(`.agents/`) tetap ikut disalin/di-commit apa adanya, karena repo dipakai bersama.

Saat User menyuruh agen membaca kit (proyek baru, melanjutkan proyek, atau `/mulai-sesi`):

1. Agen menentukan jenis proyek dari `docs/PROJECT.md` dan `ARCHITECTURE.md` (ber-UI, web/backend/akan deploy,
   proyek besar/banyak library, perlu membaca web), lalu mengecek alat wajib inti DAN alat bersyarat yang
   syaratnya terpenuhi (bagian 2) HANYA untuk platform tempat agen itu berjalan (Claude Code: 3A-3F dengan
   `claude plugin list`, `~/.claude/skills/`, `.claude/skills/`; Antigravity: 3G dengan `agy plugin list`,
   `npx skills ls -g -a antigravity`), serta CLI lintas platform (`<alat> --version`).
2. Agen memasang yang belum ada (tanpa menunggu ACC), memverifikasi, dan mencatat versi terpasang di session log.
3. Agen melaporkan SATU daftar: yang dipasang, yang gagal, dan langkah sekali-saja yang butuh User (bagian 5).
4. Setelah terpasang, setiap alat terpanggil sendiri sesuai kolom "Terpanggil" di bagian 3.

Level pemasangan:
- **Global** (sekali untuk semua proyek): blok A, B, dan F, serta gitleaks dan SkillSpector.
- **Per proyek**: Semgrep, Cloudflare security-audit, Strix (konfigurasi dan kunci berbeda per proyek);
  Playwright (devDependency); `graphify hook install`.
- **Claude Design** (akun claude.ai): skill blok E (UI dan Avoid AI Writing). DIPASANG USER di Claude Design,
  BUKAN oleh agent proyek. Agent proyek (Claude Code/Antigravity) TIDAK memasang skill blok E; untuk proyek
  ber-UI ia hanya mengingatkan User memastikan skill itu aktif di Claude Design, dan tetap memasang Playwright
  (library tes, per proyek).
- **Antigravity**: alat yang sama, cara pasang di bagian 3G. Bila akun dipakai bersama, jangan mematikan plugin milik orang lain.

## 2. Ringkasan: wajib inti dan wajib bersyarat

**Wajib inti (semua proyek):** Superpowers, Ponytail, I Have ADHD, gitleaks, SkillSpector.

**Wajib bersyarat (wajib begitu syaratnya terpenuhi; syarat dicatat di `docs/PROJECT.md`):**

| Syarat | Alat |
|---|---|
| Proyek besar atau memakai banyak library | Graphify, Context7 |
| Proyek ber-UI | Anti-Slop, ui-ux-pro-max, Emil Kowalski Skills, Modern Web Guidance (semuanya di Claude Design, dipasang User); Playwright (library tes E2E, dipasang agent di proyek) |
| Proyek yang menerbitkan tulisan panjang (artikel, dokumentasi publik, caption) | Avoid AI Writing (di Claude Design, dipasang User) |
| Proyek web, punya backend, atau akan deploy | Semgrep, Cloudflare security-audit-skill, Strix (sebelum deploy) |
| Agen perlu membaca web | Agent Reach |
| Menyiapkan proyek atau mencari alat baru | Claude Code Setup, find-skills (repo vercel-labs/skills) |

Contoh: aplikasi desktop offline satu pengguna (Pochi) = inti + skill UI + Playwright; tanpa Strix, Cloudflare,
Semgrep, Graphify, Context7 kecuali syaratnya berubah.

**Boleh dengan alasan tercatat** (tidak wajib, tidak dilarang): Matt Pocock Skills dan Playwright MCP boleh dipakai
bila proyek mencatat alasannya di `docs/PROJECT.md` (keputusan User 24 Nov 2026; Databeat memakai keduanya).
Aturan bentrok bagian 4 tetap berlaku.

Pengelompokan blok di bagian 3 (A-F) hanya untuk cara pasang; status wajib mengikuti tabel di atas.

## 3. Rincian per alat

### A. Perilaku agen

| Alat | Repo | Pasang (Claude Code) | Terpanggil | Antigravity |
|---|---|---|---|---|
| Superpowers | https://github.com/obra/superpowers | `/plugin install superpowers@claude-plugins-official` | Otomatis lewat hook `SessionStart` (`using-superpowers`) | Lihat bagian 3G |
| Ponytail | https://github.com/DietrichGebert/ponytail | `/plugin marketplace add DietrichGebert/ponytail` lalu `/plugin install ponytail@ponytail` | Aktif setiap sesi; `/ponytail ...` opsional | Lihat bagian 3G |
| I Have ADHD | https://github.com/ayghri/i-have-adhd | `claude plugin marketplace add ayghri/i-have-adhd` lalu `claude plugin install i-have-adhd@i-have-adhd`, lalu `touch ~/.claude/.i-have-adhd-always` | Otomatis lewat hook `SessionStart` bila berkas penanda ada; tanpa penanda hanya lewat `/i-have-adhd` | Lihat bagian 3G |

Catatan:
- Superpowers: matikan telemetri dengan `SUPERPOWERS_DISABLE_TELEMETRY=1`. Hook-nya berdampingan dengan hook
  kit; mengubah hook = ACC (modul `platform-claude-code.md` 48).
- I Have ADHD: "stop adhd mode" mematikannya untuk sesi itu saja.

### B. Memori dan konteks

| Alat | Repo | Pasang (Claude Code) | Terpanggil | Antigravity |
|---|---|---|---|---|
| Graphify | https://github.com/Graphify-Labs/graphify | `uv tool install graphifyy` (atau `pipx install graphifyy`), lalu `graphify install`; per proyek `graphify hook install` | Agen membangun graf sendiri lewat CLI saat setup proyek; graf diperbarui otomatis oleh git hook saat commit/checkout; hook Claude Code mengarahkan agen ke graf | Lihat bagian 3G |
| Context7 | https://github.com/upstash/context7 | `npx ctx7 setup --claude` | Otomatis untuk pertanyaan library/API (skill dari `ctx7 setup`) | Lihat bagian 3G |

Catatan:
- Graphify: mode `--strict` DILARANG (menolak Read/Grep; reviewer dan pagar kit butuh membaca berkas langsung).
  Jangan menyuruh agen membaca seluruh folder manual bila graf tersedia.
- Context7: login OAuth sekali oleh User (bagian 5).

### C. Browser dan tes

| Alat | Repo | Pasang | Terpanggil | Catatan |
|---|---|---|---|---|
| Agent Reach | https://github.com/Panniantong/Agent-Reach | Mengikuti `install.md` repo; isi dibaca dulu sebelum dijalankan | Otomatis saat agen perlu membaca platform yang memblokir bot | Menyalin cookie login Chrome: pakai AKUN KEDUA. Data di `~/.agent-reach` |
| Playwright | https://github.com/microsoft/playwright | `npm i -D @playwright/test` per proyek | Saat menulis/menjalankan tes E2E | HANYA library tes. Playwright MCP untuk browsing TIDAK dipakai (diganti Agent Reach) |

### D. Keamanan

| Alat | Repo | Pasang | Terpanggil | Kapan |
|---|---|---|---|---|
| Cloudflare security-audit-skill | https://github.com/cloudflare/security-audit-skill | `npx skills add https://github.com/cloudflare/security-audit-skill --global` | Otomatis bila tugas cocok ("security audit", "find vulnerabilities") | Sebelum rilis; butuh Node.js dan sandbox OS |
| Semgrep | https://github.com/semgrep/semgrep | `pipx install semgrep` | Agen menjalankan `semgrep scan` sendiri | Tiap task yang menyentuh auth, data, API, unggahan; Sprint Hardening |
| gitleaks | https://github.com/gitleaks/gitleaks | Paket resmi (`brew install gitleaks`, `winget install gitleaks`, atau rilis biner) | Agen menjalankan `gitleaks detect` sendiri | Sprint Hardening dan sebelum repo dibuat publik (playbook AF / bagian rahasia) |
| SkillSpector | https://github.com/NVIDIA/SkillSpector | `uv tool install git+https://github.com/NVIDIA/skillspector.git@<commit>` | Agen menjalankan `skillspector scan <path>` sendiri | SEBELUM memasang skill/plugin baru apa pun, termasuk saran find-skills |
| Strix | https://github.com/usestrix/strix | `pipx install strix-agent` (bukan `curl \| bash`); butuh Docker dan kunci LLM | Agen MENGUSULKAN run; jalan setelah ACC User per run | Sebelum deploy, HANYA di staging/sandbox dengan data dummy, tanpa kredensial asli. [BAHAYA] Dilarang ke produksi |

### E. UI dan tulisan (HANYA di Claude Design; dipasang User, BUKAN agent proyek)

Agent proyek tidak menjalankan perintah pasang di bawah. Kolom "Pasang" hanya acuan sumber; di claude.ai skill
diunggah sebagai zip (`<nama>/SKILL.md`) atau diaktifkan lewat pengaturan akun.

| Alat | Repo | Pasang | Terpanggil |
|---|---|---|---|
| Anti-Slop | https://github.com/miqdadbadjuber/anti-slop | `/plugin marketplace add https://github.com/miqdadbadjuber/anti-slop` lalu `/plugin install antislop@anti-slop` (jalur plugin dipilih; `npx antislop-ai` menulis ke home dan `--update` menimpa berkas) | Skill inti selalu termuat; skill lain (ui, human, layoutmobile) saat tugas membutuhkan |
| ui-ux-pro-max | https://github.com/nextlevelbuilder/ui-ux-pro-max-skill | `/plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill` lalu `/plugin install ui-ux-pro-max@ui-ux-pro-max-skill`; butuh Python 3 | Otomatis saat ada pekerjaan UI/UX |
| Emil Kowalski Skills | https://github.com/emilkowalski/skills | `npx skills add emilkowalski/skills` (seluruh 18 skill; catat commit); di claude.ai unggah zip dengan jalur `<nama>/SKILL.md` | Otomatis saat animasi, gesture, polish komponen |
| Modern Web Guidance | https://github.com/GoogleChrome/modern-web-guidance | `claude plugin install modern-web-guidance@claude-plugins-official` | Otomatis saat menulis kode web |
| Avoid AI Writing | https://github.com/conorbronsdon/avoid-ai-writing | `/plugin marketplace add conorbronsdon/avoid-ai-writing` lalu `/plugin install avoid-ai-writing@conorbronsdon-skills` | Otomatis saat merapikan tulisan panjang yang dipublikasikan |

Akun claude.ai yang dipakai bersama: 5 duplikat skill Emil versi personal dihapus; plugin milik orang lain
tidak dimatikan.

### F. Perkakas

| Alat | Repo | Pasang | Terpanggil |
|---|---|---|---|
| Claude Code Setup | https://claude.com/plugins/claude-code-setup | `/plugin install claude-code-setup@claude-plugins-official` | Saat setup proyek: merekomendasikan otomasi (baca-saja); penerapan lewat ACC |
| find-skills (repo utuh vercel-labs/skills) | https://github.com/vercel-labs/skills | `npx skills add vercel-labs/skills --global` | Otomatis saat agen mencari kemampuan yang belum ada; MEMASANG tetap lewat ACC + SkillSpector |

### 3G. Antigravity (AG)

Kit dipakai di Claude Code DAN Antigravity. Daftar alat sama; cara pasang berbeda. Jalur umum Antigravity:
plugin lewat `agy plugin install <url-repo>`; skill lewat `npx skills add <repo> -g -a antigravity`; MCP di
`~/.gemini/config/mcp_config.json` (global) atau `.agents/mcp_config.json` (proyek; = konfigurasi agent, ACC).

| Alat | Pasang di Antigravity | Terpanggil di Antigravity / catatan |
|---|---|---|
| Superpowers | `agy plugin install https://github.com/obra/superpowers` (diperbarui dengan perintah yang sama) | Repo resmi mendukung Antigravity. Pemanggilan otomatis setara hook `SessionStart` belum diuji di kit: uji di sesi pertama, laporkan bila tidak aktif sendiri |
| Ponytail | `agy plugin install https://github.com/DietrichGebert/ponytail` (diverifikasi pembuatnya di Antigravity CLI 1.3.3) | Plugin CLI tanpa hook, jadi tidak selalu-aktif. Selalu-aktif: isi `AGENTS.md` Ponytail disalin ke `.agents/rules/ponytail.md` (frontmatter `trigger: always_on`). DILARANG menimpa `AGENTS.md` kit |
| I Have ADHD | `agy plugin install https://github.com/ayghri/i-have-adhd` | Selalu-aktif: tempel blok gaya keluaran dari repo ke `~/.gemini/GEMINI.md` |
| Graphify | `graphify antigravity install` (CLI sama dengan Claude Code) | Graf dibangun agen lewat CLI; git hook `graphify hook install` berlaku untuk semua platform |
| Context7 | Tambah server remote `https://mcp.context7.com/mcp` ke `mcp_config.json` (header kunci dari context7.com, atau OAuth otomatis bila server mendukung) | Tambahkan aturan "pakai Context7 untuk dokumentasi library/API" bila skill-nya tidak ikut terpasang |
| Agent Reach | Sama: agen mengikuti `install.md` repo (isi dibaca dulu); CLI `agent-reach` | Dipakai agen lewat shell; akun kedua |
| Playwright, Semgrep, gitleaks, SkillSpector, Strix | Sama dengan Claude Code (CLI/library, tidak bergantung platform) | Gerbang sama: Strix ACC per run, staging saja |
| Cloudflare security-audit-skill | `npx skills add https://github.com/cloudflare/security-audit-skill -g -a antigravity` | Otomatis bila tugas cocok |
| Skill blok E (Anti-Slop, ui-ux-pro-max, Emil, Modern Web Guidance, Avoid AI Writing) | TIDAK dipasang di Antigravity | Hanya di Claude Design, dipasang User (bagian 1) |
| find-skills | `npx skills add vercel-labs/skills -g -a antigravity` | Hanya mencari; memasang lewat ACC + SkillSpector |
| Claude Code Setup | Tidak ada (khusus Claude Code) | Di Antigravity, rekomendasi otomasi dibuat agen dari `ESSENTIAL_STACK.md` + modul `platform-antigravity.md` |

Setelah memasang di Antigravity: `agy plugin list` dan `npx skills ls -g -a antigravity` untuk verifikasi.
Sinkronisasi skill KIT (`/mulai-sesi` dll.) tetap lewat `tools/sinkron_adapter.py`; alat pihak ketiga tidak
disalin ke `.agents/skills/` kit.

## 4. Aturan bila bentrok (hasil adu, ACC User 24 Nov 2026)

| Pasangan | Keputusan |
|---|---|
| Superpowers vs aturan kit | Superpowers dipasang UTUH, tetapi tiga skill ini TIDAK DIPAKAI: `finishing-a-development-branch`, `using-git-worktrees`, `subagent-driven-development` (bentrok `AGENTS.md` 11, 33, 36B). Push lewat `/gerbang-push`, review lewat `/review-independen`, agen tidak membuat/merge PR. Pagar teknis kit = lapis kedua |
| I Have ADHD vs Superpowers (gaya jawaban) | Digabung: I Have ADHD mengatur bentuk pesan ke User (ringkas, bernomor); Superpowers mengatur proses. Rencana panjang ditulis ke berkas, chat tetap ringkas |
| Anti-Slop vs ui-ux-pro-max | Digabung, urutan prioritas: `DESIGN_SYSTEM.md` proyek, lalu Anti-Slop (filter), lalu ui-ux-pro-max (data gaya/palet/font) |
| Emil vs ui-ux-pro-max (animasi) | Emil untuk gerak; preset animasi ui-ux-pro-max tidak dipakai |
| Anti-Slop vs Avoid AI Writing | Anti-Slop untuk teks UI dan kode; Avoid AI Writing untuk tulisan panjang yang dipublikasikan |
| Claude Code Setup vs find-skills | Claude Code Setup utama (resmi, baca-saja); find-skills hanya mencari |
| Graphify vs membaca berkas langsung | Graf dipakai dulu untuk navigasi; baca berkas langsung tetap boleh (tanpa `--strict`) |
| Cloudflare / Semgrep / gitleaks / Strix | Tidak bentrok: audit AI, aturan pola, rahasia git, uji serang; tahap berbeda |
| Context7 vs Modern Web Guidance | Tidak bentrok: dokumentasi library vs API web modern |

## 5. Langkah sekali-saja yang butuh User

1. Membaca laporan pemasangan dari agen (tidak perlu ACC).
2. Bila Context7 termasuk: login OAuth di browser saat `npx ctx7 setup`.
3. Bila Agent Reach termasuk: siapkan akun kedua untuk platform yang dibaca.
4. Bila Strix termasuk: kunci LLM dan Docker di mesin uji; ACC setiap run.
5. Proyek ber-UI atau yang menerbitkan tulisan: pasang/aktifkan skill blok E di Claude Design (akun claude.ai).
   Ini tugas User; agent proyek hanya mengingatkan.

## 6. Dicoret dan dilarang

| Alat | Status | Alasan |
|---|---|---|
| Matt Pocock Skills | Tidak wajib; boleh dengan alasan tercatat | 16 skill hanya bisa dipanggil manual + setup per repo; Superpowers sudah menutup fungsinya |
| Karpathy Skills | Dicoret | Prinsipnya sudah ada di inti kit (`AGENTS.md` bagian 9-10); sumber repo ganda |
| Huashu Design | Dicoret | Tumpang tindih dengan Claude Design; bukan untuk aplikasi produksi |
| Serena, Codebase Memory MCP | Dicoret | Tumpang tindih dengan Graphify |
| Thermos | Dicoret | Repo utuhnya kumpulan plugin khusus Cursor |
| Playwright MCP | Tidak wajib; boleh dengan alasan tercatat | Membaca web memakai Agent Reach |
| gstack | Dilarang | Mengedit otomatis |
| Ruflo, ai-employees | Dilarang | Otonomi terlalu tinggi, bertentangan dengan gerbang ACC/push |
| gbrain (installer resmi) | Dilarang | Agen disuruh mengikuti instruksi dari URL luar |
| Konoha, dsh-our-free-model | Dilarang | [BAHAYA], lihat `RESOURCES.md` BLOK F |

## 7. Perawatan

- Versi terpasang dicatat di session log saat pemasangan; pembaruan alat = perubahan konfigurasi agen (ACC).
- Daftar ini ditinjau saat kit naik versi atau bila sebuah alat berubah lisensi, kepemilikan, atau perilaku.
- Mengubah berkas ini (menambah/mencoret alat) hanya dengan ACC User; catat di `CHANGELOG.md`.
