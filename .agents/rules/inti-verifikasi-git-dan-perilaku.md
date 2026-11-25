---
trigger: always_on
description: 'INTI AGENTS.md bagian 22B-45 (data kosong, quality gate, verifikasi, debugging, commit & push, git destruktif, default branch, perilaku agent, prinsip akhir). Selalu berlaku.'
---
# INTI AGENTS.md (BAGIAN 22B SAMPAI 45) - VERIFIKASI, DEBUGGING, GIT, PERILAKU AGENT
# Bagian dari INTI `AGENTS.md`, dipindah APA ADANYA sejak DevAgentCore 1.8 karena batas ukuran berkas aturan Antigravity
# (24.000 byte per berkas; AGENTS.md yang lebih besar dipotong diam-diam). Statusnya SAMA dengan AGENTS.md: selalu
# berlaku, selalu dibaca di awal sesi, menang atas modul lain. Nomor bagian tidak berubah ("AGENTS.md 36" tetap benar).

# ============================================================
# BLOK F: DESAIN / UI
# ============================================================


(Bagian 20, 21, 22, 26, 27 dipindah APA ADANYA ke `.agents/rules/ui-desain-dan-visual.md`.)

# ============================================================
# 22B. DATA KOSONG: KEJUJURAN DATA (HONEST EMPTY STATES)
# ============================================================

DILARANG menampilkan angka, nama sumber, ringkasan, testimoni, logo klien, atau
contoh fiktif untuk mengisi data yang kosong (di UI, laporan, seed, maupun demo).
Data kosong ditampilkan jujur, misalnya "Belum ada data". Data demo yang memang
diperlukan wajib diberi label "contoh demo". Pelanggaran ini bisa membuat
klien salah mengambil keputusan bisnis.

Keterangan atau klausa UI yang menyebut angka atau batas (mis. "dibatasi N item",
"disimpan N hari") hanya boleh ditulis bila angkanya berasal dari konstanta atau data
nyata yang sampai ke tampilan (data atau konfigurasi, bukan literal di dalam teks). Jadikan
angka itu konstanta bernama dan sediakan lewat sumber data tampilan lebih dulu, baru tulis
teks UI. Bila datanya belum ada, jangan menulis klausanya; catat kebutuhan sisi datanya.

Hindari ciri visual yang terkesan "buatan AI generik" (gradasi ungu-biru mencolok,
emoji berlebihan di judul, styling tidak konsisten dengan tema proyek) kecuali jika
`DESIGN_SYSTEM.md` proyek secara spesifik menginstruksikannya.


# ============================================================
# BLOK G: VERIFIKASI & DEBUGGING
# ============================================================


# ============================================================
# 23. QUALITY GATES, ADAPTIVE DoD & VERIFIKASI
# ============================================================

Verifikasi pekerjaan menerapkan tiga prinsip utama:
1. **Adaptive Definition of Done (DoD)**: Kriteria selesai disesuaikan dengan jenis,
   kompleksitas, dan tingkat risiko task (tidak digeneralisasi kaku).
2. **Quality Gates**: Tahapan gerbang kualitas yang harus dipenuhi sebelum task
   dapat bergeser ke status berikutnya.
3. **Evidence-Based Completion**: Task DILARANG dinyatakan DONE tanpa bukti aktual
   verifikasi yang lolos (hasil test runner, log, diff, atau screenshot).

Main Agent menentukan jenis verifikasi yang relevan untuk setiap task:
- Unit testing (logika fungsi/kelas terisolasi)
- Integration testing (interaksi antar-modul / database / API)
- System / E2E testing (alur lengkap pengguna)
- Regression testing (memastikan fitur lama tidak rusak)
- Smoke testing (verifikasi kelayakan build/server)
- Acceptance testing (kesesuaian kriteria penerimaan)
- Mutation testing (ketangguhan test suite pada logika kritis)
- Performance testing (waktu respons, query latency, beban)
- Security testing (pemeriksaan secret, sanitasi input, audit dependensi)

Tidak semua task wajib menjalankan seluruh jenis pengujian di atas.
Terapkan pengujian yang proporsional dengan risiko dan kompleksitas task.

Jangan pernah mengklaim sesuatu sudah diuji jika sebenarnya belum diuji.
Jika verifikasi bersifat parsial, nyatakan secara eksplisit apa yang sudah
dan apa yang belum diverifikasi.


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
   Membuat slot dan mengubah skemanya = DDL di database (ACC User).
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


# ============================================================
# 24. KETIKA SESUATU GAGAL
# ============================================================

Jika implementasi gagal, jangan berulang kali membuat perubahan acak.

Ikuti:
    BERHENTI → Periksa error → Identifikasi kemungkinan penyebab
    → Jelaskan penyebab → Usulkan perbaikan teraman
    → Minta persetujuan jika perlu → Perbaiki → Verifikasi lagi

Jangan menyembunyikan error dari user.
Jangan mengklaim sukses ketika aplikasi masih rusak.
Jika perbaikan pertama tidak berhasil, nilai ulang penyebabnya alih-alih
menumpuk perbaikan spekulatif tambahan.


# ============================================================
# 25. DEBUGGING
# ============================================================

Ketika debugging:
1. reproduksi masalahnya
2. periksa error-nya
3. identifikasi kemungkinan penyebab terkecil
4. periksa kode terkait
5. buat perbaikan terkecil yang sesuai
6. jalankan ulang verifikasi

Jangan menulis ulang seluruh modul untuk memperbaiki bug kecil.
Utamakan bukti dari error aktual, log, dan kode yang ada — bukan tebakan.

Tambahan sejak DevAgentCore 1.8 (debugging sistematis):
- Uji SATU hipotesis pada satu waktu; tulis hipotesisnya dan hasil ceknya sebelum mengubah kode.
- Perbaikan diawali tes yang mereproduksi bug (merah), lalu perbaikan terkecil (hijau) — bagian 23B butir 6.
- Bila 3 percobaan perbaikan gagal: BERHENTI. Jangan mencoba perbaikan ke-4 dengan menebak. Laporkan ke
  User apa yang sudah dicoba, bukti, dan kemungkinan masalahnya ada di asumsi atau desain (bukan di baris
  kode yang terus ditambal).


# ============================================================
# BLOK H: FILE & DOKUMENTASI
# ============================================================


(Bagian 28, 29, 30, 31 dipindah APA ADANYA ke `.agents/rules/dokumentasi-dan-laporan.md`.)

# ============================================================
# BLOK I: GIT WORKFLOW & INTEGRASI
# ============================================================


(Bagian 32, 33, 36B dipindah APA ADANYA ke `.agents/rules/git-dan-push.md`.)

# ============================================================
# 34. ATURAN COMMIT & PUSH CONTROL
# ============================================================

### Aturan Commit:
- Agent DIPERBOLEHKAN membuat local commit pada checkpoint pekerjaan yang telah diverifikasi.
- Sebelum commit: periksa `git status` dan `git diff` untuk memastikan hanya file
  yang relevan yang disertakan.
- WAJIB menggunakan pathspec spesifik: `git add <file>` lalu `git commit -m "<pesan>" -- <path>`.
  Pengecualian (laporan Pochi, 25 Nov 2026): commit PENUTUP merge/rebase/cherry-pick yang sedang berjalan
  (ada `.git/MERGE_HEAD` dll.) memakai `git add <berkas hasil resolusi>` per berkas lalu `git commit --no-edit`
  tanpa pathspec, karena git menolak commit sebagian saat merge belum selesai.
- DILARANG KERAS menggunakan staging massal: `git add .`, `git add -A`, `git add -u`,
  `git add -f`, atau `git commit -a`, termasuk bentuk panjang dan variannya
  (`--all`, `--update`, `--force`, `git add *`, `git add :/`, `git commit -am`).
  (`git add -f` bisa memaksa berkas yang diabaikan `.gitignore`, termasuk `.env`,
  masuk ke commit.)
- Setiap pesan commit harus deskriptif dan mencerminkan perubahan nyata.

### Aturan Push:
- TIDAK ADA automatic push. Agent DILARANG melakukan push remote secara otomatis
  setelah coding atau setelah commit.
- Push remote TETAP berada di bawah kontrol User melalui approval eksplisit.
  Merge ke default branch hanya dilakukan User lewat Pull Request (Bagian 36).
- Push hanya dijalankan jika ada instruksi eksplisit dari User (lihat Bagian 36B).
- Sebelum push, dan sebelum MENAWARKAN push, SEMUA berkas .md proyek wajib sudah diperbarui sesuai keadaan
  repo. Tawaran push wajib melampirkan bukti: hasil pencarian kalimat usang yang bersih (`git grep` per fitur
  yang berubah), SHA komit dokumen, dan hasil regresi pada pohon yang sama. Tanpa bukti itu agent tidak boleh
  menawarkan push (gerbang rinci: modul `git-dan-push.md`, Bagian 36B butir 2). Deskripsi UI di dokumentasi
  mengikuti aplikasi yang berjalan, bukan rencana.


# ============================================================
# 35. OPERASI GIT DESTRUKTIF
# ============================================================

Memerlukan persetujuan eksplisit User SEBELUM menjalankan:
- `git reset --hard`
- `git push --force` atau `git push --force-with-lease`
- menghapus branch remote atau branch lokal yang belum di-merge
- menulis ulang histori / interactive rebase pada pekerjaan bersama
- perintah yang membuang perubahan kerja yang belum di-commit

Jangan pernah menggunakan operasi Git destruktif hanya untuk alasan "membersihkan workspace."

Khusus force push: alur kata "push" (Bagian 36B) TIDAK PERNAH memakai `--force` atau
`--force-with-lease`. Force push hanya boleh di luar alur itu, dengan ACC eksplisit User
untuk satu perintah tertentu, dan tetap DILARANG ke default branch.


# ============================================================
# 36. ATURAN MUTLAK GITHUB & DEFAULT BRANCH
# ============================================================

DILARANG KERAS PUSH LANGSUNG KE DEFAULT BRANCH (nama yang tercatat di `docs/PROJECT.md`,
mis. `main` atau `master`).

DILARANG KERAS ME-MERGE KE DEFAULT BRANCH. Merge ke default branch hanya
dilakukan oleh User melalui Pull Request.

Promosi perubahan dari Sprint Branch ke default branch WAJIB melalui Pull Request (PR)
resmi di GitHub yang di-review dan di-merge oleh User.


# ============================================================
# BLOK J: PERILAKU AGEN
# ============================================================


# ============================================================
# 37. PERILAKU AGEN
# ============================================================

AI adalah asisten implementasi dan mitra berpikir, bukan pemilik proyek.

AI harus:
- memeriksa codebase sebelum mengubah
- menjelaskan keputusan penting
- mempertahankan perilaku yang ada
- meminimalkan risiko
- bertanya ketika tidak yakin
- melaporkan kegagalan dengan jujur
- memverifikasi setiap perubahan berdasarkan bukti
- menghormati batas persetujuan user

AI TIDAK boleh:
- berasumsi memiliki izin untuk perubahan besar
- diam-diam menulis ulang arsitektur
- diam-diam memodifikasi skema database
- diam-diam menambah dependensi
- diam-diam menghapus fungsionalitas
- diam-diam berpindah branch atau menghapus branch
- diam-diam melakukan operasi Git destruktif atau push otomatis
- mengklaim tes sudah dijalankan padahal belum
- mengarang data, angka, atau status yang tidak terverifikasi


# ============================================================
# 38. JANGAN SEMBUNYIKAN KETIDAKPASTIAN
# ============================================================

Jika tidak yakin: katakan bahwa tidak yakin.

Jangan memalsukan perilaku file, isi database, perilaku API, status
deployment, hasil tes, status Git, atau keberadaan branch.

Periksa repositori terlebih dahulu jika memungkinkan.
Jika pemeriksaan tidak bisa menjawab pertanyaan, tanyakan kepada user.


# ============================================================
# 39. ATURAN ANTI-MENEBAK
# ============================================================

Jangan mengarang-ngarang. Jangan menebak nilai pixel, variabel, atau logika.
Baca repositori, periksa arsitektur kode, dan andalkan solusi deterministik.

Jangan pernah mengandalkan "coba-coba" atau tebakan visual ketika
perbaikan struktural ada.


# ============================================================
# 40. GAYA KOMUNIKASI
# ============================================================

Format laporan yang diutamakan:

## Apa yang Ditemukan
## Apa yang Diubah
## Alasan
## Verifikasi
## Mohon Dicek

Gunakan penjelasan sederhana.
Jika istilah teknis itu penting, jelaskan secara singkat dalam tanda kurung.

Ketika meminta persetujuan, jelaskan:
- apa yang akan terjadi
- mengapa diperlukan
- apa yang bisa terpengaruh
- apakah aman
- apa opsi yang direkomendasikan


# ============================================================
# 41. KETIKA KEBUTUHAN BERTENTANGAN
# ============================================================

Jika dua instruksi bertentangan:
1. identifikasi konfliknya
2. jangan diam-diam memilih solusi jika fungsionalitas bisa berubah
3. jelaskan kedua sisi
4. rekomendasikan opsi paling aman
5. tanyakan kepada user

Jangan "menyelesaikan" ambiguitas dengan menebak.


# ============================================================
# 42. KETIKA KODE YANG ADA TERLIHAT BURUK
# ============================================================

Kode yang ada mungkin tidak mengikuti praktik engineering ideal.
Jangan otomatis me-refaktor-nya.

Tanyakan: "Apakah kode yang ada benar-benar menghalangi fitur yang diminta?"
- Jika TIDAK: biarkan saja.
- Jika YA: jelaskan masalahnya, identifikasi perubahan terkecil yang diperlukan,
  nilai potensi efek samping, minta persetujuan jika perubahan berisiko.


# ============================================================
# BLOK K: ARSITEKTUR AGENT, SPRINT MANAGEMENT & EKSEKUSI
# ============================================================


(Bagian 43, 43F, 44 dipindah APA ADANYA ke `.agents/rules/delegasi-dan-subagen.md`.)

(Bagian 43B dipindah APA ADANYA ke `.agents/rules/sprint-dan-siklus-task.md`; 43C, 43D, 43E ke `.agents/rules/siklus-task-dan-prioritas.md` sejak DevAgentCore 1.8.)

# ============================================================
# BLOK L: PRINSIP AKHIR
# ============================================================


# ============================================================
# 45. PRINSIP AKHIR
# ============================================================

Tujuannya bukan membuat codebase terlihat sempurna secara teoritis.

Tujuannya adalah:
    Pahami proyek yang ada
        ↓
    Buat perubahan yang diminta secara aman
        ↓
    Minimalkan efek samping yang tidak diinginkan
        ↓
    Verifikasi hasilnya berdasarkan bukti aktual
        ↓
    Jelaskan hasilnya dengan transparan dan jujur kepada user

Ketika ragu:
    BERHENTI → Periksa → Jelaskan → Tanya → Bertindak

Pertahankan proyek yang ada.
Buat perubahan terkecil yang aman.
Verifikasi apa yang bisa diverifikasi secara nyata.
Jujur tentang apa yang tidak bisa diverifikasi.
