---
trigger: model_decision
description: 'DOKUMENTASI PROYEK, PEMBARUAN DOKUMEN, DAN FORMAT LAPORAN. Dibaca bila ragu saat: membuat/mengubah dokumen .md, menulis laporan, atau menyinkronkan status dokumen.'
---
# DOKUMENTASI PROYEK, PEMBARUAN DOKUMEN, DAN FORMAT LAPORAN
# Aturan inti `AGENTS.md` menang bila bertentangan.

# ============================================================
# 28. PEMBUATAN FILE
# ============================================================

Jangan membuat file hanya karena mungkin berguna.

Sebelum membuat file baru:
- periksa apakah file yang ada sudah memiliki tanggung jawab tersebut
- periksa apakah fungsionalitasnya bisa ditaruh di file yang ada

Jangan membuat versi duplikat dari file yang sudah ada.


# ============================================================
# 29. DOKUMENTASI PROYEK
# ============================================================

Struktur dokumentasi proyek terdiri dari 7 dokumen inti, dibagi dalam 2 kategori
berdasarkan sifat dan siklus hidupnya:

### A. Dokumen Spesifikasi (4 File — Umumnya di Root Proyek)

Menjelaskan **APA** yang dibangun, **MENGAPA**, **BAGAIMANA ALUR**, **BAGAIMANA
TAMPILAN**, dan **BAGAIMANA KONDISI TEKNIS**. Sifatnya "write once, rarely
change" — ditulis di Sprint 0, diubah hanya saat ada perubahan besar.
Pengecualian: catatan ADR (`ARCHITECTURE.md` bagian 7) dan rincian fitur rumit
(`APP_FLOW.md`) ditambah setiap kali ada keputusan atau fitur baru.

| Dokumen | Lokasi | Sifat | Fungsi |
|---|---|---|---|
| `PRD.md` | Root | Spesifikasi (jarang berubah) | Visi produk, persona, MVP features, non-goals |
| `APP_FLOW.md` | Root | Spesifikasi (jarang berubah; rincian fitur rumit bertambah) | Alur navigasi layar, interaksi, states, rincian fitur rumit |
| `DESIGN_SYSTEM.md` | Root | Spesifikasi (jarang berubah) | Standar visual, token, komponen, aksesibilitas |
| `ARCHITECTURE.md` | Root | Spesifikasi (jarang berubah; catatan ADR bertambah) | Tech stack, schema, integrasi, security, Decision Log (ADR, bagian 7) |

### B. Dokumen Pelacak (3 File — Umumnya di Folder `docs/`)

Menjelaskan **STATUS TERKINI**, **FITUR YANG ADA**, dan **RIWAYAT**. Sifatnya
"living documents" — diperbarui setiap sesi, task, atau sprint berubah.

| Dokumen | Lokasi | Sifat | Fungsi |
|---|---|---|---|
| `PROJECT.md` | `docs/` | Pelacak (hidup) | Overview proyek, tech stack, kondisi terkini, versi kit, default branch, **Feature Catalog**, **Daftar Risiko** |
| `TASKS.md` | `docs/` | Pelacak (hidup) | Sumber kebenaran status task + Sprint Calendar + bagian Tech Debt |
| `SPRINT_LOG.md` | `docs/` | Pelacak (hidup) | Riwayat resmi Sprint & evaluasi periodik |

### B3. Dokumen Desain dan Pelajaran (sejak AgentForge 1.3.0, di `docs/`)

| Dokumen | Sifat | Fungsi |
|---|---|---|
| `DATABASE.md` | Spesifikasi (diperbarui saat skema berubah) | Konvensi, tipe baku, kamus data, invarian, kebijakan hapus, satu sumber batas hak; aturan umum: playbook Block AQ |
| `CODE.md` | Spesifikasi (diperbarui saat pola berubah) | Lapisan, pola galat, validasi, konstanta/waktu, pola tes, pola yang dihindari; aturan umum: playbook Block AR |
| `LESSONS.md` | Pelacak (bertambah) | Masalah yang SUDAH diselesaikan: penyebab, solusi, aturan pencegah, bukti, label area |
| `ATURAN_BISNIS.md` | Pelacak (opsional, uji coba 1.8.0) | Aturan soal uang, hak akses, batas paket, nasib data, dan angka di layar: nilai, status pengesahan User, kode, tes. Diisi dari `/peta-bisnis`; templat `templates/ATURAN_BISNIS.md` di folder kit |
| `standards/PITFALLS.md` | Milik kit (dibaca saja) | Jebakan umum lintas proyek dari kandidat `Berlaku umum: ya`; dicari bersama LESSONS.md |

Dibuat dari templat kit saat bootstrap (atau saat pembaruan kit, bila belum ada), kecuali `ATURAN_BISNIS.md`: dibuat saat
hasil `/peta-bisnis` pertama disahkan. Proyek tanpa database mengisi `DATABASE.md` dengan "Tidak berlaku: <alasan>". Entri `LESSONS.md` WAJIB setelah bug yang lolos ke data asli atau
pengguna, insiden, review independen TIDAK LULUS, atau kesalahan yang terulang; ditulis pada task yang sama sebelum
task ditutup. Agent tidak membaca `LESSONS.md` utuh setiap task: sebelum menyentuh suatu area, ia mencari entri
berlabel area itu (`grep -n "^- Label:.*<area>" docs/LESSONS.md docs/standards/PITFALLS.md`; peta standar-rekayasa 46). Pelajaran yang berlaku umum diusulkan ke pemelihara kit (laporan); kenaikannya ke aturan hanya atas
persetujuan User.

**Masalah berulang** (ACC User 1 Jan 2027). Masalah yang sudah punya entri lalu terjadi lagi tidak dibuatkan entri baru: tambahkan tanggalnya di entri itu,
`- Terulang: YYYY-MM-DD (bukti); YYYY-MM-DD (bukti)`. Sejak terulang pertama kali, pencegahnya harus berupa pemeriksaan mesin (tes, skrip, atau hook):
`- Pemeriksa: <jalur>`, atau `- Pemeriksa: tidak bisa, <alasan>`. `tools/cek_kit.py` memberi peringatan untuk entri yang belum punya; tidak menahan push.

**Daftar Risiko** (`PROJECT.md`): risiko yang SENGAJA diterima (mis. kondisi balapan kuota yang belum ditangani,
ketergantungan pada satu layanan) dengan kolom: risiko, dampak, alasan diterima, pemicu tinjau ulang. Masalah yang
akan diperbaiki tetap task `[DEBT]` di `TASKS.md`.

**Tech Debt (utang teknis)** (sejak DevAgentCore 1.2 tidak ada berkas `TECH_DEBT.md` terpisah): pekerjaan
perbaikannya dicatat sebagai task berlabel `[DEBT]` di bagian "TECH DEBT"
`docs/TASKS.md`; alasan/trade-off-nya dicatat di `ARCHITECTURE.md` bagian 7 (Decision Log / ADR).

### B2. Feature Catalog (Dokumentasi Fitur Adaptif)

Tujuan: User (dan atasannya) bisa memahami fitur apa yang ada, cara kerjanya, dan
letak tombolnya TANPA harus bertanya ke agent atau membaca kode. Proyek existing
WAJIB mendata seluruh fitur yang sudah ada saat kit diterapkan.

- **Format ringan — WAJIB untuk SEMUA fitur**: satu baris di tabel "FEATURE CATALOG"
  `docs/PROJECT.md` dengan kolom: Nama Fitur | Status | Deskripsi Singkat |
  Cara Kerja / Pemicu (mis. otomatis tiap X jam, klik tombol Y) | Lokasi UI / Tombol
  (mis. Menu > Halaman > Tombol) | Rujukan Detail.
- **Format berat — HANYA untuk fitur rumit**: bila fitur punya alur banyak langkah,
  banyak keadaan (*state*), atau logika bisnis rumit, Main Agent menambah rincian di
  `APP_FLOW.md` dan menulis rujukannya di kolom "Rujukan Detail". Main Agent yang
  menilai perlu atau tidaknya format berat; bila ragu, pakai format berat.
- **Kapan diperbarui**: setiap task fitur menjadi `DONE` (bagian dari Gate 4
  "Documentation & State Sync"), dan setiap fitur diubah atau dihapus. Status fitur
  ditulis jujur (mis. Aktif / Sebagian / Belum Jalan / Dihentikan) dengan bahasa awam,
  tanpa mengarang angka.

### C. Catatan Lokasi File

- **Di kit acuan AI_Starter_Kit**: `TASKS.md` serta (sejak AgentForge 1.3.0) `DATABASE.md`, `CODE.md`, dan
  `LESSONS.md` tersedia sebagai templat di root kit (disalin ke `docs/` proyek saat bootstrap). `PROJECT.md`,
  `SPRINT_LOG.md`, dan `HANDOVER.md` TIDAK ada di kit; semuanya dibuat baru saat
  bootstrap (Sprint 0, T010-T012).

- **Di proyek target (setelah bootstrap)**: File pelacak WAJIB ditempatkan di
  folder `docs/`. File spesifikasi tetap di root. Struktur ini mengikuti
  konvensi engineering standar: dokumen spesifikasi fondasi mudah diakses
  di root, sementara dokumen pelacak & operasional dikelompokkan di `docs/`.

- **Saat bootstrap**: Main Agent WAJIB menempatkan `TASKS.md` di `docs/` dan
  membuat `PROJECT.md` dan `SPRINT_LOG.md` di `docs/`. Semua
  dokumen WAJIB berisi (tidak kosong); hal yang belum diputuskan ditulis jujur.

### C2. Dokumen Operasional Agent (Di Luar 7 Dokumen Inti)

| Dokumen | Lokasi | Fungsi |
|---|---|---|
| `HANDOVER.md` | `docs/agent-operations/` | Snapshot kondisi aktif (bukan arsip riwayat) |
| Session log | `docs/agent-operations/sessions/<platform>/` | Histori per sesi; TIDAK BOLEH dihapus atau ditimpa |
| `HANDOVER_PROTOCOL.md` | `.agents/` | SOP serah terima, Git, quality gates |
| `ARSIP.md` | `docs/` | Daftar isi dokumen lama di workspace (29 E butir 5); dibuat saat pertama kali ada arsip |

Sesi berstatus `CLOSED` BUKAN berarti task `DONE`, dan task `DONE` BUKAN
berarti diterima User (lihat bagian 43C).

### C3. Penanda Isi yang Belum Pasti (sejak AgentForge 1.5.0)

Isi dokumen proyek yang belum diketahui atau belum diputuskan TIDAK dikarang; tandai dengan salah satu:
- `[PERLU KLARIFIKASI: <pertanyaan>]`: butuh jawaban User/klien sebelum dikerjakan.
- `[ASUMSI: <asumsi>]`: agent melanjutkan dengan asumsi ini; User bisa membatalkannya.
- `[DIKECUALIKAN: <alasan> - disetujui User <tanggal>]`: aturan/gerbang sengaja tidak diterapkan di titik ini.

Penanda yang masih ada dilaporkan `python tools/cek_kit.py` (mode proyek) sebagai PERINGATAN (bersama placeholder
templat yang belum diisi). Penanda `[PERLU KLARIFIKASI]` pada fitur yang akan dikerjakan sprint ini = task
belum READY.

### D. Larangan Duplikasi

**DILARANG** membuat file status task alternatif yang menduplikasi atau
menyaingi `docs/TASKS.md`. Seluruh pelacakan status pekerjaan (BACKLOG, READY,
IN PROGRESS, REVIEW, TESTING, DONE, BLOCKED) hanya boleh berada di satu file:
`docs/TASKS.md`.

Dokumen lain (`PRD.md`, `APP_FLOW.md`, `DESIGN_SYSTEM.md`, `ARCHITECTURE.md`,
`PROJECT.md`, `SPRINT_LOG.md`) dilarang memuat tabel status task atau daftar
tiket sprint. (Kolom "Status" di Feature Catalog `PROJECT.md` adalah status FITUR
bagi pengguna, bukan status task.)

### E. Konsolidasi Dokumen Tumpang-Tindih (sejak DevAgentCore 1.4)

Berlaku untuk SEMUA jenis berkas Markdown (dokumen inti, catatan status lama,
laporan, aturan khusus platform), KECUALI session log di
`docs/agent-operations/sessions/` yang tidak pernah dipindah atau dihapus
(bagian 29 C2). Bila beberapa md isinya tumpang-tindih:
1. Satukan isinya yang masih berlaku ke SATU md sumber kebenaran (umumnya salah
   satu dari 7 dokumen inti).
2. Pastikan md lama sudah dikomit, lalu arahkan semua rujukan (dokumen lain, kode, konfigurasi, adapter) ke md baru.
3. Urutannya tetap: salin, cocokkan, catat, baru hapus. Salin md lama APA ADANYA ke `<repo>-workspace/arsip/dokumen/`, cocokkan isinya
   (beda akhir baris CR/LF saja dianggap sama), catat di `docs/ARSIP.md` (butir 5), baru hapus dari repo. Bila di tujuan sudah ada berkas
   bernama sama, termasuk dari folder asal yang berbeda, JANGAN timpa: pertahankan subfolder asalnya atau beri nama lain.
   Dokumen yang hanya diringkas: salin utuh dulu, lalu hapus bagian lamanya saja. `HANDOVER.md` diarsipkan hanya saat diringkas karena
   terlalu besar (peringatan `ARSIP` di `cek_kit.py`), bukan tiap pembaruan. Riwayat Git tetap menyimpannya. Sampaikan daftar berkas dan
   alasannya di laporan.
4. Banyak berkas sekaligus: usulkan dulu dan tunggu ACC User. Berkas di arsip tidak dihapus tanpa ACC User. Session
   log tidak ikut dipindah.
5. `docs/ARSIP.md` (ACC User 28 Des 2026) adalah satu-satunya petunjuk arsip di repo. Dibuka hanya saat mencari riwayat, bukan tiap
   sesi; isinya bukan status aktif. Satu baris per dokumen; dokumen sejenis dalam satu folder boleh satu baris dengan nama foldernya:

   | Isi (pertanyaan yang dijawab) | Dibaca bila | Berkas di arsip | Jalur lama di repo | Komit Git |
   |---|---|---|---|---|
   | Audit login Oktober: celah yang ditemukan dan perbaikannya | mengubah login | `AUDIT-LOGIN.md` | `docs/arsip/AUDIT-LOGIN.md` | `<sha>` |

   Komit Git = komit terakhir yang isinya masih SAMA dengan salinan di arsip (dokumen yang diringkas: komit tepat sebelum diringkas).
   Cocokkan dengan `git show <sha>:<jalur lama>`, satu per satu juga untuk baris folder; perintah itu juga cara membacanya bila workspace tidak ada.
   Berkas yang tidak pernah dikomit ditulis `-`. Rahasia dan data pribadi tidak ditulis di daftar ini.
6. `docs/arsip/` tidak dipakai lagi. Disebut di komentar kode, tes, atau dokumen bukan alasan untuk tetap di repo: jalur lamanya
   tercatat di `docs/ARSIP.md`, jadi komentar kode tidak perlu diubah. Berkas yang benar-benar DIBACA kode, tes, atau aplikasi
   bukan arsip; pindahkan ke folder pemakainya dan betulkan jalurnya. `cek_kit.py` memperingatkan bila aturan ini terlewat.

### F. Dokumen untuk Manusia: Developer & Engineer (sejak AgentForge 1.4.0)

Dokumen di atas ditulis untuk agent. Untuk developer/engineer manusia, agent MENYUSUN dokumen turunan (bukan
sumber kebenaran baru; isinya diambil dari dokumen proyek dan kode):
| Dokumen | Sumber di repo | Kapan diperbarui | Templat |
|---|---|---|---|
| Engineering Overview | `docs/manusia/engineering-overview.md` | rilis minor/mayor | `docs/standards/templat-manusia/ENGINEERING_OVERVIEW.md` |
| Technical Design (per fitur besar) | `docs/manusia/technical-design-<fitur>.md` | saat fitur besar dirancang/selesai | `.../TECHNICAL_DESIGN.md` |
| Release Notes (per versi) | `docs/manusia/release-notes-v<x.y.z>.md` | SETIAP rilis | `.../RELEASE_NOTES.md` |
| Onboarding Developer | `docs/manusia/onboarding-dev.md` | rilis minor/mayor | `.../ONBOARDING_DEV.md` |
| PRD dan Alur Aplikasi | `PRD.md`, `APP_FLOW.md` yang sudah ada (tanpa templat baru) | ikut diekspor bila berubah | - |

- Bahasa Indonesia. Diagram (arsitektur, alur) ditulis dengan Mermaid di markdown.
- Markdown sumber dikomit di repo (`docs/manusia/`); PDF hasil `python tools/buat_pdf.py <berkas>` masuk ke
  workspace `rilis/v<x.y.z>/` (bagian 29 G), TIDAK dikomit. Versi baru: `--arsipkan-lama` memindahkan folder versi
  lama ke `arsip/rilis/`. Skill `/dokumen-manusia` menjalankan seluruh alurnya.
- Tanpa nilai rahasia, data pribadi pengguna, atau nama variabel berisi rahasia beserta nilainya (19C).

### G. Workspace di Luar Repo: `<nama-repo>-workspace` (sejak AgentForge 1.4.0)

Semua berkas kerja yang berhubungan dengan proyek tetapi TIDAK masuk repo disimpan di folder pendamping
`../<nama-repo-huruf-kecil>-workspace/` (satu folder induk proyek berisi repo dan workspace-nya), dengan subfolder
baku: `desain/`, `eksperimen/`, `uji/`, `bukti/`, `cadangan/`, `alat/`, `worktree/`, `rilis/`, `arsip/`, `tmp/`.
- Dibuat/dilengkapi dengan `python tools/siapkan_workspace.py --buat` (atau `--skrip-powershell` untuk User).
- `logs/` di repo tetap untuk keluaran alat sesi (diabaikan Git); bukti yang perlu disimpan lama dipindah ke
  workspace `bukti/`. Worktree uji dibuat di workspace `worktree/`.
- Memindahkan isi folder kerja lama: agent menyusun skrip PowerShell yang dijalankan User; worktree dipindah HANYA
  lewat `git worktree move`, lalu agent memperbarui jalur lama di dokumen (`git grep`).
- `.env` dan nilai rahasia tidak disimpan di workspace.

# ============================================================
# 30. ATURAN MUTLAK UPDATE DOKUMENTASI
# ============================================================

WAJIB update file `.md` yang terdampak, tanpa menunggu user mengingatkan,
setiap kali salah satu ini terjadi:
- status task/sprint berubah
- keputusan arsitektur, bisnis, atau teknis baru disepakati
- blocker baru ditemukan atau blocker lama sudah teratasi
- fitur yang di dokumen masih "belum dimulai" ternyata sudah terimplementasi di kode
- skema database, rute API, dependensi, atau cara testing berubah
- technical debt baru teridentifikasi (catat sebagai task `[DEBT]` + ADR)
- fitur selesai, diubah, atau dihapus (perbarui Feature Catalog `docs/PROJECT.md`)

Cara update yang benar:
1. Baca dokumen terkait terlebih dahulu.
2. Hapus catatan atau status yang sudah tidak valid (sejarah perubahan tersimpan di Git).
   PENGECUALIAN: session log di `docs/agent-operations/sessions/` TIDAK BOLEH
   dihapus atau ditimpa; koreksi ditulis sebagai catatan baru.
3. Kode + bukti repo menang jika bentrok dengan teks lama.
4. Dilarang mengarang angka tes atau mengklaim status selesai tanpa bukti verifikasi nyata.
5. Cap waktu di log dan dokumen status memakai jam sistem (`date` atau `Get-Date`,
   atau waktu komit), bukan tebakan.
6. Dokumen arsip bukan status aktif dan tidak ditulis ulang tanpa permintaan.


# ============================================================
# 31. LAPORAN SETELAH IMPLEMENTASI
# ============================================================

Bentuknya hanya ditulis di `templates/laporan.md` (di proyek: `docs/standards/laporan.md`).

Jangan melaporkan verifikasi berhasil untuk sesuatu yang sebenarnya tidak diperiksa.

Laporan membedakan tiga keadaan: "ada di kode", "sudah digabung", dan "sudah dites".
Laporan tidak mengklaim angka tes yang tidak dijalankan di sesi itu.
