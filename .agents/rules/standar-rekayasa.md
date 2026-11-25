---
trigger: model_decision
description: 'STANDAR REKAYASA: RINCIAN BAGIAN 9-10 (SEDERHANA, LINGKUP BEDAH), PENERAPAN PLAYBOOK, BASELINE KEAMANAN PER TASK, DATA PRIBADI, RANTAI PASOK. Wajib dibaca bila: Menulis/mengubah kode, Menyusun ARCHITECTURE.md/acceptance criteria, mengerjakan task yang menyentuh auth, data, API, database, berkas unggahan, data pribadi, atau mengusulkan dependensi baru.'
---
# STANDAR REKAYASA: PENERAPAN PLAYBOOK, BASELINE KEAMANAN PER TASK, DATA PRIBADI, RANTAI PASOK
# Modul aturan DevAgentCore 1.8 (BARU di ver.claude). Bagian 46, 46B, 46C, 46D; rincian bagian 9 dan 10 (AgentForge 1.0).
# Aturan inti `AGENTS.md` menang bila bertentangan. Wajib dibaca bila: Menyusun ARCHITECTURE.md/acceptance criteria, mengerjakan task yang menyentuh auth, data, API, database, berkas unggahan, data pribadi, atau mengusulkan dependensi baru.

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
| Query, skema, migrasi, transaksi | G, L, R.2, AN.4 |
| Uang, stok, gaji, pajak, laporan periode | AN, G.3, O.4 (property-based) |
| Tanggal, jam, shift, jadwal, zona waktu | AA.1, AN.2 |
| Unggah berkas / impor CSV-Excel | I.4, AN.4 |
| Data pribadi, HR, pelanggan, ekspor data | V (seluruhnya), G.4, S.1 |
| Integrasi pihak ketiga, webhook, pembayaran | F.2, J.2, V.3, E.2 (idempotensi) |
| Fitur yang memakai LLM | Y (seluruhnya) + modul `fitur-ai-dalam-produk.md` (49) |
| UI / komponen / aksesibilitas | D (seluruhnya) + modul `ui-desain-dan-visual.md` |
| Dependensi baru, CI, Docker | N (termasuk N.3), M |
| Deploy, monitoring, insiden, backup (Sprint Hardening) | R, S, T, W, AG.5 |
| Konfigurasi agent, MCP, hook | AK, AM + modul 47, 48 |

# ============================================================
# 46B. BASELINE KEAMANAN & MUTU PER TASK
# ============================================================

Untuk setiap task fitur berisiko MEDIUM ke atas, Main Agent menulis di acceptance criteria task
(`docs/TASKS.md`) butir yang relevan dari daftar ini. Yang tidak relevan tidak ditulis (bukan
checklist birokrasi).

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

