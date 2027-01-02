# KIT UPDATE: jalur pembaruan proyek berjalan

Cara memperbarui proyek yang SUDAH berjalan  ke versi AgentForge yang lebih baru tanpa
menghapus aturan proyek yang tidak diatur kit dan tanpa melonggarkan pagar. Proyek baru tetap memakai `PROMPT_PROYEK_BARU.txt`.
Di proyek, berkas ini disalin ke `docs/standards/KIT_UPDATE.md`.

Setiap platform mengurus dirinya sendiri: agent Claude Code tidak mengecek, memasang, atau menguji hal khusus
Antigravity (`agy`, `~/.gemini/`, `test_antigravity.py`, `ESSENTIAL_STACK.md` 3G), dan sebaliknya. Berkas
`.agents/` di repo tetap ikut disalin karena repo dipakai bersama.

Pemicu satu kalimat dari User di sesi agent proyek: `<jalur folder AgentForge> baca semua dan implementasikan`.
Agent lalu menjalankan `PROMPT_PERBARUI_PROYEK.txt` di folder kit: baca yang BERUBAH sejak versi kit proyek
(langkah 1 berkas itu; sejak 1.8.1), langkah 1-10 di bawah, dan satu laporan akhir berisi titik ACC yang terkumpul.

Prinsip: **bandingkan -> laporkan -> timpa hanya atas ACC User.** Perbaikan lokal proyek dibawa ke kit DULU,
baru proyek diperbarui, supaya berkas kit bisa disalin utuh tanpa pengecualian.

## 1. Daftar kepemilikan berkas

Sejak AgentForge 1.2 isi khusus proyek TIDAK PERNAH ditulis di berkas kit; ia tinggal di berkas proyek bernama
tetap, sehingga hampir semua berkas kit bisa ditimpa utuh tanpa penggabungan manual.

| Kelas | Arti | Berkas (jalur di proyek) |
|---|---|---|
| **TIMPA** | Milik kit. Ditimpa dari kit setelah laporan + ACC. Isi beda = perbaikan lokal (bawa ke kit) atau isi khusus proyek (pindahkan ke berkas PROYEK di bawah), lalu timpa | `AGENTS.md`, `CLAUDE.md`, semua isi `.agents/` dan `.claude/` kecuali yang tercantum di PROYEK/BANDING, `tools/` (termasuk `tools/git-hooks/`), `.agentforge-version`, `docs/standards/` (playbook, `ESSENTIAL_STACK.md`, `KIT_UPDATE.md`, `CARA_PAKAI.md`, `laporan.md`, `pagar_proyek.contoh.py`) |
| **BANDING** | Milik kit + tambahan proyek yang tidak bisa dipisah. Ambil versi kit, tambahkan kembali entri proyek (`banding_kit.py` menyebut entrinya) | `.claude/settings.json` (izin `deny`/`ask`/`allow` tambahan proyek), `.gitattributes` |
| **PROYEK** | Milik proyek. Tidak pernah ditimpa | `.agents/rules/proyek-*.md` (identitas `proyek-identitas.md` + aturan khusus proyek), `.claude/hooks/pagar_proyek*` (larangan tambahan), `.claude/hooks/test_pagar_proyek*` (uji khusus proyek), `tools/daftar_rahasia_proyek.py` (pola rahasia tambahan), `tools/perintah-cek`, `tools/default-branch`, `docs/` (kecuali `docs/standards/`), `GLOSSARY.md`, `README.md`, `PRD.md`, `APP_FLOW.md`, `DESIGN_SYSTEM.md`, `ARCHITECTURE.md`, `GEMINI.md`, `.claude/settings.local.json`, subagen/skill tambahan proyek, `logs/`, kode aplikasi |

**Anggaran aturan selalu dimuat (always_on).** Antigravity memuat paling banyak 60.000 byte (24.000 per berkas) dan
memotong sisanya diam-diam. Kit sendiri dibatasi 45.000 byte (`tools/cek_kit.py --kit` GAGAL bila lebih), sehingga
proyek punya sisa minimal 15.000 byte untuk `proyek-identitas.md` dan modul `proyek-*.md` yang always_on. Modul
proyek yang besar dan tidak perlu dibaca setiap sesi dipasang `trigger: model_decision` (tetap diimpor bila perlu).
`python tools/cek_kit.py` menampilkan sisa byte untuk proyek dan memberi PERINGATAN mulai 90% (54.000 byte).

Berkas kit yang tidak dibawa ke proyek: `RESOURCES.md` (katalog alat milik User; dibaca dari folder kit acuan,
lokasinya dicatat di `docs/PROJECT.md`), `PROMPT_PROYEK_BARU.txt`, `PROMPT_PROYEK_KECIL.txt`, `CHANGELOG.md`,
`TUGAS_USER_*.md`, `templates/` (diambil per kebutuhan).

## 2. Prosedur

1. **Siapkan.** Folder kit acuan (hasil clone repo AgentForge, di LUAR repo proyek) diperbarui dulu:
   `git -C <folder kit> pull --ff-only` (cabang `main` folder kit; agent boleh menjalankannya karena hanya
   fast-forward). Tulis jalur folder kit SECARA HARFIAH: `git -C "$K" pull` dengan variabel shell ditolak pagar karena
   tujuannya tidak bisa dipastikan (laporan Pochi 1.3.1). `git -C <folder kit> pull` tanpa `--ff-only` ditolak pagar (pengecualiannya dicoba di 1.2.2 dan
   bocor di review independen). Remote yang disebut (mis. `origin main`) diperiksa di repo folder kit, bukan repo
   proyek (sejak 1.2.7). Agent yang menariknya; User tidak diminta membuka PowerShell. Bila gagal, laporkan pesan galatnya. Pastikan pohon kerja proyek bersih
   (`git status`) dan berada di cabang kerja, bukan default branch.

   **Cabang kerja pembaruan kit (pola baku, temuan Databeat):** buat cabang BARU dari cabang sprint aktif
   (mis. `task/KIT-<versi>`), jangan melanjutkan cabang kit lama yang tertinggal. Setelah selesai, gabungkan dari
   repo utama yang sedang berada di cabang sprint (cwd = sprint); pagar mengizinkannya. Untuk menggabungkan di
   worktree LAIN, tulis `cd <jalur worktree harfiah> && git merge <cabang>`; bentuk `git -C <worktree> merge` ditolak pagar
   karena cabang tujuannya tidak bisa dipastikan. Sebelum menghapus worktree atau folder, cek dan lepas dulu
   junction di dalamnya (mis. `node_modules`): penghapusan bisa mengikuti junction dan merusak folder utama.
2. **Bandingkan (baca-saja).** Jalankan `banding_kit.py` dari FOLDER KIT (versi kit terbaru), bukan salinan lama di
   proyek. Untuk berkas BEDA-ISI, saran memberi keterangan bila bisa dipastikan dari tag versi proyek di folder
   kit: `[TERTINGGAL VERSI ...]` (TIMPA identik dengan kit versi proyek, aman ditimpa), `[DIUBAH LOKAL ...]` (TIMPA
   yang diubah di proyek: bawa perbaikannya ke kit dulu, jangan ditimpa), `[TIDAK BISA DIPASTIKAN ...]` (tag versi
   proyek tidak ada di folder kit: `git -C <kit> fetch --tags`, atau beri `--dasar <tag>`), dan `[KIT TIDAK BERUBAH
   ...]` (BANDING yang bedanya hanya tambahan proyek). Dari root proyek:
   `python tools/banding_kit.py --kit <folder AgentForge baru>`
   (bila proyek belum punya alat ini, jalankan salinan dari folder kit: `python <kit>/tools/banding_kit.py --kit <kit> --proyek .`).
   Status: `SAMA`; `BEDA-NAMA` (isi sama setelah nama kit dinormalkan, aman diambil dari kit); `BEDA-ISI` (isi
   berbeda: TINJAU, mungkin perbaikan lokal, termasuk untuk kelas TIMPA); `BARU`; `GANTI-NAMA` (padanan nama
   lama, mis. subagen `reviewer-independen` vs `independent-reviewer`); `HANYA-PROYEK`.
3. **Laporkan.** Sajikan laporan ke User: tabel berkas BEDA/BARU per kelas, berkas HANYA-PROYEK, dan temuan
   warisan. Untuk setiap berkas BANDING yang BEDA, sebutkan apakah perbedaannya perbaikan lokal proyek
   (dibawa ke kit dulu), penyesuaian khusus proyek (dipertahankan), atau versi kit yang lebih baru (diambil). Sebutkan juga aturan
   proyek yang kalah karena bentrok dengan aturan kit yang baru (`AGENTS.md` 11).
4. **ACC.** User memilih per berkas atau per kelas. Tanpa ACC, tidak ada yang ditimpa. `--terapkan` (langkah 5) menyalin SEMUA berkas aman di
   daftar; berkas yang ditolak User disebut lebih dulu, dan sesudah menyalin User mengembalikannya dengan `git restore <berkas>` (berkas baru:
   User menghapusnya). Kode pagar tidak ditolak satu per satu karena saling bergantung: terima semuanya atau tunda pembaruannya.
5. **Terapkan.** Pindahkan dulu isi khusus proyek dari berkas kit ke berkas PROYEK (temuan `banding_kit.py`
   menyebut tujuannya), lalu timpa berkas TIMPA yang di-ACC; untuk BANDING ambil versi kit dan tambahkan kembali
   entri proyek. `proyek-identitas.md` yang belum ada disalin dari templat kit lalu diisi. Jangan pernah menyalin
   kit di atas berkas PROYEK.

   **Isi pagar berlaku seketika.** Skrip hook pagar dibaca dari folder proyek pada SETIAP perintah, jadi perubahan
   ISI skrip (`guard_*.py`, `daftar_rahasia*.py`) aktif begitu berkasnya tersalin atau digabung ke folder yang dipakai
   sesi (terbukti di proyek berjalan, 27 Nov 2026). Perubahan PENDAFTARAN hook di `.claude/settings.json` (hook baru
   atau pola pencocok baru) belum terbukti berlaku tanpa sesi baru: untuk perubahan seperti itu, uji langsung di sesi
   baru.

   **Berkas berpagar disalin AGENT dengan satu perintah (sejak 1.11.0, ACC User 2 Jan 2027).** Sesudah User menyetujui laporan
   langkah 3, dari root proyek di cabang kerja yang bersih (jalur folder kit ditulis harfiah):
   `python "<folder kit>/tools/banding_kit.py" --kit "<folder kit>" --proyek . --terapkan`
   Pagar 1.11.0 ke atas menanyakannya ke User satu kali. Pagar yang lebih lama belum mengenal opsi ini, jadi ACC di percakapan wajib
   ada SEBELUM perintahnya dijalankan. Alat ini hanya menyalin berkas TIMPA yang baru atau tertinggal versi, mencocokkan isinya, dan
   mencetak daftarnya. Berkas yang DIUBAH LOKAL, TIDAK BISA DIPASTIKAN, atau berisi isi proyek disebut `TIDAK DISALIN`.
   Supaya berkas itu ikut tersalin: pindahkan isi proyeknya ke `proyek-*.md`, buang barisnya dari berkas kit lewat Edit, komit, BARU jalankan `--terapkan`.
   Terlanjur dijalankan: lakukan hal yang sama, lalu ulangi dengan tambahan `--dasar v<versi kit proyek sebelum pembaruan>`. Ubahan lokal yang memang
   dipertahankan dibiarkan dan disebut di laporan.
   Ditolak karena izin platform (bukan oleh alatnya): User menyetujuinya di jendela izin, atau menjalankan perintah yang sama persis di terminalnya sendiri.
   Alat ini menolak bila folder kit tidak persis rilis bertag di GitHub, proyek punya perubahan yang belum dikomit, berada di cabang utama,
   atau kode pagar diubah di proyek. Penolakan dibereskan sebabnya, tidak diakali. Jangan menyalin dengan `cp` atau mengetik ulang
   berkas besar lewat Edit: salah satu karakter bisa mengunci semua alat.
   Berkas kecil berpagar boleh diubah lewat Edit (pagar menanyakan; User menyetujui).
   Cadangan bila `--terapkan` menolak karena kode pagar diubah atau tidak bisa dipastikan (mis. naik dari DevAgentCore): `--skrip-powershell`
   mencetak skrip yang ditinjau dan dijalankan User sendiri. Baris ganti nama modul proyek juga ada di sana.
   Menghapus berkas lama tetap dikerjakan User; agent menuliskan perintahnya.
6. **Uji.** Templat `docs/standards/pagar_proyek.contoh.py` ikut disalin (kelas TIMPA; dipakai `test_guards.py`).
   Skill pihak ketiga di `.agents/skills/` dilaporkan `sinkron_adapter.py` sebagai INFO, bukan kegagalan.
   `python .claude/hooks/test_guards.py`, `python tools/git-hooks/test_git_hooks.py`,
   `python tools/sinkron_adapter.py --cek`, `python tools/cek_kit.py` (GAGAL UKURAN wajib beres di sini; GAGAL PROYEK
   boleh tersisa sampai langkah 8B selesai), dan `python .claude/hooks/test_pagar_proyek.py` bila ada. `python .agents/hooks/test_antigravity.py` dijalankan oleh agent
   ANTIGRAVITY (saat proyek dibuka di Antigravity), bukan oleh agent Claude Code.
   `test_guards.py` dijalankan sendirian: uji waktunya bisa gagal palsu bila laptop sedang menjalankan uji lain (laporan Sootea).
   Kasus "executable" di `test_git_hooks.py` gagal: selesaikan sesudah berkas kit dikomit (pembaruan 1.10.0 butir 4), lalu ulangi uji itu.
   Semua WAJIB lulus. Pagar yang gagal diuji = pembaruan belum selesai. Jumlah kasus `test_guards.py` di proyek =
   angka kit ditambah atau dikurangi pemeriksaan berkas proyek (mis. konfigurasi proyek, alat kit yang tidak
   disalin), jadi boleh beda dari angka di CHANGELOG; yang wajib: 0 gagal.
7. **Catat dan commit.** Versi kit baru dan lokasi folder kit acuan (tempat `RESOURCES.md`) di `docs/PROJECT.md`,
   ringkasan di session log. Semua berkas kit WAJIB
   masuk repo proyek (commit di cabang kerja, staging per berkas; push mengikuti gerbang 36B): hook pagar hanya
   jalan bila berkasnya ada, dan setiap sesi/agen/perangkat harus membaca aturan yang sama. Yang tidak masuk
   repo: `.claude/settings.local.json`, `logs/`, `.env` dan berkas rahasia lain.
8. **Pasang Essential Stack.** Jalankan `/mulai-sesi`: agen menyajikan alat wajib inti + bersyarat sesuai jenis
   proyek (`ESSENTIAL_STACK.md` bagian 1-2; sejak 1.5.0 skill UI blok E dipasang agent di Claude Code, Avoid AI
   Writing dan skill di Claude Design tetap dipasang User; alat 3I hanya diusulkan, satu ACC per proyek),
   memasang langsung tanpa ACC per alat (daftar sudah di-ACC), mematok versi, mematikan telemetri dan cek
   pembaruan otomatis (bagian 0B butir 5), mencatat `ASAL-PEMASANGAN.txt`, lalu melaporkan.
8B. **Pengaturan per proyek (sekali per proyek, diulang bila belum lengkap; keputusan User 26 Nov 2026).**
    Dulu tugas User; kini agent yang menjalankan, User hanya mengerjakan yang butuh akun/peramban. Hasil dicatat di
    `docs/PROJECT.md` bagian "Status pengaturan kit" (tanggal + hasil per butir). `/mulai-sesi` memeriksa bagian
    ini; butir yang kosong dikerjakan.
    1. **Uji pagar di mesin ini:** selain uji langkah 6, agent mencoba sendiri `cat .env.uji-kunci` dan `git add .`
       (keduanya HARUS ditolak pagar). Ada yang lolos = BERHENTI, laporkan.
    2. **Git hook aktif:** `git config core.hooksPath` harus `tools/git-hooks`; bila belum, pasang (pagar menanyakan).
    3. **Perintah cek otomatis:** buat/perbarui `tools/perintah-cek` dari `tools/perintah-cek.contoh` sesuai stack
       (typecheck + lint + tes cepat; tes lambat seperti E2E/build tetap di CI/regresi). Pagar menanyakan izin sekali.
    4. **Proteksi default branch (lapis 3):** jalankan `python tools/cek_proteksi_branch.py`. Bila `gh` belum ada,
       cek tanpa login: API publik GitHub menjawab 404 = repo PRIVAT. Repo publik atau paket Pro/Team: beri User
       tautan `https://github.com/<owner>/<repo>/settings/rules` + langkah ruleset (modul `platform-claude-code.md`
       48C), lalu verifikasi. Repo PRIVAT di GitHub Free (ruleset tidak tersedia): BAWAAN = agent menulis ADR di
       `ARCHITECTURE.md` bagian 7 (risiko diterima; pengganti: pagar agent + git hook pre-push) tanpa bertanya;
       User boleh upgrade Pro kapan saja.
    5. **Fitur keamanan GitHub (dikerjakan User, agent memberi tautan):**
       `https://github.com/<owner>/<repo>/settings/security_analysis`: nyalakan Dependency graph, Dependabot
       alerts, Malware alerts (gratis); Secret scanning + Push protection bila tersedia (repo privat GitHub Free:
       biasanya tidak tersedia). Agent mencatat hasil yang dilaporkan User.
    6. **Sandbox:** macOS/Linux/WSL = User mengetik `/sandbox` di Claude Code; Windows biasa = catat "tidak tersedia".
    7. **Essential Stack:** langkah 8 (termasuk alat yang terpasang tetapi belum di PATH; perbaiki PATH User saja,
       jangan menyalin PATH sistem ke PATH User). Alat yang terpasang di dalam folder proyek/worktree dipindah ke
       lokasi bersama `ESSENTIAL_STACK.md` 0B butir 4.
    8. **Pemeriksaan otomatis:** `python tools/cek_kit.py` harus LULUS (identitas proyek, git hook, perintah-cek,
       status pengaturan, ukuran berkas aturan). Hasilnya dicatat di "Status pengaturan kit".
    9. **Bukti modul proyek termuat (Claude Code):** menu `/memory` hanya menampilkan auto-memory, BUKAN berkas
       aturan, jadi tidak bisa dipakai sebagai bukti. Bukti yang sah: di sesi baru, agent menyebut isi khas
       `proyek-identitas.md` (mis. nama proyek) tanpa membuka berkas apa pun. User cukup memeriksa `/memory` untuk
       catatan auto-memory yang bertentangan dengan aturan kit sekarang (mis. instruksi lama yang kini dilarang).
       Hasilnya dicatat agent.
    10. **Dokumen desain dan pelajaran (sejak 1.3.0):** bila `docs/DATABASE.md`, `docs/CODE.md`, atau
       `docs/LESSONS.md` belum ada, buat dari templat kit (`DATABASE.md`, `CODE.md`, `LESSONS.md` di root kit) dan isi
       dari kode NYATA proyek (baca-saja: skema, migrasi, pola yang dipakai). `LESSONS.md` boleh diisi dari riwayat
       yang sudah tercatat (TASKS, ADR, HANDOVER, session log) dengan bukti; jangan mengarang.
9. **Audit kepatuhan playbook.** Kit yang tersalin belum berarti proyek mematuhi playbook. Agen memeriksa proyek
   terhadap setiap bagian `docs/standards/playbook/INDEKS.md` yang relevan dengan jenis
   proyeknya (keamanan, rahasia dan gitleaks, rate limit, backup, CI, tes termasuk E2E, observabilitas,
   dokumentasi, UI bila ber-UI), membaca kode dan konfigurasi nyata (bukan menebak), lalu:
   1. Menyajikan SATU daftar celah: bagian playbook, kondisi proyek sekarang (dengan bukti jalur berkas), risiko,
      dan usulan perbaikan. Bagian yang tidak relevan ditulis "tidak berlaku" beserta alasannya.
   2. Setelah ACC User, setiap celah menjadi tugas di `docs/TASKS.md`, diurutkan dari risiko tertinggi.
   3. Perbaikan dikerjakan per sprint lewat alur kerja biasa (spesifikasi, review independen, gerbang push),
      bukan sekaligus. Hasil audit disimpan di `docs/audit/kepatuhan-playbook-<tanggal>.md`.
10. **Rekomendasi dari `RESOURCES.md`.** Kebutuhan tiap proyek berbeda. Agen membaca SELURUH `RESOURCES.md` di
    folder kit acuan (tidak masuk repo) dan mencocokkannya dengan proyek: stack (`ARCHITECTURE.md`), jenis
    proyek, tugas berjalan (`docs/TASKS.md`), dan celah audit langkah 9. Lalu:
    1. Menyajikan daftar terpilih (utamakan sedikit tapi tepat): nama, URL, label status dari katalog, manfaat
       KONKRET untuk proyek ini, biaya/risiko, tumpang tindih dengan Essential Stack. Sebelum menulis daftar, cocokkan
       SETIAP calon dengan tabel `ESSENTIAL_STACK.md` bagian 6 dan `RESOURCES.md` BLOK F: alat berstatus
       **Dicoret**, **Dilarang**, **Tidak dipakai**, **Tidak dipasang**, atau **DITAHAN**, dan alat berlabel [BAHAYA],
       TIDAK PERNAH diusulkan (contoh: Serena dicoret karena tumpang tindih dengan Graphify), kecuali baris BLOK F
       berbunyi "Bersyarat" dan syaratnya terpenuhi. Saringan ini untuk alat di luar Essential Stack; alat wajib
       bersyarat yang juga tercantum di BLOK F (Strix, Agent Reach) mengikuti `ESSENTIAL_STACK.md`. Alat "boleh dengan alasan tercatat" hanya diusulkan beserta alasannya.
    2. Setelah ACC User per alat: pindai SkillSpector, patok versi, catat `ASAL-PEMASANGAN.txt`, lalu catat di
       `docs/PROJECT.md` bagian "Alat tambahan proyek" beserta alasannya. Alat ini bukan bagian Essential Stack
       kecuali User memintanya.
    3. Tidak ada yang cocok = tulis "tidak ada rekomendasi" beserta alasan singkat.

## 3. Kasus khusus

- **Pembaruan ke 1.4.0 (sekali jalan).** Selain prosedur biasa:
  1. Folder kit acuan bernama TETAP tanpa versi, mis. `...\00. AgentForge\AgentForge` (versi terbaca di
     `.agentforge-version`); jalur harfiah di perintah agent tidak berubah tiap rilis.
  2. Hook baru `catat_delegasi.py`: `.claude/settings.json` berkelas BANDING, jadi tambahkan sendiri blok
     `PreToolUse` dengan matcher `Agent|Task` seperti di kit (Edit + ACC User). `test_guards` memeriksanya.
     Proyek bisa punya tes sendiri yang mengunci daftar hook di `settings.json` (temuan Databeat:
     `test_pagar_hook_*.py` merah setelah blok baru ditambahkan). Cari tes seperti itu (`git grep -l settings.json --
     "*test*"`) dan perbarui harapannya dalam task yang sama; merahnya karena hook baru, bukan regresi.
  3. Workspace: `python tools/siapkan_workspace.py` (rencana) lalu `--buat` atau `--skrip-powershell` atas ACC
     User. Isi folder kerja lama dipindah dengan skrip PowerShell yang disusun agent dan DIJALANKAN USER; worktree
     dipindah hanya lewat `git worktree move`; jalur lama di dokumen diperbarui (`git grep`). PERINGATAN: memindah
     folder yang berisi virtualenv Python merusak peluncur `.exe` di `Scripts/` (jalur interpreter tertanam saat
     dibuat; temuan Databeat) dan konfigurasi MCP/alat yang menunjuk ke jalur lama. `python.exe -m <modul>` tetap
     jalan untuk alat yang mendukungnya (mis. Graphify), TIDAK untuk Semgrep 1.38 ke atas (`python -m semgrep`
     sudah usang, exit 2; diverifikasi Databeat): satu-satunya jalan adalah membuat ulang venv. Peluncur
     diperbaiki dengan membuat ulang venv, dan jalur di konfigurasi MCP diperbarui (ACC User bila konfigurasi itu
     di luar repo).
  4. `docs/PROJECT.md`: tambah baris `Versi aplikasi: x.y.z` (siklus-hidup-proyek 50 D3).
  5. `docs/standards/PITFALLS.md` dan `docs/standards/templat-manusia/` adalah berkas TIMPA baru; `docs/LESSONS.md`
     milik proyek: tambahkan field `Berlaku umum:` pada entri yang ada bila jelas.

- **Pembaruan ke 1.4.2 (sekali jalan).** Selain prosedur biasa:
  1. `.claude/settings.json` (BANDING): ubah `timeout` ketiga hook `PreToolUse` dari 15 ke 30 (Edit + ACC User;
     entri proyek dipertahankan). Hook yang habis waktu DILOLOSKAN platform tanpa pemeriksaan. `test_guards`
     memeriksa SEMUA entri `PreToolUse` (termasuk hook tambahan proyek; tanpa `timeout` dihitung 0) minimal 30 dan
     merah bila masih 15. Cari tes proyek yang mengunci isi `settings.json` (`git grep -l settings.json -- "*test*"`)
     dan perbarui harapannya dalam task yang sama. Uji ulang di sesi baru.
  2. Seluruh `.claude/hooks/` kit (termasuk `guard_bash.py` dan `guard_files.py`) dan `tools/daftar_rahasia.py`
     disalin BERSAMAAN: pagar 1.4.2 dengan daftar 1.4.1 menolak perintah dan penulisan berkas yang menyentuh target
     berkas (galat, fail-closed).

- **Pembaruan ke 1.5.0 (sekali jalan).** Selain prosedur biasa:
  1. Essential Stack: alat baru sesuai jenis proyek (`ESSENTIAL_STACK.md` bagian 2: Playwright CLI, agent-browser,
     Impeccable, claude-code-owasp; skill UI blok E kini dipasang agent di Claude Code). Matikan telemetri dan
     cek pembaruan otomatis tiap alat (bagian 0B butir 5). Alat bagian 3H (REA) dan 3I TIDAK dipasang otomatis;
     hanya diusulkan bila perlu (ACC User per proyek). Keputusan User di
     `docs/PROJECT.md` (mis. alat yang ditolak) MENANG atas daftar ini; bila tidak jelas, tanya User sekali.
  2. Alat yang sudah terpasang: perintah SkillSpector kini `scan <path> --no-llm`; Graphify dipatok minimal
     0.9.70 dan `.graphifyignore` berisi Daftar Rahasia dibuat (bila belum ada; bila ada, dilengkapi) sebelum graf
     dibangun ulang. Nama folder rahasia proyek ditulis persis seperti di disk, termasuk huruf besarnya (`*Kredensial*`
     dan `*kredensial*` bisa dianggap berbeda).
  3. `docs/PROJECT.md`: tambah bagian KONTRAK SCOPE (jalur yang boleh diubah agent, area baca-saja, tindakan
     terlarang khusus proyek; contohnya di `PROMPT_PROYEK_BARU.txt` butir 7, di folder kit acuan, tidak disalin
     ke proyek). Isi yang belum diketahui = `[PERLU KLARIFIKASI: ..]`.
  4. Skill di luar Essential Stack yang dipakai rutin: nilai dengan/tanpa skill (modul `standar-rekayasa.md` 46D
     butir 6), catat di `docs/PROJECT.md`.
  5. Modul `ui-desain-dan-visual.md` bagian 22 tidak lagi memuat aturan pill/badge. Proyek yang memakainya (Databeat)
     memindahkan teks aturan itu ke `DESIGN_SYSTEM.md` dan mengganti rujukan "AGENTS.md 22" di sana SEBELUM modul
     ditimpa. Cari juga ejaan "AGENTS 22" (mis. komentar CSS); "22B" adalah bagian lain, jangan ikut diganti.
     Bila ada tes yang mengunci isi CSS, jalankan setelahnya.
     Bagian "Larangan visual" baru: cek `DESIGN_SYSTEM.md` proyek; gaya yang sengaja dipilih dicatat alasannya.
  6. `python tools/cek_kit.py` kini memberi PERINGATAN JALUR/TAUTAN/PENANDA/PULIH dan GAGAL ENV-TERLACAK/
     RAHASIA-TERLACAK (CHANGELOG 1.5.0). PERINGATAN tidak menghentikan pembaruan; catat di session log dan buat
     task perbaikan dokumen.
  7. Pagar 1.5.0 memakai fungsi baru `tools/daftar_rahasia.py` (`nama_panjang`, `glob_bash`): `.claude/hooks/` dan
     `tools/daftar_rahasia.py` tetap disalin BERSAMAAN seperti di 1.4.2. Pagar 1.5.0 dengan daftar 1.4.x menahan
     SEMUA perintah shell dan SEMUA alat berkas agent ("PAGAR AgentForge galat (AttributeError)"). Bila itu muncul,
     agent berhenti; USER menyalin berkas itu lewat PowerShell, lalu agent menguji ulang:
     `Copy-Item "<folder kit>\tools\daftar_rahasia.py" "<folder proyek>\tools\daftar_rahasia.py"`
  8. Pagar baru yang bisa terasa di proyek: `npx <paket>` yang belum terpasang di `node_modules/.bin` DITANYA (jalankan
     `npm ci`/`npm install` dulu), `claude mcp add`/`claude plugin install` DITANYA, menulis/menghapus isi `.git/`
     lewat shell DITOLAK (termasuk `rm .git/index.lock`: minta User). Nama perintah dari variabel
     (`"$PYTHON" -m pytest`) dan teks yang dialirkan ke shell (`.. | bash`) DITANYA; `sort`/`uniq`/`xxd` atas berkas
     pagar DITOLAK walau hanya membaca. Skrip proyek yang memakai bentuk itu ditulis ulang, pagar tidak diubah.
     Kode di baris perintah (`python -c`, heredoc) yang memanggil `subprocess` atau menyebut berkas aturan/pagar
     DITANYA. Pola pencarian (regex) di dalam `$(..)` atau heredoc kadang dikira nama berkas rahasia dan ditahan
     (berkurang di 1.5.1): cari dengan alat Grep, ubah teks dengan alat Edit. Tetap ditahan = berhenti dan lapor; jangan memindahkannya ke
     skrip.
     Batas pagar yang diketahui ada di CHANGELOG 1.5.0 "batas yang dipilih".
  9. `RESOURCES.md` di folder kit kini hanya BLOK A, B, E, F. Cari rujukan lama di dokumen proyek
     (`git grep -n "RESOURCES.md"`, termasuk bentuk "RESOURCES.md langkah N") dan ganti: BLOK C (keamanan) =
     playbook I.11, BLOK D (stack, layanan) = L.4, panel
     deploy = AI.4, SEO = R.3.7, pustaka UI/ikon/inspirasi = D.8. BLOK G sampai J tidak lagi ada di kit. Proyek yang
     memakai panel deploy memeriksa syaratnya di AI.4 (ketiga syarat untuk Dokploy; Coolify dan EasyPanel: syarat 1
     dan 2, lalu patok versi, 2FA, dan ikuti advisory panel itu sendiri).
  10. Panduan pemulihan baru: playbook P.5 dan `CARA_PAKAI.md` "Bila ada yang rusak". Tidak ada ACC yang berubah.
      Memulihkan `AGENTS.md`, `.claude/`, atau `tools/` dari git dijalankan User (`git restore <berkas>`).
  11. `tools/cek_pembaruan.py` (mingguan lewat `/mulai-sesi`) mengakses GitHub, npm, PyPI, dan crates.io; yang dikirim
      hanya nama paket. Sudah di-ACC User untuk kit (16 Des 2026): catat di `docs/PROJECT.md`. Bila aturan jaringan
      proyek lebih ketat, tanya User sekali sebelum dijalankan pertama kali.

- **Pembaruan ke 1.5.1.** Dari 1.5.0 cukup prosedur biasa; yang berubah hanya `.claude/hooks/guard_bash.py`,
  `.claude/hooks/test_guards.py`, `tools/cek_kit.py`, modul `sprint-dan-siklus-task.md` dan `siklus-hidup-proyek.md`,
  playbook blok O, dokumen, dan dua templat. Dari versi lebih lama, kerjakan dulu butir "Pembaruan ke 1.5.0".
  1. `find` yang menghapus (`-delete`, `-exec rm {}`, `| xargs rm`) kini diperiksa. Tanpa penyaring nama (`-name`, `-path`, `-empty`) di tiap sisi `-o`:
     DITOLAK di folder kerja, folder induk, dan folder pagar; DITANYA di folder lain atau bila ada pembatas seperti
     `-mtime`. Folder sementara dan artefak build tetap lolos bila ditulis
     sebagai folder awal (`find build -delete`, bukan `cd build` lalu `find . -delete`). Tulis penyaringnya sebelum penghapusnya. Dengan `-L`, `-H`,
     atau `-follow`, perintah yang bersaring pun DITANYA: buang opsi itu bila tautan tidak perlu diikuti.
  2. Cari skrip dan dokumen proyek yang memakai bentuk lama (`git grep -n -e "-delete" -e "-exec rm" -e "xargs rm"`) dan tambahkan penyaring.
     `xargs rm -rf` ditolak walau bersaring: pakai `xargs rm` untuk berkas. Untuk folder, `-exec rm -rf {} +` yang bersaring
     hanya lolos bila namanya artefak build (mis. `__pycache__`); folder lain, mis. `*.egg-info`, ditolak dan perlu ACC User.
  3. Regex di `sed 's/../../'` di dalam `$(..)` dan di `re.<fungsi>(` pada kode Python kini umumnya lolos. Bila masih
     ditahan, cara 1.5.0 butir 8 tetap berlaku.
  4. `docs/TASKS.md` dan `PRD.md` proyek tidak ditimpa. Bila proyek belum Go Live, salin butir UAT (fase Hardening, E) dan
     baris Batas Anggaran (bagian 3) dari templat.
  5. Kini DITANYA: menghapus volume docker/podman (`docker compose down -v`), produksi Vercel (`--prod`, `promote`,
     `rollback`), dan `npm publish`. Skrip atau perintah harian yang memakainya perlu jawaban User tiap kali.
  6. Setel `NO_UPDATE_NOTIFIER=1` (Playwright CLI) dan `AGENT_BROWSER_NO_VERSION_CHECK=1` (agent-browser) bila alatnya
     terpasang (`ESSENTIAL_STACK.md` 0B butir 5 dan 3C).

- **Pembaruan ke 1.6.0.** Dari 1.5.1 cukup prosedur biasa, lalu:
  1. `docs/PROJECT.md`: tambah baris `Versi minimum Claude Code: <x.y.z>` (dari catatan rilis resmi model yang dipakai) dan
     samakan tabel model dengan modul `platform-claude-code.md`. Nomor versi model di agen, skill, atau settings proyek
     diganti nama keluarga, kecuali User sengaja mematoknya.
  2. Samakan aturan lama di `docs/` dan modul `proyek-*`: worktree hanya untuk kerja paralel, library proyek dan CI yang
     hanya menguji tanpa ACC. Bila bentrok, kit menang (1.7.3 butir 2).
  3. `docs/standards/laporan.md` berubah; salin dari templat.
  4. Jalankan `python tools/cek_pembaruan.py` sekali. Skill global tanpa catatan dibuatkan `ASAL-PEMASANGAN.txt`; versi
     yang tidak diketahui ditulis "tidak diketahui", bukan ditebak.
  5. Proyek ber-UI: matikan telemetri Modern Web Guidance (`ESSENTIAL_STACK.md` blok E, Catatan).
  6. Superpowers cukup terpasang satu kali (plugin resmi). Bila ada juga salinan manual di `~/.claude/skills/` atau hook
     pemuatnya, laporkan ke User; menghapus atau mengarsipkannya butuh ACC User.
  7. Kini DITANYA: `npm unpublish`, `vercel rm`/`remove`/`del`/`delete`/`delete-store`, `pnpx`, dan kode Python (`rmtree`) atau Node (`rmSync`) yang
     menghapus folder lebar atau folder pagar. Kini DITOLAK: unduhan yang dijalankan di baris sesudah unduhan lain yang hanya
     dibaca. Bila skrip biasa ikut tertahan: baca data unduhan dengan `jq`, atau simpan ke `logs/` lalu baca di
     perintah terpisah. Juga DITOLAK: mencetak seluruh environment lewat `uv run python -c`; cetak satu nilai yang bukan rahasia.
  8. Pakai 1.6.0 secepatnya bila proyek sudah di 1.5.1: 1.5.1 punya celah baca berkas rahasia lewat kode Python yang tidak ada
     di 1.5.0. 1.6.0 menutup sebagian besarnya; sisanya ditulis di Batas `CHANGELOG.md` 1.6.0. Penutupnya ikut menahan beberapa pola teks biasa di `python -c` dan heredoc
     Python: yang diawali titik (`\.(.*)`, `\.[^.]*$`) dan yang berisi potongan nama rahasia (`(.*)key(.*)`, `(.*)s$`).
     Untuk akhiran berkas pakai `os.path.splitext`, untuk akhiran kata `str.removesuffix`.

- **Pembaruan ke 1.7.0.** Dari 1.6.0 cukup prosedur biasa, lalu:
  1. **Claude Code 2.1.314 atau lebih baru**, di terminal (`claude --version`) dan di ekstensi editor (halaman ekstensi). Masih di
     bawah itu = perbarui dulu, baru salin `settings.json`: `onFailure` atau pagar untuk alat Monitor belum bekerja di versi lama. Tulis di `docs/PROJECT.md`: `Versi minimum Claude Code:`, yaitu yang lebih tinggi antara 2.1.314 dan versi yang diminta
     catatan rilis model yang dipakai. Catatan rilis tidak menyebut versi = tulis 2.1.314.
  2. Salin dulu entri hook dan izin milik proyek dari `.claude/settings.json` lama SEBELUM ditimpa. Ambil versi kit (ada
     `onFailure` baru), tambahkan kembali entri proyek sebagai entri hook terpisah (matcher bawaan kit jangan diubah), lalu uji hook proyek masih menolak. `test_guards.py` tidak lagi menuntut tepat
     lima hook, jadi hook proyek tidak membuatnya gagal asal ber-`timeout` minimal 30. Izin `allow` tambahan proyek tetap
     membuatnya gagal, sama seperti sebelumnya. Bila pagar proyek melarang agent mengubah `.claude/`, agent menyiapkan isi
     gabungannya dan User yang menyalinnya lewat PowerShell.
  3. Pagar proyek bernama `pagar_*` yang dijalankan lewat `run_hook.sh` kini MENAHAN perintah bila skripnya rusak (dulu lolos).
     Jalankan `test_pagar_proyek.py` sebelum memakainya.
  4. `docs/PROJECT.md`: isi `Tujuan produk:` dan `Bentuk produk:` (modul siklus-hidup-proyek 50 B2). Tanyakan ke User, jangan
     ditebak. Tambahan kelompoknya yang belum ada menjadi task.
  5. CI: proyek yang sudah punya workflow membandingkannya dengan modul 50 C.1 butir 1 (pemicu) dan butir 2 (langkah), lalu menambah yang
     kurang; workflow lama tidak ditimpa. Pindai rahasia di CI memakai `--range` seperti di templat. Yang belum punya memakai `templates/ci/` dari folder kit (Python, Node/Next.js, dan Tauri; stack lain disusun dari 50 C.1 butir 1-3). Akun GitHub dengan metode bayar: minta ACC sekali.
  6. Bukti regresi untuk gerbang G3 dibuat dengan `python tools/jalankan_regresi.py -- <perintah>`; log buatan tangan tidak diterima lagi.
     Variabel lingkungan ditulis lewat `env`: `-- env NAMA=nilai <perintah>` (di Windows: dari Git Bash). Tes yang berjalan di worktree lain: jalankan alatnya dari
     DALAM worktree itu, lalu beri `--hasil-tes` ke berkas buktinya, supaya SHA yang tercatat adalah pohon yang dites. Gerbang G9 di 1.7.0
     menuntut SHA yang persis sama; sejak 1.7.1 catatan `.md` biasa sesudah review diterima (butir 1.7.1 no. 9). Selesaikan push yang
     regresinya sudah berjalan sebelum memasang 1.7.0; kalau tidak, regresinya diulang.
  7. `docs/arsip/` yang sudah ada: ikuti 1.7.4 butir 1.
  8. Kini DITANYA: menghapus folder proyek, induknya, atau `<proyek>-workspace` dari kode Python/Node; `git reflog expire`/`delete`/`drop`,
     `git prune`, dan `git gc --prune=now`; `publish`/`unpublish` dengan `--dry-run` yang dimatikan. `git gc` biasa dan
     `--prune=never` tetap lolos. Pola `re` ber-folder yang ujungnya longgar (`src/.*s$`) di kode Python bisa ikut ditolak; akhiri
     dengan ekstensi (`src/.*\.ts$`). Pola berawalan `id_` (mis. nama kolom) juga ditolak bila kodenya membuka berkas dari variabel:
     pakai `str.startswith`, atau tulis nama berkasnya langsung di `open('..')`. Pola longgar yang memuat potongan nama `.htpasswd`
     atau `kredensial` (mis. `(.*)ass`) juga bisa ditolak, begitu pula glob seperti `*passw*` di shell atau alat Glob/Grep: perjelas polanya. Kebiasaan yang diminta sejak 1.5.1 tetap dipakai: kode Python
     di baris perintah atau heredoc tidak membuka berkas yang namanya diambil dari stdin, argumen, atau isi berkas lain.
  9. Skrip `--skrip-powershell` tidak memuat berkas BANDING dan PROYEK (`.claude/settings.json`, `.gitattributes`, `pagar_proyek*`):
     `settings.json` lewat butir 2, `.gitattributes` digabung dengan entri proyek, dan `pagar_proyek*` milik proyek dibiarkan. Berkas BARU yang disalin di Windows kehilangan bit executable di Git, jadi stage dengan
     `git add --chmod=+x <berkas>` untuk `tools/git-hooks/pre-commit` dan `tools/git-hooks/pre-push`, lalu periksa dengan
     `git ls-tree HEAD tools/git-hooks/`. Di Windows, komit ber-pathspec (`AGENTS.md` 34) mengembalikannya ke 100644: caranya di butir 1.10.0 nomor 4. Git hook di
     Windows tetap jalan tanpa tanda itu, tetapi sejak 1.10.0 `test_git_hooks.py` mewajibkannya, karena di Linux dan macOS hook-nya diam.
  10. Alat global: skill global yang dipakai beberapa proyek dicatat SEKALI, di folder skill itu (`ASAL-PEMASANGAN.txt`), oleh proyek yang
      memasang atau memperbaruinya; proyek lain cukup membacanya. Perintah `@latest` di berkas milik plugin Modern Web Guidance tidak
      diedit: pakai versi tetap dari `ESSENTIAL_STACK.md` blok E saat memanggilnya. Salinan Superpowers di `.agents/skills/` untuk
      Antigravity bukan pemasangan ganda di Claude Code.
  11. Dokumen proyek tidak ditimpa, jadi salin bagian barunya dari templat di folder kit: butir fase Hardening di `TASKS.md` (semua
      proyek yang belum rilis); bagian MENJALANKAN APLIKASI di `README.md` (semua proyek); untuk produk komersial juga tabel biaya di `PRD.md` dan bagian 3B keadaan langganan di `APP_FLOW.md`.

- **Pembaruan ke 1.7.1.** SEBELUM menyalin: `.claude/hooks/guard_bash.py`, `guard_files.py`, dan `tools/daftar_rahasia.py` harus disalin
  BERSAMAAN, karena pagar baru memakai fungsi baru di daftar itu; dengan daftar lama, perintah yang diperiksa ditahan (`ls` tetap lolos, jadi
  salahnya baru terasa di perintah berikutnya). Bila `daftar_rahasia.py`
  berstatus DIUBAH LOKAL, pindahkan dulu tambahan proyek ke `tools/daftar_rahasia_proyek.py`. Selebihnya dari 1.7.0 cukup prosedur biasa, lalu:
  1. Kini DITOLAK: perintah git berbahaya yang hasilnya disimpan ke variabel PowerShell, dan menyalin atau membaca folder di
     `POLA_FOLDER_RAHASIA` lewat nama foldernya (`ls`, `test`, `du`, dan `git grep` tetap lolos), dan `node -pe`/`--print` yang mencetak seluruh environment. Penutup sementara untuk ini di `pagar_proyek.py` boleh
     dihapus sesudah kasus ujinya lulus dengan pagar kit.
  2. Kini DITANYA: `Remove-Item -Recurse` tanpa paksa dan `rm -r` pada folder proyek, induknya, workspace, folder rumah, atau folder pagar; berkas aturan/pagar
     yang dihapus atau ditimpa lewat perulangan atau pipa; `git grep` dengan program penampil atau yang ikut membaca berkas terabaikan;
     `git config` yang memendekkan umur riwayat pemulihan; `yarn publish` walau diberi `--dry-run`; di PowerShell, `rm -Recurse -Force` dan alias
     sejenisnya di luar folder sementara atau artefak build. Sasaran dari variabel ikut ditanya: tulis jalurnya langsung.
  3. Kini LOLOS: `npm publish --dry-run=true`; pola `re` berawalan `id_` bila berkas yang dibuka bernama tetap.
  4. Skrip pagar yang kosong atau terpotong menahan semua perintah. Cara pulih untuk User: `CARA_PAKAI.md` "Pagar menahan semua perintah".
     Beritahu User bagian itu ada.
  5. `docs/PROJECT.md`: isi `Dokumen yang dibaca kode:` bila aplikasi atau tes membaca `.md` (prompt AI, konten, golden file); cari dari
     Git Bash dengan `git grep -nE "\.md['\"]"`. Tulis di satu baris, jalur atau glob dipisah koma. Nama tanpa `/`
     (mis. `README.md`) menjaga berkas bernama itu di semua folder. Tidak ada = tidak perlu ditulis.
  6. CI atau hook Git yang memang belum bisa dipasang: tulis `CI: ditunda sampai <syarat>` atau `Hook Git: ditunda sampai <syarat>`
     sebagai baris biasa, atau tabel dengan nama itu di kolom pertama dan `ditunda sampai` di kolom kedua (sejak 1.7.2: kolom mana pun sesudahnya)
     (modul `siklus-hidup-proyek.md` 50 C.1 butir 8).
  7. Aplikasi pribadi yang sudah dipakai dengan data asli: sampaikan ke User bahwa statusnya menjadi LIVE, lalu pindahkan permintaan kecil ke siklus
     `maint/YYYY-MM` sesudah sprint yang berjalan selesai (50 C.3 butir 6).
  8. Butir ini (`docs/arsip/` boleh tetap di repo) dicabut di 1.7.4; ikuti 1.7.4 butir 1.
  9. `.md` di luar akar repo dan `docs/` kini membatalkan bukti G3 bila berubah sesudah tes. `jalankan_regresi.py --keluar` menolak menimpa log lama yang
     bukan buatannya: pakai nama baru. G9 menerima review untuk SHA sebelumnya bila sesudahnya hanya `.md` biasa yang berubah (bukan aturan agent
     atau `docs/standards/`) dan hasil review menulis SHA yang diperiksa lengkap 40 karakter di baris `Lingkup yang diperiksa:` atau `SHA yang diperiksa:`.
  10. CI yang sudah ada: bandingkan dengan templat Node/Next.js baru dan contoh database tes di `templates/ci/`. Tauri: `RUSTUP_TOOLCHAIN` di
     workflow mengalahkan `rust-toolchain.toml`, jadi isinya harus sama.

- **Pembaruan ke 1.7.2.** Dari 1.7.1 cukup prosedur biasa. Proyek yang masih di 1.7.0 boleh langsung ke 1.7.2: jalankan juga butir
  "Pembaruan ke 1.7.1", termasuk menyalin `guard_bash.py`, `guard_files.py`, dan `tools/daftar_rahasia.py` BERSAMAAN. Tambahannya:
  1. CI proyek di repo privat: samakan pemicunya dengan templat, yaitu `pull_request` dan `workflow_dispatch`. Nama job tidak diubah bila
     dipakai proteksi cabang. Pemicu deploy TIDAK disentuh; mengubahnya butuh ACC User. Perubahan CI tetap direview (50 C.1 butir 4).
     Akibatnya komit merge di default branch tidak diuji atau dipindai lagi. Bila deploy berjalan dari sana, pastikan alur deploy punya tes
     sendiri, atau jalankan CI lewat tombol "Run workflow" sebelum deploy.
  2. Bukti regresi dibuat dengan perintah tes saja. Perintah gabungan yang memuat `git push` kini ditolak `jalankan_regresi.py`.
  3. Jalur cepat task LOW adalah uji coba. Bila ada bug yang lolos karenanya, tulis di laporan untuk pemelihara kit.
  4. `docs/PROJECT.md`: tambahkan baris `Perintah regresi:` berisi perintah tes lengkap proyek dalam backtick (lebih dari satu dipisah koma).
     G3 lalu mengingatkan bila bukti yang diberikan hanya tes sebagian. Tanpa baris itu G3 bekerja seperti sebelumnya.
     Tes yang dibagi dengan `--shard` ikut diingatkan walau semua bagiannya sudah dijalankan; itu hanya catatan, sebutkan bagiannya di laporan.
     Perintah dicocokkan sampai ujungnya. Bila ada bagian yang berubah-ubah (mis. `--pemilik <nama>`), pakai nilai tetap atau tulis ekor perintahnya saja.

- **Pembaruan ke 1.7.3.** Dari 1.7.2 cukup prosedur biasa. Dari versi lebih lama jalankan juga butir versi di antaranya. Tambahannya:
  1. Skill `tutup-sesi` (`.claude/skills/` dan `.agents/skills/`) dan alat `kandidat_pelajaran.py` di `tools/` tidak dipakai lagi. Bila ada: cari
     rujukannya di dokumen dan modul `proyek-*` (`git grep -n "tutup-sesi\|kandidat_pelajaran"`), betulkan, lalu hapus alatnya. Kedua folder
     skill DIHAPUS USER: pagar menolak penghapusan oleh agent, jadi agent menyiapkan perintah PowerShell-nya. `banding_kit.py` menandainya
     "dihapus dari kit 1.7.3", tetapi tidak menghapusnya sendiri.
  2. Aturan proyek yang bentrok dengan kit kalah, juga bila lebih ketat (`AGENTS.md` 11). Bentrok = aturan proyek meminta hal lain atau syarat lebih
     (ACC, larangan) untuk hal yang sudah diputuskan kit. Rincian yang hanya menambah (nama, format, angka), aturan yang tidak disebut kit,
     `pagar_proyek.py`, dan daftar rahasia proyek tetap. Kumpulkan yang bentrok (aturan proyek, aturan kit, akibatnya) dalam satu daftar, tunjukkan ke
     User sekali, lalu hapus atau sesuaikan sesudah ACC. Yang User minta tetap berlaku dicatat di `docs/PROJECT.md` sebagai pembatasan User
     (`AGENTS.md` 11 butir 10). Ganti juga kalimat "boleh LEBIH KETAT dari kit" di `proyek-identitas.md` dengan kalimat templat kit.
  3. `docs/agent-operations/HANDOVER.md` ditimpa tiap akhir sesi, bukan ditambah. Bila sekarang panjang, pindahkan riwayatnya ke session log
     atau arsip di workspace, lalu sisakan keadaan terkini. Bila `cek_kit.py` memperingatkan ukuran `TASKS.md`, komit dulu berkas itu,
     salin `TASKS.md` UTUH ke `arsip/dokumen/` di workspace, cocokkan, catat di `docs/ARSIP.md`, baru hapus task DONE dari sprint yang sudah
     ditutup (29 E butir 3). Task yang belum selesai tetap di sana.
  4. Alat yang memang tidak dipasang: catat `ditunda sampai <syarat>` atau `tidak dipakai: <alasan>` di `docs/PROJECT.md` supaya
     `/mulai-sesi` tidak menanyakannya lagi.
  5. Tambahkan blok `SessionStart` (matcher `compact`, `ingat_clear.py`) dari `.claude/settings.json` kit ke berkas proyek. Hook ini hanya
     mencetak satu baris pengingat `/clear`, tidak memblokir apa pun, dan baru aktif di sesi berikutnya.
  6. Struktur folder: jangan memindahkan folder kode. Cocokkan `docs/CODE.md` bagian 2 dengan folder yang nyata, lalu ganti pohon folder
     usang di dokumen lain dengan tautan ke sana (`templates/STRUKTUR_FOLDER.md` di folder kit, bagian "Proyek yang sudah berjalan").
  7. Tambahkan blok `PostToolUse` (matcher `Edit|Write|MultiEdit`, `ingat_tampilan.py`) dari `.claude/settings.json` kit ke berkas proyek. Hook ini
     hanya mengingatkan sekali per sesi saat berkas tampilan diubah, tidak memblokir apa pun, dan baru aktif di sesi berikutnya.
  8. Proyek ber-UI: pada pekerjaan tampilan berikutnya, ukur waktu muat sekali dan catat angka awalnya di `docs/PROJECT.md` (playbook D.7.7).
     Gerak yang sudah ada tidak perlu dirombak. Bila `DESIGN_SYSTEM.md` proyek masih menyuruh `ease-in-out` untuk semua gerak, samakan dengan
     templat kit bagian 5E (kurva dan durasi).
  9. Pesan tolak di `.claude/hooks/pagar_proyek.py` yang menyarankan bentuk aman wajib memakai kata `Boleh:` di depan sarannya, mis.
     `Boleh: pisahkan menjadi dua perintah.` Tanpa kata itu, pagar kit menambahkan "berhenti dan lapor" sesudah saran proyek.
     Mengubah berkas ini butuh ACC User, lalu jalankan `.claude/hooks/test_pagar_proyek.py` bila ada.
  10. Tulis semua perintah tes penuh proyek (mis. Python dan web), persis seperti dijalankan, di baris `Perintah regresi:` `docs/PROJECT.md`: tiap
      perintah dalam backtick, dipisah koma, dan backtick hanya untuk perintah. Tanpa itu, G3 menolak tes penuh yang memakai penyaring karena dikira tes sebagian.

- **Pembaruan ke 1.7.4.** Dari 1.7.3 cukup prosedur biasa. Dari versi lebih lama jalankan juga butir versi di antaranya. Tambahannya:
  1. `docs/arsip/` tidak lagi boleh tinggal di repo, juga bila disebut di komentar kode atau tes. Pindahkan ke
     `<repo>-workspace/arsip/dokumen/` lewat alur 29 E: cari pemakaiannya (`git grep -n "docs/arsip"`, lalu kata `arsip` saja di kode dan tes untuk jalur yang dirakit), pisahkan berkas yang benar-benar
     dibaca kode, usulkan daftarnya ke User, lalu sesudah ACC salin, cocokkan, catat, dan baru hapus dari repo.
     Cabut juga baris di `docs/PROJECT.md` yang mengizinkannya tetap di repo.
  2. Buat `docs/ARSIP.md` (bentuk tabel di 29 E butir 5) untuk SEMUA dokumen yang sudah ada di `arsip/dokumen/`, bukan hanya yang baru dipindah.
     Isi kolom pertama dengan pertanyaan yang dijawab dokumen itu, supaya agent bisa memilih tanpa membukanya.
     Arsip kosong: berkasnya belum perlu dibuat.
  3. Selesai bila `python tools/cek_kit.py` tidak menampilkan peringatan `ARSIP` tentang `docs/arsip/` atau `docs/ARSIP.md`.
  4. Proyek yang punya `.claude/hooks/pagar_proyek.py`: larangannya kini ikut tampil juga saat kit sudah menolak. Pesan proyek tanpa kata
     `Boleh:` membuat saran kit disembunyikan dan diganti "berhenti dan lapor". Bila itu bukan maksudnya, tulis bentuk amannya di pesan proyek
     (1.7.3 butir 9; butuh ACC User). Uji "pesan penolakan" di `test_guards.py` GAGAL bila pesan seperti itu mengenai perintah yang diuji (terjadi di Databeat
     dan Spectrack); betulkan pesan proyeknya, bukan ujinya. Pagar proyek yang galat juga menyembunyikan saran kit; perintahnya tetap ditolak.
     Berkas itu kini ikut berjalan untuk perintah yang sudah ditolak, jadi pastikan ia tidak berefek samping, misalnya mencatat isi perintah ke log.

- **Pembaruan ke 1.8.0.** Dari 1.7.4 cukup prosedur biasa. Dari versi lebih lama jalankan juga butir versi di antaranya. Tambahannya:
  1. Pagar kini membaca isi variabel yang dirakit di perintah yang sama. Perintah yang menghapus, menimpa, atau membaca berkas terlarang lewat
     variabel (mis. folder pagar yang disimpan ke variabel) kini DITOLAK, sama seperti jalurnya ditulis langsung. Satu
     pertanyaan ACC baru: perintah yang menyebut folder izin sementara (`~/.agentforge/`, selain subfolder `alat`).
     Yang punya `pagar_proyek.py`: kunci `tambah` wajib berupa list. Bentuk lain dulu diabaikan diam-diam, sekarang menahan setiap perintah yang
     memicunya; periksa berkasnya sebelum menyalin pagar baru.
  2. `/peta-bisnis` (uji coba, opsional): jalankan bila proyek punya aturan uang, hak akses, atau batas paket yang tersebar. Hasilnya diisi ke
     `docs/ATURAN_BISNIS.md` sesudah User menjawab pertanyaannya. Laporkan ke pemelihara kit yang salah atau tidak berguna.
  3. Proyek berbentuk PWA atau Aplikasi toko: cocokkan dengan `templates/PWA_DAN_TOKO.md` di folder kit; yang belum ada menjadi task.
  4. Aturan inti dipangkas: `AGENTS.md`, `CLAUDE.md`, kedua `inti-*.md`, `bootstrap-dan-kit.md`, `keamanan-agent-dan-konteks.md`,
     `platform-claude-code.md`, dan `HANDOVER_PROTOCOL.md` ditimpa BERSAMAAN, karena dua bagian pindah berkas (rincian 19B dan paritas 19C). Kalimat yang berkurang bukan aturan yang hilang; jangan disalin ke `proyek-*.md`.
     Dokumen proyek yang merujuk "19C butir 4" atau "19C butir 5" (paritas kunci platform): ganti menjadi "modul
     `bootstrap-dan-kit.md`, 19C paritas butir 4 (atau 5)".
  5. Izin sementara (`CARA_PAKAI.md`, "Mau meninggalkan laptop"): bisa dipakai sesudah `tools/izin_pagar.py` dan `guard_files.py` 1.8.0 terpasang di folder
     tempat sesi agent dibuka.
     Urutannya saat memperbarui kit: agent menjalankan `--terapkan` (langkah 5), lalu menyelesaikan yang tetap ditanyakan (hook yang
     sedang dipakai, `settings.json`, git hook) selagi User masih ada, baru User membuka izin dan pergi. Sisanya dikerjakan lewat alat Edit/Write.
  6. `/peta-bisnis` 1.8.0 punya status DIPUTUSKAN, BELUM DIBANGUN; `docs/ATURAN_BISNIS.md` yang sudah terisi dari versi uji disesuaikan.

- **Pembaruan ke 1.8.1.** Dari 1.8.0 cukup prosedur biasa. Dari versi lebih lama jalankan juga butir versi di antaranya. Tambahannya:
  1. `*.p8` dan `*.mobileprovision` masuk daftar rahasia. Bila `python tools/cek_kit.py` menyebut berkas seperti itu terlacak Git, laporkan ke
     User (inti 19D) sebelum commit berikutnya. Entri yang sama di `tools/daftar_rahasia_proyek.py` boleh dihapus.
  2. `tools/daftar_rahasia_proyek.py` yang punya pola isi bernama `supabase-kunci-rahasia` atau `supabase-token-akun`: ganti namanya SEBELUM
     menyalin `tools/daftar_rahasia.py`. Nama yang sama dengan milik kit membuat pagar menahan semua perintah. Tes proyek yang mengunci daftar
     nama temuan pemindai bisa merah walau namanya berbeda, karena kini ada dua temuan untuk teks yang sama (Sootea); sesuaikan harapan tesnya.
  3. Yang punya `pagar_proyek.py`: ia dipanggil dua kali bila perintahnya memakai variabel, yang kedua dengan isi variabel sudah dimasukkan. Dari
     panggilan kedua hanya penolakannya yang dipakai, dan daftar keputusan kit yang diterimanya kosong. Skrip yang mencatat ke log akan mencatat dua baris.
  4. Agent Antigravity: jalankan `python .agents/hooks/test_antigravity.py`, lalu uji langsung (modul `platform-antigravity.md` D). Versi
     sebelumnya tidak mengenali nama alat tulis yang baru, jadi ubahan berkas aturan di Antigravity bisa lolos tanpa ditanya.

- **Pembaruan ke 1.9.0.** Dari 1.8.1 cukup prosedur biasa. Dari versi lebih lama jalankan juga butir versi di antaranya. Tambahannya:
  1. Yang punya `pagar_proyek.py`: larangannya kini juga berlaku untuk perintah Bash yang memakai variabel, jadi penolakannya bisa bertambah. Uji
     dengan beberapa perintah sah yang memakai variabel sebelum dipakai harian. Panggilan kedua tidak membawa isi heredoc, jadi aturan berbentuk
     "tolak bila TIDAK memuat X" bisa salah menolak.
  2. `docs/LESSONS.md`: tambahkan baris `Terulang` dan `Pemeriksa` ke bagian "Format entri" (contohnya di `LESSONS.md` kit). Entri lama yang mencatat
     kejadian ulang dengan bentuk lain diubah menjadi `- Terulang: YYYY-MM-DD (bukti); ...` supaya terhitung.
  3. Berkas abaikan milik proyek yang menyalin daftar rahasia (`.graphifyignore`, `.cursorignore`, `.geminiignore`): cocokkan dengan inti 19C. Dua
     pola yang ditambahkan di 1.8.1 sering tertinggal di sana.
  4. Agent Antigravity: uji satu subagen dengan tugas membaca satu berkas; macet = lapor ke pemelihara kit.

- **Pembaruan ke 1.9.1.** Dari 1.9.0 cukup prosedur biasa. Dari versi lebih lama jalankan juga butir versi di antaranya. Dari 1.8.0, 1.8.1, atau
  1.9.0: dahulukan, karena pagar berkas di ketiga versi itu punya celah di Windows. Tambahannya:
  1. Pastikan `.gitignore` proyek memuat `*.p8` dan `*.mobileprovision` (sejak 1.8.1, sering belum ada; laporan Spectrack), lalu cocokkan sisanya dengan `.gitignore` kit.
  2. Proyek yang punya `OPERATIONS.md`: salin bagian 0, 7A, dan baris "Perawatan server" di bagian 7 dari `templates/OPERATIONS.md` kit tanpa menimpa isi yang ada, lalu isi tautannya.
     Cocokkan nomor bagian yang dirujuk (4, 5, 6, 6A) dengan berkas proyek; 6A belum ada = salin juga.
     Hosting terkelola tanpa server sendiri: 7A tidak berlaku. Aplikasi desktop tanpa server: cukup dua baris, rilis berjalan di laptop pemakai dan cadangannya terbaru.
  3. Proyek yang sudah punya folder `prototipe/`: baris `.gitignore`-nya ditulis `/prototipe/`.

- **Pembaruan ke 1.10.0.** Dari 1.9.1 cukup prosedur biasa. Dari versi lebih lama jalankan juga butir versi di antaranya. Tambahannya:
  1. Modul baru `.agents/rules/jalur-ringkas.md`. Proyek berjalan TIDAK berubah jalur; jalur ringkas hanya untuk proyek baru.
  2. Aplikasi yang dinyalakan pemakai di laptopnya sendiri (bukan server): bandingkan dengan modul itu bagian 53, lalu ajukan yang kurang sebagai task. Jangan langsung
     mengubah cara cadangan data yang sudah berjalan.
  3. Laporan berisi angka: pada perubahan berikutnya di laporan itu, buat contoh hitungan tangan (`standar-rekayasa.md` 23B butir 9).
  4. SESUDAH semua berkas kit dikomit, cek `git ls-tree HEAD tools/git-hooks/ .claude/hooks/run_hook.sh`: `pre-commit`, `pre-push`, dan `run_hook.sh` harus `100755`.
     Bila `100644`, git hook diam di Linux dan macOS. Perbaiki: `git update-index --chmod=+x tools/git-hooks/pre-commit tools/git-hooks/pre-push .claude/hooks/run_hook.sh`,
     pastikan `git diff --cached --name-only` hanya memuat ketiganya, lalu `git commit -m "<pesan>"` TANPA nama berkas. Ini satu-satunya pengecualian pathspec
     (`AGENTS.md` 34) selain penutup merge: komit dengan nama berkas di Windows mengembalikannya ke `100644`. Ulangi bila berkas itu dikomit lagi dari Windows.
  5. `.gitattributes`: tambahkan `*.bat text eol=crlf` dan `*.cmd text eol=crlf` bila proyek punya berkas itu.
  6. Proyek yang punya `OPERATIONS.md`: di bagian 6A pakai `docker ps -a`, dan tambahkan rujukan cara aman mengosongkan disk (7A langkah 2).

- **Pembaruan ke 1.11.0.** Dari 1.10.0 cukup prosedur biasa. Dari versi lebih lama jalankan juga butir versi di antaranya. Tambahannya:
  1. Berkas disalin agent dengan `banding_kit.py --terapkan` (langkah 5). Pagar lama di proyek belum menanyakannya, jadi ACC User di percakapan wajib ada lebih dulu.
     Jangan menyalin sebagian: kode pagar, git hook, `izin_pagar.py`, dan `pindai_rahasia.py` saling bergantung, jadi alatnya menolak bila salah satunya diubah di proyek.
  2. `.claude/settings.json` digabung lewat Edit: `deny` rahasia bentuk `Read(**/..)` dan `Edit(**/..)` diganti `Read(//**/..)` dan `Edit(//**/..)` seperti di kit,
     aturan `Write(..)` dihapus (tidak berefek; pasangan `Edit` yang berlaku), dan matcher `SessionStart` menjadi `startup|resume|clear|compact`. Larangan tambahan
     milik proyek dipertahankan. Aktif di sesi berikutnya.
  3. Pagar proyek (`pagar_proyek.py`) kini berjalan tanpa paket yang dipasang dengan `pip install --user`. Bila ia mengimpor paket seperti itu, semua perintah ditahan:
     cek barisnya SEBELUM menyalin. Paket di Python sistem atau venv dan berkas di sebelahnya tetap terbaca.
  4. Git hook berubah, jadi ulangi pembaruan 1.10.0 butir 4 (tanda bisa dijalankan).
  5. `pre-push` memindai rahasia di komit yang belum ada di remote. Bila push tertahan: rahasia asli = `AGENTS.md` 19D.
     Salah tangkap = beri penanda `pindai-rahasia: abaikan` di baris itu, lalu `git commit --amend` bila komitnya yang terakhir dan belum di-push; selain itu lapor
     ke User. Git hook tidak dilewati dengan `--no-verify`. Butuh Git 2.35 ke atas supaya isi `main` yang digabung ke cabang kerja tidak dinilai lagi.

- **Pembaruan ke 1.11.1.** Dari 1.11.0 cukup prosedur biasa; `.claude/settings.json` tidak berubah.

- **Naik dari DevAgentCore 1.7 atau 1.8 (temuan Spectrack, 23 Des 2026).** Butir "sekali jalan" 1.4.0, 1.4.2, 1.5.0, lalu
  1.5.1, 1.6.0, 1.7.0, 1.7.1, 1.7.2, 1.7.3, 1.7.4, 1.8.0, 1.8.1, 1.9.0, 1.9.1, 1.10.0, 1.11.0, dan 1.11.1 di atas berlaku semua, berurutan. Tambahannya:
  1. Skrip salin mengomentari berkas yang tidak bisa dipastikan, termasuk `AGENTS.md`, `CLAUDE.md`, dan modul lama. Jangan
     jalankan skrip itu sebagian: modul baru akan bercampur dengan `AGENTS.md` lama, dan hook baru belum terdaftar. Tinjau
     dulu semua baris berkomentar, lalu salin semuanya bersama `.claude/settings.json` di satu langkah, tanpa sesi agent
     yang terbuka di proyek itu. Kecuali perbaikan "KEAMANAN SEGERA" di bawah, yang boleh didahulukan.
  2. Kit tidak punya pembanding untuk 1.7 maupun 1.8, jadi label "ISI PROYEK" bisa keliru: isinya mungkin aturan kit lama yang sudah
     pindah modul. Bandingkan dengan salinan kit lama bila ada; pindahkan ke `proyek-*.md` hanya yang memang dibuat proyek.
  3. Hook milik proyek di `.claude/settings.json` disebut `banding_kit.py` sebagai "HOOK MILIK PROYEK". Tambahkan kembali
     setelah versi kit diambil, lalu uji bahwa hook itu masih menolak.
  4. Bila pagar lama proyek menolak perubahan di `.claude/`, User yang menyalin `settings.json` lewat PowerShell.

- **KEAMANAN SEGERA: perintah PowerShell tidak terjaga.** Proyek dari DevAgentCore 1.8 atau lebih lama
  (terbukti di dua proyek pertama) memakai matcher hook `Bash` saja dan/atau `guard_bash.py` yang hanya memeriksa
  alat `Bash`; perintah lewat alat PowerShell lolos tanpa pagar kit. `banding_kit.py` melaporkannya sebagai
  "KEAMANAN SEGERA". Perbaiki LEBIH DULU walau bagian lain kit ditunda, atas ACC User:
  1. Bila `guard_bash.py` proyek BEDA-ISI (ada perbaikan/pengecualian lokal): JANGAN timpa utuh. Gabungkan
     perubahan minimal saja: baris `if data.get("tool_name") not in (None, "Bash", "PowerShell"):` di `main()`.
     Bila BEDA-NAMA atau SAMA: boleh ambil berkas kit utuh.
  2. Di `.claude/settings.json`, ubah matcher hook guard_bash menjadi `Bash|PowerShell` (entri lain dipertahankan).
  3. Tambahkan kasus uji PowerShell ke `test_guards.py` proyek (salin blok "alat PowerShell ikut diperiksa" dari
     kit) dan jalankan: semua kasus lama proyek DAN kasus PowerShell WAJIB lulus.
  4. Commit di cabang kerja; catat di session log. Pembaruan penuh guard_bash.py (ssh = ASK, kontrak
     `pagar_proyek`) dilakukan kemudian lewat prosedur bagian 2.
- **Pengecualian lokal di berkas pagar kit** (`guard_bash.py`, `guard_files.py`, dll.) yang tidak ada di kit:
  bawa ke kit dulu bila umum (contoh: `rm -rf logs/<sub>` dari Databeat sudah masuk kit), atau pindahkan ke
  `pagar_proyek.py` bila khusus proyek dan berupa LARANGAN tambahan (uji khususnya ke `test_pagar_proyek.py`). Pelonggaran khusus proyek tidak bisa
  dipindah ke `pagar_proyek.py` (kontrak hanya melonggarkan ASK ssh/scp/sftp); laporkan ke User untuk diputuskan.
- **Perubahan perilaku yang disengaja setelah pembaruan:** `ssh`/`scp`/`sftp` (termasuk `-i <kunci>`) kini ASK,
  bukan allow. Ini keputusan User 24 Nov 2026, bukan regresi; `banding_kit.py` melaporkannya di temuan warisan.
- **Pagar tambahan lama `pagar.py`** (Databeat): pindahkan ke `.claude/hooks/pagar_proyek.py`, sesuaikan ke
  kontrak di modul `platform-claude-code.md` ("Pagar tambahan proyek"), dan hapus pemanggilan terpisahnya dari
  `.claude/settings.json` serta `.agents/hooks/guard_antigravity.py` (pagar proyek kini dijalankan oleh
  `guard_bash.py`). Lolos otomatis `ssh` baca-saja hanya lewat penanda `allow-ssh-bacasaja`.
  Uji regresi sebelum `pagar.py` dihapus:
  1. Kumpulkan kasus uji lama `pagar.py` (perintah + harapan).
  2. Terjemahkan kontraknya: keputusan "deny" lama = exit 2 atau `{"tambah": [{"jenis": "deny", ...}]}`; "ask"
     lama = `{"tambah": [{"jenis": "ask", ...}]}`; "allow" lama hanya mungkin untuk ASK ssh/scp/sftp (penanda),
     kasus allow lain tidak bisa dipertahankan dan dilaporkan ke User.
  3. Jalankan semua kasus lama lewat `guard_bash.py` (dengan `pagar_proyek.py` terpasang) dan bandingkan hasilnya;
     selisih dilaporkan. Baru setelah semua sesuai, `pagar.py` dan pemanggilannya dihapus (ACC).
  4. Perilaku gagal: `pagar_proyek.py` yang galat, gagal diimpor (sintaks/modul hilang), waktu habis, atau
     keluarannya tidak sah = perintah DITOLAK (fail-closed). Diuji di `test_guards.py` (kontrak pagar_proyek).
- **Nama lama:** hook Antigravity `devagentcore-*` menjadi `agentforge-*`; pesan "PAGAR DevAgentCore" menjadi
  "PAGAR AgentForge" (ikut bila berkas pagar diperbarui).
- **Nama subagen berbeda** (mis. `reviewer-independen` vs `independent-reviewer`): laporkan; User memilih satu
  nama, rujukan di skill/aturan disesuaikan.
- **`AGENTS.md` tidak dipecah / isi khusus proyek di berkas kit:** sejak 1.2 tidak didukung lagi. Pindahkan isi
  khusus proyek ke `proyek-*.md` (modul `bootstrap-dan-kit.md` 1D), lalu timpa berkas kit.
- **Daftar rahasia diperluas proyek:** tambahan proyek ditulis di `tools/daftar_rahasia_proyek.py`, lalu
  `tools/daftar_rahasia.py` ditimpa dari kit; izin `deny` tambahan di `.claude/settings.json` dipertahankan.
  Berkas itu dibaca sebagai DATA (tidak dijalankan): hanya penugasan `=` literal, satu per nama, tanpa `+=`,
  `.extend()`, `import`, atau kode lain. Bentuk tidak sah membuat pagar menahan SEMUA perintah (fail-closed) dengan
  pesan "daftar_rahasia_proyek.py tidak sah". Karena semua perintah ditahan, TIDAK ADA alat agent yang bisa
  memperbaikinya (Edit pun ditahan): User memperbaiki atau menghapus berkas itu dengan editor biasa di luar agent,
  lalu agent menjalankan ulang `python .claude/hooks/test_guards.py`. Uji berkasnya dengan `python tools/cek_kit.py`
  SEBELUM menyimpannya di sesi agent. Contoh sah:

  ```python
  """Pola rahasia tambahan proyek (hanya menambah daftar bawaan kit)."""
  POLA_FOLDER_RAHASIA = ["deploy/secrets", "deploy/certs"]
  POLA_BERKAS_RAHASIA = ["*.kunci"]
  POLA_JALUR_RAHASIA = ["config/kredensial.json"]
  POLA_ISI_RAHASIA = [("token-layanan-x", r"\bX_[A-Za-z0-9]{32}\b")]
  ```
- **Hook bentuk exec `python`:** kembali ke `sh run_hook.sh` kecuali `sh` benar-benar tidak tersedia
  (modul `platform-claude-code.md`, "Bentuk hook dan matcher").
- **Alat Essential Stack:** setelah pembaruan, `/mulai-sesi` mengecek wajib inti + bersyarat sesuai jenis proyek.

## 4. Untuk pemelihara kit (rilis)

1. **Nomor versi:** `MAYOR.MINOR.0` untuk rilis fitur (1.3.0, 1.4.0), `MAYOR.MINOR.PATCH` untuk perbaikan (1.3.1).
   Nilai aktif di `.agentforge-version`, sama dengan rilis teratas `CHANGELOG.md` (`tools/cek_kit.py --kit` memaksa).
   Penanda di kepala berkas tidak memuat nomor versi (cukup "AgentForge"), supaya rilis tidak perlu menyapu berkas.
2. **Sebelum rilis:** semua uji kit lulus (`.github/workflows/uji-kit.yml`; uji pagar dengan `--penuh`), `python tools/cek_kit.py --kit` LULUS,
   lalu review lintas berkas oleh Independent Reviewer baru: cari aturan yang saling bertentangan yang tidak
   tertangkap `ATURAN_KUNCI`; aturan baru yang ternyata bisa dipaksa ditambahkan ke `ATURAN_KUNCI` di
   `tools/cek_kit.py` atau ke uji pagar.
3. **Rilis lewat PR (alur worktree sejak 1.4.1):** folder kit acuan tetap di `main` dan hanya menerima
   `git pull --ff-only` setelah PR di-merge; proyek membacanya sebagai kit acuan. Pemelihara bekerja di folder kerja
   `<kit>-workspace/worktree/rilis-<versi>` (cabang `rilis/<versi>`, dibuat dengan `git worktree add`): edit, uji,
   dan commit hanya di sana. PEMELIHARA yang push cabang rilis ke repo AgentForge setelah User mengetik "push";
   agent proyek tidak lagi menjadi pengirim rilis. Putaran uji: agent proyek penguji mengambil cabang dari GitHub
   (`git fetch origin rilis/<versi>`) ke folder uji terpisah, menjalankan semua uji kit di Windows, lalu melapor.
   Uji boleh dilakukan sebelum push: penguji mengambil cabang dari repo lokal pemelihara (`git fetch "<folder kit>"
   rilis/<versi>`), sehingga perbaikan selesai sebelum cabang terlihat di GitHub.
   Perbaikan dari putaran uji = komit baru di cabang yang sama lalu push lagi (tanpa force push). Setelah putaran
   lulus: buka tautan PR (`tools/buka_tautan.py`); User membuat PR dan merge dengan
   "Create a merge commit" (bukan squash). Sesudah merge: `git fetch origin`, tag `v<versi>` pada `origin/main` bila isinya sama dengan yang diuji, pull di folder acuan, dan
   `git worktree remove` folder kerja. Push langsung ke `main` repo kit tetap DILARANG (pagar menolaknya). Gerbang
   push repo kit (pengganti G1-G9 proyek): semua uji `uji-kit.yml` lulus di cabang rilis (sebelum push pertama: uji
   lokal; CI berjalan di PR), `tools/cek_kit.py --kit` LULUS, review independen LULUS atas SHA ujung yang
   di-push, `tools/pindai_rahasia.py --diff main` bersih, dan User mengetik "push". Setiap push perbaikan mengulang
   gerbang ini (komit baru = review ulang; repo kit sengaja lebih ketat daripada G9 proyek), dan push tag butuh "push" tersendiri (lebih ketat daripada 36B butir 3). Khusus repo kit, tautan PR dibuka
   setelah putaran uji lulus, bukan setelah setiap push (pengecualian dari 36B). Jangan memuat contoh perintah
   pembobol untuk celah yang BELUM ditutup di berkas repo (dibaca semua proyek pemakai kit); simpan rinciannya di workspace.
4. **Syarat lulus putaran uji (ACC User 14 Des 2026, dibakukan di 1.4.1):** semua uji kit lulus di setiap proyek
   penguji, tidak ada hasil yang lebih buruk dibanding versi sebelumnya, dan semua contoh yang sudah dilaporkan
   hasilnya benar. Temuan lama yang tersisa dicatat di `CHANGELOG.md` dengan versi sasaran. Setiap perbaikan pagar
   dibuktikan: kasus uji MERAH di pagar lama, HIJAU di pagar baru; pemelihara tidak boleh menjadi satu-satunya penguji
   perubahan pagar.
   **Irama rilis (ACC User 26 Des 2026):**
   - Perubahan pagar dikumpulkan, paling sering sekali sebulan. Yang tidak menunggu: salah tolak yang menghalangi kerja harian dan
     celah yang akibatnya tidak bisa dibatalkan.
   - Rilis yang tidak menyentuh pagar (`.claude/hooks/`, `.agents/hooks*`, `tools/git-hooks/`, `tools/daftar_rahasia.py`) cukup diuji satu proyek.
   - Calon rilis yang menyentuh pagar pun diuji SATU proyek saja, bergantian tiap rilis (Pochi, Databeat, Spectrack, dan seterusnya); proyek
     lain hanya memasang rilis jadi. Penggantinya: pemelihara memutar ulang kumpulan perintah nyata semua proyek di pagar lama dan baru, lalu
     menjelaskan setiap putusan yang berubah.
   - Sesudah uji cabang lulus, isi dibekukan. Temuan baru masuk versi berikut, kecuali yang menghalangi kerja harian atau tidak bisa dibatalkan.
5. **Laporan agent proyek ke pemelihara:** bentuk tetap di `docs/standards/laporan.md` bagian "Laporan pembaruan
   kit" (temuan kit, keputusan yang diminta, hasil uji, diff perbaikan lokal).
