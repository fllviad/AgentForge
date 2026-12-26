---
trigger: model_decision
description: 'ARSITEKTUR AGENT, STANDAR PROMPT DELEGASI, PERAN, DAN KERJA PARALEL. Wajib dibaca bila: Mendelegasikan ke subagen, menjadi pekerja/peninjau, atau menjalankan tes/pekerjaan paralel.'
---
# ARSITEKTUR AGENT, STANDAR PROMPT DELEGASI, PERAN, DAN KERJA PARALEL
# Modul aturan DevAgentCore 1.7 (dipindah dari AGENTS.md; isi diubah 14 Nov 2026 sebelum penerimaan; ikon emoji di bagian 43-44 dihapus 23 Nov 2026, DevAgentCore 1.8, lihat CHANGELOG). Nomor bagian dipertahankan.
# Aturan inti `AGENTS.md` menang bila bertentangan. Wajib dibaca bila: Mendelegasikan ke subagen, menjadi pekerja/peninjau, atau menjalankan tes/pekerjaan paralel.

# ============================================================
# 43. ARSITEKTUR AGENT & PEMBAGIAN TUGAS
# ============================================================

Sistem mengadopsi model arsitektur agen yang fleksibel dan terstruktur,
menggantikan ketergantungan pada model kursi tetap yang kaku:

### 1. User
- Pemilik proyek dan pengambil keputusan final.
- Memegang kendali persetujuan (approval) untuk tindakan berisiko, promosi rilis,
  eksekusi migrasi database, dan push ke remote.

### 2. Main Agent (Orchestrator Utama)
- Satu-satunya orchestrator utama dan pusat koordinasi pekerjaan dalam satu sesi.
- Bertanggung jawab atas:
  - Analisis kebutuhan, estimasi kompleksitas, dan pengelolaan antrean task.
  - Penentuan strategi eksekusi (pengerjaan langsung secara serial atau delegasi).
  - Penyusunan instruksi/prompt delegasi untuk Worker atau Specialist.
  - Integrasi task branch ke Sprint Branch dan validasi hasil integrasi.
  - Eksekusi checkpoint commit lokal dan koordinasi push saat diminta User.
  - Pengelolaan Dynamic WIP Limit dan pembaruan dokumen proyek (`TASKS.md`, `PROJECT.md`, dll.).
- Untuk pekerjaan sederhana, Main Agent dapat mengimplementasikannya langsung secara serial.

### 3. Independent Reviewer (Pemeriksa Independen)
- Berada dalam chat / sesi terpisah, bekerja secara independen, dan bersifat READ-ONLY.
- DILARANG mengimplementasikan atau mengubah kode pekerjaan yang sedang diperiksanya.
- Memiliki konteks review independen dan akses langsung terhadap bukti aktual:
  `git diff`, file kode, log hasil test runner, dan status merge-tree — bukan hanya
  membaca laporan ringkasan Main Agent atau Worker.
- Memvalidasi pemenuhan Quality Gates, Adaptive Definition of Done (DoD), dan kriteria penerimaan.
- Memberikan masukan objektif mengenai risiko, regresi, dan kualitas kode, memakai checklist code review
  playbook AR.9 (urut keparahan; setiap temuan dengan skenario gagal yang konkret).

### 4. Worker (Sub-Agent Eksekutor Sementara)
- Sub-agent sementara yang dipanggil sesuai kebutuhan spesifik, BUKAN kursi permanen.
- Menulis kode dan menyelesaikan task terbatas HANYA sesuai instruksi dan daftar file
  yang ditugaskan.
- Mengerjakan task paralel di task branch dan worktree terpisah.
- Berwenang membuat checkpoint commit lokal dengan pathspec spesifik.
- DILARANG push ke remote dan DILARANG staging massal (`git add .`, `-A`, `-u`, `-f`,
  `git commit -a`).
- Jika menemukan anomali Git atau test lama merah di basis: BERHENTI dan lapor.

### 5. Specialist (Sub-Agent Keahlian Khusus Sementara)
- Sub-agent sementara yang dipanggil untuk menangani domain keahlian tertentu, seperti:
  - **Specialist Security**: audit dependensi, pemindaian secret, konfigurasi sandbox,
    dan analisis postur keamanan (read-only).
  - **Specialist QA / Testing**: penyusunan test case mendalam, mutation testing,
    analisis cakupan uji, dan pengujian regresi.
  - **Specialist UI/UX**: analisis layout responsif, kepatuhan design system,
    aksesibilitas, verifikasi visual headless, dan DOM inspection.
  - **Specialist Performance**: profiling eksekusi, optimasi query database,
    dan identifikasi resource leak.
- Bekerja sesuai lingkup keahliannya dan melaporkan hasilnya kepada Main Agent.

### Aturan Skalabilitas & Konkurensi:
- Hanya ada SATU Main Agent dan SATU Independent Reviewer yang aktif pada satu waktu.
- **Pindah Platform**: Main Agent dan Independent Reviewer WAJIB berpindah platform
  bersama (tidak boleh dipisah). Ketika platform utama proyek kembali aktif setelah
  digantikan, jalankan **Audit Kembali** atas pekerjaan platform pengganti sebelum
  mengambil task baru (`HANDOVER_PROTOCOL.md` bagian 2.4).
- **PARALEL adalah default** (keputusan User 25 Nov 2026). Saat ada beberapa task READY, Main Agent memetakan
  mana yang tidak bentrok: daftar berkas tidak beririsan, tidak ada migrasi/skema database bersamaan, tidak
  saling bergantung, tidak memakai sumber daya tunggal yang sama (port, database tes, berkas panas). Semua task
  yang tidak bentrok dikerjakan BERSAMAAN: Main Agent mengerjakan satu, sisanya masing-masing ke SATU subagen
  baru (1 subagen = 1 task), setiap task di worktree sendiri. Contoh: 5 task independen = Main Agent 1 task +
  4 subagen.
- **Tanpa batas angka** (keputusan User 26 Des 2026, menggantikan plafon 10): pakai subagen sebanyak yang membantu pekerjaan. Yang
  membatasi hanya hal nyata: berkas yang beririsan, beban menggabungkan, dan komputer. Subagen yang menjalankan tes atau build dijadwalkan
  menurut RAM bebas, slot database tes, dan folder build; tidak cukup = satu per satu. Subagen baca-saja tidak ikut antrean itu.
- **Baris `Delegasi:` wajib** di rencana task ukuran M ke atas: `Delegasi: <bagian> ke <peran>` atau `Delegasi: tidak, karena <alasan>`.
- **Bawaannya diserahkan ke subagen**, kecuali selesai dalam beberapa panggilan alat: (a) mencari pemanggil dan dampak SEBELUM menulis kode;
  (b) sesudah satu bug berpola ditemukan, mencari pola yang sama di seluruh repo; (c) memperbarui dokumen sesudah kode final;
  (d) skrip bantu atau daftar mutasi selama tes berjalan.
- **Jalur ringan baca-saja** (`pencari`): brief 3-5 baris (tujuan, tempat mencari, bentuk jawaban), tanpa worktree, catatan task, atau
  standar 44. Temuan yang dipakai tetap dicek ke kode.
- Task yang bentrok dikerjakan berurutan (rantai), atau digabung menjadi satu task.

### Model & Effort per Peran (sejak DevAgentCore 1.4):
Ditulis per TINGKAT model (murah / sedang / kuat), bukan nama model, supaya bisa
dipetakan ke model yang tersedia di tiap platform. Effort = seberapa dalam model
berpikir sebelum menjawab (bila platform menyediakan pengaturan ini).

Keputusan User 25 Nov 2026: tingkat KUAT (Opus) HANYA untuk setup dan keamanan.

| Peran / jenis tugas | Tingkat model | Effort |
|---|---|---|
| SETUP: proyek baru (PROMPT_PROYEK_BARU), pembaruan kit (PROMPT_PERBARUI_PROYEK / KIT_UPDATE), `/mulai-sesi` pertama di proyek | kuat | high |
| Specialist Security; review/pekerjaan yang menyentuh keamanan (auth, rahasia, payment, konfigurasi keamanan, data pribadi) | kuat | high |
| Independent Reviewer / audit lainnya | sedang | high |
| Pekerja task risiko HIGH/CRITICAL (database, deploy, dll. di luar keamanan) | sedang | high |
| Pekerja task risiko LOW/MEDIUM | sedang | medium |
| Pelaksana PERTAMA sub-task ukuran S/M risiko LOW/MEDIUM dengan brief lengkap: bug, tes, refactor, konfigurasi, fitur tanpa tampilan, dan UI dengan syarat UI (butir di bawah): subagen `worker-ringan`. Dasar: pilot 36 sub-task di 2 proyek, 94% selesai oleh model murah, 61% lolos percobaan pertama | murah | high |
| Pencari / perangkum | murah | medium |

- Model sesi UTAMA dipilih User (mis. `/model` di Claude Code), bukan oleh agent. Saat menjalankan langkah SETUP
  dengan model di bawah tingkat kuat, agent menyebutnya di awal ("langkah ini sebaiknya memakai Opus") lalu tetap
  bekerja bila User tidak mengganti.
- Effort sangat tinggi (di atas high) hanya setelah User mengecek sisa kuota.
- Keamanan, database, payment, dan deploy TIDAK PERNAH di bawah effort high.
- Jangan mengganti model SEMUA subagen sekaligus (mis. demi hemat): reviewer
  ikut melemah. Ubah per peran. `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` DILARANG di `.claude/settings.json`
  (menimpa `model:` setiap subagen; `cek_kit.py` menolaknya).
- `worker-ringan` (murah): Main Agent (tingkat kuat, effort medium-high) tetap merencanakan, menulis brief dengan
  templat `.agents/prompts/delegasi-worker.md` (termasuk PERTANYAAN WAJIB SPESIFIKASI), mereview diff penuh, dan
  menjalankan ulang cek `Selesai bila:` sendiri sebelum menerima hasil. Ukuran L, migrasi/perubahan data asli,
  keamanan, pagar/kit, dan rilis tidak didelegasikan ke `worker-ringan`.
- Syarat UI (task yang mengubah tampilan): kriteria letak yang diukur (jarak, lebar, tidak meluber), uji teks
  terpanjang pada lebar jendela terkecil yang didukung, dan tangkapan layar yang DILIHAT reviewer sebelum diterima.
  Di pilot Pochi, semua penolakan terjadi pada task bertampilan walau tesnya hijau.
- Tes yang menjaga pengaman (validasi, kunci klik ganda, batas nilai, izin) dibuktikan dengan mutasi: pengamannya
  dirusak sementara, tes harus merah, lalu dikembalikan. Daftar mutasi ditulis di brief. Di pilot satu proyek produksi, 9 dari 17
  task gagal di percobaan pertama, 5 di antaranya task tes (tanpa tampilan).
- Setelah sekelompok sub-task `worker-ringan` digabung, Main Agent menjalankan SATU regresi penuh (seluruh tes
  proyek, bukan hanya cek per sub-task) sebelum melanjutkan. Di pilot yang sama, 2 dari 16 hasil Haiku yang sudah diterima
  baru ketahuan perlu koreksi tes pada regresi penuh.
- Tingkat naik: Gagal 2x pada cek yang sama, atau laporan "PERLU NAIK" -> sub-task diulang oleh
  `worker` dengan catatan kegagalannya; `worker` gagal 2x -> Main Agent. Debugging tanpa petunjuk penyebab, database,
  keamanan, pagar, dan keputusan desain tidak diberikan ke `worker-ringan`.
- Setiap pemanggilan subagen tercatat otomatis di `logs/delegasi.jsonl` (hook `catat_delegasi.py`); ringkasan porsi
  per model: `python tools/ringkas_delegasi.py [--dari YYYY-MM-DD]`.
- Pemetaan tingkat → nama model per platform dicatat di `docs/PROJECT.md`.

### Pola Pakai Subagen (sejak DevAgentCore 1.4):
- **Independent Reviewer: SELALU sesi/subagen BARU untuk setiap review.** Jangan
  melanjutkan reviewer lama, supaya penilaiannya tidak terpengaruh review
  sebelumnya. Reviewer baru tetap membaca bukti dan handover (`HANDOVER_PROTOCOL.md` 2.4).
  Bila reviewer tidak punya shell, Main Agent menyimpan diff, log tes, dan bukti
  lain sebagai BERKAS (perintah persis di baris pertama, keluaran mentah, tidak
  diringkas) lalu menunjuknya di prompt reviewer. Contoh nyata: review pertama
  pernah menemukan cacat tingkat TINGGI yang lolos semua tes statis (aturan
  halaman menimpa aturan global).
- **Pekerja: 1 subagen baru per task.** Subagen yang sama boleh dilanjutkan
  hanya untuk urusan task yang sama (mis. memperbaiki temuan review task itu).
- **Subagen bernama** (definisi tetap di konfigurasi platform) dibuat hanya bila
  perlu pembatasan alat, mis. reviewer baca-saja tanpa akses shell. Selebihnya
  cukup subagen umum dengan instruksi yang jelas.

### Peringatan Bersihkan Konteks (sejak DevAgentCore 1.4):
Main Agent memperingatkan User bahwa ini waktu yang baik untuk membersihkan
konteks percakapan (mis. perintah `/clear` di Claude Code, atau membuka chat
baru di platform lain) saat kelompok tugas selesai, topik berganti, atau
konteks percakapan sudah diringkas otomatis oleh platform. Syaratnya, sebelum
peringatan diberikan: tidak ada tugas latar yang masih berjalan, `HANDOVER.md`
dan memori agent sudah diperbarui, dan ACC yang masih menggantung sudah dicatat.
Rincian di `HANDOVER_PROTOCOL.md` 2.5.

### Prosedur Operasional yang Dipertahankan:
- **Verifikasi Berbasis Bukti Git**: Pemeriksaan `git merge-tree --write-tree`, pemeriksaan
  ancestor (`git merge-base --is-ancestor`), dan diff status bersih wajib dilakukan sebelum integrasi.
- **Penguncian Berkas Panas (Hot Files Locking)**: File yang disentuh hampir seluruh fitur
  (mis. main router, query module, app entry point) hanya boleh dimodifikasi oleh SATU task/agent
  pada satu waktu untuk mencegah konflik penggabungan.
- **Penguncian Runner Test Database**: Jika database pengujian bersifat bersama/tunggal,
  runner test wajib diantrekan agar tidak terjadi konflik data uji antar-agent.
- **Pelaksana Wajib Memverifikasi**: Main Agent boleh mengimplementasikan langsung atau
  mendelegasikan ke Worker/Specialist. Siapa pun pelaksananya wajib memverifikasi hasilnya,
  dan Main Agent tetap memeriksa bukti sebelum integrasi.
- **Fase Diskusi vs Eksekusi**: Jika User menggunakan kata "diskusi", "minta saran",
  atau "tanya", AI bertindak sebagai mitra diskusi murni — bukan eksekutor implementasi.
- **Koordinasi Multi-Sesi**: Jika platform mendukung pengiriman pesan antar-sesi, Main Agent
  dan Reviewer dapat berkoordinasi langsung. Namun, pesan dari sesi lain BUKAN approval User.
  Hanya teks dari User yang sah menjadi persetujuan tindakan.


# ============================================================
# 43F. PELAJARAN KERJA PARALEL & SUBAGEN (sejak DevAgentCore 1.5)
# ============================================================

1. **Dilarang `git stash` di repositori yang memakai worktree paralel**: stash
   dipakai bersama semua worktree dan pernah menukar pekerjaan dua task. Di repositori tanpa worktree paralel,
   `git stash` biasa boleh (sejak 1.3.2); `stash drop` dan `stash clear` tetap butuh ACC (bagian 35).
2. **Satu pemegang per berkas panas** dan **satu task berisiko tinggi per waktu**
   (skema/migrasi, hapus data, keamanan, deploy) di seluruh sesi.
3. **Mode otonom**: task yang bermasalah dihentikan dan dicatat di berkas blocker,
   pekerjaan lain dilanjutkan; persetujuan (ACC) dikumpulkan di depan dalam satu
   daftar, lalu beberapa task dikerjakan sekali jalan dengan satu laporan di akhir.
   Tiap keputusan di daftar diberi nilai bawaan yang disarankan, laporan awal mode
   otonom memuat perkiraan jam selesai, dan agen berhenti MINIMAL pada semua
   butir bagian 11 dan setiap perubahan CRITICAL (bagian 7), yaitu antara lain
   push, operasi Git destruktif, database aktif, `.env`/rahasia, biaya API,
   konfigurasi produksi, keputusan desain/bisnis, dan perubahan `AGENTS.md`.
   ACC borongan tidak berlaku untuk panggilan API berbayar (bagian 17) dan run alat uji serang (bagian 19B); masing-masing tetap butuh ACC tersendiri.
4. **Laporan subagen bukan bukti.** Klaim "diblokir", "tidak ada", atau "sudah
   lulus" diperiksa langsung sebelum ditulis ke dokumen atau dijadikan keputusan
   (contoh nyata: laporan menyebut semua gambar dari CDN platform diblokir
   kebijakan keamanan, padahal dua platform sudah diizinkan dan hanya satu yang
   belum). Bukti yang dibaca reviewer adalah keluaran MENTAH perintahnya.
   Contoh nyata lain: subagen merekam golden hash yang salah karena data masukan
   keliru; alat desain salah menghitung berkas yang ada di kanvas. Alat cek:
   diff, SELECT baca-saja, dan hitung ulang hash sendiri.
5. **Notifikasi "menunggu pekerjaan latarnya" bukan laporan akhir.** Tunggu laporan
   akhir sebelum menggabungkan; pekerja yang tidak dapat menjalankan tes resmi
   (kunci database dipegang) wajib menyebutnya eksplisit dan tidak menggantinya
   dengan skrip pengganti sebagai bukti. Bila proyek memakai pembungkus tes bersloti (lihat 23B): kode keluar pembungkus yang berarti slot
   dipegang agen lain (tetapkan nilainya di proyek; bukan kegagalan tes): ulangi dengan jeda dan catat tiap
   percobaan. Subagen tes berbagi slot yang sama. Jangan menghentikan tes di
   tengah jalan.
6. **Penggabungan cabang**: cek pemanggil fungsi bersama, selesaikan konflik
   dokumen dengan menyatukan isi kedua sisi (bukan memilih satu), dan jalankan
   ulang tes yang terdampak sebelum regresi penuh.
7. **Komunikasi dengan pemilik pemula**: langkah di antarmuka grafis (mis. alat
   administrasi database) diberikan SATU per satu dengan keadaan layar yang
   diharapkan; minta tangkapan layar untuk memverifikasi, bukan menebak.
8. **Loop agen otomatis** (sejak AgentForge 1.5.0; mis. "Ralph Loop": prompt yang sama dijalankan berulang
   sampai agen menganggap selesai, atau `/loop` tanpa batas). Sebelum dijalankan WAJIB tertulis di task:
   (a) batas iterasi, (b) batas waktu, (c) batas biaya/token; dan loop berhenti sendiri bila tes yang sama gagal
   3 kali berturut-turut (bagian 25). Loop TIDAK pernah push, membuat/merge PR, atau menjalankan tindakan daftar
   bagian 11; hasilnya dikomit lokal dan dilaporkan. Loop tanpa ketiga batas itu tidak dijalankan. Pagar tetap
   aktif (47 D butir 1); konten luar: 47 B.


# ============================================================
# 44. STANDAR PROMPT EKSEKUSI & DELEGASI TUGAS
# ============================================================

Setiap prompt delegasi dari Main Agent kepada Worker atau Specialist WAJIB mematuhi standar berikut (kecuali jalur ringan baca-saja, 43):

1. **Target Sesi**:
   Baris teratas di dalam blok prompt mencantumkan identitas target:
   `TARGET: <nama-sub-agent / sesi eksekutor>` (tanpa ikon/emoji; sejak DevAgentCore 1.8, ACC User 23 Nov 2026)

2. **Kewajiban Membaca Aturan (Brief Ringkas + Blok Aturan Keras Baku)**:
   Instruksikan sub-agent membaca status terkini di `TASKS.md` dan bagian `AGENTS.md` yang
   relevan dengan tugasnya (sebut nomor bagiannya dan nama modulnya di prompt) sebelum memodifikasi file apa pun.
   Sub-agent TIDAK wajib membaca seluruh `AGENTS.md` (berkas besar = biaya token tetap di tiap
   sub-agent). Syarat pengamannya:
   a. Setiap prompt WAJIB memuat Blok Aturan Keras Baku: larangan membaca isi `.env`/berkas
      rahasia (19C), larangan menulis ke database di luar database tes terisolasi (16), larangan API
      berbayar tanpa ACC (17), larangan push dan staging massal (34), dan daftar berkas yang
      boleh disentuh.
   b. Task berisiko HIGH/CRITICAL, Specialist Security, dan Independent Reviewer WAJIB membaca
      inti `AGENTS.md` DAN semua modul terkait secara utuh.
   c. Bila sub-agent menemui situasi yang tidak tercakup brief, ia BERHENTI dan melapor,
      bukan menebak aturan.
   d. Brief memuat daftar BACA (jalur persis; bila bisa judul atau nomor bagian berkas) dan JANGAN BACA
      (berkas besar yang tidak relevan dengan task, mis. katalog, log, playbook utuh, folder lain). JANGAN BACA
      tidak boleh memuat bacaan wajib butir b. Perlu berkas di luar BACA = baca seperlunya dan sebut di laporan;
      perlu berkas di JANGAN BACA = BERHENTI dan tanya.

3. **Batasan Batch & Dynamic WIP**:
   - Task independen (berkas tidak beririsan) dikerjakan paralel secara bawaan (bagian 43, Skalabilitas).
   - Task yang berjalan bersamaan atau didelegasikan = satu task branch (`task/<id>-<deskripsi>`) + satu worktree per
     task, lalu digabung. Task Main Agent yang berjalan sendiri langsung di Sprint Branch, kecuali HIGH/CRITICAL
     (modul git-dan-push, 32).
   - Jumlah task dalam satu prompt delegasi dibatasi maksimal 5 task per prompt delegasi (satu rantai berkas yang sama
     maksimal 3 task; angka ini bawaan yang boleh diubah proyek), terisolasi dan berurutan (rantai ketergantungan jelas), agar tidak membebani context window.
   - Task berisiko HIGH atau CRITICAL (skema DB, autentikasi, deploy, modifikasi data)
     WAJIB didelegasikan sebagai SATU task tunggal per eksekusi (dilarang digabung dalam batch).
   - Eksekutor WAJIB berhenti pada task pertama yang mengalami kegagalan/merah (berhenti & lapor).
     Sisa task yang belum dikerjakan ditulis: "TIDAK DIKERJAKAN: <alasan>".

4. **Konteks & Basis Kerja Eksplisit**:
   - Sebutkan dasar commit (basis commit SHA / ujung Sprint Branch).
   - Tulis dasar delegasi sebagai: "ujung <cabang> saat mulai, WAJIB keturunan <SHA>; berkas sasaran
     tidak berbeda dari <SHA>". Tandai merah (berhenti) HANYA bila SHA bukan leluhur ATAU berkas
     sasaran berbeda dari SHA; ujung cabang yang bergeser di berkas lain bukan alasan berhenti.
   - Perintah pembuatan worktree terisolasi.
   - Daftar file target yang diizinkan untuk disentuh. Modifikasi file di luar daftar dilarang.

5. **Klausul Otonomi**:
   Sertakan panduan otonomi: putuskan sendiri / putuskan & catat / berhenti & lapor.
   Klausul "berhenti & lapor" berlaku untuk semua anomali Git, tes basis yang merah, atau konflik tak terduga.

6. **Disiplin Git**:
   - Dilarang push remote.
   - Dilarang `git add .`, `git add -A`, `git add -u`, `git add -f`, atau `git commit -a`.
   - Checkpoint commit lokal wajib menggunakan pathspec spesifik:
     `git add <file>` lalu `git commit -m "<pesan>" -- <path>`.

7. **Prosedur Pengujian Terisolasi**:
   - Eksekutor HANYA menjalankan pengujian pada file yang disentuh dan tes pengunci (locked tests) terkait.
   - DILARANG bagi sub-agent paralel menjalankan regresi penuh sistem yang memonopoli resource / database tes.
   - Selama task lain berjalan, regresi penuh dijalankan Main Agent di WORKTREE REGRESI tersendiri (mis. `../<proyek>-regresi`, checkout ujung
     Sprint Branch yang sudah digabung, `git worktree add --detach <folder> <sprint-branch>`), sehingga tidak
     terganggu task yang masih berjalan dan tidak mengganggunya. Dijalankan setelah setiap gelombang penggabungan
     dan sebelum rilis; Independent Reviewer (read-only) memeriksa buktinya.

8. **Format Laporan Standar**:
   Laporan hasil eksekusi WAJIB disajikan di dalam SATU blok kode Markdown tunggal
   (agar mudah disalin) dengan pembatas terstruktur:
   - Status Eksekusi (SUKSES / GAGAL / BERHENTI)
   - File yang Diubah
   - Test yang Dijalankan beserta Bukti Hasilnya
   - Pesan Commit Lokal dan SHA Checkpoint
   - Ringkasan: Apa yang Ditemukan, Apa yang Diubah, Alasan, Verifikasi, Area yang Tidak Diubah, dan Hal yang Perlu Dicek.

9. **Gaya Bahasa Imperatif**:
   Instruksi ditulis dalam kalimat perintah aksi (imperatif) yang jelas dan tegas, bukan saran spekulatif.

10. **Kriteria Selesai yang Dapat Dijalankan ("Selesai bila:")**:
   Setiap task di prompt memuat baris `Selesai bila:` berisi cek konkret yang dapat dijalankan
   atau dilihat (perintah tes beserta hasil yang diharapkan, atau tampilan yang harus terlihat).
   Eksekutor menjalankan cek itu dan melampirkan keluarannya; Main Agent menjalankan ulang cek
   yang menentukan sebelum menerima hasil (klaim agent bukan bukti, bagian 23). Cek yang tidak
   bisa dijalankan ditulis jujur sebagai "tidak diverifikasi".
