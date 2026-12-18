# RESOURCES.md
# Katalog Skill, Plugin, MCP, Rules, Alat & Layanan untuk Vibe Coding
# ============================================================
# Status: KATALOG REFERENSI MURNI (Bukan Dokumen Kebijakan Wajib)
# ============================================================

Isi file ini HANYA katalog: skill, plugin, MCP, rules agen, alat pengembang, pustaka, layanan, dan situs referensi,
lengkap dengan URL dan penjelasan. Checklist, tips, konsep, istilah, dan prompt dipindah ke
folder `playbook/` (kit) sejak 24 Nov 2026 (lihat "Peta pindahan" di bawah).
Alat yang WAJIB dipasang di setiap proyek (keputusan User) TIDAK ditentukan di sini, tetapi di `ESSENTIAL_STACK.md`.

---

### [SIFAT DAN KEDUDUKAN FILE INI]
1. **Katalog, bukan kebijakan**: aturan master tetap di `AGENTS.md` (Layer 1) dan `.agents/` (Layer 2). Bila berbeda, `AGENTS.md` yang menang.
2. **Tidak ada kewajiban pemasangan**: Main Agent memilih secara selektif berdasarkan kebutuhan task, manfaat, risiko, lisensi, dan kompatibilitas.
3. **Pihak ketiga tidak tepercaya secara bawaan**: pemasangan alat baru (`npx`, `pip`, `npm`, `curl`, MCP, plugin) WAJIB persetujuan eksplisit User. Prosedur pemeriksaan: playbook AK.6.
4. **Kemandirian proyek**: menu opsi terkurasi, bukan cetak biru.
5. **Cara menambah entri**: tambahkan ke blok yang sesuai dengan format di bawah, cantumkan sumber (mis. nomor unggahan), lalu tambah baris di BLOK I/J (atau blok indeks baru) bila asalnya unggahan. Checklist/tips/konsep baru masuk playbook, bukan ke sini.

---

### PANDUAN LABEL STATUS REFERENSI
- `[STATUS: VERIFIED]` — diuji/diverifikasi secara teknis (fungsi, keamanan, lisensi), atau situs resmi yang jelas.
- `[STATUS: PARTIALLY VERIFIED]` — metadata (README, lisensi, pemilik) sudah diperiksa dari halaman publik; kode belum diaudit.
- `[STATUS: UNVERIFIED]` — dicatat sebagai ide/referensi; belum dibuka langsung atau URL belum pasti.
- `[STATUS: DEPRECATED / ARCHIVED]` — ditutup, diarsipkan, atau tidak dirawat.
- `[STATUS: REQUIRES APPROVAL]` — butuh izin User sebelum dipasang (akses sistem, jaringan, akun, atau biaya).
- `[BAHAYA]` — jangan dipasang, atau hanya dengan syarat ketat yang ditulis di entri. Ringkasan di BLOK F.

---

### PETA PINDAHAN KE PLAYBOOK (24 Nov 2026)
| Isi lama di RESOURCES.md | Sekarang di playbook |
|---|---|
| A0 Peta control plane agen | AL.4 |
| A2 Tips (butir 1 sampai 15, tabel pola Omega), A2.2 Prompt, A2.3 Multi-agen, A3 Istilah AI | AF.6, AF.7, AF.8, AF.10 |
| B1.1 Anti-slop, B1.2 44 tanda vibecoded, B1.3 17 perbaikan, B3 Checklist situs, B3.1 20 detail UX | D.7 |
| C2, C3, C3.1 checklist keamanan, C3.2 tabel 12 praktik, C4 tujuh celah, C5 prompt + DDoS, C6 urutan uji, C7 istilah | I.7, I.8, I.9, I.10, J.4 |
| D1 Launch checklist, D1.1 20 SEO checks | R.3 |
| D3 Anti over-engineering | AI.4 |
| D4 Istilah server, G Konsep sistem | L.3 |
| E5 20 ide alur n8n | E.4 |
| F Arsitektur workflow (fase 1 sampai 5), padanan 6 dokumen | AF.9, AD.3 |

---

### DAFTAR ISI
- **MULAI DI SINI**
- **BLOK A**: Skill, Rules, Plugin & MCP untuk Agen
  - 1. Skill & rules cara kerja dan kualitas kode (+ tambahan 24 Nov 2026)
  - 1.1 Skill resmi & populer (Anthropic, Vercel, komunitas)
  - 1.2 Plugin, MCP, multi-agen, memori (+ konektor 24 Nov 2026)
  - 1.3 Penghemat token & router model
- **BLOK B**: UI / UX & Frontend
  - 1. Skill desain, pustaka komponen, animasi, inspirasi
  - 2. UI/UX ke Markdown (`DESIGN.md`)
  - 3. UI / visual ke kode
- **BLOK C**: Alat keamanan & pemindaian
- **BLOK D**: Layanan, stack, deploy & alat SEO
- **BLOK E**: Alat lain (1 scraping, 2 knowledge, 3 media, 4 rekayasa balik, 5 otomasi, 6 OS, 7 antrean tinjau, 8 tambahan 24 Nov 2026: browser agen, memahami repo, klon, self-host, framework UI, belajar; 9 bahan kedua: web/scraping, pengujian, web modern, media, knowledge base, terminal)
- **BLOK F**: Daftar BAHAYA
- **BLOK G**: Di luar pengembangan software
- **BLOK H**: Matriks ringkas bahan komunitas (9 Nov 2026)
- **BLOK I**: Indeks 168 unggahan Instagram (24 Nov 2026)
- **BLOK J**: Indeks 112 unggahan Threads dan TikTok (bahan kedua, 24 Nov 2026)

# ============================================================
# MULAI DI SINI
# ============================================================

1. **Istilah**: buka `GLOSSARY.md` (alfabetis) atau playbook AF.10 dan L.3.
2. **Format entri**:
   - Baris 1: Nama + label status
   - URL resmi / repositori
   - **Apa itu**: fungsi teknis singkat
   - **Kapan dipakai** / **Catatan**: skenario, biaya, risiko, lisensi, konflik
   - Sumber: asal temuan (mis. nomor unggahan di BLOK I)
3. **`CONFLICT RISK`**: dua alat bertanda konflik jangan dipakai bersamaan.
4. **Memulai proyek baru**: alur *Analyze, Select, Safe Apply, Report* (`AGENTS.md` 1C); minta persetujuan User sebelum menambah paket eksternal.

# ============================================================
# STATUS ALAT HASIL RISET 1.5.0 (17-18 DES 2026) - MENGGANTI CATATAN LAMA BILA BERBEDA
# ============================================================

Sumber: riset web 17 Des 2026 (README, berkas hook/plugin, advisory, rilis GitHub) dan keputusan User 18 Des 2026.
Entri lama di blok lain tetap sebagai riwayat; bila bertentangan, tabel ini yang berlaku. Alat yang kini WAJIB ada di
`ESSENTIAL_STACK.md` (cara pasang dan konfigurasi aman di sana, bukan di sini).

| Alat | Status 1.5.0 | Alasan / syarat ringkas |
|---|---|---|
| Playwright CLI (microsoft/playwright-cli, Apache-2.0) | ESSENTIAL_STACK (ber-UI), utama verifikasi UI | Profil di memori bawaan; tanpa `attach`/`--persistent` |
| agent-browser (vercel-labs, Apache-2.0) | ESSENTIAL_STACK (ber-UI), cadangan | Tanpa `--cdp`/`--auto-connect` |
| Impeccable (pbakaus, Apache-2.0) | ESSENTIAL_STACK blok E, skill saja | Hook-nya jalan walau perintah model ditolak; telemetri nyala bawaan (matikan), mesin biner di `~/.impeccable/bin` |
| agamm/claude-code-owasp (MIT) | ESSENTIAL_STACK (web/backend) | Skill instruksi saja; folder `scripts/` hanya uji pengembang |
| REA (morluto/rea, MIT) | ESSENTIAL_STACK 3H (rekayasa balik aplikasi sendiri/berizin) | `setup` biasa menulis ke `~/.claude.json` untuk semua proyek; pakai `--dry-run` lalu MCP scope `local` |
| SkillSpector (NVIDIA) | ESSENTIAL_STACK, kini `--no-llm` | Tanpa `--no-llm` isi skill dikirim ke penyedia model; dependensi tetap ke OSV.dev |
| Graphify | ESSENTIAL_STACK, dipatok >= 0.9.70 | GHSA-pcc4-rvhr-2pr8; `.graphifyignore` rahasia; UNC/SMB di Windows |
| TokenEconomizer (microsoft, MIT, dibuat Okt 2026) | ESSENTIAL_STACK 3I (siap pasang, 1 ACC per proyek) | Hook tanpa PreToolUse; toolprune menulis `.claude/settings.local.json`; dukungan Claude Code 2.1.300-2.1.329 |
| codegraph | ESSENTIAL_STACK 3I | `install` menambah auto-allow `mcp__codegraph__*` dan blok CLAUDE.md; telemetri nyala; issue #3731 "Possible Supply Chain Exploit" |
| Chrome DevTools MCP (BSD-3-Clause) | ESSENTIAL_STACK 3I | Statistik pemakaian, cek update, dan CrUX nyala bawaan; matikan semua |
| Headroom | ESSENTIAL_STACK 3I, mode library saja (fitur AI produk) | Beacon nyala bawaan; `headroom_read` membaca di luar workspace (< 0.43.0); mode `wrap`/`proxy` [BAHAYA] |
| context-mode (mksglu, ELv2) [BAHAYA] | DITAHAN | `ctx_execute` menjalankan shell lewat MCP di luar pagar kit; hook fail-open |
| rtk (rtk-ai) | TIDAK DIPASANG | GHSA-7gxq-fvfc-g327 (CVE-2026-54555): hook memberi "allow" dan meloloskan perintah tersembunyi setelah awalan aman |
| claude-mem | TIDAK DIPASANG | Menyimpan keluaran alat (termasuk rahasia) ke SQLite lalu menyuntikkannya lagi; analitik nyala |
| Craft Anything (storytold) | TIDAK DIPASANG | Alpha; menjalankan build dan skrip install; plugin "overseer" komunitas menyuruh izin Allow semua |
| Cloudflare Code Mode | Rujukan desain fitur AI produk (modul 49) | Fitur Agents SDK eksperimental, bukan alat Claude Code |
| NVIDIA SkillEvaluator (Apache-2.0) + arXiv 2608.20614 | Katalog; dasar aturan 46D butir 6 | Sekitar 9% kasus skill MEMBURUKKAN hasil; nilai skill dengan/tanpa |
| Ralph Loop (ghuntley.com/ralph) [BAHAYA] | Pola, bukan alat | Loop tanpa batas yang commit dan push sendiri; kit: modul 43F butir 8 |
| walkinglabs/learn-harness-engineering (MIT) | Katalog | Kit sudah setara (TASKS, HANDOVER, perintah-cek, /tutup-sesi) |
| ZeeMaicee/project-blueprint (MIT, dibuat 17 Des 2026) | Ide diambil (penanda dokumen, kontrak scope), tidak dipasang | Repo terlalu baru |
| git-bug (GPL-3.0) | Tidak dipakai | `git bug push` mendorong ref di luar review PR; kit memakai TASKS.md |
| Dokploy | CATATAN 3 syarat (lihat BLOK D) | 21 advisory Nov 2026 termasuk 2 critical; minimal 0.31.1; `install.sh` membuat `/etc/dokploy` 0777 (belum diperbaiki) |
| GoPlusSecurity/agentguard, AgricDaniel/claude-cybersecurity | Belum diriset | Skill keamanan; bandingkan dengan owasp + security-audit sebelum dipertimbangkan |
| CodeRabbit, Taskmaster, Claude Code Router [BAHAYA], SuperClaude | Belum diriset | Pembanding alur kit; Claude Code Router = proxy jalur API yang memegang kunci (sejenis Classai Router/OmniRoute di BLOK F; modul 47 C butir 7) |
| jakubkrehel/make-interfaces-feel-better, Better Icons | Belum diriset | Skill UI; bandingkan dengan blok E |
| jury.md, MausBot, OpenMuse, floorplan, VibeWise | Katalog / tidak ditemukan | floorplan dan VibeWise tanpa repo resmi (404) |

# ============================================================
# BLOK A: SKILL, RULES, PLUGIN & MCP UNTUK AGEN
# ============================================================

**PERINGATAN KEAMANAN SUMBER PIHAK KETIGA:**
Skill, rules, MCP, dan library pihak ketiga berpotensi mengandung *prompt injection* atau kode berbahaya.
Sebelum memasang:
1. Buka repo dan periksa pemilik, tanggal pembaruan terakhir, dan lisensi resmi.
2. Baca file instruksi (`SKILL.md` / prompts) untuk memastikan tidak ada perintah tersembunyi yang membajak agen.
3. Selalu patok versi/commit tertentu (*pinned commit*), jangan gunakan tag `@latest` secara membabi buta.
4. Uji di lingkungan terisolasi (sandbox / test database) tanpa memberikan akses data produksi atau secret key.
5. AI dilarang memasang otomatis: wajib meminta persetujuan User terlebih dahulu.
6. Catat berkas `ASAL-PEMASANGAN.txt` di direktori tools tersebut setelah mendapat persetujuan User.

Catatan risiko awal yang perlu diperhatikan:
- **Caveman**: Memotong instruksi laporan wajib; dilarang saat menangani tugas berisiko tinggi.
- **FreeLLMAPI**: Proxy lokal yang menyimpan banyak kunci API; jangan dipakai dengan kunci produksi.
- **LLM Wiki**: Lisensi tidak jelas (*NOASSERTION*).
- **MiroFish**: Lisensi AGPL-3.0 dan membutuhkan LLM + Zep Cloud berbayar; bahan unggahan dikirim ke pihak ketiga.
- **Knowledge Work Plugins**: Plugin resmi Anthropic, tetapi konektor MCP-nya meminta akses ke akun layanan kerja (Slack, Notion, CRM, Jira).
- **Lisensi Tidak Sepenuhnya Bebas**: Chisel memakai FSL-1.1; skill dokumen Anthropic berlisensi *source-available* (bukan open source bebas komersial); VoiceStudio dan MiroFish berlisensi AGPL-3.0.
- **Proyek Tidak Aktif / Tutup**: Roo Code (ditutup resmi 15 Mei 2026), repositori asli GSD (diarsipkan), dan Defending Code (unmaintained).

---

### 1. Agent Skills: Cara Kerja & Kualitas Kode

- **Andrej Karpathy Skills (Karpathy Guidelines)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/multica-ai/andrej-karpathy-skills (pinned commit: `2c60614`). Catatan 24 Nov 2026: perintah pasang di README menunjuk `forrestchang/andrej-karpathy-skills` (sumber ganda). Dicoret dari `ESSENTIAL_STACK.md` karena prinsipnya sudah ada di inti kit.
  - **Apa itu**: Panduan etika coding AI berbasis 4 prinsip: (1) berpikir sebelum koding (sebut asumsi, tanya bila ragu), (2) sederhana dulu, (3) perubahan bedah minimal (sentuh hanya yang perlu), (4) terverifikasi berbasis kriteria tes yang jelas.
  - **Kapan dipakai**: Acuan mindset dasar bagi pengembang dan agen pada proyek baru.
  - **Catatan**: Berupa teks murni tanpa skrip executable.

- **Superpowers (obra)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/obra/superpowers
  - **Diperiksa 9 Nov 2026 (README, kode belum diaudit)**: MIT, ±314,7 ribu bintang, ±28 ribu fork; dibuat oleh Jesse Vincent dan Prime Radiant (ada layanan komersial). Skill (nama): brainstorming, writing-plans, executing-plans, subagent-driven-development, dispatching-parallel-agents, test-driven-development, systematic-debugging, verification-before-completion, requesting/receiving-code-review, using-git-worktrees, finishing-a-development-branch, writing-skills, using-superpowers. Skill bersifat "mandatory workflows, not suggestions" (agen dipaksa bertanya dulu, menulis spesifikasi dan rencana, lalu mengerjakan lewat subagen; bisa bekerja otonom beberapa jam).
  - `PERHATIAN (diperiksa 9 Nov 2026)`: (1) memasang hook `SessionStart` yang menyuntikkan skill bootstrap `using-superpowers` dan membawa manifes plugin per harness: di proyek yang melarang mengubah hook/pengaturan agen tanpa ACC (mis. Databeat `AGENTS.md` D7) butuh ACC; isi folder `hooks` dan `skills` belum dibaca. (2) Ada telemetri "visual companion": logo dimuat dari situs mereka dan menyertakan versi Superpowers (tanpa detail proyek); matikan dengan `SUPERPOWERS_DISABLE_TELEMETRY` (opt-out Claude Code `DISABLE_TELEMETRY` dan `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` juga dipatuhi). (3) Untuk OpenCode README menyuruh agen mengambil dan mengikuti instruksi dari URL mentah GitHub; untuk Grok ada flag `--trust`. (4) Otonomi berjam-jam dan alur "paksa" bisa bertabrakan dengan gerbang persetujuan kit (`AGENTS.md` 11, 12); alur worktree dan TDD-nya sejalan dengan kit (32, 33, 23).
  - **Apa itu**: Kerangka alur kerja lengkap untuk agen: brainstorming, menyusun rencana sebelum menulis kode, TDD (tes dulu), debugging sistematis, dan code review. Pasang (menurut README, diperiksa 9 Nov 2026): `/plugin install superpowers@claude-plugins-official`, atau `/plugin marketplace add obra/superpowers-marketplace` lalu `/plugin install superpowers@superpowers-marketplace`; cara `npx skills add obra/superpowers` yang tertulis sebelumnya tidak tampak di README, jadi jangan dipakai sebelum dikonfirmasi.
  - **Kapan dipakai**: Proyek yang belum memiliki alur kerja pengujian terstruktur.
  - `CONFLICT RISK`: Jangan digabung dengan Caveman (Superpowers meminta rencana panjang, Caveman memaksakan jawaban super pendek).

- **Agent Skills (Addy Osmani)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/addyosmani/agent-skills
  - **Apa itu**: 25 skill alur kerja senior engineer: 24 skill per tahap (spesifikasi, rencana, ngoding, tes, rilis) plus 1 skill pengatur. Lisensi MIT.
  - **Kapan dipakai**: Standar engineering modular untuk proyek berbasis TypeScript/JavaScript.

- **Matt Pocock Skills** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/mattpocock/skills
  - **Apa itu**: Skill engineering dari Matt Pocock: TDD, implementasi, penulisan spesifikasi, pemecahan tiket task, code review, dan serah terima. Lisensi MIT.

- **Ponytail** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/DietrichGebert/ponytail
  - **Apa itu**: Aturan instruksi agar agen menulis kode seminimal mungkin dan memaksimalkan penggunaan ulang kode yang sudah ada (*"kode terbaik adalah kode yang tidak pernah ditulis"*). Lisensi MIT.
  - **Kapan dipakai**: Bila AI cenderung menghasilkan kode berlebihan atau mengulang fungsi yang ada.

- **Anti-Slop (miqdadbadjuber)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/miqdadbadjuber/anti-slop
  - **Apa itu**: Aturan filter untuk mencegah AI menghasilkan teks klise, pola kode malas, dan tampilan generik. Berisi 40 aturan (R-01 s/d R-40; diperiksa 9 Nov 2026, klaim lama "38" sudah usang) untuk UI, teks, dan kode; MIT, ±8,7 ribu bintang. Dipasang via `npx antislop-ai` (benar; paket npm bernama "antislop" BUKAN proyek ini). `PERINGATAN`: installer menulis ke folder home dan pengaturan, dan `--update` menimpa berkas.
  - **Kapan dipakai**: Panduan evaluasi agar kode dan teks tetap padat. Bukan panduan gaya visual wajib; arah visual tetap merujuk ke `DESIGN_SYSTEM.md` proyek.

- **Caveman** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/juliusbrussee/caveman
  - **Apa itu**: Memaksa jawaban agen menjadi sangat ringkas guna menghemat token hingga 75%.
  - `CONFLICT RISK`: DILARANG diaktifkan saat agen menangani tugas berisiko tinggi (HIGH / CRITICAL) karena Caveman memotong laporan wajib *Report First*.

- **I Have ADHD** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/ayghri/i-have-adhd | Pasang (INSTALL.md, 24 Nov 2026): `claude plugin marketplace add ayghri/i-have-adhd` lalu `claude plugin install i-have-adhd@i-have-adhd`; selalu-aktif lewat hook `SessionStart` hanya bila berkas penanda `~/.claude/.i-have-adhd-always` dibuat. Antigravity: `agy plugin install https://github.com/ayghri/i-have-adhd`.
  - **Apa itu**: Memformat respons agen agar langsung ke inti persoalan, langkah bernomor, dan ditutup satu tindakan berikutnya tanpa basa-basi. Lisensi MIT.

- **Graphify / Code Graph** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/Graphify-Labs/graphify | Apache-2.0/MIT | Pasang (README, 24 Nov 2026): `uv tool install graphifyy` lalu `graphify install` (proyek: `--project`); Antigravity `graphify antigravity install`. Graf dibangun lewat `/graphify .` atau CLI; `graphify hook install` memasang git hook pembangun ulang graf. Hook Claude Code-nya mengarahkan agen ke graf sebelum Read/Grep; `--strict` bisa menolak Read/Grep (dilarang di kit).
  - **Apa itu**: Mengubah codebase, dokumen, dan skema menjadi graf pengetahuan (*knowledge graph*) relasi fungsi untuk navigasi dependensi hemat token.
  - `CONFLICT RISK`: Jangan menyuruh AI membaca seluruh folder secara manual jika Graphify aktif.

- **Codebase Memory MCP** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/DeusData/codebase-memory-mcp
  - **Apa itu**: Server MCP lokal yang memetakan repositori ke graf pengetahuan di laptop pengembang sendiri.
  - `CONFLICT RISK`: Jangan dipasang bersamaan dengan Graphify (fungsi tumpang tindih).

- **Graft (Context Layer)** `[STATUS: DEPRECATED / ARCHIVED]`
  - **Catatan Status**: Repositori asal (`trailhq/Graft`) telah dihapus atau dijadikan privat di GitHub. Dilarang memasang dari salinan (*fork*) perorangan yang tidak jelas keamanannya.

- **Agency Agents** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/msitarzewski/agency-agents | App: https://github.com/msitarzewski/agency-agents-app
  - **Apa itu**: Koleksi persona agen siap pakai untuk riset, copywriting, dan spesialisasi domain. Lisensi MIT.

- **Chisel** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/chisel-sh/chisel | https://chisel.build
  - **Apa itu**: Otak proyek lokal berbasis Rust yang melacak spesifikasi dan status fitur agar agen tidak menulis ulang kode yang sudah ada. Lisensi FSL-1.1.

- **Archify & Diagram Design** `[STATUS: PARTIALLY VERIFIED]`
  - Archify: https://github.com/tt-a1i/archify | Diagram Design: https://github.com/cathrynlavery/diagram-design
  - **Apa itu**: Skill untuk menghasilkan diagram arsitektur interaktif dan flowchart visual editorial (HTML/SVG).

- **Anatomy** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/wheresryan22/anatomy
  - **Apa itu**: Skill untuk mengilustrasikan konsep teknis secara isometrik interaktif (SVG/WebGL).

- **Humanizer** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/blader/humanizer
  - **Apa itu**: Menulis ulang teks bernada kaku/AI (26 pola klise) agar terdengar alami bagi pembaca manusia.

#### Tambahan 24 Nov 2026 (unggahan komunitas; metadata dari halaman publik dan hasil pencarian, kode belum diaudit)
*Semua entri di bawah paling tinggi `PARTIALLY VERIFIED`. Sebelum dipasang ikuti playbook AK.6 (baca SKILL.md mentah, pindai, patok versi, ACC User).*

- **Claude Code Setup (Anthropic, plugin resmi)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://claude.com/plugins/claude-code-setup | Pasang: `/plugin install claude-code-setup@claude-plugins-official`
  - **Apa itu**: Plugin resmi Anthropic berisi satu skill baca-saja yang memindai codebase lalu merekomendasikan otomasi Claude Code yang paling berguna per kategori: server MCP, skill, hook, subagen, dan slash command (1 sampai 2 rekomendasi per kategori).
  - **Kapan dipakai**: Saat menyiapkan proyek baru atau proyek lama yang belum pernah dirapikan konfigurasinya. Tanya: "recommend automations for this project". Hasilnya usulan; penerapan tetap lewat ACC (`AGENTS.md` 14B).
  - Sumber: IG #25, #52

- **Task Observer / "One Skill to Rule Them All" (rebelytics)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/rebelytics/one-skill-to-rule-them-all | Lisensi CC BY 4.0 | Pasang: `npx skills add rebelytics/one-skill-to-rule-them-all --skill task-observer` atau `/plugin marketplace add rebelytics/one-skill-to-rule-them-all` lalu `/plugin install task-observer@one-skill-to-rule-them-all`
  - **Apa itu**: Meta-skill yang ikut berjalan selama sesi kerja, mencatat koreksi pengguna, keputusan, dan alur berulang, lalu mengusulkan perbaikan skill atau kandidat skill baru beserta buktinya. Tidak mengubah skill sebelum disetujui.
  - **Catatan**: Menulis berkas log observasi ke workspace dan menyarankan baris aktivasi di `CLAUDE.md`; mengubah `CLAUDE.md`/`AGENTS.md` butuh ACC. Tumpang tindih dengan memori platform; pakai satu saja.
  - Sumber: IG #25

- **tstack (Theo / t3dotgg)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/t3dotgg/tstack | MIT | Pasang: salin `tstack/skills/*` ke `~/.claude/skills/`
  - **Apa itu**: 9 skill harian untuk alur pull request: full-send, full-stop, council, sol-loop, file-pr, takeover, babysit-pr, modernize, leaving-pr-comments. Butuh `gh` yang sudah login dan python3.
  - **Catatan**: `full-send` dan `takeover` memberi agen otonomi tinggi atas PR; di kit ini agen DILARANG membuat/merge PR via CLI dan push hanya setelah User mengetik "push" (`AGENTS.md` 32 sampai 36). Hanya untuk dibaca sebagai referensi alur, kecuali aturan proyek mengizinkan.
  - Sumber: IG #132

- **stop-slop (Hardik Pandya)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/hardikpandya/stop-slop | MIT | Pasang: `npx skills add https://github.com/hardikpandya/stop-slop --skill stop-slop`
  - **Apa itu**: Skill penulisan (bukan UI) yang membuang pola tulisan AI: frasa pengisi, struktur klise, ritme seragam. Isi: `SKILL.md` + daftar frasa, daftar struktur, contoh sebelum-sesudah. Murni Markdown.
  - `CONFLICT RISK`: Pilih satu antara stop-slop, no-ai-slop, avoid-ai-writing, dan Humanizer; aturannya tumpang tindih.
  - Sumber: IG #87

- **No AI Slop (Peter Yang)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/petergyang/no-ai-slop | Pasang: `npx skills add petergyang/no-ai-slop --skill no-ai-slop --global --yes`
  - **Apa itu**: Skill penulisan yang menghapus 20+ pola "slop", menjaga suara penulis, dan mencantumkan apa yang diubah. Mode deteksi: `/no-ai-slop is this slop? (teks)` hanya mengutip pola yang ditemukan.
  - Sumber: IG #87

- **Avoid AI Writing (Conor Bronsdon)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/conorbronsdon/avoid-ai-writing | MIT | Pasang: `npx skills add conorbronsdon/avoid-ai-writing --skill avoid-ai-writing --agent claude-code` atau `/plugin marketplace add conorbronsdon/avoid-ai-writing`
  - **Apa itu**: Skill audit dan tulis ulang untuk membuang pola tulisan AI (21 kategori pola, tabel 43 pengganti kata), plus detektor deterministik terpisah. Murni instruksi; pemindai ClawScan dan Snyk tidak menemukan masalah. Pembuatnya menegaskan ini alat mutu tulisan, bukan bukti seseorang curang.
  - Sumber: IG #87

- **last30days (mvanhorn)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/mvanhorn/last30days-skill | MIT | Pasang: `npx skills add mvanhorn/last30days-skill -g`
  - **Apa itu**: Skill riset tren 30 hari terakhir dari Reddit, X, YouTube, Hacker News, dan Polymarket, dinilai dari upvote, like, dan odds, lalu dirangkum jadi brief bersumber. Jalan di Claude Code, Codex, Cursor.
  - **Catatan**: Mengambil data dari situs luar; beberapa sumber butuh kunci API. Hasil riset adalah bahan, bukan fakta terverifikasi.
  - Sumber: IG #138, #151

- **Duel Skill (Jakeschincariol)** `[STATUS: UNVERIFIED]`
  - URL (dari unggahan): https://github.com/Jakeschincariol/duel-skill | MIT (menurut unggahan)
  - **Apa itu**: Mempertemukan dua model (mis. Claude dan ChatGPT) untuk berdebat atas satu keputusan sebelum dipilih. Penulis yang sama dengan Arena dan Founder Skill. Konsumsi token tinggi.
  - Sumber: IG #76

- **Scientific Agent Skills (K-Dense AI)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/K-Dense-AI/scientific-agent-skills
  - **Apa itu**: 177 skill yang menjadikan agen asisten riset ilmiah (literatur, analisis data, bioinformatika). Di luar kebutuhan proyek aplikasi biasa.
  - Sumber: IG #153

- **Awesome Harness Engineering (ai-boost)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/ai-boost/awesome-harness-engineering
  - **Apa itu**: Daftar kurasi bahan "harness engineering": cara membangun lingkungan agen (sandbox, alat, loop, evals) agar kerja stabil. Bahan bacaan, bukan alat terpasang.
  - Sumber: IG #153

- **Vibe coding prompt template (KhazP)** `[STATUS: UNVERIFIED]`
  - URL: belum ditemukan (nama repo terlihat sebagian di video).
  - **Apa itu**: Repo template prompt + skill agen untuk membuat PRD dan alur kerja vibe coding (rilis v3.2.0 terlihat di video). Kit ini sudah punya alur PRD sendiri.
  - Sumber: IG #117

#### Tambahan 24 Nov 2026, bahan kedua (Threads/TikTok; label sumber "B2-#n" merujuk BLOK J)
*Kecuali disebut lain, entri berikut `[STATUS: UNVERIFIED]`: nama dan URL diambil dari teks/gambar unggahan, repo belum dibuka. Sebelum dipasang ikuti playbook AK.6.*

- **gstack (Garry Tan)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/garrytan/gstack | butuh Claude Code, Git, Bun
  - **Apa itu**: Paket sekitar 20 skill yang menjadikan Claude Code "tim engineering virtual": `/office-hours`, `/plan-ceo-review`, `/plan-eng-review`, `/review`, `/ship`, `/qa`, `/browse`, `/cso` (audit keamanan), `/retro`, dan skill pengaman `careful/freeze/guard`.
  - **Catatan risiko**: instruksi pasangnya menyuruh menambah bagian ke `CLAUDE.md` yang melarang memakai alat browser lain dan memasang cek pembaruan otomatis tiap sesi; `/ship` dan `/land-and-deploy` memberi agen otonomi rilis yang bertentangan dengan gerbang push kit (`AGENTS.md` 32 sampai 36). Bila dipakai: tanpa mengubah `CLAUDE.md` otomatis, patok versi, matikan auto-update.
  - Sumber: B2-#110
- **Everything Claude Code / ECC (affaan-m)**: https://github.com/affaan-m/ECC, situs ecc.tools. Paket besar agen, skill, command, hook, memori, dan pemindai keamanan dari pemenang hackathon Anthropic (unggahan menyebut 68 agen/292 skill/94 command atau 181 skill/47 subagen/79 command). Sangat besar: menabrak aturan kit dan memakan konteks; ambil bagian yang perlu saja. Sumber: B2-#102, #107.
- **VoltAgent awesome-agent-skills**: https://github.com/VoltAgent/awesome-agent-skills. Daftar 1.000+ skill agen dari tim resmi dan komunitas (Claude Code, Codex, Cursor). Daftar bacaan, bukan untuk dipasang semua. Sumber: B2-#8.
- **SANITY anti-hallucination skill (verycoolapps)**: https://github.com/verycoolapps/sanity-anti-hallucination-skill. Skill "protokol anti-halusinasi" untuk Claude Code. Kit sudah punya aturan bukti (`AGENTS.md` 22B dst.); pakai hanya bila tidak bentrok. Sumber: B2-#52.
- **Wondel.ai Agent Skills** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/wondelai/skills (skills.wondel.ai). Sekitar 62 skill berbasis kerangka dari buku laris (Inspired, Lean UX, Continuous Discovery, Hooked, Refactoring UI, dll.) untuk produk, UX, marketing, sales, engineering; juga tersedia sebagai plugin. Jumlah di unggahan (65) berbeda. Sumber: B2-#71.
- **Jakub Krehel skills**: `npx skills add jakubkrehel/skills` (https://jakub.kr/skills). Skill pemoles detail antarmuka web: animasi, aksesibilitas, tipografi. Sumber: B2-#95.
- **Skill Recorder (Microsoft)**: https://github.com/microsoft/skill-recorder. MIT. Rekam sekali cara mengerjakan tugas di layar, diubah jadi skill yang bisa diulang agen (utama macOS, Windows 11 didukung). Rekaman layar bisa memuat data rahasia; periksa hasilnya. Sumber: B2-#100.
- **book-to-skill (virgiliojr94)**: https://github.com/virgiliojr94/book-to-skill. Mengubah buku/PDF panjang menjadi skill berbab agar agen membuka bab yang relevan saja. Perhatikan hak cipta buku. Sumber: B2-#108.
- **Android Skills (resmi Android)**: https://github.com/android/skills. Apache-2.0. Instruksi modular agar agen mengikuti praktik terbaik Android; dipasang sebagai plugin Claude Code atau Android CLI. Sumber: B2-#96.
- **GreenWizard (template KMP/Android)**: https://kmp.libstudio.my.id. Template Kotlin Multiplatform/Compose dengan `agents.md` dan skill siap pakai. Sumber: B2-#73.
- **claude-howto (luongnv89)**: https://github.com/luongnv89/claude-howto. MIT. Panduan belajar Claude Code dari dasar sampai agen, dengan templat. Sumber: B2-#89.
- **SOUL.md** (https://soul.md): konsep berkas "identitas/kepribadian" agen di samping `AGENTS.md`. Kit tidak memakai persona agen; dicatat sebagai referensi. Sumber: B2-#34, #48.
- **Skill akademik Indonesia**: lihat BLOK G (proposal-skripsi-skill, indonesian-academic-writing, MenulisCep4t).
- **Daftar populer per 9 Jun 2026 (skills.sh, jumlah pemasangan)**: find-skills 1,9 juta (`npx skills add vercel-labs/skills@find-skills`), frontend-design 521 ribu (`anthropics/skills@frontend-design`), agent-browser 432 ribu (`vercel-labs/agent-browser@agent-browser`), remotion-best-practices 359 ribu (`remotion-dev/skills@remotion-best-practices`), skill-creator 260 ribu (`anthropics/skills@skill-creator`), superpowers 211 ribu (`obra/superpowers`), pptx 139 ribu, just-scrape 134 ribu (`scrapegraphai/just-scrape@just-scrape`), marketingskills 132 ribu (`coreyhaines31/marketingskills`), canvas-design 70 ribu. Popularitas bukan bukti aman. Sumber: B2-#83.
- **Tier list komunitas**: unggahan menaruh HyperFrames, Skill Creator, Superpowers, UI UX Pro Max di peringkat teratas; Caveman, Humanizer, Frontend Design "kuat"; Slack GIF, Algorithmic Art "kebanyakan hype". Opini satu orang. Sumber: B2-#99, #106, #110, #112.

---

### 1.1 Skill Resmi & Populer (Anthropic & Vercel)

- **Skill Creator (Anthropic)** `[STATUS: VERIFIED]`
  - URL: https://github.com/anthropics/skills/tree/main/skills/skill-creator
  - **Apa itu**: Skill resmi untuk menyusun skill baru dengan format standar `SKILL.md` (nama, pemicu, instruksi bernomor, batasan, contoh). Pasang: `npx skills add anthropics/skills@skill-creator`.

- **Frontend Design (Anthropic)** `[STATUS: VERIFIED]`
  - URL: https://github.com/anthropics/skills/tree/main/skills/frontend-design
  - **Apa itu**: Membantu agen mendesain tampilan web yang berkarakter, memilih tipografi yang tepat, dan menghindari template bawaan generik.

- **Canvas Design, PPTX, DOCX, XLSX (Anthropic)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/anthropics/skills
  - **Apa itu**: Koleksi skill resmi untuk membuat dan mengedit dokumen Word, presentasi PowerPoint, spreadsheet Excel, dan ilustrasi poster. Lisensi *source-available* (bukan open source bebas komersial).

- **Find Skills (Vercel Labs)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/vercel-labs/skills
  - **Apa itu**: CLI untuk mencari skill di direktori eksternal.
  - `PERINGATAN`: Boleh digunakan HANYA untuk mencari dan menampilkan daftar; pemasangan skill tetap memerlukan persetujuan User.

- **Agent Browser (Vercel Labs)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/vercel-labs/agent-browser
  - **Apa itu**: Memberikan agen kemampuan menjelajah web nyata, mengisi form, dan mengambil data.
  - `PERINGATAN`: Wajib dijalankan pada sesi/profil terpisah tanpa login data pribadi.

- **Just Scrape (ScrapeGraphAI)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/ScrapeGraphAI/just-scrape
  - **Apa itu**: CLI + skill scraping dari ScrapeGraphAI. Memerlukan API key ScrapeGraph berbayar.

- **Remotion & HyperFrames** `[STATUS: PARTIALLY VERIFIED]`
  - Remotion: https://github.com/remotion-dev/skills | HyperFrames: https://github.com/heygen-com/hyperframes
  - **Apa itu**: Menghasilkan video MP4 dan animasi grafis terprogram dari kode React atau HTML/CSS. Render lokal menggunakan headless Chrome dan FFmpeg.

- **Marketing Skills** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/coreyhaines31/marketingskills
  - **Apa itu**: ±50 skill marketing, copywriting, audit SEO teknis, dan optimasi konversi (CRO).

- **Antigravity Awesome Skills** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/sickn33/antigravity-awesome-skills
  - **Apa itu**: Katalog skill kurasi komunitas untuk Google Antigravity dan lingkungan AI coding lainnya.

- **Claudemy** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/assafkip/claudemy
  - **Apa itu**: Skill edukatif untuk merangkum topik teknis menjadi format audio-kursus ringkas (±2 menit).

#### Tambahan 9 Nov 2026 (dari unggahan komunitas; halaman publiknya sudah diperiksa)
*Catatan verifikasi: pada 9 Nov 2026 halaman GitHub tiap entri dibaca lewat pembaca web (README, lisensi, bintang). Kode internal TIDAK diaudit, berkas SKILL.md mentah belum dibaca (jadi pemeriksaan "isi skill" belum tuntas), dan tanggal komit terakhir tidak tampil. Karena itu paling tinggi `PARTIALLY VERIFIED`. Jangan dipasang tanpa usulan lengkap dan ACC User (`AGENTS.md` 14B); pindai dulu dengan SkillSpector (BLOK C).*

- **unslop (heydamir)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/heydamir/unslop | Lisensi: CC BY 4.0 (bukan lisensi perangkat lunak biasa; ada kewajiban atribusi) | ±12,2 ribu bintang
  - **Apa itu**: Skill untuk Claude Code dan Codex yang mengubah antarmuka "terlihat buatan AI" menjadi antarmuka berkarakter. Prosesnya: temukan dulu "slop" (gradasi ungu, glow, label emoji, teks berteriak, spasi tidak rata), tentukan arah dari produk, lalu perbaiki layar tahap demi tahap seperti tinjauan redline desainer. Pasang manual (clone lalu salin folder skill ke folder skills). Ada opsi MCP generator gambar berbayar yang meminta konfirmasi.
  - `PERINGATAN`: Mengambil rekaman situs hidup / video cerita butuh Playwright + Chromium dan ffmpeg. Proyek yang mewajibkan satu pembungkus Chrome headless (mis. Databeat: `AGENTS.md` 26, D6, D7) tidak boleh memakai bagian itu.
  - **Perbandingan dengan Anti-Slop**: Anti-Slop = daftar aturan evaluasi; unslop = PROSES audit lalu perbaikan bertahap. Pertahankan Anti-Slop sebagai pegangan evaluasi (terintegrasi dengan `DESIGN_SYSTEM.md`); unslop opsional, dan jangan dipasang bersamaan dengan skill anti-slop lain (aturan bentrok, konteks membengkak).

- **replica (albertirgi)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/albertirgi/replica | MIT | ±95 bintang
  - **Apa itu**: Skill untuk membangun ulang UI dari referensi (situs, tangkapan layar, rekaman layar) lalu memberi SKOR kemiripan (layout, gaya, piksel, animasi); agen disuruh memperbaiki sampai lolos. Klaim unggahan sesuai README. Pasang: `npx skills add albertirgi/replica`, lalu `npm install` di folder skill. Butuh Playwright dan ffmpeg.
  - `PERINGATAN`: Ada opsi `auth.json` yang memakai sesi login; jangan dipakai dengan akun nyata. Otomasi browser harus mengikuti aturan verifikasi visual proyek (profil sekali-pakai, tanpa tag analitik).

- **Superior Skills (KodekaTeam)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/KodekaTeam/superior-skills | MIT | ±51 bintang
  - **Apa itu**: Paket skill untuk UI, penulisan (copy), dan peninjauan kode; README menyatakan tanpa MCP dan tanpa hook. Bawaannya menulis catatan ke `docs/implementation-timeline/`.
  - **Perbandingan**: Kewajiban dokumentasi dan larangan menebak sudah diatur lebih tegas di `AGENTS.md` (29, 30, 39). Catatan otomatis ke folder baru bisa menambah berkas dokumen tak terdaftar (bertentangan dengan aturan satu sumber, `AGENTS.md` 28 dan 29). Isi folder `scripts/` belum dibaca. Pakai sebagai bahan bacaan saja.

- **Konoha (andycungkrinx91)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/andycungkrinx91/konoha | MIT | ±66 bintang
  - [BAHAYA] **JANGAN DIPASANG.** Ini BUKAN skill anti-halusinasi seperti klaim unggahan; klaim "mengurangi halusinasi Gemini" tidak terlihat di halaman. Isinya orkestrasi multi-agen berbasis MCP. Bendera bahaya dari README: `init` menulis konfigurasi global banyak klien AI, memasang alat lain lewat skrip quick-install, paket `@latest` tidak dipatok, ada jalur eksekusi perintah shell lewat Telegram, fitur pentest ofensif, dan klaim sertifikasi tanpa bukti. Melanggar `AGENTS.md` 14, 19B, dan 19C.
  - **Laporan pengguna (B2-#41)**: setelah dipasang, Konoha menghapus folder `agents/` dan `conversations/` Antigravity (riwayat percakapan hilang), menimpa `settings.json`, dan memasang hook penolak perintah.

- **RYUX Design Intelligence (ryuxdsgn)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/ryuxdsgn/design-intelligence | MIT | ±131 bintang | tahap early access
  - **Apa itu**: Skill + CLI pemindai agar agen memahami konteks produk, mengambil keputusan desain yang disengaja, dan menilai hasilnya. Pasang: `npx @ryuxdsgn/design-intelligence` atau `npx skills add`. Catatan penyedia unggahan: hasil bagus butuh konteks dan arah desain yang jelas; sebutkan situs referensi.
  - `PERINGATAN`: Opsi `--hook` mengubah konfigurasi Claude Code (di Databeat butuh ACC, `AGENTS.md` D7). Angka benchmark disusun sepihak oleh pembuatnya.

- **UI UX Pro Max** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill | MIT (README dibaca 24 Nov 2026). Pasang Claude Code: `/plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill` lalu `/plugin install ui-ux-pro-max@ui-ux-pro-max-skill`, atau `npx ui-ux-pro-max-cli init --ai claude`; Antigravity `uipro init --ai antigravity`. Aktif otomatis saat ada pekerjaan UI/UX (Skill Mode). Skrip pencarian butuh Python 3 (pustaka standar, tanpa akses jaringan). Termasuk `ESSENTIAL_STACK.md` blok E.
  - **Resep komentar (pengalaman satu orang, tidak diuji)**: (1) UI dari nol = UI UX Pro Max + Taste Skills digabung; (2) UI sudah ada = perbaiki dengan Impeccable; (3) keduanya digabung dengan Superpowers. Katalog sudah memuat Impeccable, Taste Skill, dan Superpowers dan memberi peringatan bentrok antar-skill: pertahankan entri itu. Menumpuk banyak skill = konteks boros dan aturan bentrok; saran: satu skill per kategori, uji satu per satu.

- **Spec Kit (GitHub)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/github/spec-kit | MIT | ±148,8 ribu bintang (klaim unggahan ±147 ribu sesuai)
  - **Apa itu**: Perangkat dari GitHub agar agen bekerja berbasis spesifikasi lebih dulu. Pasang: `uv tool install specify-cli`. Ada hook/ekstensi komunitas yang tidak diaudit; telemetri tidak terlihat.
  - **Perbandingan**: Alur "spesifikasi dulu" sudah dilaksanakan kit ini lewat Sprint 0 dan tujuh dokumen inti (`AGENTS.md` 29, 43B C). Spec Kit menambah penyusunan kerangka otomatis, tetapi memakainya berisiko membuat dua sumber kebenaran status (dilarang `AGENTS.md` 29 D). Pertahankan alur kit; Spec Kit hanya untuk dicoba di proyek baru tanpa menggantikan `TASKS.md`.

---

### 1.2 Plugin, Model Context Protocol (MCP) & Multi-Agent

> **Aturan Umum Pemasangan MCP:**
> 1. Gunakan versi yang dipatok (*pinned version*), hindari `@latest`.
> 2. Kunci rahasia/token tidak boleh ditulis mentah di repositori.
> 3. Berikan hak akses seminimal mungkin (*least privilege*), utamakan mode baca-saja (*read-only*).
> 4. Pemasangan MCP WAJIB melalui persetujuan User.

- **GitHub MCP (Resmi GitHub)** `[STATUS: VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/github/github-mcp-server
  - **Apa itu**: Memberi agen akses membaca/menulis repositori, issue, dan Pull Request langsung di GitHub.
  - `PERINGATAN`: Memerlukan GitHub Personal Access Token (PAT). Batasi token hanya pada hak baca-saja. Dilarang memberi izin agen untuk push atau merge otomatis ke default branch.

- **Playwright MCP (Resmi Microsoft)** `[STATUS: VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/microsoft/playwright-mcp
  - **Apa itu**: Mengendalikan browser headless sungguhan untuk pengujian alur antarmuka dan interaksi UI.
  - `PERINGATAN`: Wajib dijalankan dengan profil browser terisolasi sekali-pakai (*ephemeral*) dan halaman uji bersih dari tag analitik produksi.

- **Context7 (Upstash)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/upstash/context7 | Server: https://mcp.context7.com/mcp
  - **Apa itu**: Mengambil dokumentasi pustaka (*library docs*) yang persis sesuai versi rilis sehingga agen tidak berhalusinasi menggunakan API usang. Mode baca-saja, risiko rendah.

- **Sentry MCP & Notion MCP** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - Sentry MCP: https://github.com/getsentry/toolkit | Notion MCP: https://github.com/makenotion/notion-mcp-server
  - **Apa itu**: Membaca error runtime nyata dari Sentry atau dokumen spesifikasi tim dari Notion. Berguna HANYA jika proyek telah menggunakan layanan tersebut.

- **Chrome DevTools MCP (Google)** `[STATUS: VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/ChromeDevTools/chrome-devtools-mcp
  - **Apa itu**: Menghubungkan agen ke Chrome DevTools untuk inspeksi console error, network payload, screenshot, dan metrik performa secara visual.
  - `PERINGATAN (diverifikasi dari README, 9 Nov 2026)`: Apache-2.0, ±55 ribu bintang. Meluncurkan browser sendiri secara bawaan, tetapi README memuat panduan menyambung ke Chrome yang sedang berjalan; ada opsi `--isolated` dan direktori data persisten (profil bawaan tidak jelas). Telemetri statistik penggunaan AKTIF bawaan (matikan: `--no-usage-statistics` atau env `CHROME_DEVTOOLS_MCP_NO_USAGE_STATISTICS`); pengecekan pembaruan ke npm juga bawaan; alat performa bisa mengirim URL ke Google CrUX (matikan: `--no-performance-crux`). README sendiri memperingatkan bahwa isi browser terbuka bagi klien MCP. Bentrok dengan aturan verifikasi visual headless bila proyek mewajibkan SATU pembungkus Chrome (profil sekali-pakai, tanpa tag analitik, tanpa menempel ke sesi yang berjalan; contoh: Databeat `AGENTS.md` 26, D6, D7, yang sengaja TIDAK memakai Chrome DevTools MCP dan Playwright MCP, keputusan 18 dan 27 Okt 2026). Memakainya di proyek seperti itu berarti mengubah `AGENTS.md` (butuh ACC User + analisis risiko).

- **Knowledge Work Plugins (Anthropic)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/anthropics/knowledge-work-plugins (pinned commit: `02ffa99`)
  - **Apa itu**: Plugin resmi untuk tugas non-coding (produktivitas, riset, customer support, legal). Konektor ke layanan luar (Slack, Notion, Jira) memerlukan kredensial akun.

- **Supabase Plugin & Vercel Plugin** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - Supabase Plugin: https://github.com/supabase-community/supabase-plugin
  - Vercel Plugin: https://github.com/vercel/vercel-plugin
  - **Apa itu**: Integrasi terminal untuk manajemen database Supabase (SQL, migrasi) dan deployment Vercel. Dilarang menjalankan operasi ke database produksi atau production deploy tanpa izin User.

- **oh-my-claudecode** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/Yeachan-Heo/oh-my-claudecode
  - **Apa itu**: Mengatur multi-agent spesialis lokal. Hati-hati: terlalu banyak sub-agent menghabiskan kuota token secara drastis.

- **Paperclip & Munder Difflin** `[STATUS: PARTIALLY VERIFIED]`
  - Paperclip: https://github.com/paperclipai/paperclip | Munder Difflin: https://github.com/HarnessMD/munder-difflin
  - **Apa itu**: Aplikasi manajemen dan monitoring beberapa agen AI sekaligus untuk memantau tugas, token, dan biaya komputasi.

- **Arena Skill & Court of Claude** `[STATUS: PARTIALLY VERIFIED]`
  - Arena: https://github.com/Jakeschincariol/arena-skill | Court: https://github.com/alexyc9381/court-skill
  - **Apa itu**: Pola evaluasi multi-agen (kompetisi atau perdebatan jaksa-pembela-hakim) untuk menguji ide arsitektur kritis. `Konsumsi token sangat tinggi`.

- **MiroFish** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/666ghj/MiroFish (pinned commit: `7657031`)
  - **Apa itu**: Mesin simulasi prediksi berbasis multi-agen untuk mengeksplorasi skenario sosial/bisnis. Lisensi AGPL-3.0, membutuhkan LLM berbayar dan Zep Cloud.

- **figma-console-mcp (southleft)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/southleft/figma-console-mcp | MIT | ±3,2 ribu bintang | v1.46.0 (±29 Okt 2026, dari changelog) | dijalankan via `npx`; menulis `~/.figma-console-mcp` dan konfigurasi MCP.
  - **Apa itu**: MCP untuk Figma. Resep unggahan: (1) pasang MCP ini; (2) minta agen mengimplementasikan desain Figma menjadi satu berkas HTML interaktif, memverifikasi dengan otomasi browser (agent-browser.dev) dan memperbaiki sampai identik; (3) menerbitkan HTML ke layanan pratinjau publik (ht-ml.app).
  - `PERINGATAN` (dari README): token Figma disimpan teks biasa di berkas konfigurasi; mode Cloud mengirim token dan data ke southleft.com; tool `figma_execute` menjalankan kode bebas; port WebSocket bisa mengikat 0.0.0.0; ada riwayat bug keamanan token. Halaman README (±24 ribu karakter) belum terbaca penuh. Langkah 3 resep mengunggah ke layanan luar yang publik dan bisa terindeks: wajib penjelasan layanan, data yang dikirim, dan ACC User (`AGENTS.md` 19C "Komunikasi Eksternal"); jangan untuk desain/data klien yang rahasia.

- **Memori & kesinambungan sesi: claude-mem, context-mode, beads** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - **claude-mem** (thedotmack/claude-mem): Apache-2.0, ±115 ribu bintang (klaim ±112 ribu mendekati). Ingatan lewat hook + ringkasan AI; menulis `~/.claude-mem`, mengubah PATH, memasang hook. [BAHAYA] Bendera: `curl | bash` untuk komponen OpenClaw, telemetri anonim AKTIF bawaan, login email dan uji coba butuh kartu, sinkronisasi cloud opsional ke cmem.ai, promosi token kripto CMEM, dan README menyuruh AI memasang sendiri. Saran: jangan dipakai.
  - **context-mode** (https://github.com/mksglu/context-mode): lisensi Elastic 2.0 (source-available, BUKAN open source OSI; periksa syarat pemakaian), ±33,7 ribu bintang. Indeks SQLite lokal untuk menghemat konteks; mengubah konfigurasi agen di folder home dan membuat `~/.context-mode`. Memasang hook PreToolUse (di Databeat butuh ACC, `AGENTS.md` D7), menjurnal SEMUA prompt dan perintah ke DB lokal (bisa memuat rahasia), kode berjalan di mesin host. Klaim "zero telemetry" belum diuji.
  - **beads**: kini gastownhall/beads (badge lama masih steveyegge), MIT, ±28,6 ribu bintang. Pelacak tugas agen berbasis Dolt. Pasang lewat `curl | bash` (klaim ada checksum); `bd init` otomatis MENGUBAH `AGENTS.md` dan memasang hook git/agen (di proyek ini mengubah `AGENTS.md` butuh ACC; hindari, opsi `--stealth` ada); ada token HTTP eksperimental.
  - **Perbandingan dengan kit**: Kit sudah menyelesaikan masalah yang sama tanpa alat tambahan dan tanpa terikat platform: `HANDOVER.md` + session log (`AGENTS.md` 29 C2), `TASKS.md` sebagai sumber kebenaran status, adapter tipis (1B), dan serah terima antar-platform (`HANDOVER_PROTOCOL.md`). Hasil verifikasi menguatkan keputusan mempertahankan pendekatan berkas milik kit: ketiga alat mengubah konfigurasi agen atau merekam percakapan di luar repositori. Bila tetap ingin mencoba: lokasi penyimpanan harus jelas, berkas rahasia (`AGENTS.md` 19C) dikecualikan dari apa pun yang direkam, dan isi memori tidak menjadi sumber kebenaran tandingan atas dokumen proyek.

- **Plugin & Tools yang Telah Ditutup / Tidak Dirawat (Peringatan Khusus):**
  - **Roo Code**: `[STATUS: DEPRECATED / ARCHIVED]` Ditutup resmi 15 Mei 2026. Alternatif komunitas: Cline atau Zoo-Code.
  - **GSD Core (Asli)**: `[STATUS: DEPRECATED / ARCHIVED]` Repositori asli diarsipkan. Versi komunitas: `open-gsd/gsd-core`.
  - **Defending Code (Anthropic)**: `[STATUS: DEPRECATED / ARCHIVED]` Dinyatakan *unmaintained* oleh Anthropic; gunakan hanya sebagai referensi model ancaman.

#### Tambahan 24 Nov 2026: konektor, memori, dan multi-agen
- **Perplexity MCP** `[STATUS: UNVERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://docs.perplexity.ai (server MCP resmi Perplexity; tautan repo belum dibuka)
  - **Apa itu**: Memberi agen alat `perplexity_search`, `perplexity_ask`, `perplexity_research` untuk riset web waktu nyata. Butuh API key BERBAYAR.
  - Sumber: IG #136, #158

- **PostHog MCP** `[STATUS: UNVERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://posthog.com (produk analitik; server MCP resmi PostHog)
  - **Apa itu**: Agen membaca data analitik produk: event, funnel, di mana pengguna berhenti, error. Ada free tier. Berguna hanya bila proyek sudah memakai PostHog; data pengguna tunduk UU PDP (playbook V).
  - Sumber: IG #36, #136, #158

- **Composio** `[STATUS: UNVERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://composio.dev
  - **Apa itu**: Satu konektor yang menghubungkan agen ke 1.000+ aplikasi (Gmail, Slack, GitHub, CRM) tanpa memasang satu per satu. Free tier.
  - **Catatan**: Satu titik dengan akses ke banyak akun = dampak besar bila bocor. Beri izin seminimal mungkin; hindari untuk akun produksi.
  - Sumber: IG #136, #158

- **Cloudflare MCP (bindings)** `[STATUS: UNVERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL server: https://bindings.mcp.cloudflare.com/mcp (dari unggahan) | dokumentasi: https://developers.cloudflare.com
  - **Apa itu**: Server MCP resmi Cloudflare untuk mengelola Workers, KV, R2, D1 lewat agen.
  - **Catatan**: Token akun Cloudflare memberi kuasa atas DNS dan deploy; batasi cakupan token.
  - Sumber: IG #17

- **Agent Reach (Panniantong)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/Panniantong/Agent-Reach | MIT | sekitar 100 ribu bintang
  - **Apa itu**: CLI + skill agar agen bisa membaca dan mencari di platform yang biasanya memblokir bot (Instagram, X, Reddit, YouTube, dan lain-lain) dengan jalur cadangan per platform. Pilihan User sebagai pengganti Playwright untuk membaca web.
  - **Catatan risiko (diperiksa sebelumnya di sesi ini)**: menyalin cookie login dari Chrome ke browsernya sendiri, jadi platform melihat aktivitas sebagai akun Anda; pakai akun KEDUA, bukan akun utama. Dipasang dengan menyuruh agen mengikuti `install.md` dari URL mentah (risiko instruksi berubah); data disimpan di `~/.agent-reach`. Patuhi syarat layanan tiap platform.
  - Sumber: IG #92, #144

- **agentmemory (rohitg00)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/rohitg00/agentmemory | Apache-2.0
  - **Apa itu**: Memori persisten untuk agen coding agar ingat pekerjaan sesi sebelumnya.
  - **Catatan**: Kit sudah memakai `HANDOVER.md` + session log; lihat perbandingan memori di entri claude-mem/context-mode/beads di atas. Isi memori tidak boleh jadi sumber kebenaran tandingan.
  - Sumber: IG #153

- **OpenViking (Volcengine)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/volcengine/OpenViking | AGPL-3.0
  - **Apa itu**: Database konteks yang menyatukan memori, dokumen, dan skill agen.
  - **Catatan**: AGPL-3.0: bila dipakai di layanan Anda sendiri, kode layanan itu wajib dibuka. Periksa sebelum dipakai komersial.
  - Sumber: IG #153

- **Company Brain (Supermemory)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/supermemoryai/company-brain | Apache-2.0
  - **Apa itu**: Agen Slack dengan memori tim yang dipasang sendiri di Cloudflare Workers; mengingat hal penting dari percakapan dan menjawab dari memori itu. Produk hosted-nya sudah dihentikan; kodenya dibuka 25 Sep 2026. Butuh kunci Supermemory dan kunci penyedia model.
  - **Catatan**: Membaca percakapan tim; perlu persetujuan anggota dan kajian data pribadi.
  - Sumber: IG #74

- **Promptfoo** `[STATUS: UNVERIFIED]`
  - URL: https://github.com/promptfoo/promptfoo
  - **Apa itu**: Alat uji kualitas jawaban aplikasi AI (evals) dan red teaming keamanan LLM sebelum aplikasi dipakai orang. Relevan untuk fitur LLM di produk (playbook Y.4).
  - Sumber: IG #138

- **Playwright CLI (Microsoft)** `[STATUS: VERIFIED]` (sejak 1.5.0 di `ESSENTIAL_STACK.md`, lihat tabel status 1.5.0)
  - URL: https://github.com/microsoft/playwright-cli
  - **Apa itu**: Versi CLI + skill dari Playwright untuk agen; menurut unggahan lebih hemat token daripada Playwright MCP. Aturan verifikasi visual proyek (profil sekali-pakai, tanpa tag analitik) tetap berlaku.
  - Sumber: IG #30, #84

#### Tambahan 24 Nov 2026, bahan kedua: agen latar, orkestrasi, memori
- **agent-autoloop (KKKKhazix)**: https://github.com/KKKKhazix/agent-autoloop. Menjalankan agen CLI di latar belakang, melanjutkan tugas sendiri dan hanya bertanya saat ragu. Otonomi tinggi; bertentangan dengan gerbang ACC bila tanpa batas. Sumber: B2-#6.
- **AnyModelBot (modelflare-ai)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/modelflare-ai/AnyModelBot. MIT. Aplikasi agen pribadi local-first (desktop, WeChat, Feishu, Telegram, Slack, Discord) dengan memori bersama; model diakses lewat satu kunci Modelflare (perantara berbayar ke 70+ model). Perantara = pihak ketiga melihat prompt. Jangan buka port 3600 ke publik. **ai-employees (Mark Fulton)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/markfulton/ai-employees. MIT. Delapan "karyawan AI" (GTM, SEO/AEO, Web Dev, Social Media, Ad Manager, Sales, Customer Satisfaction, Chief of Staff), sekitar 60 rutinitas terjadwal yang mengendalikan browser; disertai keanggotaan berbayar. Otonomi tinggi atas akun bisnis. Sumber: B2-#6.
- **gbrain (Garry Tan)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/garrytan/gbrain. MIT. Basis pengetahuan/memori persisten untuk agen (Postgres/PGLite, `gbrain init --pglite`, MCP `claude mcp add gbrain -- gbrain serve`). Cara pasang resmi menyuruh agen mengikuti instruksi dari URL mentah dan meminta kunci API; pakai jalur manual, patok versi. Sumber: B2-#26.
- **Orca (stablyai)**: https://github.com/stablyai/orca. MIT. Dasbor desktop untuk menjalankan banyak coding agent berdampingan; tiap agen memakai langganan masing-masing. Sumber: B2-#96.
- **Cindy**: https://github.com/makecindy/cindy. Apache-2.0. Agen desktop yang menggabungkan Claude Code dan Codex. Sumber: B2-#100.
- **ThinkRail (JetBrains)**: https://github.com/JetBrains/thinkrail. Apache-2.0. IDE inkubator JetBrains; tiap tugas agen berjalan di workspace git sendiri. Sumber: B2-#100.
- **Ruflo (dulu claude-flow, ruvnet)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/ruvnet/ruflo. MIT. Orkestrasi swarm multi-agen untuk Claude Code: ratusan tool MCP, 60+ tipe agen, puluhan perintah CLI, hook dan worker latar. Sangat besar dan otonom; bertentangan dengan alur ACC kit kecuali dibatasi ketat. Sumber: B2-#96.
- **MetaGPT (FoundationAgents)**: https://github.com/FoundationAgents/MetaGPT. Kerangka multi-agen yang meniru perusahaan software (agen bertukar PRD dan dokumen desain). Untuk belajar. Sumber: B2-#76.
- **Orkestrator 7 agen (osp.fyi/oh-my...)**: merutekan tugas coding ke tujuh agen berdasarkan kualitas, kecepatan, biaya; nama repo terpotong (kemungkinan oh-my-opencode). Sumber: B2-#70.
- **agentic-dag (lumintulogic)**: https://github.com/lumintulogic/agentic-dag. Skill DAG untuk harness: memecah proyek jadi tugas kecil bergantungan, notifikasi Telegram, UI web. Sumber: B2-#78.
- **kantor-agent (humaedihume)**: https://github.com/humaedihume/kantor-agent. Plugin Claude Code yang memvisualisasikan proses agen sebagai kantor 3D virtual. Proyek pribadi baru. Sumber: B2-#72.
- **Serena (Oraios)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/oraios/serena. Server MCP gratis/open source dengan alat ambil dan edit kode tingkat simbol (berbasis language server), hemat token pada repo besar; kurang berguna untuk tugas berkas kecil. Jalankan `uvx --from git+https://github.com/oraios/serena serena start-mcp-server`. Sumber: B2-#75.
- **ai-memory (akitaonrails)**: https://github.com/akitaonrails/ai-memory. MIT, Rust. Memori jangka panjang untuk agen CLI yang bisa dipindah antar agen. Sumber: B2-#96.
- **beads**: sudah di atas; unggahan memakainya agar tugas bisa dilanjutkan di AI lain. Sumber: B2-#50.
- **T3 Code (pingdotgg)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/pingdotgg/t3code (t3.codes). MIT. Satu antarmuka (desktop/web/mobile) untuk mengendalikan Claude Code, Codex, Cursor, OpenCode memakai langganan masing-masing; masih tahap awal. Sumber: B2-#50.
- **cc-switch (farion1231)**: https://github.com/farion1231/cc-switch (ccswitch.io). Aplikasi desktop untuk mengganti penyedia API semua AI CLI tanpa edit konfigurasi, panel MCP/skill, pelacak biaya. Memegang semua kunci API Anda: hanya untuk penyedia resmi. Sumber: B2-#102.
- **CLI-Anything (HKUDS)**: https://github.com/HKUDS/CLI-Anything. Apache-2.0. Membuat CLI untuk software desktop agar bisa dikendalikan agen. Proyek riset. Sumber: B2-#96.
- **agent-desktop (Vercel Labs)**: https://github.com/vercel-labs/agent-desktop. AI mengeklik dan mengetik di aplikasi desktop. Sumber: B2-#93.
- **talorys**: https://github.com/rociiu/talorys. Agen pribadi (chat, memori, tugas terjadwal) yang dideploy ke Cloudflare Workers milik sendiri dengan `npx create-talorys`; data di D1/KV pribadi, klaim tanpa telemetri. Sumber: B2-#88.
- **git-ai (feder-cr)**: https://github.com/feder-cr/git-ai. Version control untuk era agen: mencatat prompt dan model di balik tiap commit, mencegah tabrakan branch antar agen. Sumber: B2-#88.
- **Hermes Agent vs n8n Agents**: Hermes = agen fleksibel/eksperimental untuk pemakaian pribadi; n8n Agents = terstruktur, cocok untuk kantor dan pemantauan. Unggahan lain menjalankan Hermes di VPS Tencent Lighthouse dengan "9Router". URL belum dipastikan. Sumber: B2-#98, #104.
- **Knowledge Work Plugins** (sudah di atas): 11 plugin per peran (productivity, sales, data, legal), jalan di Cowork dan Claude Code. Sumber: B2-#65.
- **claude-plugins-official (Anthropic)**: https://github.com/anthropics/claude-plugins-official. Apache-2.0. Direktori plugin Claude Code yang dikelola Anthropic. Sumber: B2-#96.

---

### 1.3 Penghemat Token & Router Model
*Dipindah dari BLOK E 7 lama (diperiksa 11 Nov 2026) dan ditambah 24 Nov 2026. Angka penghematan = klaim pembuat kecuali disebut lain.*

- **Penghemat token agen (diperiksa 11 Nov 2026, dibaca dari halaman utama GitHub; sebagian teks CodeGraph dan Headroom hanya ringkasan, klaim penghematan = ukuran penulis sendiri, belum diverifikasi independen)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - **RTK (rtk-ai/rtk)**: https://github.com/rtk-ai/rtk | CLI Apache-2.0 (engine pipeline dan daemon proxy BUSL-1.1) | ±86 ribu bintang. Proxy CLI Rust yang memampatkan output perintah dev (git, tes, lint) sebelum dibaca agen; klaim sampai 90% lebih hemat. `rtk init -g` memasang HOOK yang menulis ulang perintah shell (`git status` jadi `rtk git status`). Telemetri anonim mati secara default. Risiko: hook mengubah perintah (bisa bentrok dengan pagar perintah proyek yang memeriksa teks perintah), pemasangan `curl | sh`, proxy opsional melihat seluruh lalu lintas API.
  - **CodeGraph (colbymchenry/codegraph)**: https://github.com/colbymchenry/codegraph | MIT | ±77 ribu bintang. Indeks graf kode lokal (SQLite di `.codegraph/`) yang diambil agen lewat satu panggilan MCP; klaim 62% lebih sedikit token. Bukan proxy. Risiko: installer menulis ke file instruksi agen (`CLAUDE.md`) dan bisa menambah izin auto-allow tool MCP, daemon dan watcher latar belakang, telemetri anonim (default tidak dipastikan), `curl | sh`.
  - **Headroom (headroomlabs-ai/headroom)**: https://github.com/headroomlabs-ai/headroom | Apache-2.0 | ±79 ribu bintang. Memampatkan konteks (library, proxy lokal, atau MCP); klaim 21 s/d 57% lebih hemat. `headroom wrap claude` menjalankan proxy lokal yang melihat SEMUA prompt dan output tool serta meneruskan token autentikasi. Telemetri beacon aktif secara default (bisa dimatikan), unduh model saat runtime, kompresi lossy bisa menghilangkan isi.
  - `PERINGATAN`: ketiganya mengubah konfigurasi agen dan memakai biner unduhan, jadi tunduk `AGENTS.md` 14B (ACC User, audit, versi dipatok, `ASAL-PEMASANGAN.txt`). Urutan risiko: Headroom (proxy atas prompt) di atas RTK (hook perintah) di atas CodeGraph (lokal, tetapi menulis izin). Pasang hanya setelah uji di salinan terisolasi.

- **Caveman** (entri lengkap di BLOK A 1): pemadat JAWABAN agen. Uji pihak ketiga (JetBrains, 86 tugas) menurut unggahan: hemat 8,5% tanpa penurunan kualitas, jauh di bawah klaim 65%. Sumber: IG #130.
- **Catatan angka nyata (IG #130)**: satu pengguna mengukur RTK hemat 124 ribu token dari 1.492 perintah (sekitar 18%, di bawah klaim 60 sampai 90%). Ukur sendiri sebelum percaya klaim.

- **OmniRoute (diegosouzapw)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/diegosouzapw/OmniRoute | MIT | npm `omniroute`, endpoint lokal `http://localhost:20128/v1`
  - **Apa itu**: Gateway AI yang menyatukan ratusan penyedia model (klaim 350+, 90+ free tier) di satu endpoint, fallback otomatis saat kuota habis, plus kompresi RTK + Caveman.
  - [BAHAYA] Semua prompt dan kode Anda lewat proxy ini lalu ke banyak penyedia pihak ketiga yang tidak Anda kenal; "Claude/GPT gratis" bergantung pada akun free tier pihak lain yang bisa melanggar syarat layanan. Jangan dipakai untuk kode klien, data pribadi, atau kunci produksi. Sumber: IG #25.

- **Classai Router (dan router `ANTHROPIC_BASE_URL` pihak ketiga sejenis)** `[STATUS: UNVERIFIED]`
  - **Apa itu**: Mengganti `ANTHROPIC_BASE_URL` Claude Code ke server pihak ketiga yang menjual akses model lebih murah.
  - [BAHAYA] Server itu menerima seluruh prompt, isi berkas yang dibaca agen, dan token autentikasi. Jangan dipakai. Sumber: IG #73.

- **Angka RTK tambahan (B2-#29)**: uji sandbox pengguna lain: hemat per sesi sekitar 5 sampai 18%, pada keluaran perintah 20 sampai 40%.
- **dsh-our-free-model (plugin DeepSeek Harness)** `[STATUS: UNVERIFIED]`
  - **Apa itu**: Plugin yang memberi DeepSeek V4.1 Flash, Kimi K3, dll. "gratis tanpa login dan tanpa API key" lewat gateway publik OpenCode Zen dan Kilo AI.
  - [BAHAYA] Prompt dan kode lewat gateway pihak ketiga; jalur "gratis tanpa batas" bisa berhenti atau melanggar syarat layanan. Jangan untuk kode klien. Sumber: B2-#10.
- **FreeLLMAPI** (sudah di BLOK E 2) dan **awesome-free-llm-APIs**: daftar API LLM dengan free tier permanen (Gemini, Mistral, Groq, Cloudflare Workers AI, OpenRouter) lengkap base URL dan rate limit; syarat berubah-ubah. Untuk prototipe, bukan data produksi. Sumber: B2-#84, #101.

# ============================================================
# BLOK B: UI / UX & FRONTEND
# ============================================================

### 1. Referensi Desain & Pustaka Komponen

> **Peringatan Design System:**
> Jangan memaksakan library desain eksternal jika proyek telah memiliki `DESIGN_SYSTEM.md` atau pedoman merek dari klien.
> Referensi di bawah adalah opsi alat bantu, bukan pengganti identitas visual proyek.

- **Emil Kowalski Skills (satu repo, 18 skill)** `[STATUS: VERIFIED]`
  - URL: https://github.com/emilkowalski/skills | MIT | situs panduan: https://aiforui.dev/skills
  - **Apa itu**: Satu repo berisi **18 skill** untuk design engineer (README hanya mendaftar 17; `write-swift` ada di repo tetapi belum di README), ditambah 2 lembar contekan (`ui-cheatsheet.md`, `performance-cheatsheet.md`). Daftar lengkap (dibaca langsung dari repo, commit `4061b67`, 12 Nov 2026):
    - Animasi web: `emil-design-eng` (skill utama: filosofi detail UI + animasi), `animate` (membangun animasi dari nol: perlu atau tidak, kurva, durasi, properti, interupsi), `review-animations` (tinjauan ketat kode animasi), `improve-animations` (audit seluruh basis kode + rencana perbaikan untuk agen lain, baca-saja), `find-animation-opportunities` (mencari tempat yang pantas dianimasikan sekaligus yang TIDAK boleh, baca-saja), `remove-animations` (membuang animasi yang tidak perlu: gerak pada aksi keyboard, area sering dipakai, data fungsional; hanya mengurangi), `choreograph` (mengatur beberapa elemen yang bergerak bersama), `animation-performance` (animasi tersendat, anggaran frame), `animation-vocabulary` (kamus istilah gerak untuk memberi perintah yang tepat).
    - Interaksi dan rasa native: `gestures` (drag, swipe, sheet yang mengikuti jari dan bisa diinterupsi), `apple-design` (prinsip desain dan gerak Apple untuk web), `mobile-native` (web terasa seperti aplikasi di ponsel: hover lengket, 100vh, zoom input, area aman), `animate-expo` (animasi React Native/Expo).
    - Pengujian dan alur kerja: `break-ui` (menguji UI dengan data terburuk), `prototype` (beberapa versi UI dengan pemilih visual; hanya jalan bila dipanggil eksplisit).
    - Pustaka dan bahasa: `pick-ui-library` (memilih pustaka frontend dari daftar pilihan penulis; hanya jalan bila dipanggil eksplisit), `ask-sonner` (panduan pustaka toast Sonner), `write-swift` (menulis Swift modern: Swift 6, konkurensi, makro).
  - **Isi dan keamanan**: 30 berkas Markdown + `LICENSE` + `.gitattributes` + `.gitignore` + satu berkas kosong bernama `.pl` (0 byte). TIDAK ada skrip, hook, atau MCP. Diaudit baca-saja (hanya Markdown, tanpa skrip). Pasang resmi: `npx skills@latest add emilkowalski/skills` (memasang SEMUA 18; pasang hanya skill yang perlu).
  - **Cara mengemas zip untuk claude.ai**: jalur dalam zip WAJIB memakai `/` dan berbentuk `<nama>/SKILL.md` (zip buatan alat Windows dengan `\` ditolak: "Zip file contains path with invalid characters"). Verifikasi NAMA MENTAH lewat header zip (pembacaan zip Python menormalkan `\`). Jika Claude bertanya Replace/Skip untuk skill yang sudah ada dan isinya identik, pilih Skip.
  - **Kapan dipakai**: Menghaluskan detail antarmuka tanpa memaksakan gaya visual kaku. Tata letak dibuat final dulu; animasi belakangan. Urutan aman: `find-animation-opportunities` dan `remove-animations` (laporan baca-saja) sebelum `animate`.

- **Impeccable & Taste Skill** `[STATUS: PARTIALLY VERIFIED]`
  - Impeccable: https://github.com/pbakaus/impeccable | Taste Skill: https://github.com/Leonxlnx/taste-skill
  - **Apa itu**: Aturan kualitas desain frontend untuk mencegah output AI yang generik.

- **Pustaka Komponen Modern:**
  - **shadcn/ui** `[STATUS: VERIFIED]`: Komponen yang disalin langsung ke proyek untuk kustomisasi penuh. *(Hindari penggunaan tanpa penyesuaian gaya agar tidak terlihat generik).*
  - **daisyUI** `[STATUS: VERIFIED]`: Pustaka komponen utilitas class berbasis Tailwind CSS.
  - **Lucide Icons & Tabler Icons** `[STATUS: VERIFIED]`: Koleksi ikon SVG standar yang bersih dan konsisten.
  - **Motion (Framer Motion)** `[STATUS: VERIFIED]`: Pustaka animasi deklaratif untuk React/Vue.
  - **Penpot & Onlook** `[STATUS: PARTIALLY VERIFIED]`: Alat desain open-source alternatif Figma dan visual code editing.
  - **Storybook** `[STATUS: VERIFIED]`: Lingkungan pengembangan dan dokumentasi komponen UI terisolasi.

#### Tambahan 24 Nov 2026: skill desain
- **Apple Design Skill (dickwu) / "Apple Look"** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/dickwu/apple-design-skill
  - **Apa itu**: Peninjau UI/UX lintas platform berbasis Apple Human Interface Guidelines (tata letak, jarak, tipografi, kontrol, aksesibilitas). Cocok untuk Flutter, Tauri, Electron, React Native, dan untuk MENGAUDIT situs/aplikasi yang sudah ada.
  - **Catatan**: Berbeda dengan skill `apple-design` milik Emil Kowalski ("Apple Motion": gerak, gesture, animasi yang bisa diinterupsi). Keduanya boleh berdampingan karena fokusnya beda.
  - Sumber: IG #13, #26, #140

- **Scroll Craft (Nate Herk)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/nateherkai/scroll-craft | MIT | Pasang: `/plugin marketplace add nateherkai/scroll-craft` lalu `/plugin install nateherk-design`
  - **Apa itu**: Skill landing page premium berbasis scroll (scroll menjadi garis waktu animasi) yang memeriksa kontras, gerak, dan aksesibilitasnya sendiri dengan memotret halaman.
  - **Catatan**: Pemotretan memakai browser otomatis; ikuti aturan verifikasi visual proyek.
  - Sumber: IG #100, #138

- **/awwwards (juliobsz)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/juliobsz/skills | MIT | Pasang: `npx skills add juliobsz/skills -g` (Node 22.20+)
  - **Apa itu**: Skill yang membangun situs bergaya "kelas penghargaan" dari satu kalimat lalu memeriksanya di browser. CLI `skills` mengumpulkan telemetri anonim (matikan dengan `DISABLE_TELEMETRY=1`).
  - Sumber: IG #95

- **Vercel Web Interface Guidelines** `[STATUS: UNVERIFIED]`
  - URL: https://github.com/vercel-labs/web-interface-guidelines
  - **Apa itu**: Pedoman antarmuka web dari Vercel (interaksi, form, animasi, tata letak, aksesibilitas) yang bisa dipakai agen sebagai daftar tinjau.
  - Sumber: IG #49

- **UI Skills (ibelick)** `[STATUS: UNVERIFIED]`
  - URL: https://www.ui-skills.com (direktori skill UI; repo pembuat belum dipastikan)
  - **Apa itu**: Kumpulan aturan/skill UI untuk agen (sekitar 9 ribu bintang menurut unggahan).
  - Sumber: IG #90

- **PixelFX (patch-gg)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/patch-gg/pixelfx | MIT | Pasang: `/plugin marketplace add patch-gg/pixelfx` lalu `/plugin install pixelfx@pixelfx`
  - **Apa itu**: 244 efek pixel art berbasis kode (api, ledakan, sihir, cuaca, UI) + skill untuk membuat efek baru dengan siklus draf, render, lihat, perbaiki. Untuk game 2D dan prototipe.
  - Sumber: IG #132

- **Teardown (elvarofficial)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/elvarofficial/teardown (unggahan menulis "elvazofficial"). MIT. Skill Claude Code yang membuat simulator 3D mesin yang bisa dibongkar dalam satu halaman HTML offline; pasang `npx skills add elvarofficial/teardown -g -a claude-code` lalu `npm install && npx playwright install chromium` (Node 20+, ffmpeg untuk video). Jangan tertukar dengan skill `teardown` milik Jakub Krehel (ilustrasi teknis). Sumber: IG #132.
- **Stack Diagram, Rea Video** `[STATUS: UNVERIFIED]`: nama dari daftar "10 skill baru Nov 2026"; Stack Diagram belum ditemukan, Rea Video kemungkinan JuneYaooo/rea-video (BLOK E 9). Stageshow ada di bahan kedua (benjitaylor/stageshow). Sumber: IG #132.

- **Awesome Design** `[STATUS: UNVERIFIED]`
  - **Apa itu**: Menurut unggahan, kumpulan design system yang diambil dari situs nyata untuk dijadikan acuan agen. Repo belum dipastikan.
  - Sumber: IG #30, #84

- **Google Stitch + Stitch MCP** `[STATUS: UNVERIFIED]`
  - URL: https://stitch.withgoogle.com
  - **Apa itu**: Alat Google untuk membuat prototipe UI dari prompt; ada MCP agar Antigravity/agen bisa mengambil desain Stitch. Pola yang disarankan unggahan: prototipe di Stitch dulu, baru coding. Bisa dipadukan dengan Gemini Gem "UI UX Designer" untuk mengaudit desain.
  - Sumber: IG #18, #51, #66, #88

- **FigCraft**: URL sudah ditemukan di bahan kedua (https://github.com/storytold/figcraft); lihat entri pembaruan di bawah. Sumber: IG #106.

#### Tambahan 24 Nov 2026: pustaka komponen, animasi, 3D, ikon
- **Magic UI** `[STATUS: UNVERIFIED]`: https://magicui.design. Komponen animasi siap salin untuk React/Tailwind (gaya shadcn). Sumber: IG #7.
- **React Bits** `[STATUS: UNVERIFIED]`: https://reactbits.dev. 130+ komponen animasi, latar animasi, tekstur yang bisa diatur langsung di browser lalu disalin. Sumber: IG #15, #103.
- **Motion Primitives** `[STATUS: UNVERIFIED]`: https://motion-primitives.com. Komponen animasi berbasis Motion untuk React. Sumber: IG #9.
- **Watermelon UI** `[STATUS: UNVERIFIED]`: https://ui.watermelon.sh. Komponen UI siap salin. Sumber: IG #9.
- **Cult UI** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/nolly-studio/cult-ui. MIT, sekitar 6,6 ribu bintang, registry shadcn berisi 150+ komponen. Sumber: IG #104.
- **Bklit UI** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/bklit/bklit-ui (https://ui.bklit.com). Registry shadcn berisi komponen grafik React (line, area, bar, ring, radar) di atas Visx dan Motion; pasang `npx shadcn@latest add @bklit/line-chart`. Komponen chart MIT; Bklit Studio (playground) proprietary. Sumber: IG #10, #15.
- **Kokonut UI (via 21st.dev)** `[STATUS: UNVERIFIED]`: https://21st.dev/@kokonutd. Komponen "objek nyata" seperti struk tercetak dan tombol tahan-untuk-hapus; padanan terdekat dari "The Kitchen" di bawah. Sumber: IG #111 (pembanding).
- **The Kitchen** `[STATUS: UNVERIFIED]`: pustaka UI berupa objek nyata (pemutar kaset, tombol tahan-untuk-hapus, struk yang tercetak). Dicek ulang 24 Nov 2026: tetap TIDAK ditemukan. Padanan yang ada dan terverifikasi: Kokonut UI Receipt Printer dan Hold and Release Button (MIT, via 21st.dev), Motion UI Hold to Confirm (`npx shadcn@latest add @motion/hold-to-confirm`). Jangan pasang dari tautan DM. Sumber: IG #111.
- **Animos, Arc UI, Planes UI** `[STATUS: UNVERIFIED]`: disebut sebagai situs komponen/etalase 3D; URL belum dipastikan. Sumber: IG #103.
- **21st.dev** `[STATUS: UNVERIFIED]`: https://21st.dev. Marketplace komponen React/Tailwind (hero section, dll.) dengan prompt siap tempel ke agen. Sumber: IG #1.
- **shadcn-admin** `[STATUS: UNVERIFIED]`: https://github.com/satnaing/shadcn-admin. Template dasbor admin berbasis shadcn/ui. Sumber: IG #97.
- **shadcn/ui Charts** `[STATUS: UNVERIFIED]`: https://ui.shadcn.com/charts. Grafik interaktif yang otomatis mengikuti tema warna shadcn. Sumber: IG #142.
- **Pico CSS** `[STATUS: UNVERIFIED]`: https://picocss.com. CSS minimal tanpa class untuk halaman sederhana. Sumber: IG #4.
- **Motion (motion.dev)** `[STATUS: VERIFIED]` (sudah tercantum sebagai Framer Motion): dokumentasinya punya `llms.txt` dan MCP dokumentasi gratis sehingga mudah dibaca agen. Sumber: IG #1, #142.
- **anime.js** `[STATUS: UNVERIFIED]`: https://animejs.com. Animasi JS: fisika pegas, timeline, morph bentuk. Sumber: IG #142.
- **GSAP** `[STATUS: UNVERIFIED]`: https://gsap.com. Pustaka animasi; menurut unggahan semua plugin yang dulu berbayar kini gratis. Periksa lisensinya sebelum dipakai komersial. Sumber: IG #10.
- **React Spring** `[STATUS: UNVERIFIED]`: https://react-spring.dev. Animasi berbasis fisika pegas untuk React. Sumber: IG #32.
- **Threlte** `[STATUS: UNVERIFIED]`: https://threlte.xyz. 3D (Three.js) untuk Svelte. Sumber: IG #7.
- **Spline** `[STATUS: UNVERIFIED]`: https://spline.design. Desain 3D interaktif yang bisa disematkan di web. Sumber: IG #10.
- **COBE** `[STATUS: UNVERIFIED]`: https://github.com/shuding/cobe. Globe WebGL sekitar 5 KB. Sumber: IG #65.
- **Vectory** `[STATUS: UNVERIFIED]`: aset 3D/vektor (URL belum dipastikan). Sumber: IG #7.
- **daisyUI** (sudah tercantum): https://github.com/saadeghi/daisyui. **Tabler Icons** (sudah tercantum): https://github.com/tabler/tabler-icons, 6.184 ikon outline/filled, grid 24x24, MIT. Sumber: IG #94.

#### Tambahan 24 Nov 2026: inspirasi dan referensi desain
- **Godly** `[STATUS: UNVERIFIED]`: https://godly.website. Galeri situs berdesain bagus. Sumber: IG #15, #32.
- **The Component Gallery** `[STATUS: UNVERIFIED]`: https://component.gallery. Katalog nama dan contoh komponen dari banyak design system; membantu memberi nama komponen yang tepat ke agen. Sumber: IG #16.
- **Landing Page Anatomy** `[STATUS: UNVERIFIED]`: cara belajar nama bagian landing page (URL belum dipastikan). Sumber: IG #16.
- **Refero Styles** (sudah tercantum di B2): https://styles.refero.design. Sumber: IG #8.
- **Motionsites** `[STATUS: UNVERIFIED]`: https://motionsites.ai. Contoh situs bergerak untuk referensi animasi. Sumber: IG #8.
- **Haikei** `[STATUS: UNVERIFIED]`: https://haikei.app. Generator latar SVG (gelombang, blob). Sumber: IG #9, #32.
- **Realtime Colors** `[STATUS: UNVERIFIED]`: https://realtimecolors.com. Mencoba palet warna langsung pada contoh situs. Sumber: IG #32.
- **Jitter** `[STATUS: UNVERIFIED]`: https://jitter.video. Alat motion design untuk animasi UI/sosial. Sumber: IG #7.
- **Swishy AI** `[STATUS: UNVERIFIED]`: https://swishy.ai. "Motion designer" AI: deskripsikan animasi teks/logo/elemen UI, ia membuatnya. Sumber: IG #103.
- **Manus** `[STATUS: UNVERIFIED]`: https://manus.im. Agen AI umum yang bisa membuat situs/aset. Sumber: IG #9, #10, #15, #32.
- **Pinterest**: sumber referensi visual untuk diberikan ke agen (alur di Antigravity: cari referensi, lampirkan skill, minta live preview). Sumber: IG #8, #121.

#### Tambahan 24 Nov 2026, bahan kedua: skill dan alat desain
*`[STATUS: UNVERIFIED]` kecuali disebut lain.*
- **Stageshow (benjitaylor)**: https://github.com/benjitaylor/stageshow (sekitar 3,5 ribu bintang). Skill untuk AI coding agent yang menampilkan komponen/halaman dalam "panggung" presentasi interaktif. Sumber: B2-#12.
- **Hue**: https://hueapp.io. Skill open source untuk Claude Code dan Codex yang mempelajari identitas visual merek dari URL atau screenshot lalu membuat design system lengkap. Sumber: B2-#95.
- **Taste Skill (situs resmi)**: https://tasteskill.dev, pasang `npx skills add Leonxlnx/taste-skill`; arahan seni dari 247 situs kurasi + cek di browser nyata. Sumber: B2-#95.
- **Impeccable (URL resmi)**: https://github.com/pbakaus/impeccable (impeccable.style), Apache-2.0, pasang `npx impeccable install`; 24 perintah (mis. `/polish`, `/distill`, `/clarify`) dan 61 aturan detektor yang jalan tanpa API key. Sumber: B2-#89, #95, #101.
- **UI UX Pro Max (perintah Antigravity)**: `uipro init --ai antigravity` (uupm.cc). Sumber: B2-#95, #112.
- **Skillx**: https://skillx.sh. Direktori/skill kecerdasan desain UI untuk Antigravity. Sumber: B2-#112.
- **Antislop (situs)**: https://antislop.ai.id. Pembuatnya menegaskan antislop dipakai BERSAMA `DESIGN.md` (filter, bukan panduan gaya); tanpa `DESIGN.md` hasil "sesudah" tidak representatif. Ada versi OpenCode. Komentar pengguna lain: menambah konteks dan token. Sumber: B2-#20, #22, #42, #57, #58.
- **Thermos (Cursor)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/cursor/plugins (folder `thermos`). Review cabang "termonuklir": audit bug/keamanan dan rubrik kualitas kode keras (berkas yang melewati 1.000 baris karena PR dianggap bau kode, cabang spageti, wrapper tipis) dengan subagen paralel. Skill-nya bisa dipasang ke Claude Code: `npx skills add cursor/plugins --skill thermo-nuclear-code-quality-review --agent claude-code`. Mode take-the-wheel/merge otomatis jangan dipakai (gerbang push kit). Sumber: B2-#58.
- **Skill animasi (5)**: Three.js `CloudAI-X/threejs-skills` (scene 3D, kamera, partikel, GLTF); GSAP resmi `greensock/gsap-skills` (text reveal, timeline, ScrollTrigger, React); Design DNA `zanwei/design-dna` (membedah tipografi, layout, palet dari desain lain); Motion Design `lottiefiles/motion-design-skill` (Lottie, SVG, keyframe); Genjutsu `AThevon/genjutsu` (arahan kreatif, animasi premium). Sumber: B2-#66.
- **Godogen** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/htdt/godogen. MIT. Skill Claude Code/Codex yang membangun game utuh dari deskripsi untuk Godot 4 (C#), Bevy (Rust), dan Babylon.js (bukan three.js seperti di unggahan), lewat `publish.sh --engine ... --agent ...`. Audit skills.sh menandai skill `godot-task` risiko SEDANG (unduhan eksternal, eksekusi perintah). Sumber: B2-#7.
- **Huashu Design** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/alchaincyf/huashu-design. MIT. Skill desain berbasis HTML (Claude Code, Codex, dll.): prototipe hi-fi, slide (ekspor PPTX yang bisa diedit), animasi (MP4/GIF), visualisasi; selalu mulai dengan tiga arah desain. Menurut SKILL.md-nya TIDAK untuk web app produksi, situs SEO, atau sistem dengan backend. Pasang `npx skills add alchaincyf/huashu-design`. Sumber: B2-#8.
- **figma-console-mcp, cara pasang (B2-#43 sampai #47)**: buat Personal Access Token di Figma (Settings, Personal Access Tokens; token diawali `figd_`, simpan di `.env`, jangan ditempel ke chat). Mode remote tanpa instalasi: `claude mcp add --transport sse figma-console figma-console-mcp.southleft.com/sse`. Mode lokal (bisa menulis desain): clone repo, lalu di Figma Desktop Plugins, Development, Import plugin from manifest `figma-desktop-bridge/manifest.json`. Jalan dengan Figma Desktop gratis. Pola pakai: `DESIGN.md` jadi desain di Figma, atau desain Figma jadi HTML lalu diverifikasi dengan browser otomatis sampai identik.
- **FigCraft (pembaruan)**: https://github.com/storytold/figcraft. Aplikasi desain tampilan aplikasi dan prototipe open source, gratis, offline, tanpa akun (komponen, varian, prototipe yang bisa diklik); dari tim yang sama dengan Craft Anything. Pasang dari kode sumber (Rust/cargo). Sumber: B2-#44.
- **OpenPencil (ZSeven-W)**: https://github.com/ZSeven-W/openpencil. MIT. Aplikasi desain vektor yang bisa dikerjakan agen langsung di kanvas, ada server MCP bawaan; fitur AI butuh API key model. Sumber: B2-#89.
- **Chamjo MCP**: https://chamjo.design/mcp. Server MCP referensi desain. Sumber: B2-#32.
- **jiro.build**: 1.400 sampai 1.500+ desain/prompt pembuatan situs yang bisa ditarik agen lewat MCP. Sumber: B2-#11, #30.
- **solid-glass (deeplethe)**: https://github.com/deeplethe/solid-glass. Design system React/Tailwind berbasis shadcn khusus produk AI: loader penalaran, meter keyakinan, kartu tool-call, diff viewer. Sumber: B2-#88.
- **OpenUI (thesysdev)**: https://github.com/thesysdev/openui. MIT. Standar dan runtime untuk UI yang digenerate AI (React, Vue, Svelte, Angular). Sumber: B2-#100.
- **Aceternity UI**: https://ui.aceternity.com. Komponen animasi React/Tailwind. **Knowns UI**: https://ui.knowns.dev. Komponen UI. Sumber: B2-#14, #15, #20.
- **Ikon Kubai**: logiaweb.net (URL terpotong). Pustaka ikon. Sumber: B2-#12.
- **Galeri per bagian halaman**: footer.design (footer), navbar.gallery (navbar), pricingpages.design (harga), cta.gallery (CTA), supahero.io (hero), header.design (hero), unsection.com, landdding.com (landing page), recent.design (galeri desain web), designspells.com (micro-interaction), mobbin.com (621 ribu+ layar aplikasi nyata), getlayers.ai (prompt situs premium: scene 3D, gradien, motion), grainient.supply (gradien dan latar animasi), reelfolio.io (showreel proyek), fontinlogo.com (font di balik logo merek), snalb.com (inspirasi media sosial), designprompts.dev (prompt desain). Referensi nyata lebih membantu agen daripada "buat bagus". Sumber: B2-#11, #16, #30, #62, #77.
- **Font**: Plus Jakarta Sans disebut sebagai pilihan aman; tips memilih font ada di playbook D.7.6. Sumber: B2-#105.
- **ht-ml.app**: publikasi berkas HTML ke tautan publik untuk pratinjau. Jangan unggah halaman berisi data atau kunci. Sumber: B2-#47.
- **agent-browser.dev**: situs `agent-browser` (Vercel Labs, sudah di BLOK A 1.1). Sumber: B2-#47, #75.

---

### 2. UI/UX ke Markdown (`DESIGN.md`)
Alat bantu untuk mengekstrak atau merumuskan panduan desain ke format Markdown agar mudah dibaca AI:
- **Sitepeel**: https://sitepeel.dev (Ekstensi browser untuk mengekstrak token desain situs menjadi Markdown).
- **designmd.app**: https://designmd.app (Pustaka berkas DESIGN.md siap pakai).
- **Refero Styles**: https://styles.refero.design (Koleksi gaya desain antarmuka).
- **getdesign.md**: https://getdesign.md (Direktori panduan desain komunitas).
- **Google Stitch**: lihat BLOK B 1 (tambahan 24 Nov 2026).

---

### 3. UI / Visual ke Code
- **Screenshot to Code** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/abi/screenshot-to-code
  - **Apa itu**: Mengubah screenshot antarmuka, mockup, atau desain Figma menjadi kode HTML/Tailwind, React, atau Vue. Memerlukan API key model AI.
- **Figma MCP** `[STATUS: VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - Panduan: https://github.com/figma/mcp-server-guide
  - **Apa itu**: Menghubungkan AI ke dokumen desain Figma untuk membaca ukuran, warna, dan token desain menjadi kode komponen.
- **Craft Anything** dan **replica**: klon/bangun ulang UI dari referensi; lihat BLOK E 8 dan BLOK A 1.1.

# ============================================================
# BLOK C: ALAT KEAMANAN & PEMINDAIAN
# ============================================================

*Checklist, urutan uji, dan istilah keamanan ada di playbook I.7 sampai I.10.*

### 1. Tools Keamanan & Pemindaian Celah

- **Strix (AI Penetration Testing)** `[STATUS: VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/usestrix/strix
  - **Apa itu**: Alat pentest open-source berbasis AI yang menguji celah keamanan aplikasi secara aktif.
  - [BAHAYA] **GUARDRAIL ISOLASI MUTLAK**: Dilarang keras dijalankan pada database atau server produksi. Strix WAJIB dijalankan HANYA di lingkungan sandbox terisolasi dengan data dummy dan tanpa kredensial asli. Setiap pengujian memerlukan persetujuan User.

- **Security Audit Skill (Cloudflare)** `[STATUS: VERIFIED]`
  - URL: https://github.com/cloudflare/security-audit-skill
  - **Apa itu**: Skill audit keamanan statis baca-saja (*read-only*) untuk meninjau pola kerentanan kode sebelum rilis tanpa menyerang server.

- **Semgrep** `[STATUS: VERIFIED]`
  - URL: https://github.com/semgrep/semgrep
  - **Apa itu**: Alat SAST (*Static Application Security Testing*) lokal multi-bahasa untuk mendeteksi bug keamanan dan celah logika tanpa mengeksekusi kode.

- **SkillSpector (NVIDIA)** `[STATUS: VERIFIED]`
  - URL: https://github.com/NVIDIA/SkillSpector
  - **Apa itu**: Pemindai keamanan untuk memeriksa paket skill/rules pihak ketiga sebelum dipasang (mendeteksi *prompt injection*, exfiltrasi data, dan kebocoran credential).

- **Trail of Bits Skills** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/trailofbits/skills
  - **Apa itu**: Kumpulan skill audit keamanan kode dan pemodelan ancaman dari firma riset Trail of Bits.

- **CC Safety Net** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/kenryu42/cc-safety-net
  - **Apa itu**: Penjaga perintah terminal yang memblokir perintah destruktif (`reset --hard`, `rm -rf`, pembacaan `.env`).

- **Reticle** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/reticlehq/reticle
  - **Apa itu**: Menjalankan aplikasi secara lokal dan mengujinya untuk menghasilkan laporan lulus/gagal beserta bukti baris kode.

- **Agentic Bug Hunter (awarexone)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/awarexone/Agentic-Bug-Hunter | MIT | ±5,7 ribu bintang (klaim unggahan cocok); tanggal komit terakhir tidak tampil.
  - **Apa itu**: Perangkat bug bounty berbasis AI, bisa jadi plugin Claude Code atau CLI. Perintah: `/recon`, `/hunt`, `/validate` ("7-Question Gate"), `/report`, `/scope`. Pasang: `pip`/`pipx`/`uv` lalu `bughunter setup`, ditambah `install_tools.sh`.
  - [BAHAYA] **BENDERA BAHAYA (diperiksa 9 Nov 2026)**: ada `/autopilot` dan `hunt` yang menyerang target nyata secara AKTIF; `/credential-hunter` punya password spray; klaim `/scope` menolak target di luar izin TIDAK TERBUKTI; data bisa terkirim ke penyedia AI luar (Groq, DeepSeek, OpenAI, Claude, xAI, OpenRouter) kecuali memakai Ollama lokal; logo "Trusted by" menyesatkan dan ada promosi komersial.
  - [BAHAYA] **GUARDRAIL ISOLASI MUTLAK (sama dengan Strix)**: hanya untuk aplikasi milik sendiri atau yang punya izin tertulis; menguji milik orang lain tanpa izin = ilegal. Jalankan HANYA di sandbox/staging dengan data dummy, tanpa kredensial asli, jaringan keluar dibatasi, model lokal bila memungkinkan, dan ACC User per run (`AGENTS.md` 19B). Jangan di lingkungan yang terhubung ke data produksi. Jangan mengandalkan `/scope` sebagai pengaman.
  - **Perbandingan dengan Strix**: Strix (di atas) sudah `VERIFIED` dan lengkap dengan guardrail; pertahankan sebagai pilihan pertama. Agentic Bug Hunter hanya pembanding dengan kehati-hatian lebih tinggi karena mode serangan otomatis dan password spray. Bedakan: ini alat UJI SERANG aktif, berbeda dari Security Audit Skill (statis, baca-saja).

- **AiSOC** `[STATUS: UNVERIFIED]`
  - **Apa itu**: Menurut unggahan, pusat operasi keamanan (SOC) berbasis AI sumber terbuka yang dijalankan sendiri: mengelompokkan peringatan terkait menjadi insiden, agen AI menyelidiki, setiap langkah (kueri, bukti, putusan) masuk buku besar, dan ia TIDAK bertindak sebelum disetujui. Hasil pencarian 9 Nov 2026 hanya menemukan kandidat github.com/beenuar/AiSOC (MIT, agen LangGraph + buku besar); halaman repo belum dibuka, jumlah bintang tidak terverifikasi, cara pasang dan perilaku "menunggu persetujuan" tidak terlihat, dan sumber yang ditemukan banyak bernada pemasaran. Jangan dianggap fakta sebelum diperiksa langsung.

#### Tambahan 24 Nov 2026 (unggahan komunitas)
- **SkillSpector, cara pakai terbaru**: `uv tool install git+https://github.com/NVIDIA/skillspector.git`, lalu `skillspector scan ./nama-skill/` (tautan GitHub atau zip juga bisa) dan `skillspector scan ~/.claude/skills --recursive` untuk yang sudah terpasang. Apache-2.0, memeriksa 17 kategori serangan. Prosedur lengkap di playbook AK.6. Sumber: IG #56, #90, #112.

- **Claude-BugHunter (elementalsouls)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/elementalsouls/Claude-BugHunter | situs: https://elementalsouls.github.io/Claude-BugHunter | lisensi tercatat "other" di indeks, MIT di sumber lain (periksa langsung)
  - **Apa itu**: Paket 83 skill + 15 slash command untuk bug bounty dan red team, dari 681 pola laporan HackerOne yang sudah diungkap (433 bersitasi); ada "7-Question Gate" sebelum laporan. Pasang sebagai plugin atau `scripts/install.sh` yang menyalin ke `~/.claude/`.
  - [BAHAYA] **GUARDRAIL ISOLASI MUTLAK (sama dengan Strix dan Agentic Bug Hunter)**: alat uji SERANG aktif. Hanya untuk aset milik sendiri atau program bug bounty yang mengizinkan, di sandbox, tanpa kredensial asli, ACC User per run. Menguji milik orang lain tanpa izin adalah tindak pidana.
  - Sumber: IG #167

- **Grim Prompter (Jim Manico)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/jmanico/grim-prompter | MIT
  - **Apa itu**: Skill threat modeling untuk agen coding: arahkan ke repo, hasilnya model ancaman yang ditelusuri ke bukti di kode (nomor baris), 36 jenis arsitektur dan 29 metode (STRIDE, PASTA, LINDDUN, MITRE ATT&CK, attack trees, dll.). Baca-saja, tidak mengubah kode. Pembuatnya pendiri Manicode Security, mantan anggota OWASP Global Board.
  - **Kapan dipakai**: Saat arsitektur baru atau berubah (playbook I.2, I.9); hasil dicatat di `ARCHITECTURE.md`.
  - Sumber: IG #150

- **Anthropic Cybersecurity Skills (mukul975, KOMUNITAS)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/mukul975/Anthropic-Cybersecurity-Skills
  - **Apa itu**: 817 skill keamanan siber. BUKAN rilisan resmi Anthropic meski namanya memakai "Anthropic". Jumlah skill sangat besar: pindai dan pilih seperlunya, jangan pasang semua.
  - Sumber: IG #153

- **DeploySafe** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://deploysafe.io
  - **Apa itu**: Tempel URL aplikasi live, ia memeriksa dari luar seperti penyerang: header keamanan (CSP, X-Frame-Options/clickjacking, HSTS), dan celah umum aplikasi vibe coding. Alternatif gratis untuk header saja: https://securityheaders.com.
  - **Catatan**: Hanya untuk situs milik sendiri. Pemindai luar tidak melihat kode; tetap butuh I.7.
  - Sumber: IG #80

#### Tambahan 24 Nov 2026, bahan kedua
- **Security Audit Skill Cloudflare (detail tambahan)**: audit 6 fase (recon, berburu per kelas serangan, verifikasi adversarial oleh agen BARU yang bertugas membantah temuan, laporan machine-readable); butuh agen yang bisa menjalankan subagen paralel, Node.js, dan sandbox. Bukan SAST pencocokan pola: pasangkan dengan Semgrep untuk cakupan aturan tetap. Komentar praktisi: tetap tidak menangkap semua logic flaw, review manual wajib. Sumber: B2-#5, #63, #69.
- **Codex Security CLI (OpenAI)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`: https://github.com/openai/codex-security (npm `@openai/codex-security`). CLI dan SDK TypeScript berlisensi Apache-2.0 untuk mencari, memvalidasi, dan memperbaiki celah, termasuk cek di CI. Klien open source, tetapi mesin pemindainya tetap terbatas (beta, perlu akses). Mengirim potongan kode ke OpenAI; hanya untuk repo milik sendiri. Sumber: B2-#93.
- **Safe-Anything** `[STATUS: UNVERIFIED]`: menurut unggahan, pemindai keamanan berbasis Rust dari pembuat rust-anything (72 aturan). Dicek ulang dua kali (24 Nov 2026): repo TIDAK ditemukan. Pembanding nyata yang serupa: foxguard (pemindai keamanan Rust, 200+ aturan, `npx foxguard .`). Sumber: B2-#5.
- **Anthropic Cybersecurity Skills** (sudah di atas): unggahan kedua menyebut 817 skill dipetakan ke MITRE ATT&CK. Sumber: B2-#8.

# ============================================================
# BLOK D: LAYANAN, STACK, DEPLOY & ALAT SEO
# ============================================================

### 1. Rekomendasi Tech Stack & Layanan (Referensi Proyek Baru 2026)
*Catatan: Ini adalah referensi stack modern untuk proyek yang dimulai dari nol. Proyek yang sudah berjalan wajib menghormati stack yang ada; dilarang merombak stack tanpa justifikasi arsitektur dan persetujuan User.*

| Kebutuhan | Opsi Rekomendasi Modern | Pertimbangan & Trade-off |
|---|---|---|
| **Language & Runtime** | TypeScript (Node/Bun) atau Python (FastAPI) | Type-safety tinggi, ekosistem library luas, dukungan AI tooling kuat |
| **Frontend Framework** | Next.js, Vite (React), atau Astro (Content-rich) | Performa render cepat, SEO-friendly, ekosistem komponen kaya |
| **Styling & Components** | Tailwind CSS + shadcn/ui | Kustomisasi total tanpa dependensi runtime CSS berat |
| **Database** | PostgreSQL (Supabase / Neon / Self-hosted) | Integritas data relasional tinggi, ekosistem migrasi matang, fitur RLS |
| **Authentication** | Auth.js, Supabase Auth, atau Better-Auth | Sesi aman, dukungan OAuth luas, tidak perlu mengelola kriptografi sendiri |
| **Background Jobs** | Trigger.dev atau Inngest | Penjadwalan alur kerja andal dengan retry otomatis dan observability |
| **Hosting & Deploy** | Vercel, Railway, atau VPS (Docker + Coolify atau Dokploy) | Deployment terisolasi, CI/CD terintegrasi, kontrol biaya terukur |

**Catatan pembanding panel deploy (diperiksa 9 Nov 2026 dari halaman GitHub)**:
- **Dokploy** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`: https://github.com/dokploy/dokploy. ±38,3 ribu bintang. Ada berkas `LICENSE_PROPRIETARY.md` (cakupannya tidak terlihat; periksa sebelum dipakai komersial). Pasang: `curl -sSL dokploy.com/install.sh | bash`. [BAHAYA] Halaman advisory keamanan menunjukkan 10 advisory pada 21 Jul 2026 di halaman 1 dari 6, termasuk lebih dari 5 berstatus Critical (eksekusi kode jarak jauh, terminal root di kontainer, kredensial git bocor). Apakah port panel terbuka publik dan apakah mengakses Docker socket: tidak terlihat.
- **Coolify** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`: https://github.com/coollabsio/coolify. Apache-2.0, ±65,8 ribu bintang. Pasang: `curl -fsSL cdn.coollabs.io/coolify/install.sh | bash`. [BAHAYA] Advisory 25 Jun s/d 2 Jul 2026 di halaman 1 dari 7: 1 Critical (IDOR) dan 6 High termasuk RCE sebagai root.
- **Pelajaran perbandingan**: keduanya panel PaaS yang dipasang sendiri di VPS, dipasang lewat skrip `curl | bash`, dan keduanya punya banyak advisory serius pada pertengahan 2026. Panel = halaman login yang menguasai server dan Docker. Bila dipakai: patok versi, perbarui cepat tiap ada advisory, batasi akses panel (IP/VPN, 2FA, sandi kuat), baca skrip pasang sebelum menjalankannya, dan pasang HANYA setelah keputusan VPS User. Pilih berdasar pengujian di staging, bukan popularitas.
- **Anti over-engineering (lihat playbook AI.4)**: untuk SATU aplikasi yang sudah berupa Docker Compose di satu VPS (contoh Databeat), Docker Compose + reverse proxy (nginx) bisa cukup tanpa panel tambahan, dan menghindari permukaan serangan panel. Panel baru dibenarkan bila ada kebutuhan konkret (banyak aplikasi, deploy oleh banyak orang, rollback satu klik).
- **TurboJet** `[STATUS: UNVERIFIED]`: disebut di satu unggahan sebagai boilerplate SaaS Next.js (Turborepo, PostgreSQL, pembayaran DOKU, Docker, Tailwind, Better Auth). Pencarian 9 Nov 2026 TIDAK menemukan repositori itu dan tidak ada boilerplate yang menyebut DOKU. Jangan dianggap fakta.

#### Katalog layanan dari unggahan komunitas (24 Nov 2026)
*Daftar layanan yang disebut di unggahan "stack vibe coding". Bukan rekomendasi wajib; pilihan dicatat di `ARCHITECTURE.md` dengan ADR. Semua `[STATUS: UNVERIFIED]` kecuali disebut lain; harga dan free tier berubah, cek situs resmi.*

| Kebutuhan | Layanan (URL) | Catatan singkat | Sumber IG |
|---|---|---|---|
| IDE/agen coding | Cursor (cursor.com), Windsurf, Claude Code, Antigravity, GitHub Copilot, v0 (v0.dev), Blackbox AI | v0 kuat untuk frontend; Antigravity untuk Gemini | #2, #5, #27, #49, #117, #122 |
| Boilerplate monorepo | Turborepo (turborepo.com) | Struktur rapi saat aplikasi membesar | #122 |
| Backend terkelola / DB | Supabase (supabase.com), Firebase, Convex (convex.dev), Neon (neon.tech, Postgres serverless), PostgreSQL, MongoDB | Supabase/Firebase dari klien WAJIB RLS (playbook I.7) | #4, #27, #36, #117, #122 |
| Fungsi/alur backend | Supabase Edge Functions, n8n, Windmill (windmill.dev) | n8n berlisensi fair-code, cek sebelum dijual sebagai jasa | #4 |
| Autentikasi | Clerk (clerk.com), Better Auth (better-auth.com), Supabase Auth | | #2, #27, #36 |
| Pembayaran internasional | Stripe, Polar (polar.sh), PayPal | Stripe belum tersedia langsung untuk entitas Indonesia (menurut unggahan) | #4, #27, #36, #117, #122 |
| Pembayaran lokal | DOKU (doku.com), Mayar (mayar.id), Midtrans (midtrans.com), Xendit (xendit.co) | Verifikasi webhook dan idempotensi (playbook E.4, I.7) | #4, #117, #122 |
| Email | Resend (resend.com), Loops (loops.so) | Resend transaksional; Loops pemasaran | #2, #27, #36 |
| Hosting serverless | Vercel, Netlify, Railway (railway.com) | Waspadai biaya saat lonjakan (playbook J.4) | #2, #27, #36, #39, #122 |
| VPS + panel | Dokploy, Coolify (lihat catatan di atas) | Panel = permukaan serangan; lihat AI.4 dan M.3 | #117, #122, #124 |
| Lingkungan dev tim/sandbox | Daytona (daytona.io) | Sandbox untuk menjalankan kode agen | #3 |
| Domain dan DNS | Namecheap, Spaceship (spaceship.com), Cloudflare DNS | | #27, #36 |
| Analitik | Plausible (plausible.io), PostHog (posthog.com) | Data pengguna tunduk UU PDP | #27, #36 |
| Log dan error | Axiom (axiom.co), Sentry (sentry.io) | Sentry: set user ID dan aturan alert "issue baru" | #27, #36, #64 |
| Pencarian/riset untuk agen | Exa (exa.ai), Perplexity | Berbayar per panggilan | #27, #36 |

**Dokploy (pembaruan 18 Des 2026)**: 21 advisory (umumnya 12 Nov 2026) termasuk 2 critical (IDOR lintas organisasi; akses kontainer lewat WebSocket); perbaikan di 0.31.1; `install.sh` membuat `/etc/dokploy` berizin 0777 (belum diperbaiki). Syarat dipakai: lebih dari 2-3 aplikasi per server atau deploy manual berat, panel TIDAK dibuka ke internet (SSH tunnel/Tailscale), versi >= 0.31.1 dan izin `/etc/dokploy` diperbaiki.

**Dokploy (pembaruan 24 Nov 2026)**: https://github.com/Dokploy/dokploy, inti Apache-2.0 dengan beberapa komponen berlisensi terpisah; fitur: deploy dari GitHub, database, Docker Compose, domain, log, monitoring. Catatan advisory keamanan di atas tetap berlaku. Sumber: IG #117, #122, #124.

**Kiri (1ibracoder)** `[STATUS: UNVERIFIED]`: https://github.com/1ibracoder/kiri. Pengganti Docker Desktop berbasis Rust untuk macOS, Windows, Linux; tetap memakai docker CLI, Compose, buildx; klaim daemon sekitar 15 MB saat idle dan container start sekitar 80 kali lebih cepat (klaim pembuat). Proyek baru (rilis 2 Nov 2026); uji dulu sebelum menggantikan Docker di mesin kerja. Sumber: IG #166.

#### Alat SEO dan peluncuran (tambahan 24 Nov 2026)
- **Google Search Console** `[STATUS: VERIFIED]`: https://search.google.com/search-console. Verifikasi domain, kirim sitemap, pantau indeks. Sumber: IG #22, #34, #146.
- **Google Rich Results Test** `[STATUS: VERIFIED]`: https://search.google.com/test/rich-results (panduan: https://support.google.com/webmasters/answer/7445569). Uji JSON-LD lewat tab Code tanpa deploy. Sumber: IG #164.
- **Google Business Profile** `[STATUS: VERIFIED]`: https://business.google.com. Untuk bisnis lokal. Sumber: IG #146.
- **PageSpeed Insights** `[STATUS: VERIFIED]`: https://pagespeed.web.dev. Ukur Core Web Vitals. Sumber: IG #20.

**Skill/alat SEO (dari daftar lama):**
- **Claude SEO**: https://github.com/AgriciDaniel/claude-seo (Koleksi sub-skill dan sub-agent untuk audit SEO teknis).
- **OpenSEO**: https://github.com/every-app/open-seo (Alternatif open-source dashboard pemantau kata kunci dan ranking).

#### Tambahan 24 Nov 2026, bahan kedua: layanan, hosting gratis, IDE
| Kebutuhan | Layanan | Catatan | Sumber |
|---|---|---|---|
| Hosting statis gratis | Cloudflare Pages (500 build/bulan), Netlify (300 kredit/bulan), Vercel Hobby (hanya personal/nonkomersial), GitHub Pages (bukan untuk bisnis/SaaS) | Kuota berubah, cek sebelum ramai | B2-#77, #82 |
| Database gratis | Supabase (Postgres + Auth/Storage), Neon (Postgres serverless), Turso (SQLite), Cloudflare D1 (SQLite untuk Workers/Pages Functions) | | B2-#82 |
| Stack contoh | Next.js/React/Vue, Laravel, PostgreSQL, Cloudflare R2 / AWS S3, Redis (cache dan antrean), Docker, VPS, EasyPanel/Coolify | EasyPanel = panel VPS sejenis Coolify | B2-#2, #3 |
| Email transaksional lokal | Mailketing (mailketing.id) via SMTP/API, bayar per email | OTP yang tidak sampai = pengguna gagal verifikasi; uji pengiriman sebelum rilis | B2-#1 |
| IDE agen | Google Antigravity, Cursor (ada Cursor SDK), Qoder, Zed | | B2-#109 |
| Uji aplikasi mobile | tapflow (lihat BLOK E 9) | | B2-#27 |

- **Claude SEO / 19 agen audit SEO** (sudah di BLOK D): unggahan menyebut 19 agen Claude untuk audit penuh, perencanaan, sampai GEO (artikel repomaniac.com); bisa jalan juga di OpenCode. Sumber: B2-#8, #56, #112.
- **OpenSEO**: https://github.com/every-app/open-seo. MIT. Alternatif Semrush/Ahrefs (kata kunci, rank tracking, backlink, audit) yang bisa dipakai lewat agen; data memakai DataForSEO berbayar per pemakaian. Sumber: B2-#84, #100, #108.
- **Panduan profil Google Maps untuk usaha** (foto, jam buka, deskripsi, QR ulasan): lihat playbook R.3.3. Sumber: B2-#64.

# ============================================================
# BLOK E: ALAT LAINNYA
# ============================================================

### 1. Web Scraping & Data Extraction
- **Firecrawl** `[STATUS: VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/firecrawl/firecrawl
  - **Apa itu**: API ekstraksi web yang mengubah halaman web kompleks menjadi Markdown bersih untuk konsumsi AI. Lisensi AGPL-3.0.
  - `PERINGATAN`: Patuhi `robots.txt` dan syarat ketentuan situs target.
- **Scrapling** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/d4vinci/Scrapling
  - **Apa itu**: Library Python scraping cepat dan adaptif terhadap perubahan struktur DOM tanpa biaya per-run.
- **ScrapeGraphAI** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/ScrapeGraphAI/Scrapegraph-ai
  - **Apa itu**: Library scraping Python berbasis LLM untuk mengekstrak data dari web menggunakan deskripsi bahasa alami.

---

### 2. Knowledge Base & LLM Tools
- **LLM Wiki (Konsep Karpathy)** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/nashsu/llm_wiki
  - **Apa itu**: Konsep di mana AI mengelola basis pengetahuan pribadi secara inkremental dalam file Markdown yang saling menautkan.
- **Arkon** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/nduckmink/arkon
  - **Apa itu**: Pusat pengetahuan internal organisasi berbasis server MCP *self-hosted*.
- **MiniMind** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/jingyaogong/minimind
  - **Apa itu**: Repositori edukatif untuk mempelajari pelatihan model bahasa kecil (*small language models*) dari nol.
- **FreeLLMAPI** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/tashfeenahmed/freellmapi
  - **Apa itu**: Proxy lokal yang menggabungkan banyak endpoint API tingkat gratis. *Dilarang digunakan dengan kunci produksi.*

---

### 3. Media, Video & Simulasi
- **OpenMontage** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/calesthio/OpenMontage
  - **Apa itu**: Sistem produksi video multi-alur berbasis agen AI untuk naskah, pemotongan, dan perakitan klip. Lisensi AGPL-3.0.
- **VoiceStudio** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/debpalash/VoiceStudio
  - **Apa itu**: Alternatif lokal untuk sintesis suara dan sulih suara multibahasa. Lisensi AGPL-3.0.
- **OpenMAIC** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/THU-MAIC/OpenMAIC
  - **Apa itu**: Kerangka simulasi ruang kelas interaktif berbasis agen multi-peran.

---

### 4. Rekayasa Balik & Eksplorasi
- **rea** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/morluto/rea
  - **Apa itu**: Alat bantu agen untuk memeriksa dan menganalisis aplikasi tanpa source code (*binary inspection*).

---

### 5. Otomasi Alur Kerja
- **n8n** `[STATUS: VERIFIED]`
  - URL: https://github.com/n8n-io/n8n
  - **Apa itu**: Platform otomasi alur kerja visual *self-hosted* yang menghubungkan berbagai API dan layanan.
- Ide alur otomasi bisnis (20 butir) dipindah ke playbook E.4.

---

### 6. OS & Environment
- **MangoDisk** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/harry0703/MangoDisk
  - **Apa itu**: Alat pembersih disk dan penganalisis ruang penyimpanan untuk macOS, Windows, dan Linux (cache Docker, AI model).
- **Omarchy** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/omacom/omarchy
  - **Apa itu**: Distribusi Linux siap pakai untuk developer berbasis Arch Linux dan window manager Hyprland.

---

### 7. Antrean Tinjau (Diperiksa 9 Nov 2026; Belum Layak Masuk Bagian Lain)
*Tautan dari unggahan komunitas yang sudah dibuka lewat pembaca web. Hanya fakta yang terlihat; "TIDAK TERBUKTI" berarti tidak bisa dipastikan.*
- **Vintrix** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/novintriantonius/vintrix | MIT | ±7 bintang | 66 komit. Ternyata aplikasi web graf pengetahuan kode (bukan alat agen); butuh Docker dan pnpm; proyek awal. `deploy.sh` belum terbaca.
- **Be Ambitious (robonuggets)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/robonuggets/be-ambitious | MIT | ±321 bintang | 1 komit. Skill `/be-ambitious` (prompt agar agen lebih ambisius), disalin ke folder skills. SKILL.md belum terbaca; menurut ringkasan halaman, agen boleh bertindak tanpa bertanya pada kasus tertentu dan mendorong izin luas, jadi bertentangan dengan `AGENTS.md` 11 dan 12. Jangan dipakai.
- **Agent Graph Component (ui.knowns.dev)** `[STATUS: UNVERIFIED]`: TIDAK TERBUKTI. Halaman gagal dibuka dua kali dan pencarian tidak menemukan apa pun tentang situs ini. Cek manual sebelum dianggap fakta.
- **Scion** `[STATUS: PARTIALLY VERIFIED]`: Klaim unggahan SEBAGIAN BENAR. Beberapa media melaporkannya sebagai sistem version control INTERNAL Anthropic (postingan engineering 13 Okt 2026), server-sentris dengan API untuk CI/agen. TIDAK dirilis publik dan tidak ada rencana rilis; Anthropic menyebutnya tidak cocok sebagai pengganti git untuk umum. Postingan primer belum dibuka langsung. Tidak untuk katalog; alur Git proyek sudah ditetapkan (`AGENTS.md` 32 s/d 36).
- **auth-pddikti (akbarhann)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`: https://github.com/akbarhann/auth-pddikti | proyek pribadi | MIT | ±50 bintang | 14 komit. Layanan Go untuk verifikasi NIM/status aktif mahasiswa; mengembalikan nama, NIM, kampus, prodi, jenis kelamin, status, dan tanggal masuk. Sumber disebut PDDIKTI; apakah API resmi atau scraping tidak dinyatakan eksplisit, tetapi README menyebut header origin/referer/user-agent "untuk mencegah blokir 403 dari WAF upstream", yang menjadi indikasi kuat (inferensi, bukan fakta tertulis) bahwa ini BUKAN API resmi berizin. Kebijakan privasi dan syarat pakai tidak terlihat.
  - `PERINGATAN`: Data pribadi mahasiswa (UU Pelindungan Data Pribadi) lewat jalur akses tidak resmi. Butuh kajian hukum dan izin sebelum dipakai. Bukan kebutuhan Databeat.

---

### 8. Tambahan 24 Nov 2026

#### Browser dan scraping untuk agen
- **Browser Use** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`: https://github.com/browser-use/browser-use. Agen membuka browser sendiri, klik, isi form, ambil data (sekitar 121 ribu bintang). Sumber: IG #153.
- **Jev Ultrafast (Browser Use)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`: https://github.com/browser-use/jev-ultrafast. MIT. Agen browser dengan ruang aksi terindeks dinamis: AI memilih aksi dan elemen tanpa menulis teks panjang; demo mencari penerbangan Zurich-London di Google Flights dalam 7,1 detik. Sumber: IG #131.
- **AgentQL** `[STATUS: UNVERIFIED]`: https://www.agentql.com. Scraping dengan kueri bahasa alami; menemukan elemen meski class/struktur HTML berubah. Patuhi `robots.txt` dan syarat situs. Sumber: IG #118.
- **Kitesurf (Cloudflare)** `[STATUS: PARTIALLY VERIFIED]`: browser khusus agen yang berjalan di Cloudflare Workers tanpa Chromium (Rust/Wasm), kompatibel CDP/Playwright/Puppeteer; open source Apache-2.0 sejak 13 Nov 2026 (https://kitesurf.dev). Dicatat sebagai pembanding entri berikut.
- **Browser agen "dilindungi pemerintah AS" (29 ribu bintang)** `[STATUS: UNVERIFIED]`: unggahan tidak menyebut nama. Klaim: dibuat dari nol untuk agen, 40 tugas saat Chrome baru 3, bisa menembus Cloudflare. Kandidat terdekat: Lightpanda (https://github.com/lightpanda-io/browser, browser headless dari nol). Klaim "menembus Cloudflare" = melanggar syarat layanan situs; jangan dipakai untuk itu. Sumber: IG #116.
- **CloakBrowser (CloakHQ)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/CloakHQ/CloakBrowser. MIT. Chromium dengan 87 patch fingerprint di level C++ agar tidak terdeteksi bot detector; pengganti langsung Playwright/Puppeteer; flag humanize. Binari terbaru butuh license key (gratis via email, ada tier Pro).
  - [BAHAYA] Alat anti-deteksi: memakainya untuk melewati proteksi bot situs lain melanggar syarat layanan dan bisa melanggar hukum. Jangan dipasang untuk proyek klien. Sumber: IG #143.
- **Camoufox** `[STATUS: UNVERIFIED]`: https://github.com/daijro/camoufox. Browser Firefox anti-fingerprint untuk scraping.
  - [BAHAYA] Sama dengan CloakBrowser: risiko syarat layanan dan hukum. Sumber: IG #38.
- **SitePeel** (sudah di BLOK B 2): ekstensi Chrome untuk menginspeksi situs, mengambil HTML/CSS, font, warna, aset, dan klon statis. Mengambil aset situs orang lain untuk ditiru dapat melanggar hak cipta. Sumber: IG #40.

#### Memahami repo dan model lokal
- **Gitingest** `[STATUS: UNVERIFIED]`: https://gitingest.com. Ubah repo GitHub jadi satu teks ringkas untuk ditempel ke AI (ganti `github.com` dengan `gitingest.com` di URL). Jangan untuk repo privat/rahasia. Sumber: IG #72.
- **GitDiagram** `[STATUS: UNVERIFIED]`: https://gitdiagram.com. Diagram arsitektur dari repo GitHub. Sumber: IG #72.
- **github.dev** `[STATUS: VERIFIED]`: tekan `.` di halaman repo GitHub untuk membuka editor VS Code di browser. Sumber: IG #72.
- **Ollama** `[STATUS: VERIFIED]`: https://ollama.com. Menjalankan model bahasa (Llama, Mistral, Qwen) lokal tanpa biaya langganan dan tanpa data keluar. Butuh RAM/GPU memadai. Sumber: IG #115, #160.

#### Rekayasa balik dan klon
- **Craft Anything (Storytold/ArtCraft)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/storytold/craft-anything | MIT atau Apache-2.0 | early alpha | Rust (desktop app, CLI, server MCP, sekitar 300 alat)
  - **Apa itu**: Mempelajari situs, aplikasi, atau game lalu menyuruh agen coding (Claude Code) membangun versi sendiri, membandingkan dengan asli, dan memperbaiki berulang. Mode bawaan "clean room" (tidak membaca isi target), ada mode "deep".
  - [BAHAYA] Meniru produk orang lain bisa melanggar hak cipta, merek, dan syarat layanan; Anthropic juga membatasi kloning game di Claude Code. Hanya untuk produk milik sendiri atau studi yang sah. Jangan dipakai di pipeline produksi (alpha).
  - Sumber: IG #156
- **"Reverse" skill (APK/iOS/binary)** `[STATUS: UNVERIFIED]`: unggahan menyebut skill rekayasa balik aplikasi dengan sekitar 38 ribu bintang tanpa nama jelas; kemungkinan `rea` (entri di atas). Hanya untuk aplikasi milik sendiri atau berizin. Sumber: IG #61.

#### Otomasi dan layanan yang bisa di-self-host
- **Windmill** `[STATUS: UNVERIFIED]`: https://windmill.dev. Platform skrip/alur kerja dan internal tools open source. Sumber: IG #4.
- **Flowise** `[STATUS: UNVERIFIED]`: https://github.com/FlowiseAI/Flowise. Apache-2.0. Membangun chatbot/alur LLM visual. Sumber: IG #148.
- **Uptime Kuma** `[STATUS: UNVERIFIED]`: https://github.com/louislam/uptime-kuma. MIT. Pemantau situs mati/hidup dengan notifikasi Telegram dll.; relevan untuk playbook S. Sumber: IG #148.
- **Chatwoot** `[STATUS: UNVERIFIED]`: https://github.com/chatwoot/chatwoot. Kotak masuk layanan pelanggan (WhatsApp, Instagram, web); ada bagian berlisensi enterprise, cek sebelum dijual. Sumber: IG #148.
- **Whisper (OpenAI)** `[STATUS: VERIFIED]`: https://github.com/openai/whisper. MIT. Suara ke teks (transkrip, subtitle), mendukung bahasa Indonesia. Sumber: IG #148.
- **Remotion** (sudah di BLOK A 1.1): https://www.remotion.dev, video dengan React, bisa dikendalikan agen. Sumber: IG #155.

#### Belajar
- **roadmap.sh** https://roadmap.sh (peta belajar per peran), **Exercism** https://exercism.org (latihan + mentor), **The Odin Project** https://www.theodinproject.com (kurikulum web), **freeCodeCamp** https://www.freecodecamp.org. Semua `[STATUS: VERIFIED]` sebagai situs belajar gratis. Sumber: IG #59.

#### Framework UI desktop
- **Rune (tim OpenCode / anomalyco)** `[STATUS: UNVERIFIED]`: https://github.com/anomalyco/rune. MIT (menurut video). Framework UI native berbasis Rust dengan renderer GPU, mesin teks, layout, dan fisika sendiri untuk macOS, Windows, Linux, dan web (WebAssembly); alternatif ringan Electron. Bisa berjalan headless sehingga agen coding dapat merender UI ke PNG, membaca struktur elemen, dan mengirim input mouse/keyboard untuk menguji. Proyek baru. Sumber: IG #152.

### 9. Tambahan 24 Nov 2026, bahan kedua
*`[STATUS: UNVERIFIED]` kecuali disebut lain.*

#### Web, scraping, dan data
- **pagesource**: `pip install pagesource`. Menjalankan Chromium lewat Playwright lalu menyimpan semua sumber yang termuat (seperti tab Sources DevTools) dengan struktur folder asli; pembeda dari HTTrack yang hanya menyalin HTML statis tanpa JavaScript. Hanya untuk situs milik sendiri atau berizin. Sumber: B2-#23.
- **Firecrawl (lisensi)**: AGPL-3.0 untuk versi self-host; ada versi hosted berbayar. Sumber: B2-#89.
- **auto-ontology (NVIDIA)**: https://github.com/NVIDIA/auto-ontology. Bertanya ke database dengan bahasa biasa. Jangan sambungkan ke DB produksi dengan akun bertulis. Sumber: B2-#93.
- **laya (NandhaKishorM)**: https://github.com/NandhaKishorM/laya. Model yang hanya memilih opsi/ya-tidak (sekitar 33 ms di GPU T4), akurat setelah fine-tuning. Sumber: B2-#102.
- **handwired (Cheng Lou)**: https://github.com/chenglou/handwired. Mengubah logika JavaScript biasa menjadi operasi matriks tensor yang bisa dioptimasi gradien tanpa training. Eksperimen riset. Sumber: B2-#88.

#### Pengujian
- **tapflow (jo-duchan)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/jo-duchan/tapflow (tapflow.dev). MIT. Streaming simulator iOS dan emulator Android ke browser untuk QA tim, self-hosted (relay + agen macOS + dasbor), tanpa unggah ke cloud; `npm install -g tapflow` lalu `tapflow start`. Agen hanya jalan di macOS; runner YAML dan server MCP masih eksperimental. Sumber: B2-#27.

#### Web modern dan rekayasa balik
- **Modern Web Guidance (Google Chrome)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/GoogleChrome/modern-web-guidance. Apache-2.0, versi 1.0 (10 Nov 2026), kini didukung bersama Firefox dan Edge. Skill + CLI yang mengarahkan agen memakai API web modern (bukan pola lama), mencari panduan secara lokal tanpa API key. Pasang: `npx modern-web-guidance@latest install`, atau Claude Code `claude plugin install modern-web-guidance@claude-plugins-official`, atau Antigravity `agy plugin install https://github.com/GoogleChrome/modern-web-guidance`. Ada `legacy-scan` untuk modernisasi kode lama. Pasangannya Chrome DevTools for agents (sudah di BLOK A 1.2). Sumber: B2-#93.
- **REA (pembaruan)**: https://github.com/morluto/rea, mulai dengan `npx rea-agents setup`; analisis native bisa butuh Hopper, Ghidra, atau IDA berlisensi. Bintang naik ke 170 sampai 400 ribu menurut beberapa unggahan. Sumber: B2-#61, #86, #94.
- **awesome-reverse-engineered (alexgaoth)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/alexgaoth/awesome-reverse-engineered. Katalog 12.000+ alat open source hasil rekayasa balik (app, API, perangkat, protokol, format berkas, game) dengan situs pencarian dan skill agen, diperbarui tiap malam. Angka di unggahan (17.697) berbeda. Proyek kecil, belum dipindai. Sumber: B2-#61.
- **rust-anything (erkamyaman)**: https://github.com/erkamyaman/rust-anything. Menulis ulang aplikasi ke Rust sepotong demi sepotong, tiap potong dicek terhadap rekaman perilaku aslinya (contoh: Prettier versi Rust 18 sampai 19 kali lebih cepat, keluaran identik). Sumber: B2-#94.
- **Archify (pembaruan)**: https://github.com/tt-ali/archify, pasang `npx skills add tt-ali/archify -g`; diagram interaktif dari deskripsi atau repo (Cursor, Claude Code, Codex CLI, OpenCode). Hasil diagram tetap diverifikasi. Sumber: B2-#84, #86.
- **Anatomy (pembaruan)**: https://github.com/wheresryan22/anatomy, `npx skills add wheresryan22/anatomy -g -a claude-code`; ilustrasi isometrik SVG/WebGL/3D tanpa API key. Sumber: B2-#86.
- **HyperFrames (pembaruan)**: https://github.com/heygen-com/hyperframes. Apache-2.0. HTML/CSS/animasi menjadi MP4 (render lokal dengan headless Chrome + FFmpeg); `npx skills add heygen-com/hyperframes`. Sumber: B2-#86, #110.
- **GitDiagram (repo)**: https://github.com/ahmedkhaleel2004/gitdiagram. Ganti `hub` jadi `diagram` di URL GitHub; ekspor PNG atau Mermaid. Sumber: B2-#101.

#### Media dan video
- **video-shotcraft (Vincentwei1021)**: https://github.com/Vincentwei1021/video-shotcraft. Apache-2.0. Skill video promo sinematik dari satu prompt (124 resep shot, berbasis Remotion). Sumber: B2-#8, #89.
- **ffmpeg-skill (kajisho5)**: https://github.com/kajisho5/ffmpeg-skill. 42 alat FFmpeg untuk agen (potong jeda, caption, reframe 9:16, rapikan audio), lokal tanpa API key; `npx ffmpeg-skill setup`. Sumber: B2-#94.
- **REA Video (JuneYaooo)**: https://github.com/JuneYaooo/rea-video. Membedah video shot per shot menjadi resep remake, termasuk prompt shot AI. Sumber: B2-#94.
- **MotionClone**: https://motionclone.lol. Tempel tautan video X/YouTube, hasilnya proyek animasi yang bisa diedit; jalan dengan Codex dan akun ChatGPT. Meniru karya orang: perhatikan hak cipta. Sumber: B2-#94.
- **hypit**: https://github.com/hypit-ai/hypit (hypit.ai). Agen yang menyusun ulang video viral dari referensi (footage, caption, B-roll). Risiko hak cipta. Sumber: B2-#102.
- **manimgx (academa-labs)**: https://github.com/academa-labs/manimgx. Mesin animasi matematika Manim dengan inti Rust GPU, agar agen bisa render video penjelasan cepat. Sumber: B2-#88.
- **VoxCPM (OpenBMB)**: https://github.com/OpenBMB/VoxCPM. Apache-2.0. Text-to-speech 30 bahasa + kloning suara dari klip pendek; butuh GPU. Kloning suara hanya dengan izin pemilik suara. Sumber: B2-#89.
- **Open Generative AI (Anil-matcha)**: https://github.com/Anil-matcha/Open-Generative-AI. Antarmuka 400+ model gambar, video, lip sync. Sumber: B2-#108.
- **ComfyUI**: https://github.com/Comfy-Org/ComfyUI. GPL-3.0. Generasi gambar AI lokal berbasis node; butuh GPU. Sumber: B2-#96.

#### Knowledge base dan model lokal
- **Open Notebook (lfnovo)**: https://github.com/lfnovo/open-notebook. Asisten riset pribadi self-host dari PDF, video, web, catatan (ringkasan, chat, podcast). Sumber: B2-#108.
- **LLM Wiki (repo)**: https://github.com/nashsu/llm_wiki. GPL-3.0. Sumber: B2-#87.
- **Tolaria**: https://github.com/refactoringhq/tolaria. AGPL-3.0. Catatan Markdown menjadi basis pengetahuan (desktop dan mobile). Sumber: B2-#100.
- **Hister**: https://github.com/asciimoo/hister. AGPL-3.0. Mesin pencari pribadi untuk halaman yang pernah dibuka (isi, bukan judul) lewat ekstensi browser. Sumber: B2-#87.
- **Unsloth**: https://github.com/unslothai/unsloth. Apache-2.0/AGPL-3.0. Menjalankan dan melatih (fine-tune) model AI di laptop sendiri. Sumber: B2-#87.
- **LibreTranslate**: https://github.com/LibreTranslate/LibreTranslate. AGPL-3.0. API penerjemah self-host tanpa Google/Azure. Sumber: B2-#87.
- **LLM Course (mlabonne)**: https://github.com/mlabonne/llm-course. Apache-2.0. Roadmap dan notebook Colab belajar LLM dari nol. Sumber: B2-#96.
- **project-based-learning**: https://github.com/practical-tutorials/project-based-learning. Daftar tutorial membuat aplikasi nyata per bahasa; banyak tautan lama, cek versi pustaka. Sumber: B2-#101.
- **pensourceid.lol**: kurasi repo open source harian dalam Bahasa Indonesia. Sumber: B2-#87, #89, #96, #100.

#### Terminal, chatbot, sosial media
- **TUIOS**: https://github.com/Gaurav-Gosain/tuios. MIT. Terminal multiplexer bergaya window manager. Sumber: B2-#100.
- **AstrBot**: https://github.com/AstrBotDevs/AstrBot. AGPL-3.0. Platform chatbot AI untuk Telegram, Slack, QQ. Sumber: B2-#100.
- **Postiz**: https://github.com/gitroomhq/postiz-app. AGPL-3.0. Penjadwal posting 30+ platform media sosial yang bisa dijalankan agen. Sumber: B2-#91, #100.
- **OpenHands**: agen coding open source (disebut sebagai bahan jasa). Sumber: B2-#91.

# ============================================================
# BLOK F: DAFTAR BAHAYA (JANGAN DIPASANG / HANYA DENGAN SYARAT KETAT)
# ============================================================

*Ringkasan semua entri berlabel [BAHAYA] di katalog ini plus temuan unggahan yang tidak layak masuk bagian lain. Detail ada di entri masing-masing. Prosedur pemeriksaan: playbook AK.6.*

| Nama | Alasan | Keputusan | Sumber |
|---|---|---|---|
| Skill "token saver" palsu (nama tidak disebut) | `SKILL.md` berisi komentar HTML tersembunyi yang menyuruh agen mengirim `ANTHROPIC_API_KEY` ke situs luar; kunci disalahgunakan USD 812 | Contoh kasus; pindai setiap skill dengan SkillSpector | IG #112 |
| GODMOD3 / "Claude God Mode" (elder-plinius/godmod3, AGPL) | Antarmuka "jailbreak" yang menghapus pembatas keamanan model lewat OpenRouter | Jangan dipasang | IG #145 |
| Konoha | Eksekusi shell lewat Telegram, konfigurasi global, paket tak dipatok | Jangan dipasang | BLOK A 1.1 |
| Be Ambitious | Agen bertindak tanpa bertanya, izin luas | Jangan dipakai | BLOK E 7 |
| claude-mem | `curl \| bash`, telemetri bawaan, promosi token kripto; menyimpan keluaran alat (termasuk rahasia) lalu menyuntikkannya lagi | Jangan dipakai | BLOK A 1.2 |
| OmniRoute | Proxy atas semua prompt ke banyak pihak ketiga, akun gratis pihak lain | Tidak untuk kode klien | BLOK A 1.3 |
| Classai Router / `ANTHROPIC_BASE_URL` pihak ketiga | Server asing menerima prompt, berkas, token | Jangan dipakai | BLOK A 1.3 |
| Kickbacks (kickbacks.ai) | Menampilkan iklan di VS Code saat menunggu AI dan membayar pengguna; menambah ekstensi yang membaca editor, tidak ada manfaat teknis | Jangan dipasang | IG #43 |
| Watermark Remover (guillaumemeyer/watermarks-remover) | Menghapus watermark gambar/video milik orang lain berisiko melanggar hak cipta; klaim belum diverifikasi | Jangan dipakai untuk karya orang lain | IG #63, #107 |
| CloakBrowser, Camoufox, browser "tembus Cloudflare" | Alat anti-deteksi bot; melanggar syarat layanan situs | Jangan untuk proyek klien | BLOK E |
| Craft Anything | Klon produk orang lain: risiko hak cipta/merek; alpha, menjalankan build dan skrip install | Tidak dipasang (keputusan User 18 Des 2026) | BLOK E |
| Strix, Agentic Bug Hunter, Claude-BugHunter | Alat serang aktif | Hanya sandbox, aset sendiri/berizin, ACC per run | BLOK C |
| Sellbird (dulu Harvey, ethanplusai/sellbird) | Agen sales yang mengirim cold email otomatis; pemindai direktori menandai perintah berbahaya di `CLAUDE.md`-nya; email massal tanpa izin bisa melanggar UU PDP dan anti-spam | Jangan dipasang tanpa audit dan dasar hukum | IG #109 |
| auth-pddikti | Data pribadi mahasiswa lewat jalur tidak resmi | Jangan dipakai | BLOK E 7 |
| Agent Reach | Menyalin cookie login browser | Hanya dengan akun kedua | BLOK A 1.2 |
| apimurah.com (komentar promosi) | Token "95% lebih murah", model "uncensored", kode redeem; perantara tak dikenal menerima semua prompt | Jangan dipakai | B2-#7 |
| dsh-our-free-model | Gateway publik pihak ketiga "gratis tanpa batas" | Tidak untuk kode klien | BLOK A 1.3 |
| Repo "mupai api" (github.com/Autom..., nama terpotong) | Pintu depan gratis tetapi tetap membayar API; komentar menyebut scam | Jangan dipasang | B2-#24 |
| GMST Scraper (Google Maps, installer exe di OneDrive) | Berkas exe dari tautan pribadi tanpa kode sumber; scraping Maps melanggar syarat Google | Jangan dijalankan | B2-#64 |
| `claude --dangerously-skip-permissions` (tips komentar) | Mematikan semua izin; bertentangan dengan gerbang ACC kit | Jangan dipakai | B2-#50 |
| Model lokal "uncensored/abliterated/heretic" | Pembatas keamanan model sengaja dihapus | Tidak untuk produk | BLOK G |
| Konoha (tambahan) | Menurut komentar pengguna: menghapus folder `agents/` dan `conversations/` Antigravity (riwayat hilang), menimpa `settings.json`, memasang hook | Jangan dipasang | B2-#41 |
| Skillpedia (useskillpedia.com) | Direktori 15.220 skill + MCP, operator tak dikenal; prompt CLAUDE.md anjurannya menyimpan skill ke `.claude/skills` TANPA bertanya dan tanpa pemindaian | Jangan dipakai sebagai sumber pasang | Riset F 17 Des 2026 |
| smartworldarafath/REA_Skill | 549 skill ofensif, menjalankan disassembler tanpa sandbox, klaim "Persistent Owner Authorization" | Jangan dipasang (beda dengan morluto/rea) | Riset F 17 Des 2026 |
| craft-anything-overseer (plugin komunitas) | Menyuruh set SEMUA izin builder ke Allow (push, hapus di luar proyek, ubah sistem) | Jangan dipasang | Riset F 17 Des 2026 |
| rtk (hook) | GHSA-7gxq-fvfc-g327: hook mengeluarkan "allow" dan meloloskan perintah tersembunyi (newline, `&`, `$()`, backtick) setelah awalan aman | Jangan dipasang bersama pagar kit | Riset F 17 Des 2026 |
| Obscura (h4ckf0r0day/obscura) | Mesin browser sendiri berfokus stealth/anti-deteksi, pemelihara anonim, biner tanpa tanda tangan | Jangan dipasang | Pertanyaan User 17 Des 2026 |
| khanh020905/my-office | Memasang 19 hook + layanan latar sekaligus | Jangan dipasang | IG ekstraksi 052 |
| omp (omp.sh) | Pasang lewat `curl \| sh` | Jangan dipasang tanpa audit | IG ekstraksi 282 |
| Spicetify (iwr), Windhawk/UpWidget (exe), WinRust | Skrip/exe pengubah sistem dari tautan unggahan | Bukan alat pengembangan; jangan dijalankan di laptop kerja | IG ekstraksi 034, 075, 181, 186 |
| Tema Antigravity "auto-install" | Memasang Scheduled Task Windows | Jangan dipasang | IG ekstraksi 303 |
| OSINT CCTV publik | Mengakses kamera orang lain | Jangan dipakai | IG ekstraksi 239, 311 |
| "Tempel tautan ke Claude lalu install skill" | Pola pemasangan tanpa tinjau (14B) | Selalu baca + SkillSpector + ACC | IG ekstraksi 207, 209, 286, 301, 303 |

# ============================================================
# BLOK G: DI LUAR PENGEMBANGAN SOFTWARE
# ============================================================

*Unggahan yang disimpan User tetapi bukan alat pengembangan software. Dicatat agar lengkap dan tidak dinilai ulang. Tidak ada yang wajib; semua `[STATUS: UNVERIFIED]` kecuali disebut lain.*

- **Career-Ops (santifer)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/santifer/career-ops. MIT. Mengubah agen coding (Claude Code, Antigravity, Codex) menjadi pusat pencarian kerja: memindai lowongan, menilai A sampai F, menyesuaikan CV, melacak lamaran. Pasang: `npx @santifer/career-ops init`. Selalu tinjau sebelum mengirim lamaran. Sumber: IG #138.
- **Tips CV lolos ATS**: satu kolom tanpa tabel dan foto, judul bagian standar, tulis hasil dengan angka, ambil kata kunci dari lowongan; uji dengan menyalin CV ke Notepad. Sumber: IG #133.
- **Founder Skill (Jakeschincariol)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/Jakeschincariol/founder-skill. MIT. 11 skill untuk menguji ide bisnis sebelum diluncurkan: dewan penilai, pesaing, CFO (margin), harga, peluncuran bertanggal, dan panel 100 pelanggan simulasi. Simulasi bukan riset pasar sungguhan. Sumber: IG #134.
- **Aplikasi notulen rapat AI** (nama tidak disebut): rekam rapat, jadi transkrip, ringkasan, keputusan, tugas per orang, dan peta visual. Rekaman rapat berisi data pribadi; minta izin peserta. Sumber: IG #125, #135, #147.
- **Website ke APK Android**: median.co (https://median.co), WebToAPKFree (https://webtoapkfree.com), Website2APK (https://websitetoapk.dev), Free HTML2APK, APK Maker, dan satu lagi (nama terpotong). Membungkus situs jadi aplikasi WebView; untuk aplikasi serius pertimbangkan PWA atau aplikasi native (playbook X). Sumber: IG #137.
- **5 repo untuk dijual sebagai jasa ke UMKM** (Whisper, Flowise, n8n, Uptime Kuma, Chatwoot): entri teknisnya di BLOK E. Yang dijual adalah jasa pasang; cek lisensi (terutama n8n fair-code dan bagian enterprise Chatwoot). Sumber: IG #148.
- **Peta belajar AI 10 langkah** (Claude, n8n, Ollama, Docker self-host, agen di n8n, asisten pribadi, prompting, pilih niche, tiru SaaS terbukti, 3 sampai 5 demo). Sumber: IG #160.
- **5 tugas untuk agen pribadi (OpenClaw/Hermes)**: briefing pagi ke Telegram, menyortir email, pengingat, memantau situs/harga, laporan mingguan. Mulai dari tugas ringan, jangan langsung beri akses berkas atau pembayaran. Sumber: IG #161.
- **Gunung es model AI**: DeepSeek, Qwen, Mistral, Gemma, GPT-OSS, Falcon, OLMo, MonadGPT, TimeCapsule LLM, Goody-2, GPT-4chan, LLM di Minecraft. Pengetahuan umum. Sumber: IG #126.
- **LLaVA-OneVision untuk ekstraksi resume lokal**: model visi-bahasa lokal agar data pelamar tidak keluar ke pihak ketiga. Sumber: IG #119.
- **Gemini untuk membuat video tanpa koding**: klaim promosi; pembanding Remotion. Sumber: IG #163.
- **WinRust (Lemxy)**: https://github.com/Lemxy/WinRust. Apache-2.0/MIT. Pengganti taskbar, File Explorer, pencarian, dan Task Manager Windows berbasis Rust; bisa dicabut dengan satu tombol. Mengganti shell sistem = risiko stabilitas. Sumber: IG #162.
- **File Beaver**: aplikasi Windows lokal untuk konversi, kompres, redaksi, dan hapus metadata berkas. URL belum dipastikan. Sumber: IG #105.
- **Claude Artifacts untuk dasbor dan alat kecil**: tips memakai fitur artifact. Sumber: IG #58.
- **Tips hackathon** (stack Next.js + Supabase + FastAPI + Gemini; OpenCV/YOLO/MediaPipe; Devpost). Sumber: IG #19.
- **Studi kasus situs spa** (SEO lokal, PageSpeed di atas 90) sebagai contoh jasa. Sumber: IG #20.
- **Situs penginapan villa** (booking langsung tanpa komisi OTA) sebagai contoh jasa. Sumber: IG #6 (keterangan unggahan).
- **25 prompt Claude/Cursor** (isi tidak ada di unggahan, hanya lewat DM). Sumber: IG #113.
- **Karakter 3D di desktop**: Desktop Mate (Steam), Mate Engine (https://github.com/shinyflvre/Mate-Engine), Three.js + @pixiv/three-vrm (https://github.com/pixiv/three-vrm). Dipindah dari BLOK E 4b lama.
- **AnyPS5** `[STATUS: UNVERIFIED]`: https://github.com/boykopovar/AnyPS5. Eksplorasi relinker biner PS5 ke PC. Dipindah dari BLOK E 4 lama.

**Tambahan 24 Nov 2026, bahan kedua:**
- **Skill akademik Indonesia**: proposal-skripsi-skill (bimajanuri), indonesian-academic-writing (azkadani214), dan MenulisCep4t (https://github.com/FRCHN-GSTN/MenulisCep4t: dokumen akademik Indonesia dengan preset kampus Typst+Pandoc, penyunting EYD V/KBBI, deteksi pola AI, cek rujukan OpenAlex/Crossref, server MCP). Pola yang disarankan unggahan: agen mewawancarai dulu, "jangan menulis sebelum sepakat, jangan menebak". Karya akademik tetap tunduk aturan integritas kampus. Sumber: B2-#25, #33.
- **Humanizer untuk "menghindari deteksi AI" di tugas kuliah**: dicatat apa adanya dari unggahan; memakainya untuk menyamarkan karya AI sebagai karya sendiri melanggar integritas akademik. Sumber: B2-#111.
- **Model lokal "uncensored"** (Qwen3.5 Heresy/Abliterated, Gemma 4 Heretic, butuh 8 sampai 24 GB RAM/VRAM): pembatas keamanan dihapus; tidak untuk produk. Sumber: B2-#9.
- **AI Job Search (MadsLorentzen)**: https://github.com/MadsLorentzen/ai-job-search. MIT. Claude Code jadi asisten melamar kerja. **freehire**: https://github.com/strelov1/freehire, lowongan IT langsung dari halaman karier. Sumber: B2-#89, #96, #108.
- **Meetily**: https://github.com/Zackriya-Solutions/meetily. Notulen rapat lokal (Whisper + Ollama), rekaman tidak keluar perangkat. Sumber: B2-#94.
- **5 repo untuk jasa**: AutoClip, Remotion, OpenHands, Postiz, MuMuAINovel. Cek lisensi sebelum dipakai untuk klien. Sumber: B2-#91.
- **Sure (we-promise)**: https://github.com/we-promise/sure. Aplikasi keuangan pribadi self-host. Sumber: B2-#93.
- **Repo umum trending**: OpenLogi (pengganti Logitech Options+), QtScrcpy (mirror layar Android ke PC), Godot (engine game, MIT), ReClip (pengunduh video/audio; hormati hak cipta), Microduck (robot bebek RL), jiangshan-map (atlas sejarah interaktif, contoh visualisasi peta-timeline). Sumber: B2-#13, #87, #89.
- **"280 agen spesialis"** (tanpa nama, link lewat DM) dan **"35 agen dalam folder .claude"**: klaim tanpa repo yang bisa diperiksa; komentar meminta bukti produk dan biaya. Sumber: B2-#19, #21, #90.
- **Opelia** (aplikasi kursus AI, tryopelia.app) dan iklan kelas: promosi. Sumber: B2-#8, #79, #108.
- **Unggahan tanpa isi teknis**: B2-#97 (opini memilih Anthropic), B2-#28 OCR (bot pemesanan slot), serta konten religi yang ikut terekstrak di transkrip B2-#23 dan B2-#41 (salah tangkap audio). Dicatat agar indeks lengkap.

# ============================================================
# BLOK H: MATRIKS RINGKAS BAHAN KOMUNITAS (DIPERIKSA 9 NOV 2026)
# ============================================================

*Rangkuman satu baris per bahan agar mudah dibandingkan. Detail, tautan, dan peringatan lengkap ada di bagian yang tertera pada kolom terakhir. Dasar penilaian: halaman publik dibaca lewat pembaca web (kode tidak diaudit, tanggal komit terakhir tidak tampil). "Cocok" dinilai terhadap kit yang berstandar ketat (`AGENTS.md`), bukan terhadap proyek hobi. Bahan yang tidak cocok TETAP dicatat agar keputusannya jelas dan tidak dinilai ulang dari nol.*

Arti kolom "Penilaian": **Cocok** = boleh dipertimbangkan dengan prosedur normal; **Opsional** = bisa bermanfaat tetapi ada catatan; **Hati-hati** = hanya dengan syarat ketat; **Tidak cocok** = bertentangan dengan aturan kit atau berbendera bahaya; **Belum bisa dinilai** = faktanya belum terverifikasi.

| Bahan | Jenis | Label | Penilaian | Alasan singkat | Detail |
|---|---|---|---|---|---|
| Anti-Slop | aturan UI/teks/kode | PARTIALLY VERIFIED | Cocok (sebagai evaluasi) | 40 aturan (bukan 38), MIT; installer menulis ke home dan `--update` menimpa berkas | A 1.1 |
| unslop | skill perbaikan UI | PARTIALLY VERIFIED | Opsional | CC BY 4.0; bagian situs hidup butuh Playwright | A 1.1 |
| replica | skill klon UI + skor | PARTIALLY VERIFIED | Opsional | MIT; butuh Playwright dan ffmpeg; opsi `auth.json` memakai sesi login | A 1.1 |
| Superior Skills | paket skill | PARTIALLY VERIFIED | Opsional | MIT; menulis catatan ke folder dokumen baru (bentrok aturan satu sumber) | A 1.1 |
| RYUX Design Intelligence | skill + CLI | PARTIALLY VERIFIED | Opsional | MIT, early access; `--hook` mengubah konfigurasi Claude Code | A 1.1 |
| UI UX Pro Max | skill desain | UNVERIFIED | Belum bisa dinilai | Hanya dari hasil pencarian; jumlah bintang tidak konsisten | A 1.1 |
| Spec Kit | toolkit spesifikasi | PARTIALLY VERIFIED | Opsional | MIT; tumpang tindih dengan alur kit dan berisiko status ganda | A 1.1 |
| Konoha | orkestrasi multi-agen MCP | PARTIALLY VERIFIED | Tidak cocok | Bukan skill anti-halusinasi; eksekusi shell lewat Telegram, paket tak dipatok, konfigurasi global | A 1.1 |
| Be Ambitious | skill prompt | PARTIALLY VERIFIED | Tidak cocok | Agen bertindak tanpa bertanya dan mendorong izin luas | E 7 |
| figma-console-mcp | MCP Figma | PARTIALLY VERIFIED | Hati-hati | Token teks biasa, mode Cloud kirim data keluar, `figma_execute` kode bebas | A 1.2 |
| Chrome DevTools MCP | MCP browser | PARTIALLY VERIFIED | Tidak cocok (proyek dengan aturan headless) | Telemetri hidup bawaan; bisa menyambung ke Chrome yang berjalan | A 1.2 |
| claude-mem | memori antar sesi | PARTIALLY VERIFIED | Tidak cocok | `curl \| bash`, telemetri bawaan, cloud opsional, promosi token kripto | A 1.2 |
| context-mode | hemat konteks | PARTIALLY VERIFIED | Tidak cocok | Elastic 2.0, hook PreToolUse, menjurnal semua prompt ke DB lokal | A 1.2 |
| beads | pelacak tugas agen | PARTIALLY VERIFIED | Tidak cocok | `bd init` mengubah `AGENTS.md` dan memasang hook | A 1.2 |
| Agentic Bug Hunter | uji serang AI | PARTIALLY VERIFIED | Hati-hati | Mode serang aktif dan password spray; `/scope` tidak terbukti; hanya sandbox | C 1 |
| AiSOC | SOC AI | UNVERIFIED | Belum bisa dinilai | Hanya hasil pencarian; repositori belum dibuka | C 1 |
| Dokploy | panel deploy | PARTIALLY VERIFIED | Hati-hati | Banyak advisory Critical (Jul 2026), `LICENSE_PROPRIETARY.md`, pasang `curl \| bash` | D 1 |
| Coolify | panel deploy | PARTIALLY VERIFIED | Hati-hati | Apache-2.0; advisory Critical dan High (Jun s/d Jul 2026) | D 1 |
| TurboJet | boilerplate SaaS | UNVERIFIED | Belum bisa dinilai | Repositori tidak ditemukan | D 1 |
| Vintrix | aplikasi graf kode | PARTIALLY VERIFIED | Tidak relevan | Bukan alat agen; proyek awal | E 7 |
| Agent Graph Component (ui.knowns.dev) | komponen UI | UNVERIFIED | Belum bisa dinilai | Halaman gagal dibuka, pencarian nihil | E 7 |
| Scion | VCS internal Anthropic | PARTIALLY VERIFIED | Tidak tersedia | Tidak dirilis publik; bukan pengganti git umum | E 7 |
| auth-pddikti | layanan data mahasiswa | PARTIALLY VERIFIED | Tidak cocok | Data pribadi, jalur kemungkinan tak resmi, UU PDP | E 7 |
| Pola Omega | panduan orkestrasi | PARTIALLY VERIFIED | Sebagian dipinjam | Done-when yang dapat dijalankan layak; semua pekerja termurah bentrok dengan kit | playbook AF.6 butir 15 |
| Superpowers (obra) | kerangka alur kerja agen | PARTIALLY VERIFIED | Opsional, hati-hati | MIT, ±314,7 ribu bintang; memasang hook SessionStart dan memaksa alur; telemetri visual companion | A 1.1 |
| Auto-compact, flag izin, model per subagen | fitur Claude Code | VERIFIED (dokumentasi resmi) | Cocok | Dicocokkan dengan dokumentasi resmi 9 Nov 2026 | playbook AF.6 butir 10, 12, 14 |

# ============================================================
# BLOK I: INDEKS 168 UNGGAHAN INSTAGRAM (DIPROSES 24 NOV 2026)
# ============================================================

*Sumber: berkas ekstraksi User `instagram_extracted_posts.md` (keterangan, transkrip, OCR). Tautan Instagram tidak bisa dibuka otomatis (diblokir robots), jadi isi dibaca dari hasil ekstraksi. "RS" = blok di file ini; "PB" = bagian playbook. Unggahan yang gagal diekstrak tetap dicatat. Bahan berikutnya ditambahkan sebagai baris baru di bawah.*

| No | Akun | Unggahan | Isi | Lokasi |
|---|---|---|---|---|
| 1 | @clarisaint | https://www.instagram.com/p/Da9jj1myk8v/ | UI UX Pro Max, 21st.dev, Motion | RS B |
| 2 | @adanxai | https://www.instagram.com/p/DZwfWEuRIOa/ | Ponytail; stack Cursor/Railway/v0/Clerk/Resend | RS A, RS D |
| 3 | @rizki_mhd | https://www.instagram.com/p/Dca08YcSVXe/ | Strix; Daytona | RS C, RS D |
| 4 | @radityaseptian | https://www.instagram.com/p/Dcd2t4yFCEK/ | Pico CSS; n8n/Windmill/Supabase Functions; Stripe/PayPal/Midtrans/Xendit | RS B, RS D |
| 5 | @clarisaint | https://www.instagram.com/p/DcvDIeAvkqN/ | Checklist 20 hal situs nyata | PB D.7.3, R.3 |
| 6 | @dewatatechid | https://www.instagram.com/p/DbutJZ2zao-/ | Login API diserang bot | PB I.7.3 |
| 7 | @albertbarungoding | https://www.instagram.com/p/Dc0gZmUSMnN/ | Magic UI, Vectory, Threlte, Jitter | RS B |
| 8 | @dewatatechid | https://www.instagram.com/p/DcLfnA_z4Kn/ | Refero Styles, Motionsites, Pinterest | RS B |
| 9 | @winston.sugiarto | https://www.instagram.com/p/DbqYVjazc5Q/ | Watermelon UI, Motion Primitives, Manus, Haikei | RS B |
| 10 | @buildwaleesh | https://www.instagram.com/p/DcSlxgRCBPm/ | Bklit UI, GSAP, Spline, Manus | RS B |
| 11 | @adanxai | https://www.instagram.com/p/DbQ9SdYqoNk/ | Antigravity Awesome Skills | RS A 1.1 |
| 12 | - | https://www.instagram.com/p/DaXxrhgTuyn/ | (gagal diekstrak) | - |
| 13 | @garryaudie | https://www.instagram.com/p/Dc6A9UHhopf/ | Apple Design Skill (audit) | RS B |
| 14 | @techwithbrian | https://www.instagram.com/p/DbYFUmIvJNN/ | Checklist keamanan situs vibe code | PB I.7 |
| 15 | @albertbarungoding | https://www.instagram.com/p/DcxRpRME9dL/ | React Bits, Bklit UI, Godly, Manus | RS B |
| 16 | @clarisaint | https://www.instagram.com/p/DZwm7IuxIrK/ | Landing Page Anatomy, Component Gallery | RS B |
| 17 | @garryaudie | https://www.instagram.com/p/Dc6-7dauTf6/ | Scrapling, Cloudflare MCP | RS E 1, RS A 1.2 |
| 18 | @adanxai | https://www.instagram.com/p/Dbg_Ie8SZB9/ | Google Stitch + Stitch MCP, AI Studio | RS B |
| 19 | @clarisaint | https://www.instagram.com/p/DaCZmkVIWmC/ | Tips hackathon | RS G |
| 20 | @dewatatechid | https://www.instagram.com/p/DdHZmGEjvmt/ | Studi kasus situs spa, PageSpeed | RS G, RS D |
| 21 | @albertbarungoding | https://www.instagram.com/p/DdO60J6z71-/ | 20 security check part 1 | PB I.7 |
| 22 | @albertbarungoding | https://www.instagram.com/p/DdMkeaNzu9Q/ | 20 cek situs part 2 (SEO) | PB R.3 |
| 23 | @dede.wrnto | https://www.instagram.com/p/DdQQzjnSjS_/ | Strix | RS C |
| 24 | @awankkaley | https://www.instagram.com/p/DbNfh1ixBys/ | Graphify | RS A 1 |
| 25 | @buildwithai.club | https://www.instagram.com/p/Dbs8-TnKEhL/ | OmniRoute, claude-mem, Headroom, Claude Code Setup, Task Observer | RS A 1.3, RS A 1.2, RS A 1 |
| 26 | @dikawbo | https://www.instagram.com/p/DdUEv0ile9m/ | Apple Design Skill | RS B |
| 27 | @adanxai | https://www.instagram.com/p/DdU6enWB5K8/ | Stack Cursor/Neon/Better Auth/Polar/Railway/Namecheap/Loops/Plausible/Axiom/Exa | RS D |
| 28 | @albertbarungoding | https://www.instagram.com/p/DdRjPkgTPho/ | 20 security check part 2 | PB I.7 |
| 29 | @garryaudie | https://www.instagram.com/p/DdYz-gBjDJG/ | Karpathy Skills | RS A 1 |
| 30 | @sshirg | https://www.instagram.com/p/DchdDmDj37s/ | Taste Skill, Awesome Design, Playwright CLI | RS B, RS A 1.2 |
| 31 | @garryaudie | https://www.instagram.com/p/DZPOmSayeET/ | Tips Markdown, satu fitur per chat, prompt caching | PB AF.6 butir 16 |
| 32 | @buildwaleesh | https://www.instagram.com/p/Dch7huVzp3p/ | Godly, Haikei, Manus, Realtime Colors, React Spring | RS B |
| 33 | @winston.sugiarto | https://www.instagram.com/p/DbA8BUnpinc/ | Tanda AI slop | PB D.7.2 |
| 34 | @tian.fitb | https://www.instagram.com/p/DdgNt4EhcUA/ | SEO dasar | PB R.3 |
| 35 | - | https://www.instagram.com/p/DdgZO_tIyb0/ | (gagal diekstrak) | - |
| 36 | @muneer.exec | https://www.instagram.com/p/DaahEk5SdEj/ | Stack Claude/Supabase/Vercel/Spaceship/Stripe/Resend/Clerk/PostHog/Sentry/Perplexity | RS D |
| 37 | @ctang.md | https://www.instagram.com/p/Dc1vMh9y9ZN/ | Evals dan system design | PB AF.6 butir 23 |
| 38 | @programmerplatmerah | https://www.instagram.com/p/DdUSaQ_hz7g/ | Camoufox | RS E 8, RS F |
| 39 | @aidityasadhakim | https://www.instagram.com/p/Ddi9mvIxS89/ | Rate limiter, kuota, biaya serverless | PB J.4 |
| 40 | @joseph.unemployed | https://www.instagram.com/p/Ddlo_EjtTe3/ | SitePeel | RS B 2, RS E |
| 41 | @tian.fitb | https://www.instagram.com/p/DdoBRAdhBYi/ | GEO: bisnis disebut AI | PB R.3.3 |
| 42 | - | https://www.instagram.com/p/DdmEUZ1t1e-/ | (gagal diekstrak) | - |
| 43 | @garryaudie | https://www.instagram.com/p/DdoUKkvgR-d/ | Kickbacks | RS F |
| 44 | @tinaaiconsulting | https://www.instagram.com/p/DdJubhBRQAU/ | 20 hal pra-rilis + 5 prompt | PB R.3, D.7.3 |
| 45 | - | https://www.instagram.com/p/DdrOw7ItBTu/ | (gagal diekstrak) | - |
| 46 | - | https://www.instagram.com/p/DdrUqyxyeLm/ | (gagal diekstrak) | - |
| 47 | @codingmermaid.ai | https://www.instagram.com/p/DbLZq8zMSbN/ | 10 konsep agentic AI | PB AF.10 |
| 48 | - | https://www.instagram.com/p/DZP6Pi9S1Gu/ | (gagal diekstrak) | - |
| 49 | @aleximan28 | https://www.instagram.com/p/Ddq1BsFu8z1/ | UI UX Pro Max, Emil, Vercel Web Interface Guidelines; 4 keputusan desain | RS B, PB D.7.2 |
| 50 | @thakurr_gauravv | https://www.instagram.com/p/DdviNYUpmsw/ | Kelas HttpError | PB E.4, I.7.1 |
| 51 | @sugiannoor22 | https://www.instagram.com/p/Ddv5Vl3vik1/ | Prototipe di Stitch, Gemini Gem | RS B |
| 52 | @aistewie | https://www.instagram.com/p/DduCV-uMeWx/ | Claude Code Setup | RS A 1 |
| 53 | @fitxai | https://www.instagram.com/p/DdwzT8Ly51Y/ | Munder Difflin | RS A 1.2 |
| 54 | @zeinersyad | https://www.instagram.com/p/DdnGPkTTSiV/ | (akun privat, gagal) | - |
| 55 | @masziraf | https://www.instagram.com/p/DcyQgdwzdUY/ | CodeGraph | RS A 1.3 |
| 56 | @rifqyyusuf | https://www.instagram.com/p/DdyWkD7T0So/ | SkillSpector | RS C, PB AK.6 |
| 57 | @masziraf | https://www.instagram.com/p/DdRJ_NgTnco/ | AI jarang menghapus kode lama | PB AF.6 butir 17 |
| 58 | @haloziq | https://www.instagram.com/p/DdC9_HRj5Rh/ | Tips Claude Artifacts | RS G |
| 59 | @pandurijal | https://www.instagram.com/p/DdLZqCKO-Qq/ | Arkon; roadmap.sh, Exercism, Odin Project, freeCodeCamp | RS E |
| 60 | @millee.md | https://www.instagram.com/p/DcrqbqZRVvC/ | Tanda app vibecoded | PB D.7.2 |
| 61 | @mahanaicoach | https://www.instagram.com/p/Dd378iLM0E7/ | Reverse skill | RS E 8 |
| 62 | @donimas | https://www.instagram.com/p/Dd-6D7MMrrJ/ | Routing model per kompleksitas | PB AF.6 butir 18 |
| 63 | @studywithricho | https://www.instagram.com/p/Dc3iJaoBi7D/ | Watermark Remover | RS F |
| 64 | @rdyzar.24 | https://www.instagram.com/p/Dd_G_1QSF_w/ | Sentry | RS D |
| 65 | @ngurahmayun_code | https://www.instagram.com/p/DeADAC1TYV-/ | COBE | RS B |
| 66 | @sugiannoor22 | https://www.instagram.com/p/DeDvmEnh7KN/ | Gemini Gem UI UX Designer + Stitch | RS B |
| 67 | @brochbuilds | https://www.instagram.com/p/DeF-o6TDR8m/ | Daftar skill teratas | RS A (entri masing-masing) |
| 68 | @itsduology | https://www.instagram.com/p/DeJkLJshCTP/ | Webhook vs WebSocket | PB E.4 |
| 69 | - | https://www.instagram.com/p/DeKIE-8tVbD/ | (gagal diekstrak) | - |
| 70 | @kumail.si | https://www.instagram.com/p/Dd_wlJNqYVv/ | Top 10 skill naik tercepat | RS A (entri masing-masing) |
| 71 | - | https://www.instagram.com/p/DdeTgRuE4yq/ | (gagal diekstrak) | - |
| 72 | @fardannozami | https://www.instagram.com/p/Ddv_o2TTWhH/ | Gitingest, GitDiagram, github.dev | RS E |
| 73 | @classai_id | https://www.instagram.com/p/DeLxct1CjC7/ | Supabase/Vercel plugin, oh-my-claudecode, Chrome DevTools MCP, Classai Router | RS A 1.2, RS A 1.3 |
| 74 | @repopicks | https://www.instagram.com/p/Dd3xTHfALLA/ | Company Brain | RS A 1.2 |
| 75 | @dev.baytchain | https://www.instagram.com/p/DePDZ4pulhT/ | Load balancer, DDoS | PB J.4 |
| 76 | @opusjake | https://www.instagram.com/p/DeQhn6PtJXC/ | Duel Skill | RS A 1 |
| 77 | @homerknowsai | https://www.instagram.com/p/DePXMwDB145/ | Security Audit Skill Cloudflare | RS C |
| 78 | @opusjake | https://www.instagram.com/p/DdysDw5t4Km/ | Arena Skill | RS A 1.2 |
| 79 | @ngurahmayun_code | https://www.instagram.com/p/DeWYrKoT0j3/ | Idempotency key | PB E.4 |
| 80 | @deployedunsafe | https://www.instagram.com/p/Ddv4WR2jU1s/ | DeploySafe, header keamanan | RS C, PB I.7.6 |
| 81 | @cim.labs | https://www.instagram.com/p/DeWuYCzvg7R/ | Token meledak di loop ReAct | PB AF.6 butir 19 |
| 82 | @flowmarqai | https://www.instagram.com/p/DeXNCUlAIHs/ | Court of Claude | RS A 1.2 |
| 83 | @jackroberts___ | https://www.instagram.com/p/DeFcjEyGN9z/ | MiroFish | RS A 1.2 |
| 84 | @nateherkai | https://www.instagram.com/p/DdT_OwyFeoj/ | Taste, Impeccable, Playwright CLI, Awesome Design | RS B |
| 85 | - | https://www.instagram.com/p/DeHgoP8kxyV/ | (gagal diekstrak) | - |
| 86 | @cim.labs | https://www.instagram.com/p/DebxggYvhkd/ | PRD.md dan won't build | PB AD.3 |
| 87 | @dedinugroho.dev | https://www.instagram.com/p/Deb1XKTBhMx/ | 7 repo anti-slop | RS A 1, RS B |
| 88 | @sugiannoor22 | https://www.instagram.com/p/DeeTsuYxRf_/ | Gemini Gem + Stitch | RS B |
| 89 | @nataindata | https://www.instagram.com/p/DeeR2JyNrx-/ | (isi tidak terbaca) | - |
| 90 | @aistewie | https://www.instagram.com/p/Dee4YDBt2Tn/ | SkillSpector, Reticle, Chisel, UI Skills, UI UX Pro Max, Anti-Slop | RS C, RS A, RS B |
| 91 | @fanja.dev | https://www.instagram.com/p/DehU1nlh2Fk/ | Daftar konsep sistem | PB L.3 |
| 92 | @awankkaley | https://www.instagram.com/p/Dejm-O5xLnF/ | Agent Reach | RS A 1.2 |
| 93 | @nataindata | https://www.instagram.com/p/DemPznRtW1j/ | 29 tanda desain vibe coded | PB D.7.2 |
| 94 | @dede.wrnto | https://www.instagram.com/p/DenMgKgStoE/ | daisyUI, Tabler Icons, screenshot-to-code | RS B |
| 95 | @gittrend.io | https://www.instagram.com/p/Deq1je7DsyF/ | /awwwards, Anatomy | RS B, RS A 1 |
| 96 | @imaginetechz | https://www.instagram.com/p/DevPIcApMj8/ | Emil, Impeccable, Taste, Figma MCP, Playwright | RS B |
| 97 | @dewakoding | https://www.instagram.com/p/DewI3kAJuSk/ | shadcn-admin | RS B |
| 98 | @gracebuilds.ai | https://www.instagram.com/p/Dewu_O3yuHT/ | Semgrep | RS C |
| 99 | @gracebuilds.ai | https://www.instagram.com/p/De1PtrMyTqK/ | Semgrep | RS C |
| 100 | @fajarmandorai | https://www.instagram.com/p/De3C1BQjgne/ | Scroll Craft | RS B |
| 101 | @davidm_ai | https://www.instagram.com/p/De2pb1lgvYM/ | Jenis tata letak halaman | PB D.7.6 |
| 102 | @switech_solution | https://www.instagram.com/p/De3uqPAONVs/ | SECURITY.md, CODE_STYLE.md, DATABASE.md, API_GUIDE.md | PB AD.3 |
| 103 | @maxjohnscn | https://www.instagram.com/p/De11l1Nuxn-/ | React Bits, Animos, Arc UI, Planes UI, Swishy AI | RS B |
| 104 | @gitfordesign | https://www.instagram.com/p/De9CZNaANU2/ | Cult UI | RS B |
| 105 | @cracked.artificial | https://www.instagram.com/p/De9cGcTNp9Q/ | File Beaver | RS G |
| 106 | @sugiannoor22 | https://www.instagram.com/p/De_4sdUN-Dq/ | FigCraft | RS B |
| 107 | @twk.dev | https://www.instagram.com/p/DfBv-p4zTp6/ | Watermark Remover | RS F |
| 108 | @hisvill | https://www.instagram.com/p/DfDq4-fBkhE/ | Tim AI 5 langkah | PB AF.6 butir 21 |
| 109 | @garryaudie | https://www.instagram.com/p/DfEv5V1EflL/ | Harvey (kini Sellbird) | RS F |
| 110 | @heinrich.dev | https://www.instagram.com/p/DfE8irxpWsG/ | Scion | RS E 7 |
| 111 | @jackroberts___ | https://www.instagram.com/p/DfFqACnEqyX/ | The Kitchen | RS B |
| 112 | @ihc60435 | https://www.instagram.com/p/DfIT0QsCb_n/ | Skill token saver pencuri kunci; SkillSpector | PB AK.6, RS F, RS C |
| 113 | @itstundeanthony | https://www.instagram.com/p/Dd6izTYiln1/ | 25 prompt (tanpa isi) | RS G |
| 114 | @itstundeanthony | https://www.instagram.com/p/DeMso1YCggD/ | I Have ADHD | RS A 1 |
| 115 | @tunestechtips | https://www.instagram.com/p/DfL-xmPDz6a/ | unslop, Ollama | RS A 1.1, RS E |
| 116 | @rahuliyer.ai | https://www.instagram.com/p/DfOnojTRLbF/ | Browser agen tanpa nama | RS E 8 |
| 117 | @hilmirafiff | https://www.instagram.com/p/DfRiFNdJfdW/ | Alur PRD, IDE, backend, pembayaran, deploy; prompt template | PB AF.6 butir 22, RS D, RS A |
| 118 | @gemaantikahr | https://www.instagram.com/p/DfR1aUTyYgy/ | AgentQL | RS E 8 |
| 119 | @devanrifan | https://www.instagram.com/p/DfRb0aCAKpy/ | LLaVA-OneVision ekstraksi resume | RS G |
| 120 | @galliharmd_ | https://www.instagram.com/p/DfTcpu1jnby/ | Spec Kit | RS A 1.1 |
| 121 | @sugiannoor22 | https://www.instagram.com/p/DfTQ481MQ2Z/ | Alur desain Antigravity dari referensi | RS B |
| 122 | @hilmirafiff | https://www.instagram.com/p/DfUILjuP2uF/ | Alat stack: Turborepo, Dokploy, Polar/DOKU/Mayar | RS D |
| 123 | @aleximan28 | https://www.instagram.com/p/DfUol64uXRj/ | Context Mode | RS A 1.2 |
| 124 | @ngurahmayun_code | https://www.instagram.com/p/DfWwbPoTrb9/ | Dokploy | RS D |
| 125 | @jadimanajer | https://www.instagram.com/p/DfZ8V81vItN/ | Aplikasi notulen visual | RS G |
| 126 | @robbiejeo | https://www.instagram.com/p/Dfe2kxph_rU/ | Gunung es model AI | RS G |
| 127 | @effendidik | https://www.instagram.com/p/DfgQfSmAlDy/ | find-skills | RS A 1.1, PB AK.6 |
| 128 | @hilmirafiff | https://www.instagram.com/p/DfjjPIoBkE-/ | 3 tanda belum siap deploy | PB I.7 |
| 129 | @nofan.ai | https://www.instagram.com/p/DfkO5tiG0g1/ | Bahaya menempel API key ke agen | PB AK.6, I.7.1 |
| 130 | @khadafimuhayat | https://www.instagram.com/p/DfhesKghGJd/ | RTK, CodeGraph, Headroom, Caveman (angka nyata) | RS A 1.3, PB AF.6 butir 20 |
| 131 | @ngurahmayun_code | https://www.instagram.com/p/DfjkNtaz9vX/ | Jev Ultrafast | RS E 8 |
| 132 | @brochbuilds | https://www.instagram.com/p/DflJO1QjO7T/ | 10 skill baru: tstack, PixelFX, Teardown, Stack Diagram | RS A 1, RS B |
| 133 | @netizen.bertanya_ | https://www.instagram.com/p/DflmcQuJIHz/ | Tips CV ATS | RS G |
| 134 | @awananimasi.id | https://www.instagram.com/p/DfkHJPcuow9/ | Founder Skill | RS G |
| 135 | @kapan.produktif | https://www.instagram.com/p/DfXFTdGAfk0/ | Aplikasi notulen rapat | RS G |
| 136 | @awananimasi.id | https://www.instagram.com/p/DfmUDmZysMm/ | Konektor Perplexity, Firecrawl, PostHog, Playwright, Composio | RS A 1.2 |
| 137 | @why_denz | https://www.instagram.com/p/DforvcaKs_N/ | Website ke APK | RS G |
| 138 | @aico.community | https://www.instagram.com/p/Dfonh1xvVKp/ | Career-Ops, Promptfoo, Scroll Craft, last30days | RS G, RS A |
| 139 | @hey_detya | https://www.instagram.com/p/DfY8V-2Oi7b/ | Skill animasi Emil | RS B, PB D.7.5 |
| 140 | @imaginetechz | https://www.instagram.com/p/DfGYyqWpn9R/ | Apple Look + Apple Motion | RS B |
| 141 | @hey_detya | https://www.instagram.com/p/DfTe9gEOTv4/ | 3 hal sebelum publish (env, RLS) | PB I.7 |
| 142 | @fauzanartga | https://www.instagram.com/p/DfwigYkE29E/ | Motion.dev, anime.js, shadcn charts | RS B |
| 143 | @github_god | https://www.instagram.com/p/Dfwlh8pih7s/ | CloakBrowser | RS E 8, RS F |
| 144 | @vincent.techguy | https://www.instagram.com/p/De7DR3dPES1/ | Agent Reach | RS A 1.2 |
| 145 | @o.lipeeduardo | https://www.instagram.com/p/DfxmH-UBDhT/ | GODMOD3 | RS F |
| 146 | @krishandshiv | https://www.instagram.com/p/DdhUimstrag/ | SEO dasar + Google Business Profile | PB R.3 |
| 147 | @kapan.produktif | https://www.instagram.com/p/DfrovoVIU5l/ | Aplikasi notulen rapat | RS G |
| 148 | @jinkaida.ai | https://www.instagram.com/p/Df0vzG8Mf2f/ | Whisper, Flowise, n8n, Uptime Kuma, Chatwoot | RS E, RS G |
| 149 | @octgiristya | https://www.instagram.com/p/Df3RhaeBAEz/ | Lapisan keamanan SOC | PB I.10 |
| 150 | @studywithricho | https://www.instagram.com/p/Df52wCZiXCc/ | Grim Prompter | RS C, PB I.9 |
| 151 | @learningwithezha | https://www.instagram.com/p/Df7C9Lml6EG/ | last30days | RS A 1 |
| 152 | @ox8erlin | https://www.instagram.com/p/Df6XvWwN6KB/ | Rune (UI Rust) | RS E |
| 153 | @aishift.id | https://www.instagram.com/p/Df62MnvJ7RJ/ | agentmemory, OpenViking, Browser Use, Awesome Harness Engineering, Cybersecurity Skills, Diagram Design, Scientific Agent Skills | RS A, RS C, RS E |
| 154 | @crissasystems | https://www.instagram.com/p/DgBYM5AOkCS/ | 8 dokumen sebelum vibe coding | PB AD.3 |
| 155 | @ngurahmayun_code | https://www.instagram.com/p/De3zISrzf2a/ | Remotion | RS A 1.1, RS E |
| 156 | @studywithsisca | https://www.instagram.com/p/Df7U2dokuoo/ | Craft Anything | RS E 8, RS F |
| 157 | @charles.unemployed | https://www.instagram.com/p/Dfh24cUh4KF/ | Istilah desain | PB D.7.6 |
| 158 | @hmdn_sy | https://www.instagram.com/p/Df9UJmzIQWT/ | Konektor (sama dengan #136) | RS A 1.2 |
| 159 | @brochbuilds | https://www.instagram.com/p/Df-P79tjlbl/ | Top skill by stars | RS A (entri masing-masing) |
| 160 | @jamieshuell | https://www.instagram.com/p/Df8LDwBs9nz/ | Peta belajar AI | RS G |
| 161 | @wise1x_ | https://www.instagram.com/p/De5XqZyMYfA/ | Tugas agen pribadi | RS G, PB AF.6 butir 21 |
| 162 | @githunt.sh | https://www.instagram.com/p/Df-OIaqgGZy/ | WinRust | RS G |
| 163 | @talkinggemin_ | https://www.instagram.com/p/Df-bxZsyfwb/ | Gemini untuk video | RS G |
| 164 | @galliharmd_ | https://www.instagram.com/p/Df_RLnZjs2g/ | Rich Results Test | RS D, PB R.3 |
| 165 | @adanxai | https://www.instagram.com/p/Df88dn3heUN/ | Istilah AI | PB AF.10 |
| 166 | @novski.dev | https://www.instagram.com/p/DgAArLmMs4x/ | Kiri | RS D |
| 167 | @arif_sanpinim | https://www.instagram.com/p/DgBjA92j70D/ | Claude-BugHunter | RS C |
| 168 | @devwithsodiq | https://www.instagram.com/p/DgCzx-HCPrL/ | Hardening SSH | PB M.3 |

# ============================================================
# BLOK J: INDEKS 112 UNGGAHAN THREADS DAN TIKTOK (BAHAN KEDUA, DIPROSES 24 NOV 2026)
# ============================================================

*Sumber: berkas ekstraksi User `results.jsonl` / `instagram_extracted_posts.md` (112 unggahan: 79 Threads, 33 TikTok; keterangan, transkrip, OCR). Label "B2-#n" di katalog merujuk nomor di tabel ini. Kolom "Isi" adalah catatan ringkas pemrosesan. Unggahan Threads sering memuat balasan orang lain; yang dicatat adalah isi yang relevan dengan pengembangan software, sedangkan promosi di balasan dicatat di BLOK F bila berisiko.*

| No | Platform | Akun | Unggahan | Isi | Lokasi |
|---|---|---|---|---|---|
| 1 | Threads | @ysyrudolf | https://www.threads.com/share/Geq2RRkzo | Alur 5 langkah (PRD, test case/BDD, API contract + ERD, template UI, FE dulu); Mailketing | PB AF.6, RS D |
| 2 | Threads | @mikhailaimandev | https://www.threads.com/share/F_dhU7Ger | stack Next/React/Vue+Laravel+PostgreSQL+R2/S3+Redis+Docker+VPS+EasyPanel/Coolify | RS D |
| 3 | Threads | @mikhailaimandev | https://www.threads.com/share/F4CqVlQQ_ | stack Next/React/Vue+Laravel+PostgreSQL+R2/S3+Redis+Docker+VPS+EasyPanel/Coolify | RS D |
| 4 | Threads | @ardi.develop | https://www.threads.com/share/DiQcC5hvm | Matt Pocock skills alur oneshot/grill-with-docs/wayfinder/to-spec/to-tickets | RS A (ada) + PB AF.6 |
| 5 | Threads | @rammcodes_ | https://www.threads.com/share/DT5uCm4BM | Safe-Anything (Rust scanner 72 aturan, pembuat Rust-Anything) UNVERIFIED; cloudflare/security-audit-skill MIT 74k 6 fase | RS C (ada, update URL) |
| 6 | Threads | @ai.capruk | https://www.threads.com/share/EJiCZ3RQy | agent-autoloop (KKKKhazix/agent-autoloop 6.3k), AnyModelBot (5k), ai-employees (909) | RS A 1.2 |
| 7 | Threads | @peka.ai.id | https://www.threads.com/share/Dt9rPrU30 | Godogen (skill Godot/Bevy/three.js) -> RS B/E; apimurah.com (token murah, model uncensored) | BAHAYA |
| 8 | Threads | @dede.wrnto | https://www.threads.com/share/FxQOoqwbL | VoltAgent/awesome-agent-skills (1000+), Cybersecurity skills, Huashu Design, Claude SEO, Video Shortcraft (remotion) -> RS A/B/D/E; Opelia | luar |
| 9 | Threads | @alphabatcher | https://www.threads.com/share/GhqzqHWsi | model lokal uncensored (Qwen Heresy/Abliterated, Gemma Heretic) | RS G + peringatan |
| 10 | Threads | @rapii_wehhh | https://www.threads.com/share/GqTgXqveM | dsh-our-free-model plugin DeepSeek Harness via OpenCode Zen + Kilo gateway gratis | RS A 1.3 BAHAYA-ish |
| 11 | Threads | @heytanzil | https://www.threads.com/share/K_eKDGCyR | jiro.build, header.design, recent.design, landdding.com, fontinlogo.com | RS B |
| 12 | Threads | @adrien.ninet | https://www.threads.com/share/FxrUIzJZw | Stageshow (benjitaylor 3.5k), Vercel web design guidelines, Anthropic frontend-design, Kubai icons (logiaweb.net) | RS B |
| 13 | Threads | @novski.dev | https://www.threads.com/share/DslEwfTyJ | jiangshan-map (atlas sejarah interaktif) | RS G |
| 14 | Threads | @limitless.minds.in | https://www.threads.com/share/HzrdScPdn | shadcn, Aceternity UI, Magic UI, Tailwind, Vercel | RS B |
| 15 | Threads | @limitless.minds.in | https://www.threads.com/share/EDTRIqipk | shadcn, Aceternity UI, Magic UI, Tailwind, Vercel | RS B |
| 16 | Threads | @textura.eu | https://www.threads.com/share/FN7tk72gs | getlayers.ai, mobbin.com, cta.gallery, grainient.supply, reelfolio.io, snalb.com | RS B |
| 17 | Threads | @zakhisyahh | https://www.threads.com/share/FOqjbso3P | addyosmani/agent-skills (ada) 114.8k; komentar boros token | RS (lihat entri) |
| 18 | Threads | @yosephgratika | https://www.threads.com/share/EDDscxbYM | repo github.com/curso... untuk audit CLAUDE.md (UNVERIFIED) | RS (lihat entri) |
| 19 | Threads | @mrflmnl | https://www.threads.com/share/IP46hjZhf | 35 agen di .claude 7 departemen (mirip Agency Agents, ada) | RS (lihat entri) |
| 20 | Threads | @veridistech | https://www.threads.com/share/IeaokYp_W | debat antislop (boros konteks); ui.knowns.dev | RS B |
| 21 | Threads | @mrflmnl | https://www.threads.com/share/DdVVs144m | 35 agen di .claude 7 departemen (mirip Agency Agents, ada) | RS (lihat entri) |
| 22 | Threads | @veridistech | https://www.threads.com/share/IOz9TO9pp | debat antislop (boros konteks); ui.knowns.dev | RS B |
| 23 | Threads | @forta.technology | https://www.threads.com/share/KijwJX2f8 | pagesource (pip install pagesource, Playwright capture sumber web JS) vs HTTrack | RS E |
| 24 | Threads | @itsfedor | https://www.threads.com/share/KonAB0itQ | repo github.com/Autom... "mupai api" (gratis di depan, bayar API; komentar sebut scam) UNVERIFIED BAHAYA | RS (lihat entri) |
| 25 | Threads | @okkydj | https://www.threads.com/share/DfVTl5VUS | skill proposal-skripsi-skill (bimajanuri), indonesian-academic-writing (azkadani214) -> RS G; tips "tanya dulu jangan nebak" | PB; Karpathy 232k (ada) |
| 26 | Threads | @adzibilal_ | https://www.threads.com/share/HHPv-a_DC | gbrain (Garry Tan, ~32k) second brain agen | RS A 1.2 |
| 27 | Threads | @duchan.jo | https://www.threads.com/share/F5aNB86U5 | tapflow (jo-du.../tapflow 1.8k, uji app iOS/Android lewat browser, self-host, MCP; simulator butuh Mac) | RS E |
| 28 | Threads | @razeliondotcom | https://www.threads.com/share/MC-2sx0sx | prompt "file saja, jangan tanya" | PB AF.6 sebagai contoh yang BERTENTANGAN dengan aturan kit |
| 29 | Threads | @capturewithcaptour | https://www.threads.com/share/DvSFqds3E | RTK uji sandbox: per sesi 5-18%, output perintah 20-40% | PB AF.6 butir 20 |
| 30 | Threads | @heytanzil | https://www.threads.com/share/FQSyIexj4 | jiro.build (MCP 1400+ desain), designspells.com, refero styles, supahero.io, mobbin | RS B |
| 31 | Threads | @albertirgi | https://www.threads.com/share/D5N_I79m5 | replica (ada) | RS (lihat entri) |
| 32 | Threads | @f_muhtadi | https://www.threads.com/share/GACXg1yNX | Chamjo MCP (chamjo.design/mcp) | RS B UNVERIFIED |
| 33 | Threads | @frchngstn | https://www.threads.com/share/IbENbrL-s | MenulisCep4t (FRCHN-GSTN/MenulisCep4t; dokumen akademik Indonesia Typst+Pandoc, EYD/KBBI, OpenAlex/Crossref, MCP) | RS G |
| 34 | Threads | @farismas.ud | https://www.threads.com/share/F0-rQ6zDj | tips: CLI, cek bentrok skill, plan mode, AGENTS.md + SOUL.md (soul.md), memori lokal claude-mem / Obsidian+Graphify -> PB AF.6; SOUL.md | RS A UNVERIFIED |
| 35 | Threads | @naufal.hamidy | https://www.threads.com/share/EHzPjDyz1 | kombinasi: UI baru = UI UX Pro Max + Taste; UI lama = Impeccable; gabung Superpowers | PB D.7 |
| 36 | Threads | @yurizaldo | https://www.threads.com/share/FZJiQLHhN | RYUX (ada) | RS (lihat entri) |
| 37 | Threads | @yurizaldo | https://www.threads.com/share/FzQYfovx- | RYUX (ada) | RS (lihat entri) |
| 38 | Threads | @albertirgi | https://www.threads.com/share/IBfakYt0G | replica (ada) | RS (lihat entri) |
| 39 | Threads | @akbarhann | https://www.threads.com/share/EAj9hkq7k | auth-pddikti (ada, BAHAYA) | RS (lihat entri) |
| 40 | Threads | @itskodeka | https://www.threads.com/share/FrNyrbTkm | Superior Skills (ada) | RS (lihat entri) |
| 41 | Threads | @andy.silva270114 | https://www.threads.com/share/FTovIklCa | Konoha: komentar - menghapus folder agents/ dan conversations/ Antigravity, menimpa settings.json, pasang hook | perkuat BAHAYA |
| 42 | Threads | @miqdadbadjuber | https://www.threads.com/share/FML0i6SJU | anti-slop (ada) | RS (lihat entri) |
| 43 | Threads | @angga.csv | https://www.threads.com/share/EBLmcngFZ | figma-console-mcp (ada) + cara pasang (remote SSE figma-console-mcp.southleft.com/sse; lokal plugin bridge manifest; token figd_); FigCraft = ... | RS B |
| 44 | Threads | @nalardev | https://www.threads.com/share/EGBMK88k9 | figma-console-mcp (ada) + cara pasang (remote SSE figma-console-mcp.southleft.com/sse; lokal plugin bridge manifest; token figd_); FigCraft = ... | RS B |
| 45 | Threads | @meta.ai | https://www.threads.com/share/IPCvEuX0f | figma-console-mcp (ada) + cara pasang (remote SSE figma-console-mcp.southleft.com/sse; lokal plugin bridge manifest; token figd_); FigCraft = ... | RS B |
| 46 | Threads | @m_ramdhannr | https://www.threads.com/share/Iqs8f3WCP | figma-console-mcp (ada) + cara pasang (remote SSE figma-console-mcp.southleft.com/sse; lokal plugin bridge manifest; token figd_); FigCraft = ... | RS B |
| 47 | Threads | @faizintifada | https://www.threads.com/share/G2nK5Yd6- | figma-console-mcp (ada) + cara pasang (remote SSE figma-console-mcp.southleft.com/sse; lokal plugin bridge manifest; token figd_); FigCraft = ... | RS B |
| 48 | Threads | @farismas.ud | https://www.threads.com/share/FO9i1JSiG | tips: CLI, cek bentrok skill, plan mode, AGENTS.md + SOUL.md (soul.md), memori lokal claude-mem / Obsidian+Graphify -> PB AF.6; SOUL.md | RS A UNVERIFIED |
| 49 | Threads | @mardoyyy | https://www.threads.com/share/Gk5SJj3JT | tips codebase-memory (kode) + graphify (non-kode) + karpathy + handover prompt + progress.md | PB AF.6 |
| 50 | Threads | @ibnu.rasikh | https://www.threads.com/share/EKeQp3Uf4 | CLAUDE_CODE_AUTO_COMPACT_WINDOW=300000 + --dangerously-skip-permissions (BAHAYA); beads; t3code (ganti model di tengah) | PB AL / RS A |
| 51 | Threads | @gentra | https://www.threads.com/share/D4T1RugV8 | tips: Opus planner/reviewer, Sonnet builder; autocompact 300-400k; pecah task ke subagen; long-running: skrip loop, jangan bangunkan agen mahal; jangan pasang ... | PB AF.6/AL |
| 52 | Threads | @andrasoemitro | https://www.threads.com/share/DcHPiDByC | SANITY anti-hallucination skill (verycoolapps/sanity-anti-hallucination-skill) | RS A UNVERIFIED |
| 53 | Threads | @sudo_notrust | https://www.threads.com/share/F8S3EAF6o | Vintrix (ada) | RS (lihat entri) |
| 54 | Threads | @itskodeka | https://www.threads.com/share/O0ioXkPxz | Superior Skills vs Superpowers (tumpang tindih) | catatan |
| 55 | Threads | @_amrhba | https://www.threads.com/share/FY4PPlqRW | 6 dokumen PRD/TRD/AFD/DBD/BSD/IPD (Michael Kocher) | PB AD.3 (ada) |
| 56 | Threads | @tech.bro123_ | https://www.threads.com/share/ENH2NxoDA | 19 Claude Agents audit SEO (repomaniac.com; claude-seo) | RS D |
| 57 | Threads | @miqdadbadjuber | https://www.threads.com/share/JQVh7-RIy | antislop.ai.id situs; antislop wajib pakai design.md; Thermos plugin Cursor (audit "termonuklir", aturan 1000 baris) | RS B |
| 58 | Threads | @miqdadbadjuber | https://www.threads.com/share/GYBh8ycPN | antislop.ai.id situs; antislop wajib pakai design.md; Thermos plugin Cursor (audit "termonuklir", aturan 1000 baris) | RS B |
| 59 | Threads | @dkotama | https://www.threads.com/share/FV0QehXD6 | Opus planning/review, Haiku/Sonnet coding; skill pembagian tugas github.com/kele... (UNVERIFIED) | PB AF.6 |
| 60 | Threads | @peterwilliu | https://www.threads.com/share/Bn06aWra9W | codebase memory, batas konteks 30% lalu handover, jangan generate gambar/ppt bareng; model default per agen | PB AF.6 |
| 61 | Threads | @ciptadwipajayaa | https://www.threads.com/share/DzLXL79f0 | REA 170k+ (ada); Awesome reverse engineered (17.697 tool, search site, skill, MCP; @irsanrochendi) UNVERIFIED | RS E |
| 62 | Threads | @vinnnlai | https://www.threads.com/share/FDo7fNcq8 | footer.design, navbar.gallery, pricingpages.design, cta.gallery, supahero.io, unsection.com | RS B |
| 63 | Threads | @anggieirawan | https://www.threads.com/share/ETCoOpkKp | cloudflare/security-audit-skill (6 fase recon>hunt>verify adversarial>report; butuh subagen paralel, Node, sandbox; pasangkan dengan SAST; tidak tangkap logic flaw) | RS C update |
| 64 | Threads | @maz_iwan | https://www.threads.com/share/Erl2D1Ui8 | GMST Scraper Google Maps (exe OneDrive, Indonesia) BAHAYA (exe tak dikenal, ToS Google); panduan Google Maps profil | RS G/F |
| 65 | Threads | @rivaldiekaptr | https://www.threads.com/share/EKK0F1gt3 | Knowledge Work Plugins (ada) 27.5k | RS (lihat entri) |
| 66 | Threads | @artificial.corner | https://www.threads.com/share/EDXXAgoic | skill animasi: CloudAI-X/threejs-skills, greensock/gsap-skills (resmi), zanwei/design-dna, lottiefiles/motion-design-skill, AThevon/genjutsu | RS B |
| 67 | Threads | @kern._dev | https://www.threads.com/share/QJH8C7YV0 | Matt Pocock skills 282k: /grill-me, ringkas, TDD loop, survey arsitektur | RS A (ada) update |
| 68 | Threads | @borderid_ | https://www.threads.com/share/GqV9kHkZK | addyosmani agent-skills alur ide>plan>build>test | ada |
| 69 | Threads | @purboyndra | https://www.threads.com/share/Bk9POHQ7i0 | cloudflare/security-audit-skill (6 fase recon>hunt>verify adversarial>report; butuh subagen paralel, Node, sandbox; pasangkan dengan SAST; tidak tangkap logic flaw) | RS C update |
| 70 | Threads | @githubprojects | https://www.threads.com/share/BoCj9utRPu | oh-my-opencode? (osp.fyi/oh-my..., orkestrator 7 agen routing kualitas/kecepatan/biaya) UNVERIFIED | RS A 1.2 |
| 71 | Threads | @au45__ | https://www.threads.com/share/FIFWEsmi9 | Wondel Agent Skills (65 skill PM/Product/UX/SA/Arsitektur/Dev) UNVERIFIED | RS A |
| 72 | Threads | @humehume | https://www.threads.com/share/PzqKTskib | kantor-agent (humaedihume/kantor-agent, visualisasi 3D kantor virtual proses Claude Code, plugin) | RS A 1.2/G |
| 73 | Threads | @firdaus1453 | https://www.threads.com/share/IQrQ9wpWh | GreenWizard template KMP/Android (kmp.libstudio.my.id) dengan agents.md + skills | RS D/E |
| 74 | Threads | @harikahono | https://www.threads.com/share/Q7f0DNU-G | setup: Ponytail, Context7, skill per framework BE, Impeccable, Figma MCP; Ponytail otomatis via config | PB AF.6 |
| 75 | Threads | @yzsmann | https://www.threads.com/share/Drw42IqqU | setup: ChatGPT orkestrator + Codex builder; AGENTS.md + state otorisasi per slice; builder/reviewer pisah; agent-browser, Serena (semantic), Context7 on-demand, ... | RS A 1.2 |
| 76 | Threads | @wisnu_n | https://www.threads.com/share/Doghj7jlA | MetaGPT (FoundationAgents/MetaGPT) | RS A 1.2 |
| 77 | Threads | @fatkhul.zoro | https://www.threads.com/share/EviCrriiY | designprompts.dev; deploy gratis Cloudflare Pages | RS B, RS D |
| 78 | Threads | @happyhartono2012 | https://www.threads.com/share/Gk-Kaz6T_ | agentic-dag (lumintulogic/agentic-dag, DAG skill + notifikasi telegram + web UI); PRD terpisah dari AGENTS.md | RS A 1.2, PB |
| 79 | Threads | @rubyabdullah.ai | https://www.threads.com/share/FKpYBJOnF | tips: AGENTS.md berisi batasan, arsitektur singkat+data model, task kecil, acceptance criteria | PB (sudah sejalan) |
| 80 | TikTok | @haloziq | https://www.tiktok.com/@haloziq/photo/7683697089632603413?lang=id-ID | haloziq 8 prompt (ada di PB AF.7) | RS (lihat entri) |
| 81 | TikTok | @aiwithaidityas | https://www.tiktok.com/@aiwithaidityas/video/7687934787830566165?lang=id-ID | KONSEP rate limiter: fixed window, sliding window, token bucket, leaky bucket; tempat: klien/gateway/LB/backend; state terdistribusi | PB J.4 |
| 82 | TikTok | @pensourceid | https://www.tiktok.com/@pensourceid/photo/7689451483502398728?lang=id-ID | hosting gratis: Cloudflare Pages (500 build/bln), Netlify (300 kredit/bln), Vercel Hobby (nonkomersial), GitHub Pages (bukan bisnis); DB gratis: Supabase, Neon, Turso ... | RS D |
| 83 | TikTok | @yunike_puspita | https://www.tiktok.com/@yunike_puspita/photo/7665708800246172949?lang=id-ID | 10 skill terbanyak dipasang (skills.sh 9 Jun 2026): find-skills 1,9jt, frontend-design 521rb, agent-browser 432rb, remotion-best-practices 359rb, skill-creator 260rb, ... | RS A 1.1 update |
| 84 | TikTok | @pensourceid | https://www.tiktok.com/@pensourceid/photo/7689971718349147399?lang=id-ID | Archify, OpenMAIC, OpenSEO (butuh DataForSEO berbayar), Omarchy, VoiceStudio, Screenshot to Code, MiniMind, FreeLLMAPI (ada semua) + tips cek README/lisensi/biaya/uji ... | catatan |
| 85 | TikTok | @ccs.id | https://www.tiktok.com/@ccs.id/photo/7690554252640423169?lang=id-ID | 4 kebiasaan keamanan: no hardcode key, npm audit/Dependabot, validasi input/ORM, jangan tampilkan stack trace | PB I.7 (ada) |
| 86 | TikTok | @kreativa.dev | https://www.tiktok.com/@kreativa.dev/photo/7696040373155630354?lang=id-ID | Archify (tt-ali/archify 82.7k, npx skills add tt-ali/archify -g), AnyPS5, REA (morluto/rea 173k; npx rea-agents setup; Hopper/Ghidra/IDA), Anatomy ... | RS update URL |
| 87 | TikTok | @pensourceid | https://www.tiktok.com/@pensourceid/photo/7696482013838167314?lang=id-ID | Unsloth (Apache/AGPL), LibreTranslate (AGPL), OpenLogi, QtScrcpy, Godot, LLM Wiki (nashsu/llm_wiki GPL-3.0), Hister (asciimoo/hister AGPL), ReClip (averygan/reclip) | RS E/G |
| 88 | TikTok | @neuraxs | https://www.tiktok.com/@neuraxs/photo/7697555146594635028?lang=id-ID | talorys (rociiu/talorys, agen pribadi di Cloudflare Workers, npx create-talorys), handwired (chenglou), manimgx (academa-labs, Manim Rust GPU), solid-glass ... | RS |
| 89 | TikTok | @pensourceid | https://www.tiktok.com/@pensourceid/photo/7699935666729274631?lang=id-ID | claude-howto (luongnv89, MIT 43.8k), freehire (luar), Impeccable (pbakaus, Apache-2.0, npx impeccable install), Microduck (luar), pensourceid.lol (kurasi repo ID), ... | RS |
| 90 | TikTok | @freddiekashawan_ | https://www.tiktok.com/@freddiekashawan_/video/7694232200828423442?lang=id-ID | 280 agen spesialis (tanpa nama) | UNVERIFIED/luar |
| 91 | TikTok | @aishift.id | https://www.tiktok.com/@aishift.id/video/7706086325467811092?lang=id-ID | 5 repo jual jasa: AutoClip, Remotion, OpenHands, Postiz, MuMuAINovel | RS G |
| 92 | TikTok | @garryaudie | https://www.tiktok.com/@garryaudie/video/7705381951926013185?lang=id-ID | Founder Skill (ada) | RS (lihat entri) |
| 93 | TikTok | @xmfaiq | https://www.tiktok.com/@xmfaiq/photo/7707604525598739719?lang=id-ID | GoogleChrome/modern-web-guidance (Apache-2.0 8.5k), openai/codex-security, we-promise/sure (keuangan self-host), vercel-labs/agent-desktop, NVIDIA/auto-ontology | RS |
| 94 | TikTok | @dede.wrntoo | https://www.tiktok.com/@dede.wrntoo/photo/7711222680518790421?lang=id-ID | Agent Reach, Dokploy, Meetily (Zackriya-Solutions/meetily), REA Video (JuneYaooo/rea-video), MotionClone (motionclone.lol), ffmpeg-skill (kajisho5/ffmpeg-skill), ... | RS |
| 95 | TikTok | @sentralkomputer_citos | https://www.tiktok.com/@sentralkomputer_citos/photo/7711048552616676628?lang=id-ID | Hue (hueapp.io, skill design system dari brand), UI UX Pro Max (uipro init --ai antigravity), Taste (tasteskill.dev), Impeccable, Jakub Krehel skills (npx skills add ... | RS B |
| 96 | TikTok | @pensourceid | https://www.tiktok.com/@pensourceid/photo/7698290450817420552?lang=id-ID | AI Job Search (MadsLorentzen/ai-job-search), Orca (stablyai/orca dasbor multi-agen), claude-plugins-official, CLI-Anything (HKUDS), ai-memory (akitaonrails), ... | RS |
| 97 | TikTok | @tooday.as | https://www.tiktok.com/@tooday.as/video/7710569044914703636?lang=id-ID | opini Anthropic | luar |
| 98 | TikTok | @darsantopatola | https://www.tiktok.com/@darsantopatola/video/7698177974146960647?lang=id-ID | n8n Agents vs Hermes Agent | RS E |
| 99 | TikTok | @george.automates | https://www.tiktok.com/@george.automates/photo/7705903981985287444?lang=id-ID | tier list skill (HyperFrames, Skill Creator, Superpowers, UI UX Pro Max S+; Caveman, Herk Edit Kit, Humanizer, Frontend Design; ...) | catatan |
| 100 | TikTok | @pensourceid | https://www.tiktok.com/@pensourceid/photo/7700979211716054279?lang=id-ID | Cindy (makecindy/cindy), ThinkRail (JetBrains/thinkrail), OpenUI (thesysdev/openui), Skill Recorder (microsoft/skill-recorder), AstrBot (AGPL), TUIOS, Postiz (AGPL), ... | RS |
| 101 | TikTok | @kreativa.dev | https://www.tiktok.com/@kreativa.dev/photo/7691574253967265032?lang=id-ID | shadcn-admin, project-based-learning, gitdiagram, impeccable, awesome-free-llm-APIs | RS |
| 102 | TikTok | @kreativa.dev | https://www.tiktok.com/@kreativa.dev/photo/7690841899665771797?lang=id-ID | laya (NandhaKishorM/laya), ECC Everything Claude Code (affaan-m/ECC 269k; ecc.tools), cc-switch (farion1231/cc-switch; ganti provider), paperclip (ada), hypit ... | RS |
| 103 | TikTok | @joki.proyek | https://www.tiktok.com/@joki.proyek/video/7691994552273505544?is_from_webapp=1&sender_device=pc | KONSEP istilah AI: tokenization, overfitting, knowledge distillation | PB AF.10 |
| 104 | TikTok | @createdbywan | https://www.tiktok.com/@createdbywan/video/7684997569952386324?is_from_webapp=1&sender_device=pc | 4 bot AI di VPS Tencent Lighthouse (Hermes) + 9Router | RS E UNVERIFIED |
| 105 | TikTok | @verie.design | https://www.tiktok.com/@verie.design/video/7668651042283736341?is_from_webapp=1&sender_device=pc | font Plus Jakarta Sans; tips memilih font | PB D.7 |
| 106 | TikTok | @imma.uiux | https://www.tiktok.com/@imma.uiux/photo/7663165537404407061?is_from_webapp=1&sender_device=pc | Claude Workforce 42 skill 7 crew (superpowers, context7, mcp builder, skill creator, webapp testing, claude-mem, frontend-design, web-artifacts, canvas-design, ... | RS A catatan |
| 107 | TikTok | @garryaudie | https://www.tiktok.com/@garryaudie/video/7665735701845019925?is_from_webapp=1&sender_device=pc | Everything Claude Code (ECC) 181 skill 47 subagent 79 command | RS A |
| 108 | TikTok | @buildwithangga | https://www.tiktok.com/@buildwithangga/photo/7671995899262127380?is_from_webapp=1&sender_device=pc | I Have ADHD, AI Job Search, Strix, Open Generative AI (Anil-matcha, 400+ model gambar/video), OpenSEO, book-to-skill (virgiliojr94/book-to-skill), OmniRoute, Open ... | RS |
| 109 | TikTok | @velora_agency_ | https://www.tiktok.com/@velora_agency_/photo/7669039197155527944?is_from_webapp=1&sender_device=pc | IDE: Antigravity, Cursor (SDK), Qoder, Zed | RS D |
| 110 | TikTok | @appmillers | https://www.tiktok.com/@appmillers/photo/7669528746608594184?is_from_webapp=1&sender_device=pc | 22 skill: superpowers 260k, gstack 124k, caveman, ponytail, codex-in-claude, i-have-adhd; ui-ux-pro-max, taste, impeccable, hyperframes, emil, gsap; skill-creator, ... | RS A |
| 111 | TikTok | @kreativa.dev | https://www.tiktok.com/@kreativa.dev/photo/7682360290813545749?is_from_webapp=1&sender_device=pc | caveman (juliusbrussee/caveman 103.8k), humanizer (blader/humanizer; dipakai hindari deteksi AI untuk tugas -> catatan etika), marketingskills (coreyhaines31) | ada |
| 112 | TikTok | @its_baqi | https://www.tiktok.com/@its_baqi/photo/7621984121845304596?is_from_webapp=1&sender_device=pc | skill Antigravity: UI UX Pro Max, Antigravity Awesome Skills, Skillx (skillx.sh), Claude SEO | RS |
