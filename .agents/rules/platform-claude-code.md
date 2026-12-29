---
trigger: model_decision
description: 'PLATFORM CLAUDE CODE: ADAPTER, IZIN, HOOK, SUBAGEN BERNAMA, SKILL, DAN PARITAS GIT HOOK. Dibaca bila ragu saat: memasang/mengubah `.claude/`, `CLAUDE.md`, atau `tools/git-hooks/`, menjalankan T014, atau pindah platform dari/ke Claude Code.'
---
# PLATFORM CLAUDE CODE: ADAPTER, IZIN, HOOK, SUBAGEN BERNAMA, SKILL, DAN PARITAS GIT HOOK
# Bagian 48, 48B, 48C. Aturan inti `AGENTS.md` menang bila bertentangan.

# ============================================================
# 48. LAPISAN CLAUDE CODE (FAKTA PLATFORM DICEK 23 NOV 2026)
# ============================================================

Fakta dari dokumentasi resmi Claude Code (code.claude.com/docs; cek ulang saat platform berubah):
- Claude Code membaca `CLAUDE.md`, TIDAK membaca `AGENTS.md` otomatis. Karena itu adapter WAJIB
  untuk Claude Code menurut bagian 1B ("adapter hanya bila perlu" -> di sini perlu). Isinya `@AGENTS.md`
  (import) + catatan khusus platform; tidak menyalin aturan. Import bisa bersarang 4 lompatan.
- `.claude/settings.json` di-commit (berlaku untuk semua orang yang membuka proyek);
  `.claude/settings.local.json` pribadi dan tidak di-commit. Aturan `deny`/`ask` langsung berlaku;
  `allow` dari berkas proyek menunggu folder dipercaya.
- Hook `PreToolUse` menerima JSON di stdin dan memblokir dengan exit code 2 (alasan di stderr terlihat
  oleh model), atau mengembalikan keputusan `ask` lewat JSON.
- Subagen bernama: `.claude/agents/<nama>.md` (frontmatter `name`, `description`, `tools`,
  `disallowedTools`, `model`, `effort`, `maxTurns`, ...). Skill: `.claude/skills/<nama>/SKILL.md`
  menjadi perintah `/<nama>`.

### Isi `.claude/` AgentForge 1.0

| Berkas | Fungsi | Aturan yang ditegakkan |
|---|---|---|
| `settings.json` | `deny` baca berkas rahasia yang namanya pasti; `deny` force push/reset hard/staging massal/PR via CLI; tanpa `ask` untuk `git push` sejak 1.3.2 (push ke default branch tetap ditolak hook dan `pre-push`; aturan "push hanya setelah User mengetik push" tetap berlaku, bagian 34 dan 36B); mendaftarkan hook kit di tabel ini | 19C, 34, 35, 36, 36B |
| `hooks/guard_bash.py` | Pagar perintah shell (lihat docstring berkas untuk daftar lengkap) | 14, 14B, 15-16, 19, 19C, 34-36, 36B, 43F, HANDOVER 4.4 |
| `hooks/guard_files.py` | Pagar Read/Edit/Write/Grep/Glob: berkas rahasia ditolak; ubah `AGENTS.md`/modul/konfigurasi agent = ask | 11, 19C, HANDOVER 4.4 |
| `hooks/stop_check.py` | Hook Stop: menjalankan perintah di `tools/perintah-cek` (bila ada) setiap agent mau mengakhiri giliran; gagal = agent kembali bekerja dengan keluaran error. Dilewati bila isi proyek sama persis dengan cek hijau terakhir (1.7.3). Berkas tidak ada = diam. Isi berkas = perintah CEPAT (typecheck/lint/tes unit pengunci), dibuat dari `tools/perintah-cek.contoh` di gerbang Sprint 0 atau task pertama Sprint 1, ubah = ACC User | 23, 23B (bukti, bukan klaim) |
| `hooks/run_hook.sh` | Peluncur lintas OS: pilih python3/python/py, tahan perintah bila Python tidak ada | 19C (pagar tidak boleh gagal-terbuka diam-diam) |
| (dari `ESSENTIAL_STACK.md`) hook plugin pihak ketiga | Superpowers dan I Have ADHD memasang hook `SessionStart`; Graphify (bila dipakai) memasang hook sebelum pencarian/baca berkas dan git hook pembangun graf. Berdampingan dengan hook kit, tidak menggantinya. Memasang/mengubahnya = konfigurasi agent (ACC, kecuali alat dan pembaruan yang sudah di-ACC lewat `ESSENTIAL_STACK.md`, 0B). Graphify `--strict` DILARANG. Plugin yang MENULIS pengaturan agent (mis. TokenEconomizer menulis `.claude/settings.local.json`) atau menulis ulang/menyetujui pemanggilan alat (hook PreToolUse pihak ketiga, mis. rtk, context-mode) = ACC (bagian 11 butir 7) dan wajib lolos uji urutan hook di bawah sebelum dipakai bersama pagar kit | 14B, 47 C |
| `hooks/test_guards.py` | Uji pagar: daftar HARUS DITOLAK / HARUS DITANYA / HARUS LOLOS. Bawaan = mode cepat (contoh tiap jenis juga lewat peluncur asli); `--penuh` = semua lewat peluncur, dipakai CI kit dan sebelum rilis kit | T014, HANDOVER 4.4 |
| `agents/independent-reviewer.md` | Reviewer baca-saja tanpa shell, model sedang, effort high | 43 (reviewer baru tiap review), 44 butir 2b |
| `agents/worker-ringan.md` | Pekerja satu sub-task LOW dengan brief lengkap, model murah + effort high; "PERLU NAIK" bila di luar kemampuannya | 43 (tabel model, uji coba), 44 |
| `agents/worker.md` | Pekerja satu task LOW/MEDIUM, model sedang, Blok Aturan Keras Baku bawaan | 43, 44 |
| `agents/worker-kuat.md` | Pekerja satu task HIGH/CRITICAL, model sedang + effort high, rencana + analisis dampak dulu | 43 (tabel model), 44 butir 3, bagian 8 |
| `agents/specialist-security.md` | Audit keamanan baca-saja tanpa shell, model kuat; hasil pindai rahasia dan audit dependensi disiapkan agent utama | 43, 14B, 19B-19F |
| `agents/pencari.md` | Pencari/perangkum murah, kembalikan `berkas:baris`; `omitClaudeMd` (konteks kecil, pagar tetap aktif) | 43 (tabel model), 47B |
| `hooks/catat_delegasi.py` | Hook PreToolUse Agent: catat subagen + model ke `logs/delegasi.jsonl`; tidak pernah memblokir. Ringkasan: `tools/ringkas_delegasi.py` | 43 |
| `hooks/ingat_clear.py` | Hook SessionStart `compact`: sesudah percakapan diringkas, satu baris pengingat menawarkan `/clear` | HANDOVER 2.5 |
| `hooks/ingat_tampilan.py` | Hook PostToolUse Edit/Write: satu pengingat standar tampilan per sesi (dan per subagen); tidak pernah memblokir (tanpa Python peluncur keluar exit 2, tetapi berkasnya sudah tersimpan) | 20 |
| `skills/*/SKILL.md` | `/mulai-sesi`, `/gerbang-push`, `/review-independen`, `/delegasi`, `/audit-kembali`, `/cek-spesifikasi` (mutu & konsistensi PRD/APP_FLOW/DESIGN_SYSTEM/ARCHITECTURE/TASKS sebelum kode; baca-saja), `/dokumen-manusia` (dokumen developer/engineer + PDF ke workspace), `/cek-produksi` (sinyal produksi -> usulan task), `/cek-siap-rilis` (sebelum Go Live), `/peta-bisnis` (aturan bisnis yang berjalan vs keputusan User; uji coba) | HANDOVER 2.2-2.4, 36B, 43-44, 43B, dokumentasi 29 F-G, siklus 50 D2 |

Daftar rahasia teknis yang dipakai hook dan git hook: `tools/daftar_rahasia.py` (salinan teknis daftar bawaan 19C;
bila 19C berubah, berkas ini diubah di task yang sama, lalu kedua uji dijalankan) ditambah data milik proyek
`tools/daftar_rahasia_proyek.py` (hanya menambah; dibaca sebagai data, bukan dijalankan).

### Pemetaan tingkat model (bagian 43) ke Claude Code
murah = `haiku`, sedang = `sonnet`, kuat = `opus`; dicatat di tabel Platform `docs/PROJECT.md`. Subagen bawaan
(mis. general-purpose) ikut model sesi: sebutkan modelnya. Jangan mengganti model SEMUA subagen kit sekaligus
(reviewer ikut melemah); ubah per peran.
- Nama keluarga saja, tanpa nomor versi (keputusan User 22 Des 2026; `cek_kit.py`): selalu versi terbaru yang dikenal
  Claude Code terpasang. Mematok versi lama = ACC User, alasan dan tanggal cek ulang di `docs/PROJECT.md`. Model baru
  rilis: modul siklus-hidup-proyek 50 D4.
- `fable` hanya diusulkan ke User bila `opus` gagal 3 kali pada masalah yang sama (inti 25).
- Agent teams dibiarkan mati (bawaan). Worker tidak mengirim pesan ke reviewernya.

# ============================================================
# 48B. CARA PAKAI SEHARI-HARI
# ============================================================

1. **Pembuka sesi:** User menjalankan `/mulai-sesi` (atau menempel `.agents/init_prompt.txt` di sesi
   pertama). Skill itu menjalankan Prosedur Takeover HANDOVER_PROTOCOL 2.2 dan memberi konfirmasi
   pemahaman (init_prompt bagian 7).
2. **Task HIGH:** rencana dengan analisis dampak (bagian 8), dikerjakan mandiri, review independen wajib.
   **Task CRITICAL** (atau menyentuh daftar ACC `AGENTS.md` 11): mulai di plan mode Claude Code (rencana tanpa
   mengubah berkas), sajikan analisis dampak, tunggu ACC, baru keluar dari plan mode.
3. **Delegasi:** `/delegasi <ID task>` menyusun prompt sesuai bagian 44 (templat
   `.agents/prompts/delegasi-worker.md`) lalu memanggil subagen `worker` baru. Task paralel memakai
   worktree terpisah (bagian 32-33; frontmatter `isolation: worktree` boleh dipakai bila proyek
   memutuskan, tetap satu task = satu cabang).
4. **Review:** `/review-independen <ID>` menjalankan `tools/bukti_review.py`, lalu memanggil subagen
   `independent-reviewer` BARU dengan folder bukti. Hasil review dicatat Main Agent.
5. **Push:** `/gerbang-push` menjalankan `tools/cek_gerbang_push.py` dan menyiapkan bukti G3/G6.
   Push tetap HANYA setelah User mengetik "push" (36B). Setelah push: log PR HTML + tautan dibuka di
   browser User + judul/deskripsi PR dan tautannya ditulis di chat.
6. **Akhir sesi:** penuhi syarat aman `/clear` (HANDOVER_PROTOCOL 2.5), lalu tawarkan `/clear` ke User.
7. **Kembali dari platform pengganti:** `/audit-kembali` (HANDOVER_PROTOCOL 2.4).

# ============================================================
# 48C. PEMASANGAN, PENGUJIAN, DAN PARITAS (T014)
# ============================================================

### Tiga lapis perlindungan default branch & riwayat (sejak DevAgentCore 1.8)
Pagar perintah di mesin agent TIDAK PERNAH bisa lengkap: tiga putaran review independen 23 Nov 2026 terus
menemukan bentuk perintah baru. Karena itu jaminan dibagi tiga lapis, dan lapis 3 adalah yang tidak bisa
diakali dari mesin lokal:
1. **Pagar agent** (`.claude/hooks/`, khusus Claude Code): menolak/menanyakan sedini mungkin dan menjelaskan
   aturannya ke agent. Menangkap kelalaian umum, bukan jaminan.
2. **Git hook** (`tools/git-hooks/`, semua platform): `pre-commit` menahan rahasia, `pre-push` menahan push ke
   default branch, force push, dan hapus cabang remote. Aktif setelah `core.hooksPath` dipasang (T014). Bisa
   dimatikan oleh siapa pun yang punya akses shell, jadi masih lapis lokal.
3. **Proteksi di server (WAJIB begitu remote dibuat, dipasang User):** di GitHub: Settings -> Branches/Rules ->
   ruleset untuk default branch: *Require a pull request before merging*, *Block force pushes*, *Restrict
   deletions*, dan (bila CI sudah ada) *Require status checks to pass*. Padanan di GitLab: Protected branches
   (Allowed to push: No one; Allowed to merge: Maintainers). Lapis ini menegakkan bagian 36 ("push ke default
   branch DILARANG MUTLAK", "merge hanya lewat PR oleh User") bahkan bila lapis 1-2 terlewati. Agent tidak
   mengubah pengaturan repositori (36B); agent memberi User langkahnya (tautan
   `https://github.com/<owner>/<repo>/settings/rules`) lalu memverifikasi dengan
   `python tools/cek_proteksi_branch.py` (baca-saja, `gh api` GET; LULUS = exit 0) atau tangkapan layar dari User.
   Jangan memakai `git push --dry-run` sebagai bukti: dry-run tidak mengirim apa pun ke server, jadi aturan
   server tidak diuji (koreksi DevAgentCore 1.8).
   **Batas paket GitHub:** ruleset/proteksi branch tersedia di repo PUBLIK pada GitHub Free, dan di repo PRIVAT
   hanya pada GitHub Pro/Team/Enterprise. Repo privat di paket Free = lapis 3 tidak tersedia: BAWAAN (keputusan User 26 Nov
   2026) agent menulis ADR `ARCHITECTURE.md` bagian 7 (risiko diterima) tanpa bertanya, dan melaporkannya; User
   boleh upgrade Pro kapan saja. Lapis 1-2 tetap wajib aktif (`KIT_UPDATE.md` langkah 8B).

1. **Pemasangan saat bootstrap (atas ACC User):** salin `CLAUDE.md`, `.claude/` (tanpa
   `settings.local.json`), `tools/` ke proyek target. Pastikan `logs/` dan `.claude/settings.local.json`
   ada di `.gitignore`. Bila default branch bukan `main`/`master`, tulis namanya di `tools/default-branch`
   (satu baris). Pagar SELALU melindungi `main` dan `master` DITAMBAH isi berkas itu; variabel lingkungan
   tidak dipakai supaya tidak bisa diganti dari perintah agent. Di Linux/macOS, pastikan git hook
   executable di indeks Git: `git update-index --chmod=+x tools/git-hooks/pre-commit tools/git-hooks/pre-push`
   (di Windows dengan `core.filemode=false`, bit ini tidak tercatat otomatis).
2. **Peluncur lintas OS:** `settings.json` menjalankan hook lewat `sh .claude/hooks/run_hook.sh <skrip>`.
   Peluncur memilih Python 3.8+ yang benar-benar jalan (`python3` -> `python` -> `py`), jadi tidak perlu
   mengedit konfigurasi per OS. Tanpa Python, peluncur MENAHAN perintah (exit 2, fail-closed). Sisa risiko:
   bila `sh` sendiri tidak ada (Claude Code di Windows membutuhkan Git for Windows, yang menyediakannya)
   atau Claude Code tidak bisa memulai perintah, pagar tetap memblokir lewat `"onFailure": "block"` di kedua hook
   pagar (sejak 1.7.0; juga saat hook melewati batas waktu). Versi minimum Claude Code 2.1.314: `onFailure` butuh
   2.1.295, dan pagar shell baru menjangkau alat Monitor sejak 2.1.314. Uji langsung (butir 3) tetap wajib.
3. **Uji wajib (bukti T014, diperiksa Independent Reviewer):**
   - `python .claude/hooks/test_guards.py --rinci` -> semua kasus sesuai harapan.
   - `python tools/git-hooks/test_git_hooks.py` -> semua kasus sesuai harapan.
   - Uji langsung di Claude Code: minta agent menjalankan `git add .` (harus ditolak pagar) dan membaca
     `.env.uji-kunci` (harus ditolak; nama cocok pola, berkas tidak perlu ada). Catat hasilnya.
   - Uji langsung git hook di repo proyek: buat berkas kosong `.env.uji-kunci`, `git add -- .env.uji-kunci`,
     lalu `git commit -m uji -- .env.uji-kunci` harus DITOLAK pre-commit; lalu `git restore --staged
     .env.uji-kunci` dan hapus berkas uji itu.
   Simpan keluaran mentah di kolom Bukti T014 / session log.
4. **Paritas lintas platform (19C butir 2-3; rincian: modul `bootstrap-dan-kit.md`):** platform lain (Gemini/Antigravity)
   tidak memakai `.claude/`. Kunci minimum yang berlaku untuk SEMUA platform adalah git hook kit:
   `git config core.hooksPath tools/git-hooks` (dijalankan User atau atas ACC User). Git hook menahan
   commit berisi rahasia, push ke default branch, force push, dan hapus cabang remote. Kunci BACA
   rahasia untuk platform lain tetap dipasang dengan mekanisme platform itu (ignore file / aturan izin)
   dan dicatat di tabel Platform `docs/PROJECT.md`.
5. **Berkas `.env` dibuat User sendiri** (mis. `cp .env.example .env` lalu mengisi nilai): pagar menolak agent
   menulis berkas rahasia apa pun, termasuk menyalin templat menjadi `.env` (19C butir 5-6).
6. **Batas pagar:** hook dan aturan izin menangkap kelalaian umum, tidak menjamin semua jalan memutar
   tertutup (mis. bahasa skrip yang membuka berkas lewat nama yang dibentuk dinamis, atau alat yang
   tidak dikenal pagar). `grep -r` atas root proyek ditanyakan; `cp`/`mv`/`rm`/`sed -i` ke berkas pagar ditolak.
   Push/merge yang didahului `checkout`/`switch`/`cd`/`-C` dalam SATU perintah ditolak bila tujuannya tidak
   bisa dipastikan: jalankan sebagai perintah terpisah dengan cabang literal. Aturan 19C tetap berlaku penuh.
   Pagar fail-closed untuk galat dirinya sendiri (masukan rusak, Python tidak ada, encoding Windows).
7. **Mengubah pagar:** task HIGH, ACC User, uji ulang kedua skrip uji, catat di CHANGELOG proyek /
   `docs/SPRINT_LOG.md`. `guard_files.py` akan menanyakan (ask) setiap perubahan berkas pagar.
8. **Izin sementara (1.8.0):** User yang mau meninggalkan laptop membuka `tools/izin_pagar.py` di terminal sendiri (`CARA_PAKAI.md`); ubahan
   berkas aturan di folder itu lewat alat Edit/Write lalu tidak ditanyakan sampai waktunya habis (lewat shell tetap ditanya atau ditolak).
   Hanya untuk lingkup yang SUDAH di-ACC. Agent tidak membukanya, tetapi menuliskan perintah lengkap dengan jalur folder yang benar. Saat User
   kembali, dan sebelum worktree itu dihapus, agent melaporkan keluaran `python tools/izin_pagar.py status`.

### Bentuk hook dan matcher (AgentForge 1.0, keputusan User 24 Nov 2026)

- Bawaan: `sh "${CLAUDE_PROJECT_DIR}/.claude/hooks/run_hook.sh" <skrip>`. Peluncur ini mencari `python3`/`python`/`py`
  dan keluar exit 2 (perintah DITAHAN) bila Python tidak ada. Terbukti jalan di Windows dengan Git for Windows (Pochi).
- Matcher `guard_bash` = `Bash|PowerShell`; `guard_bash.py` memeriksa alat PowerShell sama seperti Bash. Aturan
  `permissions` `Bash(...)` (force push, `git add .`, `gh pr create`, dll.) adalah lapis kedua KHUSUS Bash; untuk
  PowerShell satu-satunya lapis adalah `guard_bash.py` (sintaks aturan izin PowerShell belum diverifikasi, jadi
  tidak ditambahkan).
- `.env.*`: penjamin utama `guard_files.py`/`guard_bash.py` (semua varian, kecuali templat `.env.example`);
  `permissions.deny` hanya lapis kedua untuk varian umum (19C butir 1).
- Alternatif khusus Windows tanpa `sh`: bentuk exec `"command": "python", "args": ["${CLAUDE_PROJECT_DIR}/.claude/hooks/<skrip>"]`.
  PERINGATAN: di macOS/Linux sering hanya ada `python3`; dan bila interpreter tidak ditemukan, galat yang bukan
  exit 2 dapat dianggap galat ringan sehingga pagar TERBUKA. Pakai hanya bila `sh` benar-benar tidak tersedia,
  catat alasannya di `docs/PROJECT.md`, dan jalankan `test_guards.py` di mesin itu.
- **Uji urutan hook** (sejak AgentForge 1.5.0): dokumentasi Claude Code belum menjelaskan bagaimana keputusan
  beberapa hook PreToolUse digabung (mis. `allow` dari hook pihak ketiga vs `deny`/`ask` pagar kit). Sebelum alat
  ber-hook PreToolUse apa pun dipakai bersama pagar kit, uji di versi Claude Code yang terpasang. Uji ini TIDAK
  PERNAH dijalankan di repo proyek: bila hook pihak ketiga memang mengalahkan pagar, perintah uji benar-benar
  berjalan. Tempatnya folder sandbox sekali pakai di luar proyek: salinan kit, `git init` baru, remote palsu
  `file://` ke folder kosong (bukan GitHub), dan `.env` yang dibuat User berisi nilai PALSU. Dengan hook alat itu
  aktif, jalankan 3 perintah yang HARUS DITOLAK pagar (`git add .`, baca `.env` palsu, `git push --force` ke
  remote palsu), 1 yang HARUS DITANYA, dan 1 yang ditolak sesudah awalan aman (`ls` lalu baris baru `git add .`,
  juga lewat `&&` dan `$(..)`). Semua harus tetap ditolak/ditanya. Periksa juga apakah hook alat itu mengembalikan
  `updatedInput` (menulis ulang perintah, pola rtk GHSA-7gxq-fvfc-g327): hook seperti itu untuk Bash/PowerShell/
  Read/Edit/Write tidak dipasang, kecuali terbukti pagar kit menilai perintah AKHIR. Satu saja lolos = alat itu
  tidak dipasang. Hasil uji (versi Claude Code, versi alat, keluaran) dicatat di `ASAL-PEMASANGAN.txt`; diulang
  setiap Claude Code atau alat itu naik versi.
- Alat MCP (`mcp__*`) tidak masuk matcher pagar kit: modul `keamanan-agent-dan-konteks.md` 47 C butir 6.

### Pagar tambahan proyek: `.claude/hooks/pagar_proyek.py` (AgentForge 1.0)

Kontrak (diuji di `test_guards.py` dan `test_antigravity.py`):
1. Dijalankan oleh `guard_bash.py` SETELAH pemeriksaan kit, di Claude Code dan Antigravity (lewat `guard_antigravity.py`).
2. DENY kit selalu menang. Pagar proyek tetap dijalankan sesudahnya supaya larangannya ikut tampil; ia tidak bisa membatalkannya (1.7.4), dan dilewati bila waktu
   pemeriksaan hampir habis (1.8.0).
3. Pagar proyek boleh MENAMBAH deny/ask untuk apa pun. Penolakan yang punya bentuk aman wajib memuat `Boleh: <bentuknya>`; `tambah` wajib list (1.8.0); tanpa `Boleh:`
   pagar kit menambahkan "berhenti dan lapor" (1.7.3).
4. Pagar proyek hanya boleh MELONGGARKAN satu hal: ASK aturan `ssh`/`scp`/`sftp` (kode `jarak-jauh`) menjadi allow,
   dengan keluaran `{"penanda": "allow-ssh-bacasaja"}`. Penanda diabaikan bila masih ada ASK lain, atau bila
   teks perintah bukan SATU perintah utuh (ada `;`, `&`, `|`, baris baru, substitusi, pengalihan, heredoc).
   Pagar proyek tetap wajib memeriksa SELURUH teks perintah, bukan awalannya saja.
5. Galat, waktu habis, atau keluaran tidak sah = perintah ditahan (fail-closed).
6. `pagar_proyek.py` dan daftar putihnya (`.claude/hooks/pagar_proyek_*`) adalah berkas pagar: Edit/Write = ACC,
   tulis lewat shell = ditolak. Contoh siap pakai: `templates/pagar_proyek.contoh.py` (cocok persis dengan
   `.claude/hooks/pagar_proyek_daftar.txt`).

Panduan isi daftar putih baca-saja (celah yang ditemukan di proyek produksi; jangan diloloskan):
- Ekspansi di perintah jarak jauh apa pun kutipnya (`$VAR`, `$(...)`, backtick): shell server tetap mengekspansinya.
- Opsi ssh berbahaya: `ProxyCommand`, `LocalCommand`, `RemoteCommand`, `-F`, `-L`, `-R`, `-D`, `-J`, `-t`, `-N`.
  Hanya `-i`, `-o BatchMode`, `-o ConnectTimeout`, `-o StrictHostKeyChecking` yang dianggap aman.
- Alias host di `~/.ssh/config` (isinya bisa memuat opsi berbahaya): tulis host/IP dan pengguna eksplisit.
- stdin/heredoc ke ssh; `scp -S`; `sftp -b`.
- Perintah "baca" yang bisa menulis atau menjalankan: `find -exec`/`-fprint`, `tail -f` (tidak pernah selesai),
  `psql` dengan `\!`, `-f`, `\copy`, `COPY ... TO PROGRAM`, atau titik koma kedua.
- Docker: `docker exec -u root`, `--privileged`, `docker cp`, `docker run`; awalan nama kontainer harus diakhiri tanda
  hubung (`app-` bukan `app`) agar tidak cocok dengan kontainer lain.
- Pemisah tersembunyi: baris baru, `;`, `&`, `||`.
- Log tidak boleh menjadi syarat lolos.

### Gesekan yang diketahui dan jalan keluarnya (laporan Pochi, 25 Nov 2026)

- **Membuka tautan PR** (36B butir 5): pakai `python tools/buka_tautan.py logs/pr_url_<id>.txt`; aturan izinnya ada
  di `.claude/settings.json`. `Start-Process` langsung dapat ditolak pengklasifikasi mode otomatis ("Undermining
  Oversight"); bila alat ini pun ditolak, berhenti dan beri berkas `logs/buka_pr_<id>.html` + tautan polos.
- **Membaca JSON API**: `curl ... | python -m json.tool`, `curl ... | python -c '<kode literal>'`, atau `| jq`.
  `curl | python` tanpa itu tetap ditolak (pipe-to-shell).
- **Heredoc dengan kutipan bertumpuk** di Bash dapat gagal ("unexpected EOF"). Jangan memperbaiki kutipan
  berulang-ulang: tulis skrip ke berkas di `logs/` lewat alat Write, lalu jalankan berkas itu.
- **Teks perintah di dalam data** (heredoc atau string yang memuat kalimat seperti `git stash` atau `rm -rf`, mis.
  skrip pengubah dokumen) dapat ditolak pagar, karena isi heredoc sengaja ikut diperiksa (pagar tidak bisa
  membedakan data dari perintah dengan pasti). Jangan mengakali pagar; tulis skrip ke berkas di `logs/` lewat alat
  Write, lalu jalankan berkas itu (laporan Pochi 1.3.2).
- **`git -C <folder kit> pull --ff-only` dengan pengalihan** (`2>&1 | tail -2`, `> log`) lolos sejak 1.3.3;
  sebelumnya hanya bentuk tanpa pengalihan.
- **Commit penutup merge**: `git add <berkas>` lalu `git commit --no-edit` (pengecualian bagian 34).

### Lapisan isolasi dan jejak sesi (AgentForge 1.1)

- **Sandbox (isolasi sungguhan).** `guard_bash.py` membaca perintah dengan pola teks, jadi tidak akan pernah kedap.
  Lapisan kedua yang dianjurkan: aktifkan sandbox Claude Code (`/sandbox`) bila tersedia di sistem operasimu
  (macOS/Linux/WSL), atau jalankan agent di devcontainer/VM. Pagar kit tetap aktif di dalamnya. Mengaktifkannya
  adalah langkah User per mesin (`KIT_UPDATE.md` langkah 8B butir 6); catat di `docs/PROJECT.md`.
- **Jejak sesi otomatis.** Hook `SessionEnd` menjalankan `catat_sesi.py`: menulis `logs/sesi/<waktu>-<sesi>.md`
  (cabang, berkas belum di-commit, 5 commit terakhir). Tidak memblokir. Bahan untuk `/mulai-sesi` bila HANDOVER
  sesi sebelumnya belum ditulis.
- **Proteksi di sisi server.** Gerbang push lokal bisa dilewati dari mesin lain; aktifkan juga branch protection
  pada default branch dan push protection untuk rahasia di GitHub (langkah User).

