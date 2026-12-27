# ESSENTIAL STACK

Daftar skill, plugin, MCP, dan alat WAJIB untuk proyek AgentForge: wajib inti (semua proyek) dan wajib bersyarat
(wajib begitu syaratnya terpenuhi). Diputuskan User 24 Nov 2026 (ACC User; komposisi inti/bersyarat dari laporan
dua proyek pertama). Katalog lengkap dan alasan tiap alat ada di `RESOURCES.md` (di folder kit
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
   `uv tool install git+<url>@<commit>`, `npx skills@<versi> add <pemilik>/<repo>` disusul pencatatan commit yang
   terpasang. Perintah di bagian 3 dan 3G ditulis tanpa nomor versi; agen MENGISI versi/commit terbaru yang
   sudah dicek saat pemasangan, bukan `@latest`. `npx <paket>` SELALU dijalankan sebagai `npx <paket>@<versi>`:
   tanpa versi npx mengunduh versi terbaru dan, di shell agent tanpa TTY, langsung menjalankannya (review 1.5.0).
   Repo yang hanya diambil sebagian (satu folder skill): `git clone` ke `~/.agentforge/alat/<nama>`, `git checkout
   <commit>`, lalu salin foldernya (bukan `npx degit`).
2. **Pembaruan alat** (keputusan User 22 Des 2026):
   - Plugin dari marketplace resmi Anthropic (`claude-plugins-official`) boleh memperbarui diri. Cek mingguan
     (`tools/cek_pembaruan.py`) mencatat versi lama dan baru; yang berubah diperiksa hook, skrip, MCP, dan perintah
     unduh di `SKILL.md`-nya, lalu dilaporkan. Batasnya: banyak plugin di sana buatan pihak lain (Superpowers, Modern
     Web Guidance), versi baru sudah berjalan sebelum diperiksa, dan hook plugin berjalan dengan hak akses User tanpa
     diperiksa pagar kit. Ini pengecualian dari "Versi dipatok" (bagian 0). `PLUGIN BERUBAH` hanya muncul sekali: langsung
     catat di session log. Mengembalikan versi lama: matikan dulu pembaruan otomatis plugin itu.
   - Alat lain (skill global, alat dari GitHub, plugin marketplace lain) tidak otomatis: tunggu 3-7 hari sejak
     rilis, baca catatan rilis, pindai SkillSpector, coba di satu proyek, baru pasang di semua dengan ACC User. Perbaikan
     keamanan melewati masa tunggu saja (pindai dan ACC tetap), dan hanya bila ada advisory resmi (GHSA/CVE) yang
     menyebut versi terpasang; rilis palsu sering mengaku perbaikan keamanan.
   - Kembali ke versi lama dan lapor bila versi baru meminta akses baru ke rahasia atau jaringan, bentrok dengan
     aturan kit, atau merusak alur. Catat versi lama sebelum memperbarui.
   - Naik versi MAYOR = ACC User sebelum dipasang. Plugin marketplace resmi bisa sudah terlanjur naik sendiri (`PLUGIN
     BERUBAH .. (MAYOR)`): periksa, lapor, lalu User memutuskan dipertahankan atau dikembalikan.
3. `ASAL-PEMASANGAN.txt` berisi: nama alat, URL resmi, lisensi, versi/commit, tanggal, siapa yang ACC, lokasi
   terpasang. Untuk pemasangan global, catatannya disimpan di `docs/standards/ASAL-PEMASANGAN.txt` proyek yang
   memicu pemasangan, dan disebut di session log. Skill global juga menyimpan salinannya di folder skill itu sendiri
   (`~/.claude/skills/<nama>/ASAL-PEMASANGAN.txt`), supaya terbaca cek mingguan dari proyek mana pun.
4. **Lokasi pasang (AgentForge 1.2):** alat yang dipasang ke folder (venv, salinan repo, biner) ditaruh di LUAR folder
   proyek dan worktree: `%USERPROFILE%\.agentforge\alat\<nama>` (Windows) atau `~/.agentforge/alat/<nama>`
   (macOS/Linux), satu subfolder per alat, dipakai bersama semua proyek. Alasan: folder proyek/worktree bisa
   dipindah atau dihapus, dan peluncur alat ikut rusak (kejadian nyata: peluncur Semgrep rusak). Yang PATH-nya perlu
   ditambah: tambahkan ke PATH User saja (jangan menyalin PATH sistem ke PATH User). Alat yang sudah terpasang di
   dalam folder proyek dipindah saat `KIT_UPDATE.md` langkah 8B.
5. **Telemetri dan cek pembaruan otomatis DIMATIKAN untuk semua alat** (keputusan User 18 Des 2026; pembaruan otomatis
   plugin marketplace resmi dikecualikan, butir 2): pakai opsi
   resmi alat (variabel lingkungan, flag, atau berkas konfigurasi; dicatat per alat di bagian 3). Variabel
   lingkungan disetel menetap (variabel lingkungan User Windows / profil shell; untuk MCP lewat `claude mcp add -e`),
   bukan `export` di satu shell; hasilnya diverifikasi (mis. alat tidak memanggil jaringan). Alat tetap
   berfungsi penuh. Opsi yang dipakai ditulis di `ASAL-PEMASANGAN.txt`. Alat tanpa opsi mematikan telemetri yang
   nyala bawaan = laporkan ke User sebelum dipasang.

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
- **Global** (sekali untuk semua proyek): blok A, B, dan F, gitleaks, SkillSpector, Playwright CLI, agent-browser,
  claude-code-owasp, dan skill UI blok E.
- **Per proyek**: Semgrep, Cloudflare security-audit, Strix (konfigurasi dan kunci berbeda per proyek);
  Playwright (devDependency); `graphify hook install`; registrasi MCP REA (scope `local`, bagian 3H, sesudah ACC User).
- **Skill UI blok E** (keputusan User 16 Des 2026, D1): di Claude Code, agent MEMASANG Anti-Slop, ui-ux-pro-max,
  Emil Kowalski Skills, Modern Web Guidance, dan Impeccable (skill saja) untuk proyek ber-UI, level global (sekali
  untuk semua proyek). Di Claude Design (akun claude.ai) skill yang sama dipasang User. Avoid AI Writing tetap
  dipasang User di Claude Design. Antigravity: lihat 3G.
- **Antigravity**: alat yang sama, cara pasang di bagian 3G. Bila akun dipakai bersama, jangan mematikan plugin milik orang lain.

## 2. Ringkasan: wajib inti dan wajib bersyarat

**Wajib inti (semua proyek):** Superpowers, Ponytail, I Have ADHD, gitleaks, SkillSpector.

**Wajib bersyarat (wajib begitu syaratnya terpenuhi; syarat dicatat di `docs/PROJECT.md`):**

| Syarat | Alat |
|---|---|
| Proyek besar atau memakai banyak library | Graphify, Context7 |
| Proyek ber-UI | Anti-Slop, ui-ux-pro-max, Emil Kowalski Skills, Modern Web Guidance, Impeccable (dipasang agent di Claude Code; di Claude Design oleh User); Playwright (library tes E2E, per proyek); Playwright CLI (verifikasi UI oleh agent, utama); agent-browser (cadangan) |
| Proyek yang menerbitkan tulisan panjang (artikel, dokumentasi publik, caption) | Avoid AI Writing (di Claude Design, dipasang User) |
| Proyek web, punya backend, atau akan deploy | Semgrep, Cloudflare security-audit-skill, claude-code-owasp (panduan saat menulis kode), Strix (sebelum deploy) |
| Agen perlu membaca web | Agent Reach |
| Menyiapkan proyek atau mencari alat baru | Claude Code Setup, find-skills (repo vercel-labs/skills) |
| Perlu memeriksa aplikasi atau biner tanpa kode sumber (milik sendiri atau berizin) | REA (bagian 3H: diusulkan agent, ACC User per proyek) |

Contoh: aplikasi desktop offline satu pengguna = inti + skill UI + Playwright + Playwright CLI; tanpa Strix,
Cloudflare, Semgrep, Graphify, Context7 kecuali syaratnya berubah.

**Boleh dengan alasan tercatat** (tidak wajib, tidak dilarang): Matt Pocock Skills boleh dipakai bila proyek
mencatat alasannya di `docs/PROJECT.md` (keputusan User 24 Nov 2026). Playwright MCP tidak lagi masuk kelompok ini:
verifikasi UI oleh agent memakai Playwright CLI (keputusan User 18 Des 2026).

**Siap pasang saat dibutuhkan** (bagian 3I; hook atau MCP yang selalu aktif): agent MENGUSULKAN, satu ACC User per
proyek, lalu memasang dengan konfigurasi aman yang tertulis: TokenEconomizer, codegraph, Chrome DevTools MCP,
Headroom (mode library saja).
Aturan bentrok bagian 4 tetap berlaku.

Pengelompokan blok di bagian 3 (A-F) hanya untuk cara pasang; status wajib mengikuti tabel di atas.

## 3. Rincian per alat

### A. Perilaku agen

| Alat | Repo | Pasang (Claude Code) | Terpanggil | Antigravity |
|---|---|---|---|---|
| Superpowers | https://github.com/obra/superpowers | `/plugin install superpowers@claude-plugins-official` | Otomatis lewat hook `SessionStart` (`using-superpowers`) | Lihat bagian 3G |
| Ponytail | https://github.com/DietrichGebert/ponytail | `/plugin marketplace add DietrichGebert/ponytail` lalu `/plugin install ponytail@ponytail` | Aktif setiap sesi bila diimpor dari berkas aturan pribadi User (catatan di bawah); `/ponytail ...` opsional | Lihat bagian 3G |
| I Have ADHD | https://github.com/ayghri/i-have-adhd | `claude plugin marketplace add ayghri/i-have-adhd` lalu `claude plugin install i-have-adhd@i-have-adhd`, lalu `touch ~/.claude/.i-have-adhd-always` | 5 baris gaya jawaban di `AGENTS.md` 40 berlaku tanpa plugin; plugin lengkapnya hanya lewat `/i-have-adhd` yang diketik User, atau hook `SessionStart` bila berkas penanda ada | Lihat bagian 3G |

Catatan:
- Superpowers: matikan telemetri dengan `SUPERPOWERS_DISABLE_TELEMETRY=1`. Hook-nya berdampingan dengan hook
  kit; mengubah hook = ACC (modul `platform-claude-code.md` 48), kecuali perubahan yang datang dari pembaruan plugin
  itu sendiri (0B butir 2: diperiksa sesudahnya).
- Ponytail (dibetulkan di 1.7.3): plugin yang terpasang belum tentu menyala. Yang terbukti menyala di setiap sesi adalah
  baris impor skill Ponytail di berkas aturan pribadi User (`~/.claude/CLAUDE.md`), tempat levelnya ditulis juga.
  Buktinya: tanya di sesi baru apakah Ponytail aktif, bukan daftar plugin. Mengubah berkas pribadi itu = ACC User.
- I Have ADHD (dibetulkan di 1.7.3): agent tidak bisa memanggil skill ini sendiri. Intinya, 5 baris gaya jawaban, sudah
  menjadi `AGENTS.md` bagian 40 dan berlaku tanpa plugin. "stop adhd mode" mematikan plugin untuk sesi itu saja.

### B. Memori dan konteks

| Alat | Repo | Pasang (Claude Code) | Terpanggil | Antigravity |
|---|---|---|---|---|
| Graphify | https://github.com/Graphify-Labs/graphify | `uv tool install "graphifyy==<versi>"` (atau `pipx install "graphifyy==<versi>"`; versi minimal 0.9.70), lalu `graphify install`; per proyek `.graphifyignore` dulu, baru `graphify hook install` | Agen membangun graf sendiri lewat CLI saat setup proyek; graf diperbarui otomatis oleh git hook saat commit/checkout; hook Claude Code mengarahkan agen ke graf | Lihat bagian 3G |
| Context7 | https://github.com/upstash/context7 | `npx ctx7 setup --claude` | Otomatis untuk pertanyaan library/API (skill dari `ctx7 setup`) | Lihat bagian 3G |

Catatan:
- Graphify: mode `--strict` DILARANG (menolak Read/Grep; reviewer dan pagar kit butuh membaca berkas langsung).
  Jangan menyuruh agen membaca seluruh folder manual bila graf tersedia.
- Graphify keamanan (riset 17 Des 2026, keputusan User 18 Des 2026): (1) versi dipatok, minimal 0.9.70
  (GHSA-pcc4-rvhr-2pr8: mengindeks repo tak tepercaya bisa membaca berkas host); (2) sebelum graf pertama, buat
  `.graphifyignore` di akar proyek berisi SEMUA pola Daftar Rahasia, disalin dari sumber tunggalnya
  `tools/daftar_rahasia.py` (POLA_BERKAS_RAHASIA dan POLA_JALUR_RAHASIA) ditambah `tools/daftar_rahasia_proyek.py`,
  bukan diketik dari ingatan; diperbarui bila daftar berubah; (3) log kueri dimatikan
  (`GRAPHIFY_QUERY_LOG_DISABLE=1`; cek nama variabel di dokumentasi versi terpasang); (4) di Windows jangan
  mengindeks repo tak tepercaya (advisory jalur UNC yang memicu autentikasi SMB keluar). Menurut README, Graphify
  tanpa telemetri.
- Context7: login OAuth sekali oleh User (bagian 5).

### C. Browser dan tes

| Alat | Repo | Pasang | Terpanggil | Catatan |
|---|---|---|---|---|
| Agent Reach | https://github.com/Panniantong/Agent-Reach | Mengikuti `install.md` repo; isi dibaca dulu sebelum dijalankan | Otomatis saat agen perlu membaca platform yang memblokir bot | Menyalin cookie login Chrome: pakai AKUN KEDUA. Data di `~/.agent-reach` |
| Playwright | https://github.com/microsoft/playwright | `npm i -D @playwright/test` per proyek | Saat menulis/menjalankan tes E2E | Library tes. Playwright MCP tidak dipakai (verifikasi UI lewat Playwright CLI, membaca web lewat Agent Reach) |
| Playwright CLI | https://github.com/microsoft/playwright-cli | `npm install -g @playwright/cli@<versi>`, lalu `playwright-cli install --skills --global` (Node >= 20) | Agen memakainya sendiri untuk membuka aplikasi lokal, mengklik, dan mengambil tangkapan layar saat memverifikasi UI | UTAMA untuk verifikasi UI oleh agent. Profil browser di memori (bawaan); DILARANG `--persistent`, `--profile=<jalur>`, dan `attach` (menyambung ke browser User yang berisi sesi login); satu-satunya pengecualian: WebView aplikasi uji yang diluncurkan agent sendiri (modul `ui-desain-dan-visual.md` bagian 26). Cek pembaruan (`npm view` sekali sehari) dimatikan dengan `NO_UPDATE_NOTIFIER=1` (dicek di kode versi 0.1.27; tidak tertulis di README). Dasbor `show` hanya di loopback |
| agent-browser | https://github.com/vercel-labs/agent-browser | `npm install -g agent-browser@<versi>`, lalu `agent-browser install` (Chrome for Testing; catat versinya), skill `npx skills@<versi> add vercel-labs/agent-browser` (catat commit) | Hanya bila Playwright CLI gagal atau tidak tersedia | CADANGAN. DILARANG `--cdp`, `--auto-connect` (menyambung ke Chrome yang sedang berjalan; pengecualian WebView aplikasi uji sama dengan Playwright CLI, hanya lewat `--cdp`), dan `--profile` ke data browser User; saat pasang, pastikan sesi memakai profil sementara. `AGENT_BROWSER_NO_VERSION_CHECK=1` mematikan cek versi Chrome (permintaan ke Google; dicek di dokumentasi 0.45.1). Cek pembaruan alatnya sendiri dan telemetri tidak disebut di dokumentasinya |

### D. Keamanan

| Alat | Repo | Pasang | Terpanggil | Kapan |
|---|---|---|---|---|
| Cloudflare security-audit-skill | https://github.com/cloudflare/security-audit-skill | `npx skills add https://github.com/cloudflare/security-audit-skill --global` | Otomatis bila tugas cocok ("security audit", "find vulnerabilities") | Sebelum rilis; butuh Node.js dan sandbox OS |
| Semgrep | https://github.com/semgrep/semgrep | `pipx install semgrep` | Agen menjalankan `semgrep scan` sendiri | Tiap task yang menyentuh auth, data, API, unggahan; Sprint Hardening |
| gitleaks | https://github.com/gitleaks/gitleaks | Paket resmi (`brew install gitleaks`, `winget install gitleaks`, atau rilis biner) | Agen menjalankan `gitleaks detect` sendiri | Sprint Hardening dan sebelum repo dibuat publik (playbook AF / bagian rahasia) |
| SkillSpector | https://github.com/NVIDIA/SkillSpector | `uv tool install --python 3.13 "skillspector @ git+https://github.com/NVIDIA/SkillSpector.git@<commit>"` | Agen menjalankan `skillspector scan <path> --no-llm` sendiri | SEBELUM memasang skill/plugin baru apa pun, termasuk saran find-skills |
| claude-code-owasp | https://github.com/agamm/claude-code-owasp | Skill saja: `git clone https://github.com/agamm/claude-code-owasp ~/.agentforge/alat/claude-code-owasp`, `git -C ~/.agentforge/alat/claude-code-owasp checkout <commit>`, lalu salin folder skill owasp-security repo itu (di bawah .claude/skills milik repo) ke `~/.claude/skills/owasp-security` (folder `scripts/` repo hanya uji pengembang, tidak dipasang) | Dipanggil saat menulis atau meninjau kode yang menyentuh login, input, data, API (modul `standar-rekayasa.md` 46B) | Saat menulis kode. Panduan, bukan pemindai: Semgrep tetap pemindai pola, Cloudflare security-audit sebelum rilis |
| Strix | https://github.com/usestrix/strix | `pipx install strix-agent` (bukan `curl \| bash`); butuh Docker dan kunci LLM | Agen MENGUSULKAN run; jalan setelah ACC User per run | Sebelum deploy, HANYA di staging/sandbox dengan data dummy, tanpa kredensial asli. [BAHAYA] Dilarang ke produksi |

Catatan SkillSpector (riset 17 Des 2026, keputusan User 17 Des 2026, F1):
- `--no-llm` SELALU dipakai. Tanpa itu SkillSpector menjalankan analisis LLM bawaan yang MENGIRIM isi berkas skill
  ke penyedia model (layanan luar, 19C). Analisis LLM hanya dengan ACC User per pemindaian.
- Pemindaian statis tetap mengirim nama dan versi dependensi skill ke OSV.dev (data publik, bukan isi berkas).
  Bila itu tidak boleh: set `SKILLSPECTOR_OSV_DB_PATH` ke snapshot OSV lokal (tidak memanggil OSV.dev).
- Commit dipatok (contoh yang sudah dicek: `7f92245f0cbe2dbb0fc4216e8a38c78de5df028c`, 17 Des 2026); Python 3.12-3.15.
- Windows: baca laporan dari stdout (opsi berkas keluaran tidak tersedia di Windows menurut riset).

### E. UI dan tulisan (Claude Code: dipasang agent; Claude Design: dipasang User)

Keputusan User 16 Des 2026 (D1), ditegaskan 18 Des 2026: untuk proyek ber-UI, agent Claude Code memasang skill UI di
bawah (level global, sekali untuk semua proyek; cek dulu apakah sudah terpasang user-level). Avoid AI Writing tetap
dipasang User di Claude Design. Di claude.ai skill diunggah User sebagai zip (`<nama>/SKILL.md`) atau diaktifkan
lewat pengaturan akun.

| Alat | Repo | Pasang | Terpanggil |
|---|---|---|---|
| Anti-Slop | https://github.com/miqdadbadjuber/anti-slop | `/plugin marketplace add https://github.com/miqdadbadjuber/anti-slop` lalu `/plugin install antislop@anti-slop` (jalur plugin dipilih; `npx antislop-ai` menulis ke home dan `--update` menimpa berkas) | HANYA saat membuat atau merombak tampilan: `antislop-ui` dipanggil sebelum menyunting (takarannya di modul UI bagian 20); skill lain (inti, human, layoutmobile, copywriting) bila tugasnya cocok (ACC User 26 Des 2026) |
| ui-ux-pro-max | https://github.com/nextlevelbuilder/ui-ux-pro-max-skill | `/plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill` lalu `/plugin install ui-ux-pro-max@ui-ux-pro-max-skill`; butuh Python 3 | Otomatis saat ada pekerjaan UI/UX |
| Emil Kowalski Skills | https://github.com/emilkowalski/skills | `npx skills add emilkowalski/skills` (seluruh 18 skill; catat commit); di claude.ai unggah zip dengan jalur `<nama>/SKILL.md` | Otomatis saat animasi, gesture, polish komponen |
| Modern Web Guidance | https://github.com/GoogleChrome/modern-web-guidance | `claude plugin install modern-web-guidance@claude-plugins-official`; matikan telemetri (catatan di bawah) | Otomatis saat menulis kode web |
| Impeccable | https://github.com/pbakaus/impeccable | SKILL SAJA, TANPA HOOK: salin folder skill impeccable milik repo Impeccable (jalur .claude/skills/impeccable di repo itu) pada commit/tag terpatok (`git clone` ke `~/.agentforge/alat/impeccable` + `git checkout <commit>`) ke `~/.claude/skills/impeccable`. JANGAN `npx impeccable install` (menawarkan hook) dan jangan menaruh repo Impeccable sebagai submodule proyek | Saat memperbaiki atau memoles UI yang SUDAH ada |
| Avoid AI Writing | https://github.com/conorbronsdon/avoid-ai-writing | `/plugin marketplace add conorbronsdon/avoid-ai-writing` lalu `/plugin install avoid-ai-writing@conorbronsdon-skills` (dipasang User di Claude Design) | Otomatis saat merapikan tulisan panjang yang dipublikasikan |

Catatan:
- Modern Web Guidance (dicek 22 Des 2026): `SKILL.md`-nya menyuruh `npx -y modern-web-guidance@latest`. Ganti dengan
  versi yang sudah dicek (`npx -y modern-web-guidance@1.0.5`; tanpa skrip pemasangan dan tanpa dependensi). Alat ini
  mengirim telemetri ke Google secara bawaan: matikan lewat `~/.mwgrc` berisi `{"telemetry": false}`, atau
  `--telemetry=false` di tiap perintah (dicek di 1.0.5; panduan 1.0.3 hanya menyebut `DISABLE_TELEMETRY`, yang bisa ikut
  memengaruhi alat lain). Jangan menambah izin otomatis `npx -y modern-web-guidance@latest *` yang dianjurkan `SKILL.md`-nya.
- Impeccable (keputusan User 18 Des 2026): tanpa hook (hook perintahnya berjalan walau perintah model ditolak),
  `IMPECCABLE_OFFLINE=1`, `IMPECCABLE_NO_UPDATE_CHECK=1`, `DO_NOT_TRACK=1`, dan `"telemetry": false` di
  `.impeccable/config.json`. Mesin bawaannya berupa biner (`~/.impeccable/bin`) yang dicatat di
  `ASAL-PEMASANGAN.txt` beserta versinya. Rilis skill yang ada masih pra-rilis (beta): versi persisnya dicatat dan
  dilaporkan ke User saat pasang. Mode live "Apply" menjalankan skrip `package.json` proyek: tidak dipakai tanpa ACC.
- Akun claude.ai yang dipakai bersama: 5 duplikat skill Emil versi personal dihapus; plugin milik orang lain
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
| Skill blok E (Anti-Slop, ui-ux-pro-max, Emil, Modern Web Guidance, Impeccable, Avoid AI Writing) | TIDAK dipasang di Antigravity | Keputusan D1 hanya untuk Claude Code; desain di Antigravity memakai `DESIGN_SYSTEM.md` + modul UI, dan skill di Claude Design dipasang User (bagian 1) |
| Playwright CLI, agent-browser, claude-code-owasp, REA, alat 3I | Belum diuji di Antigravity | Bila dibutuhkan: CLI lintas platform dipakai lewat shell; skill/MCP Antigravity = ACC sampai cara pasangnya diuji |
| find-skills | `npx skills add vercel-labs/skills -g -a antigravity` | Hanya mencari; memasang lewat ACC + SkillSpector |
| Claude Code Setup | Tidak ada (khusus Claude Code) | Di Antigravity, rekomendasi otomasi dibuat agen dari `ESSENTIAL_STACK.md` + modul `platform-antigravity.md` |

Setelah memasang di Antigravity: `agy plugin list` dan `npx skills ls -g -a antigravity` untuk verifikasi.
Sinkronisasi skill KIT (`/mulai-sesi` dll.) tetap lewat `tools/sinkron_adapter.py`; alat pihak ketiga tidak
disalin ke `.agents/skills/` kit.

### 3H. Rekayasa balik (REA): diusulkan agent, ACC User per proyek

REA adalah server MCP yang membaca berkas dan biner, dan alat MCP tidak dijaga pagar kit (modul
`keamanan-agent-dan-konteks.md` 47 C butir 6). Karena itu REA TIDAK dipasang otomatis: agent mengusulkan saat
kebutuhannya muncul, dengan kemampuan alatnya (membaca berkas/biner apa pun yang bisa dibaca proses, menjalankan
alat analisis), dan User memberi ACC sekali per proyek (pola sama dengan 3I). Proyek yang menyimpan rahasia di
folder proyek (`.env` dsb.) mengikuti 47 C butir 6(b).

| Alat | Repo | Pasang | Terpanggil |
|---|---|---|---|
| REA | https://github.com/morluto/rea (MIT) | (1) `npx -y rea-agents@<versi> setup --client claude_code --dry-run` dan baca rencananya; (2) salinan terpatok: `git clone https://github.com/morluto/rea ~/.agentforge/alat/rea` lalu `git checkout <commit>` (bukan dari cache npx); (3) registrasi PER PROYEK sesudah ACC: `claude mcp add --scope local rea -- "<jalur node>" "~/.agentforge/alat/rea/scripts/rea.mjs" mcp` | Saat agen perlu memeriksa aplikasi atau biner tanpa kode sumber |

Catatan (keputusan User 18 Des 2026):
- Hanya untuk aplikasi milik sendiri atau yang izinnya jelas.
- `setup` tanpa `--dry-run` menulis `mcpServers.rea` ke `~/.claude.json` dan skill ke `~/.claude/skills` (berlaku untuk
  SEMUA proyek): tidak dipakai. `--scope project` juga tidak dipakai (menulis `.mcp.json` ke repo). Scope `local`
  tetap ditulis di `~/.claude.json`, tetapi hanya berlaku untuk folder proyek itu.
- `install.sh` tidak dipakai di Windows. Hopper, Ghidra, atau IDA hanya dipasang bila analisis native memang perlu
  (alat di luar daftar ini = ACC).
- Alat MCP REA (`mcp__rea__*`) TIDAK dijaga pagar `guard_bash`/`guard_files` (modul `keamanan-agent-dan-konteks.md`
  47, alat MCP).

### 3I. Siap pasang saat dibutuhkan (hook/MCP selalu aktif; usul agent, satu ACC User per proyek)

Alat di bawah menambah hook atau MCP yang aktif di setiap sesi, jadi TIDAK dipasang otomatis. Agent mengusulkan
saat kebutuhannya muncul (alasan, konfigurasi aman di bawah, dampak, dan kemampuan alatnya: baca/tulis berkas,
shell, jaringan; modul 47 C butir 6), User memberi ACC sekali per proyek, lalu agent
memasang dengan konfigurasi persis seperti tertulis. Alat ber-hook PreToolUse wajib diuji bersama pagar kit dulu
(modul `platform-claude-code.md` 48, uji urutan hook).

| Alat | Repo | Kebutuhan | Konfigurasi aman wajib |
|---|---|---|---|
| TokenEconomizer | https://github.com/microsoft/TokenEconomizer (MIT) | Biaya token sesi sangat tinggi | `git clone` lalu checkout commit terpatok, `claude plugin marketplace add <jalur>`, `claude plugin install tokeneconomizer@tokeneconomizer`; lalu `config set toolprune=off loopguard=off microskills=off` dan `config set feedback=off --global` (toolprune menulis `.claude/settings.local.json`). Bahan ACC menyebut: ringkasan sesi disimpan di `~/.tokeneconomizer` lalu disuntikkan lagi (keluaran yang memuat rahasia bisa ikut tersimpan; alasan yang sama dengan penolakan claude-mem). Cek versi Claude Code terpasang masuk rentang dukungan README |
| codegraph | https://github.com/colbymchenry/codegraph (nama paket persis dibaca dari README repo pada commit yang dipatok, bukan dari ingatan) | Navigasi kode sangat besar yang tidak cukup dengan Graphify | `--no-permissions` (tanpa izin auto-allow `mcp__codegraph__*`), `CODEGRAPH_TELEMETRY=0`, versi npm terpatok; `install` menulis blok ke `CLAUDE.md` (ubah aturan agent = ACC). TIDAK dipasang sampai issue "Possible Supply Chain Exploit" (#3731) ditutup dengan penjelasan; dicek ulang tiap rilis kit. Jangan bersamaan dengan Graphify tanpa alasan |
| Chrome DevTools MCP | https://github.com/ChromeDevTools/chrome-devtools-mcp (BSD-3-Clause) | Debug performa/jaringan yang tidak cukup dengan Playwright CLI | `claude mcp add --scope local -e CHROME_DEVTOOLS_MCP_NO_UPDATE_CHECKS=1 chrome-devtools -- npx chrome-devtools-mcp@<versi> --no-usage-statistics --no-performance-crux --isolated --headless`. DILARANG `--browserUrl`, `--wsEndpoint`, `--autoConnect`, `--userDataDir` (menyambung ke Chrome User yang berisi sesi login). Bahan ACC menyebut: bisa membuka `file:///` dan menjalankan skrip di halaman (membaca berkas di luar pagar `guard_files`) |
| Headroom | https://github.com/headroomlabs-ai/headroom (nama paket persis dibaca dari README repo pada versi yang dipatok) | Fitur AI di PRODUK yang butuh kompresi konteks (modul `fitur-ai-dalam-produk.md` 49) | Mode LIBRARY saja, versi persis terpatok (minimal 0.43.0), `HEADROOM_OFFLINE=1`, `HEADROOM_BEACON=off`, `HEADROOM_UPDATE_CHECK=off`, `HEADROOM_MCP_READ` tidak diset. Mode `wrap`/`proxy` (proxy di jalur API yang memegang kunci) [BAHAYA], tidak dipakai |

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
| Playwright CLI vs agent-browser vs Playwright (library) | Playwright CLI UTAMA untuk verifikasi UI oleh agent; agent-browser hanya cadangan bila Playwright CLI gagal; Playwright library untuk tes E2E yang masuk repo (keputusan User 18 Des 2026) |
| ui-ux-pro-max + Anti-Slop vs Impeccable | UI BARU: ui-ux-pro-max + Anti-Slop. UI yang SUDAH ada (perbaikan, polish, audit): Impeccable. `DESIGN_SYSTEM.md` tetap paling atas (keputusan User 18 Des 2026) |
| claude-code-owasp vs Cloudflare security-audit vs Semgrep | owasp = panduan saat menulis kode; Cloudflare security-audit = audit sebelum rilis; Semgrep = pemindai pola. Tidak saling menggantikan |
| Graphify vs codegraph | Graphify bawaan; codegraph hanya lewat 3I dengan alasan, tidak dipakai bersamaan tanpa alasan tertulis |

## 5. Langkah sekali-saja yang butuh User

1. Membaca laporan pemasangan dari agen (tidak perlu ACC).
2. Bila Context7 termasuk: login OAuth di browser saat `npx ctx7 setup`.
3. Bila Agent Reach termasuk: siapkan akun kedua untuk platform yang dibaca.
4. Bila Strix termasuk: kunci LLM dan Docker di mesin uji; ACC setiap run.
5. Proyek ber-UI atau yang menerbitkan tulisan: bila desain juga dikerjakan di Claude Design, pasang/aktifkan
   skill blok E di sana (akun claude.ai). Ini tugas User; di Claude Code skill UI dipasang agent (blok E).
6. Alat 3I: satu ACC per proyek saat agent mengusulkan.

## 6. Dicoret dan dilarang

| Alat | Status | Alasan |
|---|---|---|
| Matt Pocock Skills | Tidak wajib; boleh dengan alasan tercatat | 16 skill hanya bisa dipanggil manual + setup per repo; Superpowers sudah menutup fungsinya |
| Karpathy Skills | Dicoret | Prinsipnya sudah ada di inti kit (`AGENTS.md` bagian 9-10); sumber repo ganda |
| Huashu Design | Dicoret | Tumpang tindih dengan Claude Design; bukan untuk aplikasi produksi |
| Serena, Codebase Memory MCP | Dicoret | Tumpang tindih dengan Graphify |
| Thermos | Dicoret | Repo utuhnya kumpulan plugin khusus Cursor |
| Playwright MCP | Tidak dipakai | Verifikasi UI memakai Playwright CLI, membaca web memakai Agent Reach (keputusan User 18 Des 2026) |
| rtk | Tidak dipasang | Hook menulis ulang perintah shell dan pernah meloloskan perintah tersembunyi (GHSA-7gxq-fvfc-g327) |
| claude-mem | Tidak dipasang | Menyimpan keluaran alat (termasuk rahasia) lalu menyuntikkannya lagi; analitik nyala bawaan |
| Craft Anything | Tidak dipasang | Alpha; menjalankan build dan skrip install; plugin komunitasnya menyuruh izin Allow semua |
| context-mode | DITAHAN (bukan ditolak) | Alat MCP `ctx_execute` menjalankan shell di luar pagar kit; dipertimbangkan ulang setelah pagar mencakup alat `mcp__*` |
| gstack | Dilarang | Mengedit otomatis |
| Ruflo, ai-employees | Dilarang | Otonomi terlalu tinggi, bertentangan dengan gerbang ACC/push |
| gbrain (installer resmi) | Dilarang | Agen disuruh mengikuti instruksi dari URL luar |
| Konoha, dsh-our-free-model | Dilarang | [BAHAYA], lihat `RESOURCES.md` BLOK F |

## 7. Perawatan

- Versi terpasang dicatat di session log saat pemasangan; pembaruan alat mengikuti 0B butir 2.
- Pemeriksaan versi baru (sejak 1.5.0): `python tools/cek_pembaruan.py` membaca `ASAL-PEMASANGAN.txt` (proyek dan skill
  global), menyebut skill global yang belum punya catatan dan plugin yang versinya berubah sejak cek terakhir, dan
  membandingkan versi terpasang dengan rilis terbaru di GitHub/PyPI/npm/crates.io (hanya nama paket yang dikirim);
  dijalankan mingguan lewat `/mulai-sesi`, hanya melapor. User (sekali): di repo GitHub tiap alat inti, klik Watch >
  Custom > Releases + Security alerts supaya rilis dan advisory masuk ke email.
- Daftar ini ditinjau saat kit naik versi atau bila sebuah alat berubah lisensi, kepemilikan, atau perilaku.
- Mengubah berkas ini (menambah/mencoret alat) hanya dengan ACC User; catat di `CHANGELOG.md`.
