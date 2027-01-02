# RESOURCES.md
# Katalog Skill, Plugin, MCP, Rules & Alat Agen untuk Vibe Coding
# ============================================================
# Status: KATALOG REFERENSI MURNI (Bukan Dokumen Kebijakan Wajib)
# ============================================================

Isi file ini HANYA katalog skill, plugin, MCP, rules, dan alat untuk agen coding, lengkap dengan URL dan penjelasan.
Checklist, tips, konsep, istilah, dan prompt dipindah ke folder `playbook/` (kit) sejak 24 Nov 2026; pustaka UI, alat
keamanan, layanan, dan alat SEO dipindah di 1.5.0 (lihat "Peta pindahan" di bawah).
Alat yang WAJIB dipasang di setiap proyek (keputusan User) TIDAK ditentukan di sini, tetapi di `ESSENTIAL_STACK.md`.

---

### [SIFAT DAN KEDUDUKAN FILE INI]
1. **Katalog, bukan kebijakan**: aturan master tetap di `AGENTS.md` (Layer 1) dan `.agents/` (Layer 2). Bila berbeda, `AGENTS.md` yang menang.
2. **Tidak ada kewajiban pemasangan**: Main Agent memilih secara selektif berdasarkan kebutuhan task, manfaat, risiko, lisensi, dan kompatibilitas.
3. **Pihak ketiga tidak tepercaya secara bawaan**: pemasangan alat baru (`npx`, `pip`, `npm`, `curl`, MCP, plugin) WAJIB persetujuan eksplisit User. Prosedur pemeriksaan: playbook AK.6.
4. **Kemandirian proyek**: menu opsi terkurasi, bukan cetak biru.
5. **Cara menambah entri**: tambahkan ke blok yang sesuai dengan format di bawah dan cantumkan sumber. Checklist/tips/konsep, pustaka, layanan, dan alat keamanan masuk playbook (peta di bawah), bukan ke sini.
6. **Sumber "IG #n", "B2-#n", dan "IG27-n"**: nomor unggahan komunitas ("IG27" = bahan 2 Jan 2027). Indeksnya (dulu BLOK I dan J), BLOK G, dan BLOK H ada di arsip pemelihara kit, tidak ikut kit.

---

### PANDUAN LABEL STATUS REFERENSI
- `[STATUS: VERIFIED]` — diuji/diverifikasi secara teknis (fungsi, keamanan, lisensi), atau situs resmi yang jelas.
- `[STATUS: PARTIALLY VERIFIED]` — metadata (README, lisensi, pemilik) sudah diperiksa dari halaman publik; kode belum diaudit.
- `[STATUS: UNVERIFIED]` — dicatat sebagai ide/referensi; belum dibuka langsung atau URL belum pasti.
- `[STATUS: DEPRECATED / ARCHIVED]` — ditutup, diarsipkan, atau tidak dirawat.
- `[STATUS: REQUIRES APPROVAL]` — butuh izin User sebelum dipasang (akses sistem, jaringan, akun, atau biaya).
- `[BAHAYA]` — jangan dipasang, atau hanya dengan syarat ketat yang ditulis di entri. Ringkasan di BLOK F.

---

### PETA PINDAHAN KE PLAYBOOK (24 Nov 2026, dilengkapi 1.5.0)
| Isi lama di RESOURCES.md | Sekarang di playbook |
|---|---|
| B1 pustaka komponen, animasi, ikon, inspirasi; B2 UI/UX ke Markdown (1.5.0) | D.8 |
| C alat keamanan dan pemindaian (1.5.0) | I.11 |
| D stack, layanan, hosting; E layanan self-host dan model lokal (1.5.0) | L.4 |
| D panel deploy, syarat Dokploy (1.5.0) | AI.4 |
| D alat SEO (1.5.0) | R.3.7 |
| E media, OS, bacaan; G, H, I, J (1.5.0) | Arsip pemelihara kit (bukan alat pengembangan atau indeks sumber) |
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
  - 1. Skill desain dan alat desain untuk agen
  - 3. UI / visual ke kode
- **BLOK E**: Alat agen lain (1 dan 8-9 web/scraping, 2 knowledge base, 4 rekayasa balik, pengujian, skill media)
- **BLOK F**: Daftar BAHAYA
- BLOK C, D, G, H, I, J sudah dipindah (lihat peta pindahan); huruf dan nomor yang tersisa tidak diubah supaya rujukan lama tetap benar.

# ============================================================
# MULAI DI SINI
# ============================================================

1. **Istilah**: buka `GLOSSARY.md` (alfabetis) atau playbook AF.10 dan L.3.
2. **Format entri**:
   - Baris 1: Nama + label status
   - URL resmi / repositori
   - **Apa itu**: fungsi teknis singkat
   - **Kapan dipakai** / **Catatan**: skenario, biaya, risiko, lisensi, konflik
   - Sumber: asal temuan (mis. nomor unggahan)
3. **`CONFLICT RISK`**: dua alat bertanda konflik jangan dipakai bersamaan.
4. **Memulai proyek baru**: alur *Analyze, Select, Safe Apply, Report* (`AGENTS.md` 1C); persetujuan User untuk skill, plugin, MCP, dan layanan; library proyek cukup lolos cek `AGENTS.md` 14.

# ============================================================
# STATUS ALAT HASIL RISET 1.5.0 (17-18 DES 2026) - MENGGANTI CATATAN LAMA BILA BERBEDA
# ============================================================

Sumber: riset web 17 Des 2026 (README, berkas hook/plugin, advisory, rilis GitHub) dan keputusan User 18 Des 2026.
Entri lama di blok lain tetap sebagai riwayat; bila bertentangan, tabel ini yang berlaku. Alat yang kini WAJIB ada di
`ESSENTIAL_STACK.md` (cara pasang dan konfigurasi aman di sana, bukan di sini).

| Alat | Status 1.5.0 | Alasan / syarat ringkas |
|---|---|---|
| Playwright CLI (microsoft/playwright-cli, Apache-2.0) | ESSENTIAL_STACK (ber-UI), utama verifikasi UI | Profil di memori bawaan; tanpa `attach`/`--persistent` (kecuali WebView aplikasi uji, modul UI 26) |
| agent-browser (vercel-labs, Apache-2.0) | ESSENTIAL_STACK (ber-UI), cadangan | Tanpa `--cdp`/`--auto-connect` (`--cdp` kecuali WebView aplikasi uji, modul UI 26) |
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
| walkinglabs/learn-harness-engineering (MIT) | Katalog | Kit sudah setara (TASKS, HANDOVER, perintah-cek, syarat aman /clear) |
| ZeeMaicee/project-blueprint (MIT, dibuat 17 Des 2026) | Ide diambil (penanda dokumen, kontrak scope), tidak dipasang | Repo terlalu baru |
| git-bug (GPL-3.0) | Tidak dipakai | `git bug push` mendorong ref di luar review PR; kit memakai TASKS.md |
| Dokploy | CATATAN 3 syarat (playbook AI.4) | 21 advisory Nov 2026 termasuk 2 critical; minimal 0.31.1; `install.sh` membuat `/etc/dokploy` 0777 (belum diperbaiki) |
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
- **LLM Wiki**: GPL-3.0 menurut unggahan, *NOASSERTION* di indeks; cek berkas lisensinya sebelum dipakai.
- **MiroFish**: Lisensi AGPL-3.0 dan membutuhkan LLM + Zep Cloud berbayar; bahan unggahan dikirim ke pihak ketiga.
- **Knowledge Work Plugins**: Plugin resmi Anthropic, tetapi konektor MCP-nya meminta akses ke akun layanan kerja (Slack, Notion, CRM, Jira).
- **Lisensi Tidak Sepenuhnya Bebas**: Chisel memakai FSL-1.1; skill dokumen Anthropic berlisensi *source-available* (bukan open source bebas komersial); VoiceStudio dan MiroFish berlisensi AGPL-3.0.
- **Proyek Tidak Aktif / Tutup**: Roo Code (ditutup resmi 15 Mei 2026), repositori asli GSD (diarsipkan), dan Defending Code (unmaintained).
- **MiniMind (jingyaogong)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/jingyaogong/minimind. Apache-2.0. Melatih model bahasa kecil (64 juta parameter) dari nol; untuk belajar cara kerjanya, bukan untuk fitur produk. Sumber: IG27-22.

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
  - **Apa itu**: Aturan filter untuk mencegah AI menghasilkan teks klise, pola kode malas, dan tampilan generik. Berisi 40 aturan (R-01 s/d R-40; diperiksa 9 Nov 2026, klaim lama "38" sudah usang) untuk UI, teks, dan kode; MIT, ±9,5 ribu bintang, 6 skill, v3.2.31 (dicek 15 Des 2026). Dipasang via `npx antislop-ai` (benar; paket npm bernama "antislop" BUKAN proyek ini). `PERINGATAN`: installer menulis ke folder home dan pengaturan, dan `--update` menimpa berkas.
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
  - Archify: https://github.com/tt-a1i/archify (pemilik `tt-a1i`; Apache-2.0, rilis lama MIT; pasang lewat archify.si; matikan cek pembaruan `ARCHIFY_UPDATE_CHECK_DISABLED=1`) | Diagram Design: https://github.com/cathrynlavery/diagram-design (MIT, 45 jenis diagram; memuat Google Fonts secara bawaan)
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

- **Task Observer / "One Skill to Rule Them All" (rebelytics)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]` (Tidak dipakai, lihat BLOK F)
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

#### Tambahan 24 Nov 2026, bahan kedua (Threads/TikTok; label sumber "B2-#n")
*Kecuali disebut lain, entri berikut `[STATUS: UNVERIFIED]`: nama dan URL diambil dari teks/gambar unggahan, repo belum dibuka. Sebelum dipasang ikuti playbook AK.6.*

- **gstack (Garry Tan)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/garrytan/gstack | butuh Claude Code, Git, Bun
  - **Apa itu**: Paket sekitar 20 skill yang menjadikan Claude Code "tim engineering virtual": `/office-hours`, `/plan-ceo-review`, `/plan-eng-review`, `/review`, `/ship`, `/qa`, `/browse`, `/cso` (audit keamanan), `/retro`, dan skill pengaman `careful/freeze/guard`.
  - **Catatan risiko**: instruksi pasangnya menyuruh menambah bagian ke `CLAUDE.md` yang melarang memakai alat browser lain dan memasang cek pembaruan otomatis tiap sesi; `/ship` dan `/land-and-deploy` memberi agen otonomi rilis yang bertentangan dengan gerbang push kit (`AGENTS.md` 32 sampai 36). Bila dipakai: tanpa mengubah `CLAUDE.md` otomatis, patok versi, matikan auto-update.
  - Sumber: B2-#110
- **Everything Claude Code / ECC (affaan-m)**: https://github.com/affaan-m/ECC, situs ecc.tools. Paket besar agen, skill, command, hook, memori, dan pemindai keamanan dari pemenang hackathon Anthropic (MIT; README v2.2.3, dibaca 20 Des 2026: 72 agen, 329 skill, 99 command, sekitar 30 hook yang sebagian berjalan di setiap panggilan alat; Windows "supported with limitations"; isi skrip belum diaudit). TIDAK dipasang: terlalu besar, hook dan skill-nya bentrok dengan pagar dan Essential Stack, memakan konteks; ambil idenya saja. Sumber: B2-#102, #107.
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
- **Skill akademik Indonesia**: proposal-skripsi-skill (bimajanuri), indonesian-academic-writing (azkadani214), MenulisCep4t (https://github.com/FRCHN-GSTN/MenulisCep4t). Di luar kebutuhan proyek aplikasi. Sumber: B2-#25, #33.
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
*Catatan verifikasi: pada 9 Nov 2026 halaman GitHub tiap entri dibaca lewat pembaca web (README, lisensi, bintang). Kode internal TIDAK diaudit, berkas SKILL.md mentah belum dibaca (jadi pemeriksaan "isi skill" belum tuntas), dan tanggal komit terakhir tidak tampil. Karena itu paling tinggi `PARTIALLY VERIFIED`. Jangan dipasang tanpa usulan lengkap dan ACC User (`AGENTS.md` 14B); pindai dulu dengan SkillSpector (`ESSENTIAL_STACK.md`).*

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
  - `PERINGATAN (diverifikasi dari README, 9 Nov 2026; lisensi dari berkas LICENSE, 20 Des 2026)`: BSD-3-Clause, ±55 ribu bintang. Meluncurkan browser sendiri secara bawaan, tetapi README memuat panduan menyambung ke Chrome yang sedang berjalan; ada opsi `--isolated` dan direktori data persisten (profil bawaan tidak jelas). Telemetri statistik penggunaan AKTIF bawaan (matikan: `--no-usage-statistics` atau env `CHROME_DEVTOOLS_MCP_NO_USAGE_STATISTICS`); pengecekan pembaruan ke npm juga bawaan; alat performa bisa mengirim URL ke Google CrUX (matikan: `--no-performance-crux`). README sendiri memperingatkan bahwa isi browser terbuka bagi klien MCP. Bentrok dengan aturan verifikasi visual headless bila proyek mewajibkan SATU pembungkus Chrome (profil sekali-pakai, tanpa tag analitik, tanpa menempel ke sesi yang berjalan; contoh: Databeat `AGENTS.md` 26, D6, D7, yang sengaja TIDAK memakai Chrome DevTools MCP dan Playwright MCP, keputusan 18 dan 27 Okt 2026). Memakainya di proyek seperti itu berarti mengubah `AGENTS.md` (butuh ACC User + analisis risiko).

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
- **Cloudflare API MCP (Code Mode)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`: https://github.com/cloudflare/mcp. Apache-2.0, resmi Cloudflare. Seluruh API Cloudflare lewat dua atau tiga alat saja (sekitar 1.000 token). Agen bisa mengubah DNS dan server produksi: pakai token baca-saja, perubahan tetap ACC (`AGENTS.md` 11). Sumber: IG27-20.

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

### 1. Skill dan Alat Desain

*Pustaka komponen, animasi, ikon, inspirasi, dan panduan `DESIGN.md`: playbook D.8.*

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

#### Tambahan 24 Nov 2026, bahan kedua: skill dan alat desain
*`[STATUS: UNVERIFIED]` kecuali disebut lain.*
- **Stageshow (benjitaylor)**: https://github.com/benjitaylor/stageshow (sekitar 3,5 ribu bintang). Skill untuk AI coding agent yang menampilkan komponen/halaman dalam "panggung" presentasi interaktif. Sumber: B2-#12.
- **Hue**: https://hueapp.io. Skill open source untuk Claude Code dan Codex yang mempelajari identitas visual merek dari URL atau screenshot lalu membuat design system lengkap. Sumber: B2-#95.
- **Taste Skill (situs resmi)**: https://tasteskill.dev, pasang `npx skills add Leonxlnx/taste-skill`; arahan seni dari 247 situs kurasi + cek di browser nyata. Sumber: B2-#95.
- **Impeccable (URL resmi)**: https://github.com/pbakaus/impeccable (impeccable.style), Apache-2.0, cara pasang: `ESSENTIAL_STACK.md` blok E (skill saja, tanpa hook); 24 perintah (mis. `/polish`, `/distill`, `/clarify`) dan 61 aturan detektor yang jalan tanpa API key. Sumber: B2-#89, #95, #101.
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
- **agent-browser.dev**: situs `agent-browser` (Vercel Labs, sudah di BLOK A 1.1). Sumber: B2-#47, #75.

#### Tambahan 2 Jan 2027: skill desain
*`[STATUS: PARTIALLY VERIFIED]`: pemilik, lisensi, dan README dicek di GitHub 2 Jan 2027; kode belum diaudit. Pemasangan tetap SkillSpector + ACC User. Pustaka UI dari bahan yang sama ada di playbook D.8.*
- **Agent Skills (Meng To, DesignCode)**: https://github.com/MengTo/Skills. MIT. Sekitar 310 skill: desain web, 3D, game, ilustrasi, edit video. Ambil satu yang cocok, jangan semua (memenuhi konteks); sebagian memakai layanan luar (ElevenLabs, HeyGen, Tripo3D). Sumber: IG27-6.
- **awesome-design-md (VoltAgent)**: https://github.com/VoltAgent/awesome-design-md. MIT. Kumpulan `DESIGN.md` hasil analisis merek terkenal. Pakai sebagai contoh bentuk dan kelengkapan; tampilan merek orang lain tidak ditiru utuh (playbook D.8.3), dan `DESIGN_SYSTEM.md` proyek tetap menang. Sumber: IG27-21, #22.
- **Stitch Skills (google-labs-code)** `[STATUS: REQUIRES APPROVAL]`: https://github.com/google-labs-code/stitch-skills. Apache-2.0, 16 skill untuk Stitch MCP (buat desain, ekstrak `DESIGN.md`, ubah ke React atau React Native). Butuh API key Stitch dan mengirim desain ke Google; README menyebut bukan produk Google yang didukung resmi. Sumber: IG27-22.
- **Dimensional Drawing (enesozturk)**: https://github.com/enesozturk/dimensional-drawing. MIT. Gambar ukuran komponen (jarak, radius) bergaya Apple, membantu menyamakan hasil dengan rancangan. Sumber: IG27-8.
- **Pixelcore (xikhar)**: https://github.com/xikhar/pixelcore. MIT. Skill gim dan animasi pixel art; baru Des 2026. Sumber: IG27-8.
- **unslop, pembaruan**: kini sekitar 36 ribu bintang; lisensi dan catatan di BLOK A 1.1 tetap berlaku. Sumber: IG27-8.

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
  - URL: https://github.com/nashsu/llm_wiki | GPL-3.0
  - **Apa itu**: Konsep di mana AI mengelola basis pengetahuan pribadi secara inkremental dalam file Markdown yang saling menautkan.
- **Arkon** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/nduckmink/arkon
  - **Apa itu**: Pusat pengetahuan internal organisasi berbasis server MCP *self-hosted*.
- **FreeLLMAPI** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/tashfeenahmed/freellmapi
  - **Apa itu**: Proxy lokal yang menggabungkan banyak endpoint API tingkat gratis. *Dilarang digunakan dengan kunci produksi.*

---

### 4. Rekayasa Balik & Eksplorasi
- **rea** `[STATUS: PARTIALLY VERIFIED]`
  - URL: https://github.com/morluto/rea
  - **Apa itu**: Alat bantu agen untuk memeriksa dan menganalisis aplikasi tanpa source code (*binary inspection*).

---

### 7. Antrean Tinjau (Diperiksa 9 Nov 2026; Belum Layak Masuk Bagian Lain)
*Tautan dari unggahan komunitas yang sudah dibuka lewat pembaca web. Hanya fakta yang terlihat; "TIDAK TERBUKTI" berarti tidak bisa dipastikan.*
- **Be Ambitious (robonuggets)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/robonuggets/be-ambitious | MIT | ±321 bintang | 1 komit. Skill `/be-ambitious` (prompt agar agen lebih ambisius), disalin ke folder skills. SKILL.md belum terbaca; menurut ringkasan halaman, agen boleh bertindak tanpa bertanya pada kasus tertentu dan mendorong izin luas, jadi bertentangan dengan `AGENTS.md` 11 dan 12. Jangan dipakai.

---

### 8. Tambahan 24 Nov 2026

#### Browser dan scraping untuk agen
- **Browser Use** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`: https://github.com/browser-use/browser-use. Agen membuka browser sendiri, klik, isi form, ambil data (sekitar 121 ribu bintang). Sumber: IG #153.
- **Jev Ultrafast (Browser Use)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`: https://github.com/browser-use/jev-ultrafast. MIT. Agen browser dengan ruang aksi terindeks dinamis: AI memilih aksi dan elemen tanpa menulis teks panjang; demo mencari penerbangan Zurich-London di Google Flights dalam 7,1 detik. Sumber: IG #131.
- **AgentQL** `[STATUS: UNVERIFIED]`: https://www.agentql.com. Scraping dengan kueri bahasa alami; menemukan elemen meski class/struktur HTML berubah. Patuhi `robots.txt` dan syarat situs. Sumber: IG #118.
- **Kitesurf (Cloudflare)** `[STATUS: PARTIALLY VERIFIED]`: browser khusus agen yang berjalan di Cloudflare Workers tanpa Chromium (Rust/Wasm), kompatibel CDP/Playwright/Puppeteer; open source Apache-2.0 sejak 13 Nov 2026 (https://kitesurf.dev). Dicatat sebagai pembanding entri berikut.
- **CloakBrowser (CloakHQ)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/CloakHQ/CloakBrowser. MIT. Chromium dengan 87 patch fingerprint di level C++ agar tidak terdeteksi bot detector; pengganti langsung Playwright/Puppeteer; flag humanize. Binari terbaru butuh license key (gratis via email, ada tier Pro).
  - [BAHAYA] Alat anti-deteksi: memakainya untuk melewati proteksi bot situs lain melanggar syarat layanan dan bisa melanggar hukum. Jangan dipasang untuk proyek klien. Sumber: IG #143.
- **Camoufox** `[STATUS: UNVERIFIED]`: https://github.com/daijro/camoufox. Browser Firefox anti-fingerprint untuk scraping.
  - [BAHAYA] Sama dengan CloakBrowser: risiko syarat layanan dan hukum. Sumber: IG #38.

#### Memahami repo
- **Gitingest** `[STATUS: UNVERIFIED]`: https://gitingest.com. Ubah repo GitHub jadi satu teks ringkas untuk ditempel ke AI (ganti `github.com` dengan `gitingest.com` di URL). Jangan untuk repo privat/rahasia. Sumber: IG #72.
- **GitDiagram** `[STATUS: UNVERIFIED]`: https://gitdiagram.com. Diagram arsitektur dari repo GitHub. Sumber: IG #72.
- **github.dev** `[STATUS: VERIFIED]`: tekan `.` di halaman repo GitHub untuk membuka editor VS Code di browser. Sumber: IG #72.

#### Rekayasa balik dan klon
- **Craft Anything (Storytold/ArtCraft)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`
  - URL: https://github.com/storytold/craft-anything | MIT atau Apache-2.0 | early alpha | Rust (desktop app, CLI, server MCP, sekitar 300 alat)
  - **Apa itu**: Mempelajari situs, aplikasi, atau game lalu menyuruh agen coding (Claude Code) membangun versi sendiri, membandingkan dengan asli, dan memperbaiki berulang. Mode bawaan "clean room" (tidak membaca isi target), ada mode "deep".
  - [BAHAYA] Meniru produk orang lain bisa melanggar hak cipta, merek, dan syarat layanan; Anthropic juga membatasi kloning game di Claude Code. Hanya untuk produk milik sendiri atau studi yang sah. Jangan dipakai di pipeline produksi (alpha).
  - Sumber: IG #156
- **"Reverse" skill (APK/iOS/binary)** `[STATUS: UNVERIFIED]`: unggahan menyebut skill rekayasa balik aplikasi dengan sekitar 38 ribu bintang tanpa nama jelas; kemungkinan `rea` (entri di atas). Hanya untuk aplikasi milik sendiri atau berizin. Sumber: IG #61.

### 9. Tambahan 24 Nov 2026, bahan kedua
*`[STATUS: UNVERIFIED]` kecuali disebut lain.*

#### Web, scraping, dan data
- **pagesource**: `pip install pagesource`. Menjalankan Chromium lewat Playwright lalu menyimpan semua sumber yang termuat (seperti tab Sources DevTools) dengan struktur folder asli; pembeda dari HTTrack yang hanya menyalin HTML statis tanpa JavaScript. Hanya untuk situs milik sendiri atau berizin. Sumber: B2-#23.
- **Firecrawl (lisensi)**: AGPL-3.0 untuk versi self-host; ada versi hosted berbayar. Sumber: B2-#89.
- **auto-ontology (NVIDIA)**: https://github.com/NVIDIA/auto-ontology. Bertanya ke database dengan bahasa biasa. Jangan sambungkan ke DB produksi dengan akun bertulis. Sumber: B2-#93.

- **RustXNG** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/RustXNG/RustXNG. AGPL-3.0-or-later. Mesin pencari dan pembaca web yang dijalankan sendiri, punya MCP; v1.0.0 terbit 19 Des 2026. Keputusan User 22 Des 2026: PANTAU, tidak dipasang (6 catatan celah keamanan sejak November 2026, 2 tinggi; pencarian bawaan dan Agent Reach sudah mencukupi). Nilai ulang sekitar Maret 2027.

#### Pengujian
- **tapflow (jo-duchan)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/jo-duchan/tapflow (tapflow.dev). MIT. Streaming simulator iOS dan emulator Android ke browser untuk QA tim, self-hosted (relay + agen macOS + dasbor), tanpa unggah ke cloud; `npm install -g tapflow` lalu `tapflow start`. Agen hanya jalan di macOS; runner YAML dan server MCP masih eksperimental. Sumber: B2-#27.

#### Web modern dan rekayasa balik
- **Modern Web Guidance (Google Chrome)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/GoogleChrome/modern-web-guidance. Apache-2.0, versi 1.0 (10 Nov 2026), kini didukung bersama Firefox dan Edge. Skill + CLI yang mengarahkan agen memakai API web modern (bukan pola lama), mencari panduan secara lokal tanpa API key. Pasang: `npx modern-web-guidance@latest install`, atau Claude Code `claude plugin install modern-web-guidance@claude-plugins-official`, atau Antigravity `agy plugin install https://github.com/GoogleChrome/modern-web-guidance`. Ada `legacy-scan` untuk modernisasi kode lama. Pasangannya Chrome DevTools for agents (sudah di BLOK A 1.2). Sumber: B2-#93.
- **REA (pembaruan)**: https://github.com/morluto/rea, cara pasang: `ESSENTIAL_STACK.md` 3H (bukan `setup` langsung); analisis native bisa butuh Hopper, Ghidra, atau IDA berlisensi. Bintang naik ke 170 sampai 400 ribu menurut beberapa unggahan. Sumber: B2-#61, #86, #94.
- **awesome-reverse-engineered (alexgaoth)** `[STATUS: PARTIALLY VERIFIED]`: https://github.com/alexgaoth/awesome-reverse-engineered. Katalog 12.000+ alat open source hasil rekayasa balik (app, API, perangkat, protokol, format berkas, game) dengan situs pencarian dan skill agen, diperbarui tiap malam. Angka di unggahan (17.697) berbeda. Proyek kecil, belum dipindai. Sumber: B2-#61.
- **rust-anything (erkamyaman)**: https://github.com/erkamyaman/rust-anything. Menulis ulang aplikasi ke Rust sepotong demi sepotong, tiap potong dicek terhadap rekaman perilaku aslinya (contoh: Prettier versi Rust 18 sampai 19 kali lebih cepat, keluaran identik). Sumber: B2-#94.
- **Anatomy (pembaruan)**: https://github.com/wheresryan22/anatomy, `npx skills add wheresryan22/anatomy -g -a claude-code`; ilustrasi isometrik SVG/WebGL/3D tanpa API key. Sumber: B2-#86.
- **HyperFrames (pembaruan)**: https://github.com/heygen-com/hyperframes. Apache-2.0. HTML/CSS/animasi menjadi MP4 (render lokal dengan headless Chrome + FFmpeg); `npx skills add heygen-com/hyperframes`. Sumber: B2-#86, #110.
- **GitDiagram (repo)**: https://github.com/ahmedkhaleel2004/gitdiagram. Ganti `hub` jadi `diagram` di URL GitHub; ekspor PNG atau Mermaid. Sumber: B2-#101.

#### Skill media dan video
- **video-shotcraft (Vincentwei1021)**: https://github.com/Vincentwei1021/video-shotcraft. Apache-2.0. Skill video promo sinematik dari satu prompt (124 resep shot, berbasis Remotion). Sumber: B2-#8, #89.
- **ffmpeg-skill (kajisho5)**: https://github.com/kajisho5/ffmpeg-skill. 42 alat FFmpeg untuk agen (potong jeda, caption, reframe 9:16, rapikan audio), lokal tanpa API key; `npx ffmpeg-skill setup`. Sumber: B2-#94.
- **REA Video (JuneYaooo)**: https://github.com/JuneYaooo/rea-video. Membedah video shot per shot menjadi resep remake, termasuk prompt shot AI. Sumber: B2-#94.
- **manimgx (academa-labs)**: https://github.com/academa-labs/manimgx. Mesin animasi matematika Manim dengan inti Rust GPU, agar agen bisa render video penjelasan cepat. Sumber: B2-#88.
- **Blender Skills (arjun988)** `[STATUS: PARTIALLY VERIFIED]` `[STATUS: REQUIRES APPROVAL]`: https://github.com/arjun988/blender-skills. MIT. 94 skill Blender untuk Claude Code, Antigravity, dan lainnya, lewat BlenderMCP. Agen menjalankan kode di dalam Blender, di luar pagar kit: pakai berkas salinan. Skill `meshy-3d` memakai layanan berbayar. Sumber: IG27-22.

#### Agen coding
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
| Strix, Agentic Bug Hunter, Claude-BugHunter | Alat serang aktif | Hanya sandbox, aset sendiri/berizin, ACC per run | playbook I.11 |
| Sellbird (dulu Harvey, ethanplusai/sellbird) | Agen sales yang mengirim cold email otomatis; pemindai direktori menandai perintah berbahaya di `CLAUDE.md`-nya; email massal tanpa izin bisa melanggar UU PDP dan anti-spam | Jangan dipasang tanpa audit dan dasar hukum | IG #109 |
| auth-pddikti | Data pribadi mahasiswa lewat jalur tidak resmi | Jangan dipakai | Arsip |
| Agent Reach | Menyalin cookie login browser | Hanya dengan akun kedua | BLOK A 1.2 |
| apimurah.com (komentar promosi) | Token "95% lebih murah", model "uncensored", kode redeem; perantara tak dikenal menerima semua prompt | Jangan dipakai | B2-#7 |
| dsh-our-free-model | Gateway publik pihak ketiga "gratis tanpa batas" | Tidak untuk kode klien | BLOK A 1.3 |
| Repo "mupai api" (github.com/Autom..., nama terpotong) | Pintu depan gratis tetapi tetap membayar API; komentar menyebut scam | Jangan dipasang | B2-#24 |
| GMST Scraper (Google Maps, installer exe di OneDrive) | Berkas exe dari tautan pribadi tanpa kode sumber; scraping Maps melanggar syarat Google | Jangan dijalankan | B2-#64 |
| `claude --dangerously-skip-permissions` (tips komentar) | Mematikan semua izin; bertentangan dengan gerbang ACC kit | Jangan dipakai | B2-#50 |
| Model lokal "uncensored/abliterated/heretic" | Pembatas keamanan model sengaja dihapus | Tidak untuk produk | Arsip |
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
| Panel deploy Dokploy, Coolify, EasyPanel | Halaman login yang menguasai server dan Docker; riwayat advisory Critical 2026 | Bersyarat: hanya bila syarat playbook AI.4 terpenuhi dan ACC User | playbook AI.4 |
| BMAD Method, GSD, Task Observer | Tidak berbahaya, tetapi membuat alur kerja dan sumber status kedua di samping kit; repo asli GSD diarsipkan dan sebagian fork menjual token kripto | Tidak dipakai (keputusan User 16 Des 2026) | Riset 15 Des 2026 |
| jcode (1jehuang/jcode) | Agen coding yang memakai login langganan Claude dari luar aplikasi resmi: mengirim identitas Claude Code sendiri ke API (OAUTH.md, dicek 2 Jan 2027). Akun berisiko dibatasi; pasang lewat `curl \| bash`; berjalan di luar pagar kit | Jangan dipakai dengan akun Claude | IG27-13 |
