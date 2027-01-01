# PITFALLS.md (Jebakan Umum Lintas Proyek)

Dokumen ini berisi jebakan yang SUDAH TERJADI di salah satu proyek AgentForge dan berlaku umum untuk proyek lain:
penyebab dan aturan pencegahnya, ditulis ulang tanpa detail khas proyek asal. Milik KIT: ditulis hanya oleh
pemelihara kit, ikut setiap pembaruan kit ke `docs/standards/PITFALLS.md`, dan TIDAK diedit di proyek.

Bedanya dengan `docs/LESSONS.md`: LESSONS.md adalah riwayat kesalahan proyek itu sendiri (ditulis agent proyek,
nomor `L-NNN`). PITFALLS.md adalah daftar jebakan bersama semua proyek (nomor `P-NNN`).

## Cara agent memakai dokumen ini
- Tidak dibaca utuh setiap task. Sebelum menyentuh suatu area, cari di KEDUA berkas sekaligus:
  `grep -n "^- Label:.*<area>" docs/LESSONS.md docs/standards/PITFALLS.md`, lalu ikuti aturan pencegahnya.
- Jalur masuk: entri `docs/LESSONS.md` bertanda `Berlaku umum: ya` dilaporkan di blok "UNTUK PEMELIHARA KIT"
  (butir kandidat pelajaran). Pemelihara memeriksa, menulis ulang secara umum, lalu memasukkannya ke sini atau
  menjadikannya aturan bila wajib.

## Label area
`database` `migrasi` `waktu` `uang` `galat` `keamanan` `tes` `konkurensi` `ui` `deploy` `alat` `agent` `proses`

---

## Format entri

### P-NNN: [judul singkat, menyebut pola kegagalan]
- Asal: [proyek], [versi kit / tanggal]
- Label: `[area]`, `[area]`
- Masalah: apa yang terjadi.
- Penyebab: akar masalah.
- Aturan pencegah: kalimat yang bisa langsung diikuti agent.
- Status: berlaku | usang (alasan) | dinaikkan ke aturan (bagian)

---

## Entri

### P-001: Repo git sementara di tes mewarisi `core.autocrlf=true` dari Git for Windows
- Asal: review AgentForge 1.3.1, 7 Des 2026
- Label: `tes`, `alat`
- Masalah: tes yang sengaja menulis berkas ber-CRLF lulus di Linux tetapi gagal di Windows, karena CRLF diubah jadi LF saat `git add`.
- Penyebab: Git for Windows memasang `core.autocrlf=true` di konfigurasi sistem, dan repo sementara di tes ikut memakainya.
- Aturan pencegah: perintah git di repo sementara tes memakai `-c core.autocrlf=false` (atau `.gitattributes` berisi `* -text`) bila tes bergantung pada akhir baris.
- Status: berlaku

### P-002: Panggilan hook/subproses di tes habis waktu di Windows saat mesin sibuk
- Asal: proyek produksi, AgentForge 1.3.1 dan 1.3.3
- Label: `tes`, `alat`
- Masalah: satu kasus tes gagal tanpa keterangan, lalu lulus saat diulang.
- Penyebab: `sh run_hook.sh ...` lewat Git Bash bisa melewati 30 detik ketika mesin menjalankan banyak agent/pytest sekaligus.
- Aturan pencegah: batas waktu panggilan hook/subproses di tes minimal 120 detik; habis waktu diulang sekali dan dilaporkan sebagai TIMEOUT, bukan kegagalan aturan. Perekam atau pengamat di dalam tes tidak diberi batas waktu sendiri; ia berhenti saat tes membaca hasilnya. Sebelum menaikkan batas, tirukan kegagalannya dengan jeda buatan.
- Status: berlaku

### P-003: Default branch lokal basi membuat pemeriksaan diff memeriksa ratusan berkas
- Asal: proyek produksi, AgentForge 1.3.1
- Label: `alat`, `proses`
- Masalah: gerbang push memeriksa 283 berkas padahal cabang hanya mengubah 22, dan memunculkan temuan palsu.
- Penyebab: pembanding memakai `main` lokal yang tertinggal 168 komit dari `origin/main`.
- Aturan pencegah: bandingkan cabang dengan `origin/<default>` (ref remote-tracking), bukan default branch lokal, dan cetak basis yang dipakai.
- Status: dinaikkan ke aturan (`cek_gerbang_push.py`, 1.3.2)

### P-004: Jalur folder lewat variabel shell ditolak pagar
- Asal: Pochi, AgentForge 1.3.1
- Label: `agent`, `alat`
- Masalah: `git -C "$K" pull` ditolak walau `$K` berisi folder kit yang sah.
- Penyebab: pagar tidak bisa memastikan isi variabel, jadi tujuan perintah dianggap tidak pasti.
- Aturan pencegah: tulis jalur folder secara harfiah pada perintah git yang diperiksa pagar; jangan mengakali dengan variabel.
- Status: berlaku

### P-005: Tes buatan pekerja hijau tetapi tidak menangkap kerusakan
- Asal: proyek produksi, pilot model cascade 14 Des 2026
- Label: `tes`, `agent`
- Masalah: 5 dari 6 task menulis tes lulus, tetapi tesnya tetap hijau saat kode sengaja dirusak (mutasi): nilai tepat di batas dan contoh dengan dua syarat sekaligus terlewat.
- Penyebab: kriteria lulus hanya "tes hijau", tanpa bukti bahwa tes bisa gagal.
- Aturan pencegah: kriteria lulus task menulis tes memuat daftar mutasi yang harus tertangkap (nilai batas, kombinasi syarat); peninjau menjalankan mutasi itu sendiri.
- Status: berlaku

### P-006: Spesifikasi delegasi tidak menyebut tes pengunci
- Asal: proyek produksi, pilot model cascade 14 Des 2026
- Label: `agent`, `tes`
- Masalah: pekerja mengubah teks/templat lalu gagal di tes yang mengunci teks sumber atau membaca templat mentah.
- Penyebab: penulis spesifikasi tidak mencari tes pengunci dulu.
- Aturan pencegah: sebelum menulis spesifikasi delegasi, cari tes yang membaca berkas sasaran (subagen `pencari`) dan sebutkan di spesifikasi.
- Status: berlaku

### P-007: Contoh rahasia sintetis di tes ditolak pemindai rahasia
- Asal: proyek produksi, pilot model cascade 14 Des 2026
- Label: `keamanan`, `tes`
- Masalah: URL bersandi tiruan dan token CSRF halaman uji ditolak pemindai; pekerja menunggu keputusan.
- Penyebab: pekerja tidak tahu ada pengecualian baris resmi.
- Aturan pencegah: untuk contoh yang terbukti tiruan, tambahkan komentar `pindai-rahasia: abaikan` di baris itu dan sebutkan alasannya di laporan. Rahasia asli tidak pernah dikecualikan.
- Status: berlaku

### P-008: Tes hijau tidak menjamin tampilan UI
- Asal: proyek produksi, pilot model cascade 14 Des 2026
- Label: `ui`, `tes`
- Masalah: tombol menempel pada kotak isian; semua tes lulus dan masalah baru terlihat di tangkapan layar.
- Penyebab: tes memeriksa perilaku, bukan tata letak.
- Aturan pencegah: perubahan UI diterima hanya setelah peninjau melihat tangkapan layar hasilnya.
- Status: berlaku

### P-009: Pekerja meninggalkan proses latar sehingga laporan terkirim berulang
- Asal: proyek produksi, pilot model cascade 14 Des 2026
- Label: `agent`, `proses`
- Masalah: laporan akhir pekerja terkirim beberapa kali.
- Penyebab: pekerja menjalankan loop/proses latar dan tidak menghentikannya sebelum melapor.
- Aturan pencegah: pekerja menghentikan semua proses latar yang ia mulai sebelum laporan akhir, dan melapor satu kali.
- Status: berlaku

### P-010: Data di layar basi setelah perubahan
- Asal: Pochi, pilot model cascade 14 Des 2026
- Label: `ui`
- Masalah: tabel tidak memuat ulang setelah ada transaksi baru; tes lulus karena hanya memeriksa muatan awal.
- Penyebab: spesifikasi tidak menyebut kapan data harus dimuat ulang.
- Aturan pencegah: spesifikasi fitur bertampilan menjawab "kapan data ini dimuat ulang?" dan tesnya memeriksa keadaan SETELAH perubahan data, bukan hanya muatan awal.
- Status: berlaku

### P-011: Tes pengaman tetap hijau walau pengamannya dihapus
- Asal: Pochi, pilot model cascade 14 Des 2026
- Label: `tes`
- Masalah: kunci klik ganda dihapus dan semua tes tetap lulus; hanya ketahuan lewat mutasi.
- Penyebab: tes tidak pernah dibuktikan bisa gagal ketika pengaman hilang.
- Aturan pencegah: setiap tes yang menjaga pengaman (validasi, kunci, batas, izin) dibuktikan dengan merusak pengamannya sementara: tes harus merah.
- Status: dinaikkan ke aturan (bagian 43, syarat tes pengaman)

### P-012: Kesalahan spesifikasi orkestrator menular ke pekerja
- Asal: Pochi dan proyek produksi, pilot model cascade 14 Des 2026
- Label: `agent`
- Masalah: pekerja gagal karena spesifikasi menyuruh langkah yang ditolak pagar, menyatakan sebab-akibat yang belum terbukti, atau memberi contoh gaya yang keliru.
- Penyebab: spesifikasi ditulis tanpa pemeriksaan; pekerja murah mengikuti spesifikasi apa adanya.
- Aturan pencegah: jawab PERTANYAAN WAJIB SPESIFIKASI di templat delegasi sebelum mendelegasikan.
- Status: dinaikkan ke aturan (templat `.agents/prompts/delegasi-worker.md`)

### P-013: Tes merah di regresi penuh tetapi lulus bila dijalankan sendirian
- Asal: proyek produksi, AgentForge 1.4.2 (L-003 17 Nov 2026, L-017 3 Des 2026)
- Label: `tes`, `database`, `waktu`
- Masalah: regresi penuh merah pada tes yang lulus saat dijalankan sendirian, padahal kodenya tidak berubah.
- Penyebab: dua pola nyata. (1) Sisa data dari tes lain yang terputus (teardown tidak jalan saat penyiapan gagal atau tes dihentikan) terbaca tes berikutnya. (2) Tes yang memanggil operasi lambat berulang sampai batas laju tercapai bergantung pada jam nyata; di bawah beban regresi paralel, jendela waktunya bergeser sebelum batas tercapai.
- Aturan pencegah: sebelum menyalahkan kode, periksa sisa data di database tes dengan SELECT dan ukur durasi tes (mis. `pytest --durations`). Fixture memasang pembersih (`try/finally` atau finalizer) SEBELUM data pertama dibuat. Tes batas laju atau jendela waktu memakai jam palsu atau jendela yang dilebarkan di tes, bukan jam nyata.
- Status: berlaku

### P-014: Kunci bersama yang basi diambil alih tanpa bukti pemegangnya mati
- Asal: proyek produksi, AgentForge 1.4.2 (L-006, 2-3 Des 2026)
- Label: `agent`, `konkurensi`, `proses`
- Masalah: subagen mengambil alih kunci slot database tes milik proses lain; di kejadian lain cabang di-merge dalam satu rantai perintah sebelum tesnya selesai.
- Penyebab: kunci tidak dilepas saat proses mati mendadak (mis. laptop restart), lalu agent memutuskan sendiri bahwa kunci itu basi dan tidak membaca kode keluar tes sebelum merge.
- Aturan pencegah: subagen tidak pernah mengambil alih kunci bersama. Main Agent mengambil alih hanya atas pilihan User dan setelah PID pemegang terbukti mati dengan cara yang benar untuk OS-nya (standar-rekayasa 19E butir 8). Merge hanya setelah kode keluar tes terbaca dari berkas (23B butir 8), tidak dirantai dalam satu perintah.
- Status: berlaku

### P-015: Alat migrasi percaya catatan, bukan keadaan database
- Asal: proyek produksi, AgentForge 1.4.2 (L-009, 1 Des 2026)
- Label: `migrasi`, `database`
- Masalah: alat migrasi buatan proyek menandai migrasi "sudah dijalankan" tanpa memeriksa objeknya ada, menolak urutan yang sah, dan bisa memproses berkas yang objeknya sudah ada.
- Penyebab: keputusan alat hanya berdasarkan catatan pelacak, bukan keadaan database sebenarnya.
- Aturan pencegah: alat migrasi memutuskan "sudah/belum" dari bukti objek di database (SELECT ke katalog skema), menolak menerapkan berkas yang objeknya sudah ada, dan punya mode cek baca-saja. Eksekusi ke database aktif tetap butuh ACC User dan cadangan (bagian 15-16).
- Status: berlaku

### P-016: Galat mentah dan URL berparameter tercetak ke log
- Asal: proyek produksi, AgentForge 1.4.2 (L-012, 30 Nov 2026)
- Label: `galat`, `keamanan`
- Masalah: log konsol dan kolom galat di database memuat objek galat mentah dan URL lengkap; kredensial di URL atau string koneksi database bisa ikut tercetak.
- Penyebab: pesan galat dicetak apa adanya di banyak jalur (pipeline, pembayaran, skrip terjadwal), tanpa satu titik penyensor.
- Aturan pencegah: semua galat yang dicetak atau disimpan lewat SATU fungsi penyensor bersama yang menutup kredensial di URL/DSN dan membuang query string; fungsi itu ditaruh di modul daun tanpa ketergantungan berat. Tes penyensor memakai nilai uji yang jelas palsu (P-007).
- Status: berlaku

### P-017: Pemeriksa kuota atau izin lolos saat statusnya tidak terbaca
- Asal: proyek produksi, AgentForge 1.4.2 (L-015, 30 Nov 2026)
- Label: `uang`, `galat`, `keamanan`
- Masalah: saat pembacaan atau reset kuota gagal (database putus, batas waktu, hak akses), gerbang kuota tidak menolak dan galatnya tidak tercatat sebagai galat sistem.
- Penyebab: galat pembacaan tidak dibedakan dari keadaan kuota; jalur galat jatuh ke "boleh".
- Aturan pencegah: pemeriksa kuota, izin, dan batas gagal-tertutup (menolak) bila statusnya tidak terbaca, dan mencatat "galat sistem, bukan kuota habis" secara terpisah. Pengecualian fail-open hanya yang tercatat di keputusan arsitektur proyek beserta alasannya. Periksa database utama dengan SELECT sendiri, bukan memanggil fungsi gerbang yang bisa berisi UPDATE (bagian 16 butir 7).
- Status: berlaku

### P-018: Pemantau dan backup ikut tumbang bersama server yang dipantau
- Asal: satu proyek produksi, 2026 (AgentForge 1.5.0)
- Label: `deploy`
- Masalah: saat server macet, pemantau uptime diam karena berjalan di server yang sama, dan backup harian hanya ada di VM yang sama (salinan luar sudah lama tidak diperbarui). Risiko serupa: DNS yang dikelola di penyedia server ikut tidak bisa diubah saat penyedia bermasalah.
- Penyebab: semua alat pengaman ditaruh di satu titik gagal yang justru sedang diamankan.
- Aturan pencegah: pemantau uptime di luar server, backup harian ke luar penyedia server (3-2-1-1-0), DNS di luar penyedia server dengan TTL pendek. Diperiksa sebagai daftar "Kesiapan pulih" sebelum Go Live (modul `siklus-hidup-proyek.md` 50 C.2 butir 7).
- Status: berlaku

### P-019: Volume berkas (unggahan, media) tidak ikut dicadangkan
- Asal: satu proyek produksi, 2026 (AgentForge 1.5.0)
- Label: `deploy`, `database`
- Masalah: backup hanya mencakup database. Risikonya: bila server hilang, pemulihan menghasilkan data yang menunjuk berkas unggahan yang tidak ada lagi (ditemukan saat audit kesiapan pulih, belum sampai terjadi).
- Penyebab: "backup" dipahami sebagai backup database saja.
- Aturan pencegah: daftar data yang dicadangkan di `OPERATIONS.md` bagian 5 memuat SETIAP volume persisten, bukan hanya database; uji pulih memeriksa berkas ikut kembali.
- Status: berlaku

### P-020: Skrip operasional dan crontab hanya ada di server
- Asal: satu proyek produksi, 2026 (AgentForge 1.5.0)
- Label: `deploy`, `proses`
- Masalah: skrip backup harian, skrip pemantau, dan crontab hanya ada di server; server baru tidak bisa dibangun ulang dari repo, dan runbook bangun ulang tidak pernah diuji.
- Penyebab: perubahan dibuat langsung di server dan tidak dikembalikan ke repo.
- Aturan pencegah: setiap skrip dan jadwal yang berjalan di server disimpan di repo dan dipasang dari sana; nama variabel `.env` di `OPERATIONS.md`, nilainya di password manager User. Gladi bangun ulang di server baru sekali dan catat durasinya.
- Status: berlaku

### P-021: Menyimpulkan penyebab server down tanpa diagnosa
- Asal: satu proyek produksi, 2026 (AgentForge 1.5.0)
- Label: `deploy`, `galat`
- Masalah: produksi menjawab 502 lambat dan langsung dianggap gangguan penyedia. Gejalanya cocok dengan aplikasi macet (memori/CPU/disk) DAN dengan VM yang tertahan di host penyedia (ping hidup, SSH macet, log bolong). Penyebab pastinya belum terbukti.
- Penyebab: bentuk galat tidak dibaca sebelum menyimpulkan penyebab.
- Aturan pencegah: ikuti `OPERATIONS.md` 6A langkah 1: timeout = server/jaringan penyedia, 502 instan = aplikasi mati, 502 lambat = aplikasi macet atau VM tertahan di host, 52x Cloudflare = asal tak terjangkau. Aplikasi maupun penyedia baru disalahkan setelah diagnosa; yang belum terbukti ditulis sebagai dugaan.
- Status: berlaku

### P-022: Admin terkunci dari SSH saat insiden, tanpa jalur masuk cadangan
- Asal: satu proyek produksi, 2026 (AgentForge 1.5.0)
- Label: `deploy`, `keamanan`
- Masalah: SSH menolak login baru ("Exceeded MaxStartups") karena antrean login penuh; admin tidak bisa masuk saat paling dibutuhkan.
- Penyebab: belum terbukti. Dugaan: banjir bot tanpa fail2ban, atau VM macet sehingga login menumpuk. Yang pasti: jalur konsol web penyedia belum pernah dicoba.
- Aturan pencegah: VPS memakai SSH kunci saja + fail2ban + firewall (50 C.2 butir 2); jalur konsol web/VNC penyedia dicoba sebelum Go Live. Saat MaxStartups, jangan mencoba SSH berulang; masuk lewat konsol.
- Status: berlaku

### P-023: Build Rust gagal di Git Bash karena `link` yang salah
- Asal: satu proyek desktop di Windows, 22 Des 2026
- Label: `alat`
- Masalah: `cargo build` atau `cargo test` dari Git Bash gagal dengan `link: extra operand ...` atau ``linker `link.exe` not found``, padahal Visual Studio Build Tools terpasang.
- Penyebab: `/usr/bin/link` milik Git Bash (perintah pembuat hard link) ditemukan lebih dulu daripada `link.exe` milik MSVC, atau lingkungan MSVC belum dimuat.
- Aturan pencegah: jalankan cargo lewat berkas `.bat` yang memanggil `vcvars64.bat` lebih dulu, lalu cargo, lalu `echo EXIT=%ERRORLEVEL%`; panggil dengan `cmd //c "<jalur>.bat"`. Hasilnya dibaca dari baris `EXIT=`, bukan dari exit code `.bat`. Jangan menghapus atau mengganti nama `/usr/bin/link`.
- Status: berlaku

### P-024: Dialog terkurung di dalam wadah yang dianimasikan
- Asal: proyek produksi, Desember 2026 (AgentForge 1.8.1)
- Label: `ui`
- Masalah: dialog layar penuh hanya menutupi sebagian layar sesudah animasi masuk halaman selesai.
- Penyebab: animasi `transform` yang ditahan di akhir (`forwards` atau `both`) membuat wadahnya menjadi acuan posisi bagi `position: fixed` di dalamnya.
- Aturan pencegah: animasi `transform` pada wadah yang bisa memuat dialog tidak ditahan sesudah selesai; tes memeriksa latar dialog menutupi seluruh layar.
- Status: berlaku

### P-025: Isian awal formulir datang terlambat dan menimpa ketikan
- Asal: proyek produksi, Desember 2026 (AgentForge 1.8.1)
- Label: `ui`, `tes`
- Masalah: ketikan cepat tercampur dengan isian awal; tesnya hanya kadang gagal, terutama di CI.
- Penyebab: isian awal diisi lewat effect yang berjalan sesudah tampilan muncul.
- Aturan pencegah: isian awal diberikan saat komponen dibuat. Tes yang gagal hanya di CI dicari sebabnya dulu, bukan diulang sampai hijau.
- Status: berlaku

### P-026: Backend tiruan di tes menutupi kolom yang hilang
- Asal: proyek produksi, Desember 2026 (AgentForge 1.8.1)
- Label: `tes`, `data`
- Masalah: kolom baru tidak pernah sampai ke tampilan di aplikasi nyata, padahal semua tes hijau.
- Penyebab: tiruan backend dibuat dari dugaan, dan tes kontrak hanya mengunci nama perintah, bukan bentuk datanya.
- Aturan pencegah: tiruan mengikuti kontrak yang dikunci dari sumber nyata, termasuk bentuk datanya; fitur yang menambah kolom dicoba di aplikasi nyata sebelum review.
- Status: berlaku

### P-027: Pemeriksaan di skrip gagal tetapi skripnya tetap berjalan
- Asal: proyek produksi, Desember 2026 (AgentForge 1.8.1)
- Label: `alat`, `data`
- Masalah: skrip atas data nyata melanjutkan langkah berikutnya walau pemeriksaannya gagal.
- Penyebab: `cek && echo ok` dikecualikan dari `set -e`: kegagalan di sisi kiri `&&` tidak menghentikan skrip.
- Aturan pencegah: di skrip yang menyentuh data nyata, setiap pemeriksaan ditulis `cek || { echo "sebab" >&2; exit 1; }`, lalu dicoba dengan setiap kegagalan buatan.
- Status: berlaku

### P-028: Tugas terjadwal hanya punya satu kesempatan per hari
- Asal: proyek produksi, Desember 2026 (AgentForge 1.8.1)
- Label: `deploy`, `proses`
- Masalah: tugas harian gagal dua hari berturut-turut karena layanan luar sibuk sesaat.
- Penyebab: tidak ada percobaan ulang di hari yang sama; pengaman biaya dihitung per putaran sehingga percobaan ulang dianggap boros.
- Aturan pencegah: tugas terjadwal yang memanggil layanan luar punya percobaan ulang di hari yang sama; batas biaya dihitung per jendela waktu, bukan per putaran.
- Status: berlaku

### P-029: Tampilan pecah di antara dua lebar layar yang diuji
- Asal: proyek produksi, Desember 2026 (AgentForge 1.8.1)
- Label: `ui`, `tes`
- Masalah: halaman lolos di ukuran HP dan laptop, tetapi pecah di lebar di antaranya; kata yang terbelah tidak dihitung galat.
- Penyebab: uji hanya memakai beberapa ukuran tetap.
- Aturan pencegah: uji tampilan memakai langkah lebar kecil di sekitar titik henti; kata yang terbelah atau terpotong dihitung sebagai kesalahan.
- Status: berlaku

### P-030: Garis fokus papan ketik tidak terlihat di latar tertentu
- Asal: proyek produksi, Desember 2026 (AgentForge 1.8.1)
- Label: `ui`
- Masalah: elemen baru bisa difokus dengan Tab, tetapi garis fokusnya menyatu dengan latar atau terpotong wadahnya.
- Penyebab: warna garis fokus dipilih untuk satu latar saja.
- Aturan pencegah: setiap elemen baru yang bisa difokus dicoba dengan Tab di latar tempat ia berada; garisnya kontras terhadap latar itu dan tidak terpotong.
- Status: berlaku

### P-031: Tes penuh dihentikan karena memori laptop habis
- Asal: proyek produksi, Desember 2026 (AgentForge 1.8.1)
- Label: `tes`, `agent`
- Masalah: tes penuh dari sesi agent berhenti di tengah; putaran berikutnya memakai sisa data uji.
- Penyebab: sesi agent, server, dan tes berjalan bersamaan di laptop dengan memori terbatas.
- Aturan pencegah: tes penuh yang panjang dijalankan dari terminal User bila sesi agent pernah terhenti karena memori; sebelum mengulang, sisa data uji dibersihkan dan jumlah tes yang dilewati dibandingkan.
- Status: berlaku
