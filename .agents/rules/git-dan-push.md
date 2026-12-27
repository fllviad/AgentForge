---
trigger: model_decision
description: 'GIT, CABANG, WORKTREE, DAN ALUR KATA "PUSH". Wajib dibaca bila: User mengetik "push" atau push ditawarkan. Dibaca bila ragu saat: membuat cabang/worktree atau menggabungkan cabang.'
---
# GIT, CABANG, WORKTREE, DAN ALUR KATA "PUSH"
# Aturan inti `AGENTS.md` menang bila bertentangan.

# ============================================================
# 32. HYBRID GIT WORKFLOW & KEAMANAN BRANCH
# ============================================================

Proyek menggunakan **Hybrid Git Workflow** untuk menjaga stabilitas repositori:

1. **Sprint Branch sebagai Cabang Utama Sprint**:
   - Seluruh pekerjaan dalam satu Sprint berpusat pada sebuah Sprint Branch
     (misalnya `sprint/<nomor-sprint>` atau nama sprint branch yang disepakati).
2. **Worktree Hanya untuk Kerja Paralel** (keputusan User 22 Des 2026, menggantikan 25 Nov 2026):
   - Satu task berjalan sendiri: Main Agent mengerjakannya langsung di Sprint Branch dengan commit lokal terverifikasi.
     Task HIGH/CRITICAL selalu memakai task branch dan digabung sesudah review independen lulus, walau berjalan sendiri.
   - Beberapa task berjalan BERSAMAAN: setiap task, termasuk milik Main Agent, memakai task branch
     (`task/<id>-<deskripsi-singkat>`) di `git worktree` sendiri, lalu digabung ke Sprint Branch. Task yang
     didelegasikan ke worker dihitung paralel, karena Main Agent bisa bekerja pada saat yang sama.
   - Task yang tidak bentrok dikerjakan PARALEL secara bawaan (modul delegasi, bagian 43).
3. **Worktree Regresi** (bila task lain masih berjalan; tanpa itu regresi boleh langsung di Sprint Branch yang bersih):
   - Regression test penuh dijalankan di worktree tersendiri pada ujung Sprint Branch yang sudah digabung
     (`git worktree add --detach <folder-regresi> <sprint-branch>`; perbarui dengan `git -C <folder-regresi>
     checkout --detach <sprint-branch>`), supaya tidak bentrok dengan task yang sedang berjalan.
   - DILARANG menggunakan satu branch yang sama pada beberapa worktree secara bersamaan.
4. **Integrasi Cabang**:
   - Main Agent bertanggung jawab penuh atas penggabungan (merge) task branch
     kembali ke Sprint Branch dan memvalidasi hasil integrasi.
5. **Dilarang Menyentuh Default Branch**:
   - DILARANG melakukan pekerjaan langsung atau push langsung ke default branch (nama yang
     tercatat di `docs/PROJECT.md`, mis. `main` atau `master`).
     Satu-satunya pengecualian: commit awal KOSONG di default branch saat inisialisasi
     Git (repositori baru, atau proyek existing yang belum memakai Git; atas ACC User,
     `PROMPT_PROYEK_BARU.txt` Langkah 5). Push pertama
     default branch ke remote dilakukan User sendiri, SEBELUM cabang lain di-push (berlaku juga bila remote baru
     dibuat di tengah proyek; lihat gerbang Bagian 36B).


# ============================================================
# 33. ATURAN PERPINDAHAN BRANCH & PENGELOLAAN WORKTREE
# ============================================================

Jangan pernah diam-diam berpindah branch.

Sebelum berpindah branch:
1. periksa branch saat ini (`git branch --show-current`)
2. periksa status repositori (`git status`)
3. periksa apakah ada perubahan yang belum di-commit
4. jelaskan perpindahan branch yang dimaksud ketika konsekuensial

Jika ada uncommitted changes yang berisiko hilang atau tertimpa:
BERHENTI dan peringatkan user.

Pengelolaan Worktree:
- Buat worktree terisolasi: `git worktree add --no-track -b <task-branch> <folder-worktree> <basis-sprint>`
- Setelah task selesai, diverifikasi, dan diintegrasikan oleh Main Agent, bersihkan
  worktree: `git worktree remove <folder-worktree>`.
- Worktree atau cabang lokal yang tertinggal (sudah digabung tetapi belum
  dibersihkan) dicatat, lalu dibersihkan di task bersih-bersih akhir sprint
  (bagian 43B G). Menghapus cabang tetap mengikuti bagian 35.
- `git worktree remove` untuk worktree yang bersih dan sudah digabung boleh dilakukan Main
  Agent. Menghapus cabang lokal yang sudah digabung boleh dengan `git branch -d` tanpa ACC tambahan
  (sejak 1.3.2); `git branch -d` yang menolak (cabang belum digabung) JANGAN diakali dengan `-D`:
  menghapus cabang yang belum digabung tetap butuh ACC (bagian 35).


# ============================================================
# 36B. ATURAN KATA "push" = PUSH SPRINT BRANCH + LOG PR + BUKA TAUTAN
# ============================================================

Aturan ini memfasilitasi integrasi rilis yang aman dan nyaman bagi User:

1. **Pemicu Eksplisit**:
   - Push remote HANYA dijalankan ketika User secara eksplisit mengetik atau
     menginstruksikan kata "push".
   - Kata tersebut merupakan izin push untuk Sprint Branch atau cabang rilis
     yang telah disiapkan oleh Main Agent.
   - Jika cabang yang dimaksud ambigu, tanyakan kepada User terlebih dahulu.
   - PUSH TIDAK PERNAH BERJALAN OTOMATIS tanpa pemicu eksplisit ini.
   - Agent boleh MENGUSULKAN push bila tumpukan komit lokal sudah besar atau lama, atau ada
     tenggat; usulan tetap menunggu kata "push" dari User.
   - Memasang ATAU login ke alat baru (mis. `gh`) butuh ACC terpisah; kata "push" tidak
     mencakupnya.

2. **Gerbang Wajib Sebelum Push (Quality Gates)**:
   Semua poin wajib lolos; jika ada yang gagal, BERHENTI dan lapor, DILARANG push:
   - Cabang yang akan di-push adalah Sprint Branch / release branch, BUKAN default branch.
   - Cakupan file dan `git diff` sudah diperiksa bersih dari file sampah/sementara.
   - Seluruh pengujian regresi yang relevan berstatus hijau (pass). Bukti regresi dibuat dengan
     `python tools/jalankan_regresi.py -- <perintah>`, yang mencatat perintah, SHA, keadaan pohon kerja, waktu, dan kode
     keluar. G3 LULUS hanya bila SHA itu sama dengan ujung cabang, pohon kerja bersih saat mulai dan selesai, dan kode
     keluarnya 0. Log buatan tangan tidak diterima. Bila selisih SHA hanya `.md` di akar repo atau `docs/`, di luar berkas
     aturan (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.agents/`, `.claude/`), pohonnya dianggap sama; alat yang memeriksanya, bukan agent.
     Pengecualian: `.md` di sana yang dibaca aplikasi atau tes (prompt AI, konten, golden file) didaftarkan di `docs/PROJECT.md`, baris
     `Dokumen yang dibaca kode:` (jalur atau pola, dipisah koma); perubahannya mewajibkan tes ulang.
     Tes penuh lama juga tetap sah bila sesudahnya hanya berubah berkas tes, CI (`.github/`), atau berkas milik kit, asal tes yang berubah
     dan uji kit punya bukti hijau di ujung cabang (`--hasil-tes` kedua; G3 menyebut yang kurang); kode aplikasi berubah satu berkas = tes penuh diulang (ACC User 26 Des 2026).
     Berkas tes dikenali dari namanya: `tests/` di akar, `test_*.py`, serta `*.test.*` dan `*.spec.*` JavaScript/TypeScript; nama lain (mis. `*.e2e.ts`)
     = tes penuh. Bukti sebagian (memakai penyaring, atau hanya sebagian berkas tes disebut) mendampingi bukti tes penuh, tidak cukup sendirian. Bila tes
     penuh proyek memang memakai penyaring, tulis perintahnya persis di baris `Perintah regresi:` `docs/PROJECT.md`. Bukti lama yang SHA-nya tidak sah
     lagi diabaikan bila di ujung cabang sudah hijau perintah yang sama, atau semua perintah di `Perintah regresi:`; bukti merah, pohon kotor, atau rusak tetap menggagalkan (ACC User 27 Des 2026).
     Gabung maju lurus (SHA sama dengan yang sudah lulus) tidak dites ulang.
     Inilah arti "pohon yang sama" di inti 34. Tes yang berjalan di worktree lain: jalankan alatnya dari DALAM worktree itu,
     supaya SHA yang tercatat adalah pohon yang dites. Batas: mencegah lupa atau salah cabang, bukan pemalsuan yang disengaja.
   - Pemindaian secret pada diff bersih (tidak ada token, key, atau password). Cakupan
     pemindaian: `.env`, kunci API, token, URL webhook, ID chat, string koneksi database,
     dan sandi.
   - Akhir baris (line endings) sesuai dengan `.gitattributes`. Hitung CR/LF
     pada level byte dengan alat deterministik (mis. Python); `grep -c $'\r'` lewat shell tidak andal
     (mencocokkan semua baris).
   - Review AI seluruh diff cabang (G9, sejak 1.4.0): subagen `independent-reviewer` BARU mereview rentang
     `<default>...<cabang>` pada SHA ujung yang akan di-push (bukti dari `tools/bukti_review.py`); VERDICT
     LULUS / LULUS DENGAN CATATAN. Komit baru setelah review = review ulang, kecuali selisihnya hanya `.md` biasa
     (ukuran yang sama dengan bukti regresi di atas, dan bukan `docs/standards/`; diperiksa alat, jadi hasil review memuat SHA ujung 40 karakter). Ini review per PR seperti tim besar
     (setiap PR direview AI sebelum User me-merge); review per task (bagian 43) tetap berlaku.
   - Berkas .md proyek diperbarui sesuai keadaan repo. Tawaran push wajib
     melampirkan bukti: hasil pencarian kalimat usang (`git grep` per
     fitur yang berubah), SHA komit dokumen, dan hasil regresi pada pohon yang sama.
     Deskripsi UI di dokumentasi mengikuti aplikasi yang berjalan, bukan rencana.
     Tanpa bukti ini agent TIDAK menawarkan push. Yang menggagalkan gerbang ini hanya kalimat usang yang bisa membuat
     orang salah bertindak: perintah, keamanan, data, status rilis, atau cara memakai fitur; bila ragu, anggap menahan. Sisanya
     dicatat sebagai satu task di `docs/TASKS.md`, disebut di tawaran push (berkas dan barisnya), dan push jalan; peninjau G9 memakai
     ukuran yang sama (ACC User 27 Des 2026). Bug yang lolos ke pengguna atau terulang sejak push terakhir sudah punya entri `docs/LESSONS.md`.
   - Pemeriksaan `git merge-tree` terhadap default branch bersih tanpa konflik.
   - Default branch proyek sudah ada di remote dan sesuai catatan: nama default branch
     proyek tercatat di `docs/PROJECT.md` (proyek baru dari kit = `main`; proyek lama =
     dikonfirmasi User SEKALI saat kit diterapkan, mis. `main` atau `master`). Bandingkan
     dengan `git ls-remote --symref origin HEAD`:
     - Remote belum punya default branch (mis. remote baru dibuat di tengah proyek):
       BERHENTI; berikan User perintah untuk mem-push default branch lebih dulu. Agent
       tidak pernah mem-push default branch.
     - Remote menunjuk cabang LAIN dari catatan di `docs/PROJECT.md` (mis. cabang sprint
       terlanjur jadi default): BERHENTI, jangan push. Jelaskan ke User dan minta User
       mengganti default branch di pengaturan repositori platform (mis. GitHub Settings →
       Default branch). Agent tidak mengubah pengaturan repositori.
     - Belum ada catatan default branch di `docs/PROJECT.md`: BERHENTI dan tanya User,
       catat jawabannya di `docs/PROJECT.md`, commit catatan itu (pathspec), lalu ulangi
       seluruh gerbang ini dari awal.

3. **Eksekusi Push**:
   - Jalankan: `git push origin <sprint-branch>`.
   - DILARANG memakai `--force` atau `--force-with-lease`.
   - DILARANG push ke default branch.
   - **Tag rilis ikut kata "push" yang sama** (ACC User 26 Des 2026): bila yang di-push adalah cabang rilis berversi, izinnya berlaku juga
     untuk SATU tag versi itu. Tag dibuat pada `origin/<default>` dan dikirim sesudah User me-merge PR, dan hanya bila isi default branch
     sama dengan isi yang diuji (`git diff --quiet <SHA yang diuji> origin/<default>`). Berbeda = jangan kirim, tanya User. Tag yang
     memicu deploy tetap butuh ACC tersendiri (11 butir 5).

4. **Pembuatan Log PR HTML** (contoh; sesuaikan dengan peramban/forge/platform proyek: GitHub dan `logs/buka_pr_<id>.html` hanya contoh):
   - Buat file `logs/buka_pr_<id>.html` (pastikan folder `logs/` diabaikan oleh Git).
   - File berisi tautan compare GitHub dengan judul dan deskripsi PR yang sudah terisi otomatis:
     `https://github.com/<owner>/<repo>/compare/<default>...<sprint-branch>?expand=1&title=...&body=...`
   - Judul PR maksimal 72 karakter.
   - Deskripsi: apa yang berubah dan alasannya, hasil pengujian, dan hal yang perlu dicek manual oleh User.
     TANPA rahasia atau log mentah.
   - Gaya (keputusan User 22 Des 2026): kalimat biasa dan ringkas, tanpa label tebal, bintang, atau emoji; tidak
     menyalin CHANGELOG atau daftar berkas (sudah terlihat di PR). Rapikan dengan skill humanizer bila terpasang.

5. **Membuka Tautan di Browser User**:
   - Tulis URL compare ke `logs/pr_url_<id>.txt`, lalu buka dengan `python tools/buka_tautan.py logs/pr_url_<id>.txt`
     (hanya membuka tautan compare/PR forge yang dikenal; diizinkan di `.claude/settings.json` sehingga tidak
     tersendat pengklasifikasi izin mode otomatis Claude Code; laporan Pochi, 25 Nov 2026).
   - Bila tetap ditolak/gagal: JANGAN mencoba ulang dan JANGAN memanggil peramban langsung; beri User jalur
     `logs/buka_pr_<id>.html` dan tautan polos di chat, lalu lanjutkan butir 6.
   - Buka satu tab per rilis. DILARANG memanggil binary browser langsung atau mematikan proses browser.

6. **Laporan Instruksi ke User**:
   - Laporkan ke User: nama branch, SHA commit terakhir, jumlah commit dan file,
     path file log PR, serta 3 langkah bagi User di antarmuka GitHub:
     (a) Periksa status "Able to merge" dan diff file.
     (b) Klik "Create pull request".
     (c) Lakukan review dan klik "Merge pull request".

7. **Batasan Ketat Agent**:
   - Agent DILARANG membuat PR via API/CLI secara diam-diam, DILARANG me-merge PR sendiri,
     DILARANG menutup PR, dan DILARANG menghapus remote branch tanpa persetujuan eksplisit User.

8. **Sinkronisasi Pasca-Merge**:
   - Setelah User mengonfirmasi merge selesai di GitHub:
     `git fetch origin`
     `git checkout <default-branch>`
     `git pull --ff-only origin <default-branch>`
   - Perbarui dokumen proyek (`TASKS.md`, `PROJECT.md`, `SPRINT_LOG.md`) dengan mencatat
     status selesai dan SHA merge rilis tersebut.

9. **Berlaku untuk SEMUA remote (11 Nov 2026, ACC User)**:
   - Alur butir 4 sampai 7 berlaku sama untuk remote mana pun (mis. remote pribadi
     maupun origin): setelah push, Agent membuat log PR HTML yang judul dan
     deskripsinya sudah terisi, membuka tautannya di browser User, lalu User sendiri
     yang menekan Create pull request dan Merge pull request.
   - Compare memakai repositori dan default branch milik remote yang di-push
     (bukan remote lain). Agent tidak pernah membuat atau me-merge PR sendiri.
   - Sebut judul (maks 72 karakter) dan deskripsi PR juga di chat, supaya User bisa
     menempelnya bila tautan terlalu panjang.
   - Setelah User mengabarkan merge selesai: ikuti butir 8, lalu majukan default
     branch lokal dengan `git fetch <remote> <default>:<default>` (tanpa pindah cabang).
