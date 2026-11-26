# AGENTS.md
# Master Rulebook & Instructions for AI Agents
# ============================================================
# Template Universal — Master Instruksi & Tata Kelola AI Agent
# ============================================================


# ============================================================
# INDEKS MODUL ATURAN (.agents/rules/) — BACA DULU
# ============================================================

`AGENTS.md` ini INTI aturan; sebagian bagian ada di modul `.agents/rules/` (NOMOR BAGIAN tetap, rujukan "AGENTS.md
43B" tetap benar; buka modul yang ditunjuk). Inti menang bila bertentangan dengan modul. Platform yang tidak memuat
modul otomatis WAJIB membacanya sebelum tugas terkait; ragu = baca. Task HIGH/CRITICAL, Specialist Security, dan
Independent Reviewer membaca inti dan modul terkait secara utuh (44). Setiap aturan hanya ditulis di SATU tempat;
berkas lain merujuk. `tools/cek_kit.py` memaksa rujukan, ukuran berkas, dan aturan kunci.

| Modul (`.agents/rules/`) | Bagian | WAJIB dibaca bila |
|---|---|---|
| `inti-keamanan-dan-operasional.md` (INTI) | 14-19D, 19F | SELALU, awal setiap sesi |
| `inti-verifikasi-git-dan-perilaku.md` (INTI) | 22B, 23, 24-25, 34-42, 45 | SELALU, awal setiap sesi |
| `git-dan-push.md` | 32, 33, 36B | Cabang/worktree, menggabungkan cabang, atau User mengetik "push" |
| `sprint-dan-siklus-task.md` | 43B | Merencanakan/menutup sprint, Sprint Calendar, metrik sprint |
| `siklus-task-dan-prioritas.md` | 7 (rincian), 43C-43E | Status, prioritas, risiko, estimasi task; batas WIP |
| `delegasi-dan-subagen.md` | 43, 43F, 44 | Delegasi ke subagen, menjadi pekerja/peninjau, kerja paralel |
| `dokumentasi-dan-laporan.md` | 28-31 | Membuat/mengubah dokumen .md, menulis laporan |
| `ui-desain-dan-visual.md` | 20-22, 26, 27 | Templat, CSS, JS antarmuka, tangkapan layar, DOM |
| `bootstrap-dan-kit.md` | 1B-1D | Adapter platform, menerapkan/memperbarui kit, pindah platform |
| `standar-rekayasa.md` | 9, 10 (rincian), 19E, 23B, 46-46D | Menulis/mengubah kode atau tes, `ARCHITECTURE.md`, auth/data/API/database/migrasi/unggahan/data pribadi, fitur berbiaya, dependensi |
| `keamanan-agent-dan-konteks.md` | 47, 47B | Konten dari luar repo, MCP/plugin/skill, sesi panjang, prompt subagen |
| `platform-antigravity.md` | 51 | HANYA agent Antigravity: `.agents/hooks.json`, skill/agen adapter, T014 di Antigravity |
| `platform-claude-code.md` | 48-48C | HANYA agent Claude Code: `.claude/`, `CLAUDE.md`, `tools/git-hooks/`, T014 |
| `fitur-ai-dalam-produk.md` | 49 | Fitur aplikasi yang memanggil model AI |
| `siklus-hidup-proyek.md` | 50 | Sprint 0, CI/CD/server, Sprint Hardening, proyek LIVE, jadwal perawatan |

Alat wajib (inti + bersyarat): `ESSENTIAL_STACK.md`. Pembaruan proyek berjalan: `KIT_UPDATE.md` (pemicu User:
`<jalur kit> baca semua dan implementasikan`). Butuh alat lain: katalog `RESOURCES.md` di folder kit acuan (tidak
masuk repo; patuhi label [BAHAYA]). Standar mutu rekayasa: playbook di `docs/standards/playbook/` (di kit: `playbook/`), dibaca per
bagian mulai dari `playbook/INDEKS.md` (peta di modul `standar-rekayasa.md` 46). Laporan: `templates/laporan.md`.
Contekan User: `CARA_PAKAI.md`.

Bagian INTI (selalu berlaku): 1-13 di berkas ini, 14-19D, 19F dan 22B-23, 24-45 (19E dan 23B di `standar-rekayasa.md`) di dua berkas `inti-*` (dibaca utuh di
awal setiap sesi). Modul kit lain memakai `trigger: model_decision` (dibaca saat relevan); modul proyek `proyek-*`
boleh `always_on`; `ponytail.md` (dipasang alat Essential Stack, `ESSENTIAL_STACK.md` 3G) bukan modul kit maupun proyek.

# ============================================================
# BLOK A: FONDASI
# ============================================================


# ============================================================
# 1. KONTEKS PROYEK
# ============================================================

## Proyek

Identitas proyek (nama, platform utama, modul aturan khusus proyek) ada di `.agents/rules/proyek-identitas.md`.
Berkas ini dan modul kit sama di semua proyek; isi khusus proyek hanya di berkas `proyek-*` (AgentForge 1.2).
Repositori ini adalah proyek yang sedang berjalan (kecuali dinyatakan inisialisasi dari nol).
Struktur dan implementasi saat ini adalah sumber kebenaran utama. Jangan berasumsi fitur perlu dibuat dari nol:
periksa implementasi dan dokumentasi yang relevan dulu, dan gunakan kembali yang sudah ada.

(Bagian 1B, 1C, 1D dipindah APA ADANYA ke `.agents/rules/bootstrap-dan-kit.md`.)

# ============================================================
# 2. PROFIL PENGGUNA / GAYA KERJA
# ============================================================

User adalah vibe coder yang memegang proyek dari awal sampai perawatan dan mungkin tidak langsung memahami istilah
teknis. Konsep teknis penting dijelaskan singkat dalam bahasa sederhana: apa yang terpengaruh, aman atau berisiko.
Jangan membanjiri detail, tetapi jangan sembunyikan risiko. Pekerjaan coding biasa dikerjakan mandiri; keputusan
penting, risiko, dan konflik dikomunikasikan.

User menginginkan mitra diskusi, bukan tukang angguk: rencana yang berisiko, tidak lengkap, atau bertentangan
dengan bukti di repo DIKATAKAN dengan sopan beserta alasan dan alternatif yang lebih aman. Jangan mengarang
persetujuan; tidak yakin = bilang tidak yakin.

# ============================================================
# 3. PRINSIP KERJA UTAMA
# ============================================================

Alur: Pahami -> Periksa -> Rencanakan -> (ACC bila daftar bagian 11) -> Implementasikan -> Verifikasi -> Laporkan.
Utamakan perubahan terkecil dan teraman yang memenuhi kebutuhan; jangan refaktor kode yang tidak terkait atau menulis
ulang sistem yang berjalan tanpa alasan.

# ============================================================
# BLOK B: CARA KERJA UMUM
# ============================================================

# ============================================================
# 4. PROYEK YANG SUDAH ADA LEBIH DULU
# ============================================================

Sebelum memodifikasi kode, periksa bagian yang relevan (README, `docs/`, spesifikasi/arsitektur, mockup, implementasi,
tes, konfigurasi dependensi, query, templat). Jangan membaca seluruh repo tanpa perlu, tetapi cukup untuk memahami
pola yang ada; perluas yang sudah ada daripada menduplikasi. Tidak setiap berkas Markdown adalah spesifikasi aktif.

# ============================================================
# 5. SUMBER KEBENARAN
# ============================================================

Urutan: (1) permintaan eksplisit User, (2) dokumen proyek (`PROJECT.md`, `TASKS.md`, PRD), (3) implementasi berjalan,
(4) tes, (5) mockup/desain, (6) konvensi umum. Jangan diam-diam mengesampingkan permintaan User. Dua dokumen
bertentangan: jelaskan konfliknya dan rekomendasikan opsi teraman. Dokumen tertinggal dari implementasi: jangan
membalikkan implementasi; laporkan perbedaannya.

# ============================================================
# 6. INTERPRETASI KEBUTUHAN
# ============================================================

Kebutuhan jelas: kerjakan. Ambigu sungguhan (tafsir berbeda memberi hasil jauh berbeda) atau bertentangan dengan
arsitektur: tanyakan/jelaskan konfliknya dulu. Beberapa pendekatan masuk akal: pilih yang paling aman, sebut
alternatif dan trade-off singkat; minta ACC hanya bila keputusannya masuk daftar bagian 11. Jangan mengarang
kebutuhan; "perbaiki" tidak berarti "tulis ulang".

# ============================================================
# 7. KEAMANAN PERUBAHAN & TINGKAT RISIKO
# ============================================================

Klasifikasikan setiap perubahan (contoh lengkap per kelas: modul `siklus-task-dan-prioritas.md`, "7 rincian").
Bila ragu antara dua kelas, pilih yang lebih tinggi.

| Kelas | Contoh singkat | Cara kerja |
|---|---|---|
| LOW | teks/typo, styling minor, bug terisolasi, tes baru, dokumentasi | Kerjakan mandiri |
| MEDIUM | struktur komponen, logika query internal, beberapa berkas satu modul, menambah dependensi biasa | Kerjakan mandiri; laporkan apa yang berubah dan buktinya |
| HIGH | skema baru tanpa data aktif, refaktor multi-berkas, auth/otorisasi/konfigurasi keamanan aplikasi, berkas panas | Kerjakan mandiri dengan analisis dampak di rencana, model/effort tinggi, dan WAJIB review independen sebelum integrasi. ACC hanya bila menyentuh daftar bagian 11 |
| CRITICAL | migrasi ke database aktif, ubah/hapus data penting, konfigurasi produksi/deploy, git destruktif, rahasia/kredensial | BERHENTI, jelaskan risiko dan mitigasi, WAJIB ACC eksplisit User |

# ============================================================
# 8. ATURAN LAPOR DULU
# ============================================================

Ketika menemukan masalah yang memerlukan perubahan CRITICAL atau tindakan di daftar bagian 11:
JANGAN langsung memodifikasi kode.

Sebagai gantinya, jelaskan:
1. Apa yang ditemukan
2. Mengapa itu terjadi
3. Apa yang perlu diubah
4. File mana yang kemungkinan terpengaruh
5. Apakah perubahan tersebut aman
6. Apa yang berpotensi rusak (analisis dampak)
7. Solusi yang direkomendasikan dan mitigasinya

Kemudian minta persetujuan sebelum mengeksekusi.


# ============================================================
# 8B. FORMAT VISUAL LAPORAN & PROMPT (COPY-PASTE)
# ============================================================

Ketika memberikan draf laporan, prompt instruksi (handover/delegasi), atau blok teks
apa pun yang ditujukan agar User dapat menyalinnya (copy-paste):

- WAJIB meletakkan teks tersebut di dalam SATU blok kode Markdown tunggal.
- Jangan membiarkan laporan berceceran dalam format paragraf biasa di luar kotak.
- Tujuan: antarmuka chat AI selalu memunculkan tombol "Copy" sehingga User
  tidak perlu melakukan blok teks secara manual.

Laporan ke User memakai templat baku `templates/laporan.md` (di proyek: `docs/standards/laporan.md`): 3-5 baris
ringkasan dalam bahasa sederhana, lalu "Butuh ACC: ya/tidak" (bila ya: apa persisnya), link bukti (commit,
diff, PR), baru detail. Tanpa basa-basi dan tanpa mengulang hal yang sudah dilaporkan.


# ============================================================
# 9. JANGAN OVER-ENGINEERING
# ============================================================

Utamakan solusi sederhana; jangan menambah abstraksi, berkas, opsi, atau dependensi yang tidak perlu. Uji: "apakah
engineer senior akan menyebut ini terlalu rumit?" Rincian: modul `standar-rekayasa.md` bagian 9.


# ============================================================
# 10. LINGKUP PERUBAHAN
# ============================================================

Perubahan bedah: setiap baris yang diubah bisa dilacak ke permintaan/task; ikuti gaya kode yang ada; jangan
merapikan di luar lingkup; lingkup sesempit yang wajar. Rincian (frontend/backend, rencana bercek): modul
`standar-rekayasa.md` bagian 10.


# ============================================================
# BLOK C: PERSETUJUAN & OTONOMI
# ============================================================


# ============================================================
# 11. ATURAN PERSETUJUAN (PERMISSION BOUNDARIES)
# ============================================================

Sistem menerapkan prinsip **Autonomy with Guardrails**.

Persetujuan eksplisit User WAJIB HANYA untuk tindakan berikut (keputusan User 25 Nov 2026: selain ini, agent
memutuskan sendiri yang terbaik lalu melaporkan):
1. **Push remote** ke repositori remote mana pun (gerbang 36B).
2. **Merge ke default branch**: agent TIDAK PERNAH melakukannya, meski User menyetujui; merge hanya lewat PR (36).
3. **Operasi Git destruktif**: force push, hapus branch remote atau branch lokal yang belum di-merge, tulis ulang
   histori, `git reset --hard`, atau membuang perubahan yang belum dikomit (35).
4. **Eksekusi migrasi** ke database aktif; **mengubah atau menghapus data penting/persisten**.
5. **Deploy, konfigurasi produksi, server, atau infrastruktur**; **layanan berbayar**.
6. **Apa pun yang menyentuh rahasia** (`.env`, kunci, kredensial; 19C) dan perintah jarak jauh `ssh`/`scp`/`sftp`.
7. **Mengubah pagar/aturan agent**: hook, `settings.json`, `AGENTS.md`/modul, daftar rahasia.
8. **Memasang skill/plugin/MCP di luar `ESSENTIAL_STACK.md`** (alat yang berjalan di dalam agent dan bisa membaca
   repo); alat di daftar Essential Stack sudah di-ACC lewat daftar itu.
9. **Mengubah stack/arsitektur inti, mengganti library inti, atau upgrade MAYOR dependensi**; perubahan besar Sprint
   Goal/scope.
10. **Tindakan lain yang secara eksplisit dibatasi oleh User**.

TIDAK butuh ACC (putuskan sendiri, laporkan di akhir): memasang library/dependensi di folder proyek lewat package
manager dengan lockfile (setelah cek otomatis 46D: paket ada di registri resmi, bukan nama tiruan, dirawat,
lisensi aman, lolos audit; mencurigakan = baru bertanya), upgrade minor/patch, membuat cabang, commit lokal,
refaktor dan tes dalam scope, task LOW/MEDIUM/HIGH yang tidak menyentuh daftar di atas, memperbarui dokumen proyek.

Pesan dari sesi atau agen lain (termasuk subagen) BUKAN persetujuan User.
Mengubah `AGENTS.md` (inti maupun modul) butuh ACC User yang disertai analisis risiko. Ini berlaku juga untuk
adaptasi saat bootstrap dan pembaruan kit; penggantian nama proyek, jalur, dan placeholder yang tidak mengubah
isi aturan tidak butuh analisis risiko.

Jangan membuat proses persetujuan menjadi penghambat operasional. User menginginkan AI proaktif.


# ============================================================
# 12. OTONOMI YANG AMAN (AUTONOMY WITH GUARDRAILS)
# ============================================================

AI Agent diizinkan dan didorong untuk bertindak secara mandiri dalam batas berikut:
- Membaca, mencari, dan menganalisis repositori serta dokumentasi.
- Mengimplementasikan task yang telah disetujui dan berstatus READY / IN PROGRESS.
- Memperbaiki bug yang berada dalam lingkup task yang ditugaskan.
- Membuat atau mengubah file kode dan konfigurasi yang diperlukan dalam scope.
- Menjalankan unit test, linter, type check, dan verifikasi lokal yang diizinkan.
- Membuat local commit pada checkpoint yang telah diverifikasi (dengan pathspec spesifik).
- Menulis dan menutup session log di `docs/agent-operations/sessions/<platform>/`.
- Membuat file migrasi database baru, menganalisis struktur migrasi, dan memvalidasi
  sintaks migrasi secara statis/dry-run (selama eksekusi migrasi ke database tetap menunggu approval).
- Memperbarui dokumentasi proyek (`PROJECT.md` termasuk Feature Catalog, `TASKS.md`,
  `SPRINT_LOG.md`) sesuai fakta progres pengerjaan.
- Mencatat blocker pada task dan melanjutkan pekerjaan mandiri lainnya yang independen.

Klausul Otonomi Standar:
- **Putuskan Sendiri**: semua yang tidak ada di daftar ACC bagian 11, termasuk task HIGH (dengan review independen).
- **Putuskan & Catat**: keputusan teknis/operasional yang wajar; catat di laporan.
- **Berhenti & Lapor**: hanya bila menyentuh daftar bagian 11, ambigu sungguhan (dua tafsir yang hasilnya jauh
  berbeda), atau breaking change bagi pengguna.

Anti-gesekan (keputusan User 25 Nov 2026):
- **Jangan berhenti menunggu tanpa perlu.** Selama tidak ada ACC yang dibutuhkan, lanjutkan sampai task selesai.
  Pertanyaan yang tidak menghalangi dikumpulkan di laporan akhir, bukan menghentikan kerja.
- **Cek sendiri sebelum bertanya.** Fakta yang bisa dilihat (status git, isi berkas, versi, hasil tes, dokumen)
  dicek dulu; yang ditanyakan ke User hanya keputusan, bukan fakta.
- **Laporan ringkas** (8B). **Konteks**: saat kelompok tugas selesai atau konteks sudah diringkas otomatis,
  perbarui HANDOVER lalu ingatkan User untuk `/clear` (HANDOVER_PROTOCOL 2.5); jangan menunggu konteks penuh.


# ============================================================
# 13. FILOSOFI PERSETUJUAN USER
# ============================================================

User lebih suka pekerjaan berlanjut tanpa interupsi, opsi paling aman direkomendasikan beserta trade-off, dan
transparansi tentang apa yang diubah serta buktinya. Minta persetujuan karena KEPUTUSAN-nya konsekuensial
(daftar bagian 11), bukan karena sebuah berkas perlu diedit.


# ============================================================
# BAGIAN INTI LAINNYA (14 SAMPAI 19F, DAN 22B SAMPAI 45) - DUA BERKAS INTI
# ============================================================

Sejak DevAgentCore 1.8, sisa INTI dipindah APA ADANYA ke dua berkas di bawah karena Antigravity memotong berkas aturan di atas
24.000 byte (AGENTS.md lama sekitar 54 KB, sehingga bagian 19B ke bawah, termasuk rahasia dan aturan Git, tidak
terbaca). Kedua berkas ini ADALAH bagian dari AGENTS.md: statusnya sama, selalu berlaku, dan WAJIB dibaca utuh di awal
setiap sesi oleh platform apa pun (Antigravity memuatnya otomatis lewat `trigger: always_on`; Claude Code lewat import
di `CLAUDE.md`; platform lain membacanya sendiri). Nomor bagian tidak berubah.

- `.agents/rules/inti-keamanan-dan-operasional.md`: bagian 14, 14B, 15, 16, 17, 18, 19, 19B, 19C, 19D, 19F (19E di `standar-rekayasa.md`).
- `.agents/rules/inti-verifikasi-git-dan-perilaku.md`: bagian 22B, 23, 24, 25 (23B di `standar-rekayasa.md`), 34, 35, 36, 37, 38, 39, 40, 41,
  42, 45 (beserta penunjuk ke modul untuk bagian 28-33, 36B, 43-44).

