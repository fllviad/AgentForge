---
trigger: model_decision
description: 'STANDAR REKAYASA: RINCIAN BAGIAN 9-10, PELAJARAN DATABASE/BIAYA (19E) DAN PENGUJIAN (23B), PENERAPAN PLAYBOOK, BASELINE KEAMANAN PER TASK, DATA PRIBADI, RANTAI PASOK. Wajib dibaca bila: menyentuh login/izin akses, data pribadi, uang, database/migrasi, berkas unggahan, atau dependensi baru. Dibaca bila ragu saat: menulis kode atau tes lain, menyusun ARCHITECTURE.md/acceptance criteria, atau membuat API.'
---
# STANDAR REKAYASA: PENERAPAN PLAYBOOK, BASELINE KEAMANAN PER TASK, DATA PRIBADI, RANTAI PASOK
# Bagian 46, 46B, 46C, 46D; rincian bagian 9 dan 10; 19E dan 23B. Aturan inti `AGENTS.md` menang bila bertentangan.

# ============================================================
# 46. PENERAPAN PLAYBOOK REKAYASA (VER.CLAUDE)
# ============================================================

Playbook (folder `playbook/`, mulai dari `playbook/INDEKS.md`) adalah standar MUTU rekayasa. `AGENTS.md`
tetap aturan PERILAKU agent. Lokasi: di kit = `playbook/`; di proyek target = `docs/standards/playbook/`.
Hanya ada pecahan ini (tanpa berkas utuh); master utuh disimpan User di luar kit.

1. Playbook TIDAK dibaca utuh di awal sesi. Baca blok yang relevan saat task menyentuhnya
   (Playbook 0.6), lewat berkas per bagian (`playbook/INDEKS.md`, mis. blok H = `block-h.md`). Pecahan hanya diubah
   User/pemelihara kit lewat `tools/pecah_playbook.py --sumber <master>` (alat kit, tidak ikut ke proyek). Task HIGH/CRITICAL, Specialist Security, dan Independent Reviewer membaca blok
   terkait secara utuh.
2. Bila playbook dan `AGENTS.md` bertentangan: aturan yang lebih ketat berlaku sementara, konflik
   dilaporkan ke User, User memutuskan (Playbook 0.4).
3. Playbook tidak membenarkan over-engineering: kontrol kondisional (Playbook AI.2) hanya dipakai
   bila konteks proyek menuntut, dengan alasan di ADR (`ARCHITECTURE.md` bagian 7).

### Peta jenis task -> blok playbook yang dibaca

| Jenis task | Blok playbook |
|---|---|
| Menyusun / mengubah `ARCHITECTURE.md`, memilih stack | C, AH, AI, K, Z |
| Form, input, endpoint baru | E.2, F.2, F.3, I.3 |
| Login, sesi, password, peran, multi-tenant | H (seluruhnya), F.3 |
| Query, skema, migrasi, transaksi | AQ (seluruhnya) + `docs/DATABASE.md`, G, L, R.2, AN.4 |
| Menulis atau mengubah kode (fungsi, util, komponen, modul baru) | AR.1-AR.6 + `docs/CODE.md` |
| Menulis atau mengubah tes, tiruan (mock), atau data tes | AR.7, AQ.10, O |
| Memperbaiki bug atau insiden | AR.8 (metode debugging), lalu entri `docs/LESSONS.md` bila berarti |
| SEBELUM task di area mana pun (database, migrasi, waktu, uang, galat, tes, ...) | cari entri berlabel area itu di `docs/LESSONS.md` dan jebakan umum kit (`grep -n "^- Label:.*<area>" docs/LESSONS.md docs/standards/PITFALLS.md`) dan ikuti aturan pencegahnya |
| Review independen atau sebelum merge | AR.9 (checklist code review) |
| Rilis aplikasi (versi, catatan rilis) | AP.7 |
| Uang, stok, gaji, pajak, laporan periode | AN, AQ.3-AQ.4 + invarian `docs/DATABASE.md`, G.3, O.4 (property-based) |
| Tanggal, jam, shift, jadwal, zona waktu | AA.1, AN.2, AQ.3, AR.6 |
| Unggah berkas / impor CSV-Excel | I.4, AN.4, AQ.11 (bila menimpa data) |
| Data pribadi, HR, pelanggan, ekspor data | V (seluruhnya), G.4, S.1 |
| Integrasi pihak ketiga, webhook, pembayaran | F.2, J.2, V.3, E.2 (idempotensi) |
| Fitur yang memakai LLM | Y (seluruhnya) + modul `fitur-ai-dalam-produk.md` (49) |
| UI / komponen / aksesibilitas | D (seluruhnya) + modul `ui-desain-dan-visual.md` |
| Dependensi baru, CI, Docker | N (termasuk N.3), M |
| Deploy, monitoring, insiden, backup (Sprint Hardening) | R, S, T, W, AG.5, AQ.11 (pemulihan cadangan) |
| Konfigurasi agent, MCP, hook | AK, AM + modul 47, 48 |

# ============================================================
# 46B. BASELINE KEAMANAN & MUTU PER TASK
# ============================================================

Untuk setiap task fitur berisiko MEDIUM ke atas, Main Agent menulis di acceptance criteria task
(`docs/TASKS.md`) butir yang relevan dari daftar ini. Yang tidak relevan tidak ditulis (bukan
checklist birokrasi). Saat menulis kode yang menyentuh login, input dari luar, atau API, panggil skill `owasp-security`
bila terpasang (ACC User 26 Des 2026).

1. **Ancaman singkat (STRIDE ringkas):** satu-tiga kalimat "siapa bisa menyalahgunakan fitur ini dan
   bagaimana dicegah". Ancaman berarti dicatat di `ARCHITECTURE.md` bagian 5; tidak membuat berkas
   `THREAT_MODEL.md` terpisah kecuali User memutuskan.
2. **Otorisasi di server per objek:** pengguna A tidak bisa membaca/mengubah data pengguna B dengan
   mengganti ID (BOLA/IDOR). Ada tes negatifnya. Untuk multi-tenant: tes lintas tenant.
3. **Validasi input di server** (tipe, panjang, rentang, format) dan keluaran di-escape sesuai konteks.
4. **Rahasia:** tidak ada nilai rahasia di kode, tes, fixture, atau dokumen; nama variabel baru
   ditambahkan ke `.env.example` tanpa nilai.
5. **Kegagalan yang jujur:** pesan error tidak membocorkan stack trace/query; state Loading, Empty,
   Error, Success mengikuti `APP_FLOW.md`; data kosong ditampilkan jujur (22B).
6. **Data bisnis:** uang = desimal/integer satuan terkecil; waktu sesuai AA.1/AN.2; perubahan data
   penting tercatat di jejak audit (Playbook AN).
7. **Tes:** minimal satu tes jalur bahagia + satu jalur negatif/otorisasi; logika hitung memakai tes
   berbasis sifat bila memungkinkan; tes baru dibuktikan merah dulu (23B butir 6).
8. **Invarian proyek diuji:** bila task menyentuh data yang punya invarian di `docs/DATABASE.md` (mis. saldo =
   saldo awal + efek transaksi), tes invarian itu ikut dijalankan atau ditambah (Playbook AQ.4).

# ============================================================
# 46C. DATA PRIBADI (UU PDP NO. 27/2022 + PP 33/2026) UNTUK AGENT
# ============================================================

Ringkasan operasional; rincian dan status verifikasi hukumnya di Playbook V.2. Ini bukan nasihat hukum.

1. Saat merancang tabel/berkas baru, Main Agent menandai kolom yang berisi data pribadi dan
   **data pribadi spesifik** (kesehatan, biometrik, genetika, catatan kejahatan, data anak, keuangan
   pribadi). Kolom spesifik = kelas Restricted: akses berbasis peran, tercatat di audit log, tidak
   dikirim ke layanan pihak ketiga (termasuk API LLM) tanpa keputusan User.
2. Data HR/payroll (gaji, NIK, NPWP, rekening, data keluarga/anak karyawan) diperlakukan sebagai
   Restricted.
3. Fitur yang memproses data spesifik dalam skala besar, profiling/keputusan otomatis, atau data anak
   butuh catatan penilaian dampak (DPIA) di `ARCHITECTURE.md` bagian 5 + ADR SEBELUM implementasi
   (task HIGH, ACC User).
4. Setiap penyedia di luar Indonesia (hosting, backup, email, analitik, LLM) dicatat di
   `ARCHITECTURE.md` bagian 4 sebagai transfer data lintas negara.
5. Rancang penghapusan/anonimisasi per subjek data dan masa retensi sejak awal (Playbook G.4, V.2).
6. Data pribadi riil DILARANG dipakai sebagai data tes, seed, demo, atau contoh di prompt/dokumen
   (Playbook O.2; 22B).
7. Agent tidak menyimpulkan status kepatuhan hukum. Pernyataan "sudah patuh UU PDP" hanya boleh ditulis
   sebagai keputusan User/ahli hukum, bukan klaim agent.

# ============================================================
# 46D. RANTAI PASOK DEPENDENSI DI ERA AGENT (ANTI-SLOPSQUATTING)
# ============================================================

Melengkapi bagian 14 dan 14B. Agent memutuskan sendiri dependensi proyek (keputusan User 25 Nov 2026), tetapi
SEBELUM memasang WAJIB mengecek butir berikut dan mencatat hasilnya di laporan task (bukan meminta ACC):

| Butir | Isi |
|---|---|
| Nama persis & registry | mis. `zod` di npmjs.com (bukan nama mirip) |
| Penerbit / organisasi | akun/organisasi pemelihara |
| Umur rilis pertama & rilis terakhir | paket berumur sangat muda = tandai merah |
| Pemakaian | unduhan mingguan / dependents (perkiraan) |
| Repositori sumber & lisensi | tautan + jenis lisensi |
| Advisory keamanan | ada/tidak (sumber) |
| Alternatif yang sudah ada di repo | hasil cek bagian 14 butir 1 |
| Dampak | ukuran, kompatibilitas, skrip instalasi |

Aturan tambahan:
1. Model AI bisa mengarang nama paket. Nama paket dari saran AI (termasuk saran agent sendiri)
   diverifikasi di registry resmi sebelum diusulkan; jangan memasang untuk "mencoba apakah ada".
2. Instal memakai lockfile (`npm ci`, `--frozen-lockfile`, `uv sync --locked`); lockfile ikut di-commit
   dan perubahannya ikut di-review.
3. Paket yang belum dipercaya dipasang pertama kali dengan skrip instalasi dimatikan
   (mis. `--ignore-scripts`) bila memungkinkan.
4. Workflow CI: action pihak ketiga dipatok ke SHA commit penuh, `permissions:` minimum.
5. Pemasangan di folder proyek lewat package manager TIDAK butuh ACC (pagar `guard_bash.py` meloloskannya). Tetap
   ACC: pemasangan GLOBAL/sistem (`-g`, `cargo install`, `pipx`, `brew`, `winget`, dll.), `pip install <paket>`
   di luar virtualenv proyek, menjalankan paket unduhan (`npx -y`, `dlx`, `uvx`), upgrade MAYOR, mengganti library
   inti. Hasil cek butir di atas yang mencurigakan (nama mirip paket populer, sangat baru, tanpa repo sumber,
   advisory terbuka) = berhenti dan tanyakan User.
6. **Skill agent dinilai dari hasil, bukan klaim** (sejak AgentForge 1.5.0; melengkapi 14B). Penelitian NVIDIA
   (arXiv 2608.20614, 947 kasus berpasangan): rata-rata skill menaikkan mutu, tetapi sekitar 9% kasus MEMBURUK, dan
   skor statis/klaim pembuat hampir tidak berkorelasi dengan hasil nyata. Skill di luar `ESSENTIAL_STACK.md` yang
   akan dipakai rutin di proyek diuji dulu pada 2-3 task nyata proyek, masing-masing dengan dan tanpa skill
   (model dan prompt sama); hasilnya (lebih baik / sama / lebih buruk + bukti singkat) dicatat di
   `docs/PROJECT.md`. Skill yang membuat hasil lebih buruk tidak dipakai. Penilaian diulang saat model utama
   sesi diganti.

# ============================================================
# 9. JANGAN OVER-ENGINEERING
# ============================================================

Utamakan solusi sederhana.

Jangan:
- memperkenalkan abstraksi yang tidak perlu
- membuat file yang tidak perlu
- membuat class yang tidak perlu
- menambah dependensi yang tidak perlu
- menulis ulang kode yang berjalan tanpa alasan
- refaktor kode yang tidak terkait
- mengubah arsitektur karena alasan gaya
- mengganti solusi yang ada dengan library baru tanpa justifikasi

"Lebih bersih" tidak otomatis "lebih baik" jika meningkatkan risiko.

Tambahan sejak DevAgentCore 1.8 (ACC User 23 Nov 2026; diadaptasi dari pedoman perilaku coding Karpathy):
- Jangan menambah "fleksibilitas", opsi, atau konfigurasi yang tidak diminta.
- Jangan membuat abstraksi untuk kode yang hanya dipakai sekali.
- Jangan menulis penanganan error untuk skenario yang mustahil terjadi; tangani kegagalan yang nyata.
- Uji sederhana: "Apakah engineer senior akan menyebut ini terlalu rumit?" Jika ya, sederhanakan.

# ============================================================
# 10. LINGKUP PERUBAHAN
# ============================================================

Sebelum implementasi, identifikasi:
- fitur yang diminta
- file yang terpengaruh
- dependensi
- aliran data
- dampak yang terlihat oleh user
- kemungkinan efek samping

Jaga lingkup implementasi sesempit yang wajar.

Jika fitur yang diminta bisa diselesaikan dengan mengubah 2 file,
jangan memodifikasi 10 file tanpa alasan.

Untuk perubahan besar yang tidak terduga, jelaskan sebelum melanjutkan.

**Perubahan bedah (sejak DevAgentCore 1.8, ACC User 23 Nov 2026):**
- Setiap baris yang diubah harus bisa dilacak langsung ke permintaan User atau task yang ditugaskan.
- Ikuti gaya kode yang sudah ada di berkas itu, walau kamu akan menulisnya berbeda.
- Jangan "merapikan" kode, komentar, atau format di sekitar bagian yang diubah.
- Kode mati yang tidak terkait: sebutkan di laporan, jangan dihapus (penghapusan = task terpisah).
- Import, variabel, atau fungsi yang menjadi tidak terpakai AKIBAT perubahanmu sendiri: hapus.
- Rencana multi-langkah ditulis dengan cek per langkah: `[Langkah] -> cek: [perintah/hasil yang dilihat]`
  (setara baris `Selesai bila:` bagian 44).

Pisahkan kepedulian (concerns) secara jelas:
- Tugas Frontend / UI/UX (template, CSS, client script, styling, tata letak).
- Tugas Backend (query, route, logika server, skema, database).
Fitur yang membutuhkan keduanya harus dikoordinasikan secara bertahap:
Backend terlebih dahulu untuk memastikan endpoint dan kontrak data siap,
kemudian Frontend mengonsumsinya. Jika di tengah pekerjaan Frontend membutuhkan
data baru, Frontend WAJIB berhenti dan melapor ke Main Agent; dilarang mengubah
query database sendiri atau mengarang data palsu.

# ============================================================
# 19E. PELAJARAN OPERASIONAL: DATABASE, KEAMANAN & PERUBAHAN BERBIAYA (sejak DevAgentCore 1.5)
# ============================================================

Pelajaran dari proyek nyata. Aturan ini melengkapi bagian 16, 17 dan 19C; tidak
menggantikannya.

1. **Akun aplikasi sengaja tidak boleh membuat database atau mengubah hak akses.**
   Bila pekerjaan butuh database baru (mis. slot database tes) atau hak yang lebih
   tinggi, itu keputusan pemilik: agent menjelaskan, pemilik menjalankan langkah
   di akun administrator, lalu agent memverifikasi hasilnya dengan SELECT. Agent
   TIDAK membaca berkas rahasia untuk mencari sandi administrator dan TIDAK
   mengubah konfigurasi keamanan database (mis. mode login) sendiri.
2. **Reset sandi administrator database dikerjakan pemilik mesin**, satu perintah
   per langkah (pemilik pemula takut salah), dan ditutup dengan verifikasi: isi
   berkas konfigurasi login dikembalikan ke aslinya (dibandingkan dengan
   cadangannya, bukan hanya "perintah sudah dijalankan"), lalu layanan di-restart.
   Selama mode login longgar aktif, database dapat dimasuki tanpa sandi: jangan
   dibiarkan lama.
3. **Migrasi ke database utama**: cadangan penuh dulu (dump) dan periksa ukurannya;
   jalankan sebagai SATU transaksi; migrasi harus idempoten (CREATE ... IF NOT
   EXISTS) dan tanpa DDL berisiko pada tabel lama; setelah selesai verifikasi
   dengan SELECT bahwa objek baru ada. Sandi tidak pernah ditampilkan: skrip
   sekali-pakai meneruskannya lewat variabel lingkungan proses anak, lalu skrip
   dihapus.
4. **Saklar fitur berbiaya**: bawaan MATI. Saklar yang dinyalakan akan langsung
   aktif begitu layanan dijalankan, tanpa menunggu tanggal rencana; beri tahu
   pemilik sebelum ia menyalakan layanan sebelum tanggal itu.
5. **Perubahan kebijakan keamanan peramban (mis. CSP)**: tambahkan hanya host yang
   terbukti ada di DATA (SELECT baca-saja), wildcard sebatas satu domain CDN,
   domain induk tanpa subdomain tidak diizinkan, dan pengunci tes yang memuat
   daftar host persis diperbarui bersamaan.
6. **Sisa data uji**: tes yang gagal di tahap penyiapan fixture bisa meninggalkan
   data di database tes. Seluruh penyiapan fixture dibungkus try/finally supaya
   teardown berjalan walau penyiapan gagal. Sisa data lama di database TES
   dihapus tanpa ACC (11): pastikan dulu databasenya memang database tes, periksa turunannya dengan SELECT,
   lalu hapus dalam satu transaksi dengan pemeriksaan jumlah baris.
7. **Skrip sekali-pakai** (pengisian ulang data, pembersihan, PoC, penguji buatan agent) DILARANG berada di
   folder terlacak: taruh di luar repositori atau di folder yang diabaikan git, jangan dikomit, hapus setelah
   dipakai; tetap tunduk bagian 16 (utamakan SELECT/dry-run). Pengecualian alat berulang hanya bila: tidak
   bekerja saat diimpor, bawaannya baca-saja/simulasi (menulis hanya dengan flag eksplisit dan menampilkan
   jumlah baris terdampak), menolak database produksi tanpa konfirmasi eksplisit, dan ada tes yang
   membuktikannya. Menambah alat berulang di folder terlacak butuh ACC User (usulkan lokasi, pemenuhan
   syarat di atas, dan tes pembuktinya).
8. **Cek proses hidup lintas OS**: `os.kill(pid, 0)` DILARANG sebagai pemeriksa "proses masih hidup" di
   Windows: di sana 0 sama dengan `CTRL_C_EVENT`, jadi panggilan itu mengirim Ctrl+C ke grup konsol (bisa menghentikan
   proses lain, termasuk pemanggil), dan sinyal lain selain CTRL_C/CTRL_BREAK langsung mematikan proses lewat
   TerminateProcess. Pakai cara per OS (mis. `tasklist /FI "PID eq <pid>"` atau pustaka seperti psutil) dan uji di
   Windows bila proyek dipakai di Windows.

# ============================================================
# 23B. PELAJARAN PENGUJIAN: REGRESI, SLOT DATABASE & GOLDEN TEST (sejak DevAgentCore 1.5)
# ============================================================

1. **Regresi penuh boleh kapan saja**, asal pekerjaan lain (task di worktree,
   dokumen, desain) tetap berjalan paralel; pohon yang sedang diregresi DIBEKUKAN
   (tidak ada penggabungan baru). Regresi dijalankan pada pohon yang PERSIS akan
   di-push, dan kode keluarnya dibaca dari berkas hasil, bukan dari keluaran yang
   disalurkan lewat pipa (tee/tail dapat menyembunyikan kode keluar).
2. **Bila proyek memakai database tes atau tes paralel: satu pintu menjalankan tes** (pembungkus) yang mengatur kunci database tes,
   antrean, dan penolakan menjalankan seluruh tes tanpa sengaja.
3. **Bila proyek memakai database tes, slot database tes paralel**: beberapa database tes (slot) membagi regresi
   dan memangkas waktunya jauh (dalam praktik: dari hitungan jam menjadi puluhan menit).
   Syarat mutlak: skema SEMUA slot harus identik dengan slot referensi SEBELUM
   dipakai. Buktikan dengan sidik jari skema (kolom + constraint) dan salin skema
   dari slot referensi, jangan mengandalkan penyiapan awal dari berkas skema dasar:
   slot baru yang tertinggal dari migrasi menghasilkan puluhan kegagalan palsu.
   Membuat database slot baru = keputusan pemilik (19E butir 1); mengubah skema slot tes yang sudah ada tidak butuh ACC (11),
   selama bukan di server database produksi.
4. **Tes yang menetapkan nama lingkungan atau nomor versi** (nama database, versi
   aset) membaca dari sumber tunggal, bukan literal; literal membuat tes merah
   begitu infrastruktur berubah.
5. **Golden test (hash keluaran)**: rekam ulang HANYA dengan bukti. Prosedur yang
   terbukti: kembalikan sementara perubahan yang disengaja (mis. nomor versi),
   jalankan tes dengan hash lama; bila hijau, selisihnya hanya perubahan itu;
   pulihkan perubahan, rekam hash baru, tulis buktinya di komentar tes. Dilarang
   merekam ulang hanya untuk "membuat hijau". Untuk perubahan yang dihasilkan skrip
   pemetaan (mekanis), buktikan dengan perbandingan byte demi byte (cmp) antara berkas
   hasil dan keluaran skrip atas berkas lama; selisih hanya boleh perubahan yang
   disengaja. Bila yang berubah hanya nomor versi aset, golden boleh menormalkan nomor
   itu (dengan bukti bahwa normalisasi tidak bisa menyembunyikan perubahan isi) sehingga
   hash lama tidak perlu direkam ulang.
6. **Merah-lalu-hijau** untuk tes baru: simpan log merah dan hijau mentah, baris
   pertama berisi perintahnya. Tes statis tanpa database ditandai agar jalan tanpa
   kunci database.
7. **Pengunci tersembunyi**: sebelum mengubah teks, konstanta, atau markup, cari
   semua tes yang mengunci bagian itu (git grep di semua folder tes, termasuk
   pemindai statis lintas modul), dan sebutkan daftarnya di prompt delegasi.
8. **Merge setelah tes membaca kode keluar, bukan teks**: bila tes dijalankan di latar atau lewat berkas log,
   tulis kode keluarnya ke berkas (bash: `echo $? > tes.exit`; PowerShell: `$LASTEXITCODE | Out-File tes.exit`) dan
   baca angka itu sebelum merge/komit; jangan menyimpulkan lulus dari potongan log atau dari tidak adanya kata "FAIL".
9. **Angka laporan dicocokkan dengan hitungan tangan** (ACC User 1 Jan 2027). Buat satu contoh kecil yang memuat pembatalan, pembayaran sebagian, dan
   uang kembali, sejauh ada di aplikasinya; hitung hasilnya di kertas sebelum melihat aplikasinya, lalu cocokkan SETIAP angka di layar, termasuk jumlah pesanan. Jadikan contoh itu tes, dan
   simpan tabel "angka, hitungan tangan, di layar" sebagai bukti review. Tanyakan juga: apakah pemakai yang hanya membaca labelnya akan mengartikan angka itu
   dengan benar? Di pilot, "Pesanan baru" ikut menghitung yang batal; tes hijau dan review tidak menahannya.
