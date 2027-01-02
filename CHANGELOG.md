# CHANGELOG — AgentForge

Berkas ini adalah sumber resmi nomor versi kit. Proyek mencatat versi kit yang dipakai saat bootstrap di `docs/PROJECT.md`.

---

## AgentForge 1.11.1 — 2 Januari 2027

Status: **diuji di repo kit saja, belum di proyek.** Belum diuji di Linux, macOS, dan Antigravity yang berjalan. Pelonggaran pagar di-ACC User 2 Januari 2027.
Dasar banding: v1.11.0. Butuh Claude Code 2.1.314 atau lebih baru.

- **Kit jalan di Python 3.8 dan 3.9** (3.9 bawaan macOS). Sebelumnya di 3.8 pagar salah menahan perulangan `for` biasa, dan beberapa alat kit berhenti dengan galat di
  3.8 atau 3.9. `cek_kit.py --kit` kini menolak tiga bentuk yang paling sering lolos.
- **Salah tolak pagar dihilangkan** (laporan Sootea): `sed` atau `grep` yang ditulis beberapa baris dengan `\` dan berisi pola `.*`, dan pola `git grep` berisi
  `.*` bersama `\(`, `\)`, atau `\|`. Baris hanya digabung bila baris berikutnya diawali opsi (`-e`) atau baris sebelumnya berakhir `&&`, `||`, atau `|`, dan belum
  ada tanda yang membuat letak kutip, komentar, atau heredoc tidak pasti, dan barisnya tidak memuat wildcard atau nama berawalan titik di luar kutip.
  Perintah yang menyebut nama berkas rahasia di mana pun tidak digabung, jadi dinilai seperti 1.11.0. Di Antigravity, PowerShell, dan perintah bash yang menyebut PowerShell (kecuali di akhir kalimat) tidak berubah. Dibandingkan dengan 1.11.0
  pada 3.721 perintah riwayat yang bisa terpengaruh dan 600 contoh lain: dua putusan berubah, keduanya salah tolak seperti ini.
- **Uji kit** (laporan Spectrack): uji salin kit tidak lagi gagal karena pagar proyek, dan uji waktu tidak gagal bila pemeriksaannya tuntas tepat sebelum tenggat.
- `banding_kit.py --terapkan`: bila gagal di tengah, tanda bisa dijalankan ikut dikembalikan (Linux dan macOS, belum diuji di sana); pesannya membedakan berkas
  baru dan menyuruh memindahkan isi proyek ke `proyek-*.md` lebih dulu.
- **Katalog dan playbook** ditambah dari 23 posting Instagram (permintaan User 2 Jan 2027): skill desain dan Blender, pustaka UI dan animasi, Trivy, CrowdSec, RAG, framework
  aplikasi HP, xtool, dan Code Mode. Tidak ada alat wajib baru. jcode masuk daftar bahaya karena memakai login langganan Claude di luar aplikasi resmi.
- Larangan `Read(//**/..)` dari 1.11.0 dicoba di sesi Claude sungguhan dengan berkas contoh: menolak di dalam dan di luar folder proyek, sedangkan bentuk lama membiarkan
  berkas di luar proyek terbaca.

## AgentForge 1.11.0 — 2 Januari 2027

Status: **terpasang di empat proyek (Sootea, Pochi, Spectrack, dan Databeat).** Belum diuji di Linux, macOS, dan Antigravity yang berjalan; di Python 3.8 ada cacat yang dibetulkan di 1.11.1. Lingkup di-ACC User 2 Januari 2027.
Dasar banding: v1.10.0. Butuh Claude Code 2.1.314 atau lebih baru.

- **Memperbarui kit tidak lagi menyuruh User membuka PowerShell**: agent menarik folder kit, lalu menyalin berkasnya dengan `banding_kit.py --terapkan` sesudah
  ACC. Yang disalin hanya berkas yang baru atau tertinggal versi, dari rilis yang tagnya sama dengan di GitHub. Berkas yang diubah di proyek tidak ditimpa. Ditolak bila
  proyek punya perubahan yang belum dikomit, berada di cabang utama, atau kode pagarnya
  diubah. Gagal di tengah = semua dikembalikan. Pagar menanyakannya satu kali.
- **Pagar lebih cepat**: pemeriksaan satu perintah turun dari 1,23 menjadi 0,74 detik, pemeriksaan berkas dari 0,64 menjadi 0,55 detik (median, satu laptop Windows).
- **Celah pagar ditutup** (laporan Spectrack dan Databeat): berkas tiruan (`.pyc`, `usercustomize`, pustaka bernama sama di `tools/`) tidak lagi ikut dijalankan pagar
  dan pemindai rahasia; pemindai yang berhenti tanpa hasil dihitung gagal; larangan pagar proyek juga melihat isi heredoc yang dijalankan shell; izin sementara menilai
  isi akhir berkas skill dan subagen, bukan potongan ubahannya.
- **Git hook `pre-push` ikut memindai rahasia** di komit yang belum ada di remote. Push pertama ke remote baru dan push ke alamat URL dilewati, dengan pemberitahuan. Dari komit merge
  hanya dinilai isi yang tidak berasal dari induknya (Git 2.35 ke atas), jadi menggabungkan `main` tidak menahan push; berlaku juga di gerbang push.
- **Ditanya**: skrip Python satu baris atau heredoc yang membaca isi semua berkas tanpa menyaring nama. **Tidak lagi ditolak**: mencari nama mode tanpa izin dengan
  `grep`, `git grep`, atau `rg`. Dari 12.767 perintah di riwayat, tidak ada putusan yang berubah.
- **Izin sementara yang masih terbuka tampil di awal setiap sesi** beserta sisa waktunya. Berkas izin yang ditulis skrip tidak bisa dicegah, hanya terlihat.
- **`settings.json`** (laporan Sootea): larangan baca dan ubah rahasia berlaku juga di luar folder proyek; empat aturan `Write(..)` yang tidak berefek dibuang.
- **`stop_check.py` punya satu batas waktu untuk semua perintah** dan menghentikan program di dalam shell (laporan Spectrack: pernah lewat 320 detik).
- `worker-kuat.md` terbaca pembaca YAML, dan `cek_kit.py` memeriksa bentuk kepala berkas itu (laporan Sootea dan Pochi).
- Jalur ringkas: hasil dikomit sebelum review, dan review ulang hanya membaca temuan lama serta perbaikannya. Penghematannya belum diukur.
- Batas yang diketahui: skrip salin yang dijalankan lewat bentuk PowerShell tidak langsung (mis. nama berkas di variabel) masih lolos tanpa ditanya,
  begitu juga skrip Python pembaca semua berkas yang menyebut nama berkas lain di kodenya. Larangan pagar proyek
  tidak melihat isi heredoc untuk shell di tempat lain (mis. `docker exec -i app sh`). Penggabungan tiga cabang sekaligus hanya dinilai lewat komit asalnya.

## AgentForge 1.10.0 — 1 Januari 2027

Status: **diuji di repo kit saja, belum di proyek.** Belum diuji di Linux, macOS, dan Antigravity yang berjalan. Lingkup di-ACC User 1 Januari 2027.
Dasar banding: v1.9.1. Butuh Claude Code 2.1.314 atau lebih baru.

Dasarnya pilot satu aplikasi laundry kecil yang dibuat dua kali, dengan dan tanpa kit, lalu dinilai dua penilai yang tidak diberi tahu mana yang memakai kit. Dengan
kit 86 dan 85, tanpa kit 80 dan 84, tetapi biayanya $19,29 lawan $1,29 dan kedua penilai lebih memilih memakai yang tanpa kit.
Sisi kit lalu diulang dengan jalur ringkas di bawah: 89 dan 84 lawan 79 dan 77, kedua penilai memilih yang memakai kit, biayanya $9,04. Jadi biayanya turun sekitar
separuh, tetapi masih sekitar 7 kali yang tanpa kit. Dua percobaan hanya menunjukkan masalah besar, bukan ukuran manfaat kit secara umum.
Pilot ulang memakai draf 1.10.0, sebelum perbaikan terakhir pada prompt, dan aplikasinya belum dicoba di HP sungguhan.

- **Jalur ringkas untuk aplikasi kecil** (uji coba): `PROMPT_PROYEK_KECIL.txt` dan modul `jalur-ringkas.md` 52. Satu putaran pertanyaan, satu dokumen proyek, satu
  sprint tanpa kalender, satu review di akhir, lalu review untuk tiap perubahan berisiko sesudahnya. Pemasangan
  Essential Stack dilewati: alat yang sudah ada dipakai, yang belum ada disebut di laporan. Pagar, rahasia, ACC, dan gerbang push tidak berubah. Tidak berlaku untuk aplikasi yang dibuka ke internet, memproses
  pembayaran, atau menyimpan data sensitif; begitu ke sana, pindah ke jalur biasa dulu.
- **Aplikasi yang dijalankan di laptop pemakai** (modul yang sama, 53) baru selesai bila: nyala dengan klik dua kali, bawaannya hanya untuk laptop itu, cadangan
  otomatis (30 salinan terakhir, dan satu per hari selama 30 hari), pemulihannya sudah dicoba, dan ada petunjuk setengah halaman.
- **Angka laporan dicocokkan dengan hitungan tangan** sebelum review, memakai contoh yang memuat pembatalan dan uang kembali (`standar-rekayasa.md` 23B butir 9).
- **Memasang kit di proyek baru cukup satu perintah**: `banding_kit.py --pasang-baru`. Menolak bila sudah ada berkas kit di sana. Pagar terbukti langsung
  aktif di sesi Claude Code yang sama (dicoba sekali di Windows, 1 Januari 2027).
- **Git hook ditandai bisa dijalankan**: pemasangan dari Windows menghilangkan tanda itu, sehingga hook diam di Linux dan macOS. Komit dengan nama berkas juga
  menghilangkannya, jadi khusus tanda ini dikomit tanpa nama berkas. Uji git hook kini memeriksa komit terakhir, bukan indeks. Langkahnya ada di `KIT_UPDATE.md`.
- `templates/OPERATIONS.md` dan `KIT_UPDATE.md` dibetulkan menurut review akhir 1.9.1; uji pagar dianjurkan dijalankan sendirian (laporan Sootea).
  Panduan server juga menyebut layanan `Up (unhealthy)` dan tugas terjadwal yang berhenti (laporan Databeat).

## AgentForge 1.9.1 — 1 Januari 2027

Status: **diuji di repo kit saja, belum di proyek.** Belum diuji di Linux, macOS, dan Antigravity yang berjalan. Lingkup di-ACC User 1 Januari 2027.
Dasar banding: v1.9.0. Butuh Claude Code 2.1.314 atau lebih baru.

- **Pagar, celah 1.8.0 sampai 1.9.0 ditutup** (laporan Spectrack): di Windows, berkas di `tools/` yang bernama sama dengan modul Python yang tidak ada di sistem itu
  bisa ikut dijalankan pagar berkas, sehingga ubahan berkas aturan lolos tanpa ditanya. Berkas rahasia tetap tertolak. Uji lamanya memakai cara berhenti yang
  memang sudah ditahan, jadi celahnya tidak terlihat; kini diuji dengan sepuluh nama modul.
- **Halaman untuk User sesudah aplikasi live**: `templates/OPERATIONS.md` bagian 0 berisi cek rutin dengan angka normal dan batas bertindaknya, serta cek sesudah
  deploy (15 menit, 1 jam, besok paginya, minggu pertama). Bagian 7A berisi perawatan server bulanan. Ketik `tuntun aku cek sesudah deploy` atau
  `tuntun aku cek rutin`. Angka batasnya nilai awal, disesuaikan per aplikasi; belum dicoba di proyek.
  Sesuaikan saat menyalinnya (temuan review akhir, templatnya dibetulkan di versi berikutnya): di 6A pakai `docker ps -a`, dan "kosongkan disk" mengikuti 7A langkah 2;
  panel penyedia yang tidak menampilkan isi disk atau memori diganti `df -h` dan `free -m`; nomor bagian yang dirujuk dicocokkan, dan 6A ikut disalin bila belum ada.
- **Jalur prototipe**: dibuat di folder utama proyek, bukan di worktree; `.gitignore` memakai `/prototipe/`; pengecualiannya kini disebut di semua larangan Sprint 0.
- `KIT_UPDATE.md` mengingatkan `.gitignore` proyek memuat `*.p8` dan `*.mobileprovision`, lalu dicocokkan dengan `.gitignore` kit.

## AgentForge 1.9.0 — 1 Januari 2027

Status: **diuji di repo kit saja, belum di proyek.** Belum diuji di Linux, macOS, dan Antigravity yang berjalan. Lingkup di-ACC User 1 Januari 2027.
Dasar banding: v1.8.1. Butuh Claude Code 2.1.314 atau lebih baru.

- **Pagar, celah 1.8.1 ditutup** (laporan Databeat): `rg` yang memakai kata `--files` sebagai teks pencarian (`-e --files`, atau sesudah `--`) dikira hanya mendaftar
  nama, jadi isi berkas rahasia bisa terbaca. Kini ditolak seperti di 1.8.0. `args.pattern` hanya dikecualikan bila `args` berasal dari
  `args = ...parse_args()` atau parameter fungsi; bentuk lain seperti `args, _ = ...parse_known_args()` bisa ditolak bila skripnya memuat pola seperti `.*?`.
- **Larangan `pagar_proyek.py` kini benar-benar berlaku lewat variabel di Bash** (laporan Databeat). Di 1.8.1 hanya berlaku di PowerShell, walau catatan
  rilisnya menyebut keduanya; uji kitnya lulus karena kasusnya keliru, dan sudah dibetulkan.
- **Jalur prototipe** (uji coba): User mengetik "bikin contohnya dulu", agent membuat contoh berdata palsu di `prototipe/<nama>/` tanpa PRD, sprint, tes, atau
  review, juga saat Sprint 0. Foldernya tidak masuk Git. Tidak boleh dipakai umum, tersambung ke layanan asli, atau diimpor kode aplikasi; bila lanjut, kodenya ditulis ulang
  (modul `siklus-task-dan-prioritas.md` "7 rincian"). Buat di folder utama proyek, bukan di worktree: `git worktree remove` ikut menghapus isinya tanpa peringatan.
- **Masalah berulang dihitung**: entri `docs/LESSONS.md` yang masalahnya terjadi lagi diberi baris `Terulang` dan `Pemeriksa`. `tools/cek_kit.py` memberi peringatan bila
  pencegahnya belum berupa tes, skrip, atau hook. Push tidak ditahan, dan yang tidak dicatat tetap tidak terhitung.
- **Subagen Antigravity** memakai nama alat baca, tulis, dan ubah yang baru. Alat cari dan daftar berkas dilaporkan tidak berfungsi di subagen Antigravity CLI
  1.5.6 sampai 1.5.28, jadi prompt subagen baca-saja harus memuat jalur lengkap.
- **Pemindai rahasia**: kunci Supabase yang menempel ke huruf ikut tertangkap, misalnya sesudah `\n` di teks JSON (laporan Sootea).
  Akibatnya nama fungsi atau tes yang memuat `sb_secret_` lalu 16 huruf atau lebih juga ditahan; ganti namanya bila itu bukan kunci.

## AgentForge 1.8.1 — 31 Desember 2026

Status: **diuji di repo kit saja, belum di proyek.** Belum diuji di Linux, macOS, dan Antigravity yang berjalan. Lingkup di-ACC User 31 Desember 2026.
Dasar banding: v1.8.0. Butuh Claude Code 2.1.314 atau lebih baru.

- **Pagar Antigravity mengenali nama alat yang baru**: `read_file`, `write_file`, dan `edit_file`. Sebelumnya hanya nama lama yang dikenali, jadi ubahan
  berkas aturan, pagar, dan `.git/` lewat nama baru lolos tanpa ditanya; berkas rahasia tetap tertolak. Alat tulis tanpa nama berkas yang dikenali
  kini ditanyakan. Batasnya: subagen Antigravity buatan kit masih memakai nama lama, dan ini belum dicoba di Antigravity yang berjalan.
- **Daftar rahasia bertambah**: `*.p8` dan `*.mobileprovision` (kunci dan profil penandatanganan aplikasi Apple). Pemindai rahasia mengenali kunci
  rahasia Supabase (`sb_secret_`) dan token akun Supabase (`sbp_`); kunci publiknya tidak ikut ditahan.
- **Pagar, lebih sedikit salah tolak**: pola `.*?` diterima di skrip Python yang memakai `if __name__ == "__main__":`, kata `modules`, `args.pattern`, atau
  operator `^`; di kode Node satu baris atau heredoc yang isinya hanya membaca teks dan mencocokkan pola; dan `rg --files -g` yang hanya mendaftar
  nama ke layar. Batasnya: kode Node di luar bentuk itu, misalnya yang mendaftar folder, tetap ditolak; `rg --files -g` hanya di alat Bash.
- **Pagar, celah ditutup**: jalur yang dirakit dengan `Join-Path` langsung di perintah PowerShell kini dinilai, dan pola yang diambil lewat `getattr` atau
  sejenisnya ditolak. `pagar_proyek.py` ikut melihat isi variabel, jadi larangan proyek berlaku walau perintahnya ditulis lewat variabel (laporan Pochi).
  (Koreksi 1 Januari 2027: di 1.8.1 ini baru benar di PowerShell; di Bash sejak 1.9.0.)
  Batasnya: skrip Python yang memuat `getattr` di mana pun tidak mendapat pengecualian pola di atas. Penilaian kedua `pagar_proyek.py` tidak melihat isi
  heredoc data, dan di PowerShell spasi di isi variabel menjadi `_`; aturan proyek yang mencocokkan isi perintah perlu diuji ulang.
  Diuji pada 3.467 perintah nyata terhadap 1.8.0 (hampir semuanya Bash; perintah PowerShell hanya diuji dengan kasus buatan): dua berubah, keduanya teks catatan yang menyebut berkas `.p8`. Pada 7.860 jalur dan pola
  berkas nyata tidak ada yang berubah.
- **Pagar memuat pustaka bawaan Python lebih dulu daripada `tools/`** (laporan Spectrack dan Databeat): di 1.8.0, berkas `tools/` yang bernama sama dengan
  pustaka bawaan ikut dijalankan pagar, dan bila isinya menghentikan program, ubahan `AGENTS.md` lolos tanpa ditanya. Folder `tools/daftar_rahasia/`
  ikut dijaga karena Python mendahulukannya dari berkas bernama sama.
- **Izin sementara** tetap bertanya untuk skill dan subagen yang memuat `hooks`, `mcpServers`, `permissionMode`, atau `allowed-tools`.
- **Pembaruan proyek lebih hemat**: agent membaca yang berubah sejak versi kit proyek, bukan seluruh kit. Kode pagar dan ujinya tidak perlu dibaca; yang
  menjadi bukti adalah hasil ujinya. Kalimat pemicunya tidak berubah.
- **Dokumen aturan**: delapan pelajaran umum masuk `PITFALLS.md` (P-024 sampai P-031). Uji urutan hook pindah utuh ke `keamanan-agent-dan-konteks.md` 47 C
  butir 8; paritas kunci platform butir 2-3 kini hanya di inti 19C; langkah "jelaskan penyebab" kembali di inti 24.

## AgentForge 1.8.0 — 31 Desember 2026

Status: **uji calon rilis lulus di Databeat (29 Desember 2026, 2c2747c; lanjutan 84e3442).** Sesudahnya izin sementara dibetulkan
(panduan, pesan, dan `tutup` yang kini menerima nama folder) dan pagar perintah diubah dari laporan Databeat, Spectrack, dan Sootea; dua ubahan pagar
itu diuji di repo kit saja, belum di proyek. Izin sementara dicoba User di repo kit (31 Desember 2026). Belum diuji di Linux dan macOS. Lingkup di-ACC User 28 Desember 2026. Dasar banding: v1.7.4. Butuh Claude Code 2.1.314 atau lebih baru.

- **Pagar, lebih sedikit salah tolak**: teks tebal Markdown di heredoc Python/Node (mis. judul yang diakhiri tanda kurung dan titik) tidak lagi
  dibaca sebagai pola berkas rahasia (laporan Databeat). Pola yang benar-benar dipakai membuka atau mendaftar berkas tetap ditolak.
  Batasnya: sebagian teks masih ditolak, antara lain yang memuat perintah `python` atau `node` di dalam backtick, kata `xargs`, atau sel
  tabel yang diawali kata seperti itu, dan `".**"` yang berdiri sendiri sebagai teks; tulis lewat alat Write.
  Pola `.*?` di `re.findall(..)` dan sejenisnya juga tidak lagi ditolak saat skrip Python mendaftar berkas biasa, misalnya `glob.glob("dist/*.html")`
  (laporan Spectrack dan Sootea). Batasnya: masih ditolak bila skripnya juga memakai operator
  `^`, atribut `.pattern`, kata `modules`, atau garis bawah ganda (termasuk `if __name__ == "__main__":`), dan pola yang sama di Node.
- **Pagar, pencarian di berkas rahasia**: `grep`, `rg`, `findstr`, dan `Select-String` yang sasarannya berkas rahasia ditolak di mana pun letak
  polanya, juga lewat pemilih berkas (`rg -g`, `--include`) dan `xargs -a` (laporan Databeat). Opsi gabungan `xargs` seperti `-0n 1` dibaca benar
  (laporan Spectrack). Pemilih yang luas di `grep --include`, misalnya `.env*`, ditanyakan. Diuji pada 4.000 perintah nyata, hampir semuanya Bash: tidak
  ada penolakan atau pertanyaan baru. Batasnya: `rg --files -g '.env*'` ikut ditolak walau hanya mendaftar nama; pakai `ls`.
- **Izin sementara berbatas waktu** (`tools/izin_pagar.py`, permintaan User 29 Desember 2026): User yang mau tidur, rapat, atau di jalan membuka
  izin paling lama 12 jam di terminal sendiri, untuk satu folder kerja di luar cabang utama. Selama itu ubahan `AGENTS.md`, `CLAUDE.md`, modul,
  skill, subagen, prompt, dan alat cek lewat alat Edit/Write tidak ditanyakan; `status` menampilkan yang berubah. Rahasia, push, hapus paksa,
  settings, git hook, pemindai rahasia, dan pagar yang sedang dipakai sesi agent tetap dijaga. Hook folder itu ikut terbuka bila sesinya
  berjalan dari folder lain. Batasnya: pertanyaan dari Claude Code sendiri (mode izin sesi)
  tidak ikut hilang, dan pagar membaca teks perintah, jadi larangan agent membuka izin sendiri tidak kebal penyamaran (19C butir 9).
- **Aturan yang dibaca setiap sesi dipangkas sekitar 6 KB** (ACC User 29 Desember 2026): kalimat yang berulang di `AGENTS.md`, dua berkas `inti-*`, dan
  `CLAUDE.md` digabung. Daftar ACC (11), aturan database (16), rahasia (19C butir 1-9), konten luar (19F), dan Git (34-36) tidak diubah. Rincian alat
  uji serang (19B) dan paritas kunci platform (19C) pindah utuh ke modul `keamanan-agent-dan-konteks.md` dan `bootstrap-dan-kit.md`; kewajiban
  pokoknya tetap di inti. Batasnya: kedua rincian itu tidak lagi terbaca otomatis di setiap sesi.
- **Pagar, isi variabel dinilai seperti ditulis langsung** (laporan Spectrack): jalur berkas rahasia, berkas pagar, dan opsi Git destruktif yang
  dirakit lewat variabel folder kini ditolak, di Bash dan PowerShell. Bacaan ini hanya menambah penolakan. Diuji pada 4.000 perintah nyata:
  tidak ada penolakan atau pertanyaan baru. Jalur dari `Join-Path` yang disimpan ke variabel ikut dibaca (laporan Databeat). Batasnya:
  penyamaran yang jarang tetap bisa lolos (19C butir 9).
- **Pesan pagar**: alasan kit tetap tampil walau `pagar_proyek.py` habis waktu atau galat; `tambah` yang bukan list ditolak dengan pesan jelas
  (dulu berupa objek diabaikan diam-diam); contoh push memakai nama cabang netral; saran hapus menyebut kapan ACC User perlu. `test_guards.py`
  membedakan perintah yang tuntas diperiksa dari yang ditahan tenggat.
- **Skill `/peta-bisnis` dan templat `docs/ATURAN_BISNIS.md` (uji coba)**: mengumpulkan aturan soal uang, hak akses, batas paket, nasib data, dan
  angka di layar yang benar-benar berjalan di kode, mencocokkannya dengan keputusan lama User, lalu menunjukkan yang bertentangan. Tidak
  mengubah proyek. Dicoba di Databeat untuk satu bagian (batas paket): 17 aturan, dua temuan baru. Batasnya: baru satu proyek, satu bagian.
- **Playbook, tampil di jawaban AI** (R.3.3 butir 9, R.3.6 butir 18): jawaban di kalimat pertama, pengalaman langsung, dan pengaturan "Search
  generative AI" di Search Console. Anjuran `llms.txt` untuk pencarian dicabut karena Google tidak memakainya. Batasnya: nama menu bisa berubah.
- **Panduan PWA dan toko aplikasi** (`templates/PWA_DAN_TOKO.md`, dibaca dari folder kit): memilih bentuk, mode luring yang aman, syarat Google
  Play dan App Store, dan bagian yang dikerjakan User. Syaratnya dicek ke situs resmi 29 Desember 2026 dan bisa berubah. Batasnya: belum ada
  proyek kit yang sudah rilis ke toko.
- **Panduan pembaruan**: penghapusan skill lama ditulis sebagai langkah User karena pagar menolaknya; uji pesan penolakan yang gagal karena
  pesan proyek dijelaskan (terjadi di Databeat dan Spectrack); `TASKS.md` disalin utuh ke arsip sebelum diringkas; beda akhir baris CR/LF tidak
  dihitung sebagai beda isi arsip.
- `bukti_review.py` menulis exit code di baris kedua, tepat di bawah perintahnya.

## AgentForge 1.7.4 — 28 Desember 2026

Status: **uji calon rilis lulus di Pochi (28 Desember 2026, b485b88).** Sesudahnya hanya kalimat panduan yang dibetulkan. Isi di-ACC User 28 Desember 2026. Dasar banding: v1.7.3. Butuh Claude Code 2.1.314 atau lebih baru.

- **Arsip selalu di luar repo, daftar isinya di repo** (`dokumentasi-dan-laporan.md` 29 E): dokumen lama disimpan di `<repo>-workspace/arsip/dokumen/`.
  Repo cukup memuat `docs/ARSIP.md`: isi tiap dokumen, kapan dibaca, nama berkas, jalur lama, dan komit Git yang isinya sama, untuk mengambilnya
  bila workspace hilang. Sebelumnya aturan 1.7.1 membolehkan `docs/arsip/` tetap di repo bila dirujuk kode atau tes, sehingga komentar kode
  saja cukup jadi alasan (terjadi di Databeat: 32 berkas).
- `cek_kit.py` memperingatkan bila `docs/arsip/` masih berisi atau dokumen arsip belum tercatat. Batasnya: yang dicek hanya nama berkas atau
  foldernya, bukan benar tidaknya keterangan isinya; tanpa workspace (CI) pemeriksaan kedua dilewati.
- **Larangan proyek ikut tampil saat kit sudah menolak** (temuan dan tambalan Pochi, diminta User): sebelumnya `pagar_proyek.py` dilewati bila kit
  menolak, jadi agent hanya melihat saran `Boleh:` dari kit walau proyek melarangnya. Putusan tidak berubah: penolakan kit tetap tidak bisa
  dibatalkan proyek. Batasnya: bila keduanya memuat `Boleh:`, saran kit tampil lebih dulu. Perintah yang ditolak menyalakan satu proses
  lagi di proyek yang punya pagar tambahan.

## AgentForge 1.7.3 — 27 Desember 2026

Status: **Uji calon rilis lulus di Pochi (27 Desember 2026, 1397e82, lalu susulan 104e505).** Sesudah susulan hanya catatan kecilnya yang dibetulkan
(pindah ke akar `/`, pesan G3, dua kalimat dokumen) dan satu aturan ditambah (AgentForge menang atas aturan proyek). Dipasang pertama di Pochi (28 Desember 2026). CI GitHub tidak berjalan (batas menit Actions), jadi belum diuji di Linux. Isi di-ACC User 26 dan 27 Desember 2026. Dasar banding: v1.7.2. Butuh Claude Code 2.1.314 atau lebih baru.
Dasarnya: audit pemakaian aturan, alat, dan skill di Pochi, Databeat, dan Spectrack, dan 132 pertanyaan agent ke User (53 di antaranya
sebenarnya bisa diputuskan agent). Daftar ACC `AGENTS.md` 11 tidak berkurang.

- **Lebih cepat**:
  - Tes penuh lama tetap sah bila sesudahnya hanya berubah tes, CI, atau berkas kit, asal tes yang berubah dan uji kit hijau di ujung cabang.
    Gabung maju lurus tidak dites ulang (`git-dan-push.md` 36B). `cek_gerbang_push.py` memeriksanya dan menyebut bukti yang kurang.
    Yang dihitung hanya penjalan tes tanpa penyaring; lint atau tes yang disaring (`-k`, `--ignore`) tidak.
    Berkas tes dikenali dari namanya: `tests/` di akar, `test_*.py`, serta `*.test.*` dan `*.spec.*` untuk
    JavaScript/TypeScript. Nama lain, misalnya `*.e2e.ts`, tetap butuh tes penuh.
  - Hook Stop melewati `tools/perintah-cek` bila isi proyek sama persis dengan cek hijau terakhir. Cek merah selalu diulang.
  - Review ulang sesudah perbaikan wajib hanya untuk login/izin akses, pagar, penghapusan data, uang, dan angka yang dilihat pengguna.
    Perbaikan lain ikut review seluruh cabang sebelum push.
  - Perubahan angka yang dilihat pengguna direview sebelum tes penuh. Sebagai gantinya, menyunting berkas panas tidak lagi otomatis HIGH.
  - Sesudah sebab bug ditemukan, pola yang sama dicari di seluruh repo sebelum tes penuh (bagian 25).
  - `test_guards.py` memakai mode cepat: kasus massal dinilai proses Python tetap lewat fungsi pagar yang sama, tanpa menyalakan proses baru per kasus.
    Jumlah kasus sama; contoh tiap jenis dan semua kasus konfigurasi tetap lewat peluncur asli. Terukur di laptop yang sama, berurutan: 16 menit menjadi
    2,5 menit, dan putusan 3.276 kasusnya sama. `--penuh` = cara lama, dipakai CI kit dan sebelum rilis kit.
  - Subagen tanpa batas angka, baris `Delegasi:` di rencana task M ke atas, dan jalur ringan baca-saja untuk `pencari`.
- **Lebih sedikit bertanya**: `AGENTS.md` 11 memuat contoh nyata yang tidak butuh ACC. Biaya dianggap Rp0. Membaca web publik bebas; ACC tetap
  untuk mengirim data proyek, login, dan layanan berbiaya. Kata "push" untuk cabang rilis berlaku juga untuk satu tag versinya, sesudah
  PR di-merge dan isi default branch terbukti sama dengan yang diuji. Paket di folder proyek mengikuti bagian 14 dan 46D; 14B hanya untuk
  skill, plugin, MCP, dan alat global.
- **AgentForge menang atas aturan proyek** (ACC User 27 Des 2026): bila keduanya bentrok, juga bila aturan proyek lebih ketat, AgentForge yang berlaku; aturan proyek yang
  tidak disebut AgentForge tetap berlaku. Sebelumnya aturan proyek yang lebih ketat dipertahankan. Risikonya, syarat tambahan yang sengaja dibuat
  proyek ikut kalah; karena itu yang bentrok ditunjukkan dulu ke User (`KIT_UPDATE.md` 1.7.3 butir 2). Daftar ACC dan `pagar_proyek.py` tidak berubah.
- **Aturan disederhanakan**:
  - Laporan ke User adalah teks biasa: hasil, bukti, satu langkah atau satu pertanyaan di akhir. Blok kode hanya untuk teks yang disalin.
    Bagian 40 berisi 5 baris gaya jawaban.
  - WAJIB dibaca hanya untuk push, kode berisiko (login, data, uang, database, unggahan, dependensi), dan tampilan. Modul lain dibuka bila
    ragu; poin pentingnya ada di definisi worker.
  - Ditolak pagar: bila pesannya menyebut bentuk aman, agent memakai bentuk itu tanpa bertanya; bila tidak, berhenti dan lapor (19F butir 4,
    disamakan dengan `HANDOVER_PROTOCOL.md` 4.4).
  - Skill `/tutup-sesi` dihapus (tidak pernah dipakai). Gantinya satu daftar syarat aman `/clear` di `HANDOVER_PROTOCOL.md` 2.5.
  - Skema database slot tes yang sudah ada boleh diubah tanpa ACC, selama bukan di server produksi; membuat database baru tetap keputusan User.
  - Tag rilis repo kit dibuat sesudah PR di-merge, bukan sebelumnya (`KIT_UPDATE.md` bagian 4).
  - Dihapus: batas satu reviewer, reviewer wajib membaca HANDOVER, batas 20 langkah alat, dan pengulangan durasi sprint di 8 tempat.
  - Status Ponytail, I Have ADHD, dan Anti-Slop di `ESSENTIAL_STACK.md` dibetulkan sesuai kenyataan. `antislop-ui` dipanggil sebelum membuat
    atau merombak tampilan, `owasp-security` saat menyentuh login, input, atau API.
  - `specialist-security` tidak lagi punya shell; agent utama yang menjalankan pindai rahasia dan audit dependensi. `/review-independen` menjadi
    3 langkah. `kandidat_pelajaran.py` dihapus karena tidak pernah dipakai.
- **Pagar**:
  - Pesan penolakan menyebut "Boleh: ..." bila ada bentuk aman. "Berhenti dan lapor" hanya untuk larangan mutlak atau wewenang User.
  - Tidak lagi salah ditolak: ekor `2>&1` dan `2>/dev/null` (misalnya `rm -rf dist 2>/dev/null`); properti `$_.Key` di PowerShell; menghitung atau
    melihat nama isi folder rahasia tanpa membukanya; kata TMP di pesan commit atau pola pencarian; menghapus isi `TMP=/tmp/x`;
    `rm -rf "$D"` sesudah `D=$(mktemp -d)`, hanya bentuk persis itu karena bila `mktemp` gagal variabelnya kosong; ekor `&>/dev/null`, `2>&-`, dan `2>logs/...`; membaca `core.hooksPath`; `Remove-Item -Recurse -Force $env:TEMP\uji`;
    `sed -i` pada berkas di `logs/` yang hanya menyebut nama pagar di teksnya.
  - Kini ditolak atau ditanya: hapus paksa lewat variabel folder sementara yang diisi ulang, juga bila namanya dirakit atau nilai bawaannya bukan
    `/tmp`; mengosongkan seluruh folder sementara (`"$TMPDIR"/*`, `rm -r -fo $env:TEMP`); `$TEMP` tanpa `env:` di PowerShell; pencarian yang menyasar sebagian nama folder rahasia; `git add` folder induk yang tersamar;
    unduhan yang dijalankan Python.
  - Menghapus folder `build`, `dist`, `coverage`, atau `venv` di luar proyek kini ditanya, karena bisa berisi pekerjaan asli. Folder yang selalu bisa
    dibuat ulang (`node_modules`, `.next`, `__pycache__`, dan sejenisnya) dan worktree proyek itu sendiri (`<proyek>-workspace/worktree/`) tetap lolos.
  - Batas: `$_.Key` masih ditolak bila menempel (`@{Nama=$_.Key}`) atau perintahnya juga menyebut `docker`, `ssh`, atau shell lain. Beri spasi atau
    pecah perintahnya. `(cd ../lain && ...); rm -rf dist` ditanya karena pagar tidak melacak subshell. Folder artefak di luar proyek masih lolos bila
    jalurnya berasal dari variabel yang tidak dikenal, menghapus seluruh folder sementara dengan `Remove-Item $env:TEMP -Recurse` (tanpa `-Force`) atau
    `rm -rf "$TMPDIR"` juga masih lolos, dan sebagian bentuk unduhan yang dijalankan Python juga masih lolos.
  - `test_guards.py --help` dan argumen yang tidak dikenal mencetak cara pakai, tidak lagi menjalankan semua uji (laporan Databeat).
  - Gerbang push (G3): bukti lama yang tidak sah lagi diabaikan bila di ujung cabang sudah hijau perintah yang sama, atau semua perintah di
    `Perintah regresi:`. Suite terdaftar yang tidak ada buktinya sama sekali tetap hanya diingatkan (PERHATIKAN), tidak menggagalkan. Bukti tes
    sebagian tidak cukup sendirian. Bila tes penuh proyek memang memakai penyaring, tulis perintahnya persis di `Perintah regresi:` `docs/PROJECT.md`.
- **Pengingat**: sesudah percakapan diringkas otomatis, hook `ingat_clear.py` mengingatkan agent menawarkan `/clear`. `cek_kit.py` memperingatkan
  bila HANDOVER di atas 20.000 byte atau TASKS di atas 150.000 byte.
- **Tampilan** (ACC User 27 Des 2026; dasarnya riset di tiga proyek: aturan tampilan dibuka di 3 dari 14 pekerjaan, waktu muat tidak punya batas di
  satu proyek pun):
  - Hook `ingat_tampilan.py` mengingatkan sekali per sesi saat berkas tampilan pertama kali diubah. Tidak menolak dan tidak bertanya. Hanya di
    Claude Code; di Antigravity yang berlaku indeks `AGENTS.md`.
  - Aturan penuh (modul, `DESIGN_SYSTEM.md`, skill, foto tiga ukuran) hanya untuk halaman, komponen, gaya baru, atau perombakan. Ubahan kecil cukup cek singkat.
  - Playbook D.7.5 memuat 11 pola animasi kecil sebagai menu pilihan, dan D.7.7 (baru) memuat batas serta cara mengukur waktu muat.
  - `DESIGN_SYSTEM.md` 5E tidak lagi bertentangan dengan playbook soal kurva gerak.
- **Push**: kalimat dokumen yang usang menahan push hanya bila bisa membuat orang salah bertindak (perintah, keamanan, data, status rilis, cara memakai
  fitur); sisanya menjadi satu task. Risikonya, kalimat usang yang ringan bisa bertahan lebih lama. Sebelum push, agent juga memeriksa bug yang lolos atau terulang
  tanpa entri `LESSONS.md`.
- **Alat**: `cek_gerbang_push.py` menerima `Dokumen yang dibaca kode: Tidak berlaku: <alasan>` (laporan Sootea). `banding_kit.py` menandai berkas
  yang dihapus kit. `cek_kit.py` hanya memperingatkan soal `tools/perintah-cek` selama proyek belum punya kode.
- **Aturan diperjelas** (laporan uji Pochi): arti "angka yang dilihat pengguna" (nilainya bisa berubah, bukan formatnya); ukuran foto layar proyek
  ditulis di `DESIGN_SYSTEM.md`, baris `Ukuran foto:`; waktu buka aplikasi berlogin dicatat dua angka; `pagar_proyek.py` boleh menulis `Boleh:`.
- **Baru**:
  - Templat pertanyaan calon klien UMKM di `templates/usaha/` (11 jenis usaha, mulai dari `INDEKS.md`).
  - Templat struktur folder kode di `templates/STRUKTUR_FOLDER.md`: pohon untuk Next.js, Vite + React, Astro, Python, Laravel, Tauri, Expo,
    Supabase, dan tampilan + server dalam satu repo. Proyek baru memilihnya sesudah teknologi diputuskan dan tidak lagi dibuatkan `src/` dan
    `tests/` kosong. Proyek berjalan tidak dirombak. Generator proyek dijalankan di folder sementara karena bisa menghapus berkas kit.
- **Rilis kit**: calon rilis diuji satu proyek bergantian; perubahan pagar dikumpulkan paling sering sebulan sekali (`KIT_UPDATE.md` bagian 4).

---

## AgentForge 1.7.2 — 26 Desember 2026

Status: **Uji cabang lulus (26 Desember 2026); diterima User lewat merge PR rilis ini.** Pochi, Databeat, dan Spectrack menguji 5dc3f82. Perbaikan
kecil pagar dari laporan Pochi dan Spectrack diuji ulang Databeat di 42ac6dc; sesudah itu hanya teks dan satu pengetatan `$TEMP` dari review penutup. Isi di-ACC User 26 Desember 2026.
Dasar banding: v1.7.1. Butuh Claude Code 2.1.314 atau lebih baru.

- **CI hanya di Pull Request**: CI repo kit dan templat `templates/ci/` tidak lagi berjalan di setiap push, merge, dan tag, supaya menit GitHub
  Actions repo privat tidak habis untuk menguji komit yang sama dua kali. Tombol "Run workflow" tetap ada. Modul `siklus-hidup-proyek.md` 50 C.1
  dan Playbook AP.3 disesuaikan. Repo publik atau proyek tim boleh menambah pemicu push.
- **Pagar, dilonggarkan** (perintah harian yang selama ini salah ditolak atau ditanya):
  - Hasil `curl` yang dibaca kode Python/Node tetap (`python -c`, `node -e`) yang hanya mengolah teks. Kode yang datang dari unduhannya tetap ditolak.
  - Variabel yang diisi teks tetap sekali di perintah yang sama (`S=/tmp/uji; rm -rf "$S/lama"`) dinilai seperti jalurnya ditulis langsung.
  - Contoh perintah hapus dan pola teks di dalam heredoc Python yang tidak menjalankan perintah; `>` di dalam pesan commit atau merge.
  - Nama dan riwayat berkas rahasia tanpa isinya: `Get-ChildItem`, `Test-Path`, `git log --oneline`, `git diff --stat`. `git log -p` tetap ditolak.
  - `Remove-Item -Recurse -Force` pada artefak build di dalam proyek (`dist`, `node_modules`), sama dengan `rm -rf dist` di Bash. `-WhatIf` lolos.
    Di Bash, `rm -rf` pada `__pycache__` di folder pagar, pada subfolder Temp (jalur penuh atau `"$TEMP/uji"`), dan pada isi folder artefak
    (`node_modules/.cache`, `.next/cache`) juga lolos, begitu pula `find ... -delete` di sana. `$TEMP` yang diisi ulang di perintah yang sama tidak dipercaya.
  - `grep -rn --include=*.md`, `git grep` dengan pola wajar, `git add` di dalam perulangan dengan nama berkas yang ditulis langsung, dan perulangan
    yang hanya menghapus salinan `.bak` berkas aturan.
- **Pagar, celah ditutup**: hapus lebar lewat perulangan, pipa, blok, atau sasaran yang dihitung perintah lain; berkas aturan atau pagar yang
  dihapus lewat perulangan dengan daftar yang terlihat di perintahnya; push polos sesudah pindah cabang di dalam `if` atau sesudah `||`; push di dalam hashtable dan `trap`
  PowerShell; `npm publish` yang dry-run-nya sebenarnya tidak aktif; `gh repo create --push`; folder proyek yang dipindah atau dihapus dari Python;
  alat Grep dengan folder induk dan glob ke folder rahasia; nama rahasia yang dipilih lewat pola lalu dibuka.
- **Pagar, batas yang tersisa** (langka atau terpulihkan lewat git, sengaja tidak dikejar): batas 1.7.1 yang tidak disebut di atas tetap berlaku.
  Daftar nama dan skrip yang dibaca dari berkas lain atau disusun perintah lain tidak terlihat pagar. Cara tidak lazim menjalankan isi unduhan
  atau menambah semua berkas ke Git juga belum semuanya dikenali; periksa `git status` sebelum komit. Hapus paksa folder bernama artefak (`build`, `coverage`) lolos walau isinya
  kode sumber, sama dengan `rm -rf` di Bash. Pencarian teks dan penyaring nama berupa kata biasa di PowerShell yang tidak menyebut berkas rahasianya tidak selalu ditahan. Push polos sesudah
  pindah cabang di dalam `if` ditolak walau cabangnya dipindah lagi sesudahnya; tulis cabang tujuannya. `rm src -r -fo` di PowerShell ditolak, bukan ditanya.
- **Pagar, masih ditolak walau aman** (laporan Pochi dan Spectrack; pakai cara di dalam kurung):
  - perintah PowerShell yang dititipkan lewat alat Bash (pakai alat PowerShell);
  - folder `target` Rust (`cargo clean`), dan hapus paksa subfolder Temp di PowerShell (alat Bash);
  - artefak di PowerShell yang jalurnya memuat `@`, diakhiri komentar, atau dihapus lewat perulangan atau pipa (tulis jalurnya satu per satu);
  - pola `git grep` dengan garis miring sebelum `.*` (alat Grep);
  - `git add "docs/$f"` di perulangan (tulis jalur lengkapnya di daftar, lalu `git add "$f"`).
- **Aturan, uji coba**: jalur cepat task LOW (`siklus-task-dan-prioritas.md` 7 rincian, ditunjuk `AGENTS.md` 7). Perubahan satu tempat yang
  penyebabnya terlihat dan terbukti dengan satu cek tidak perlu rencana, modul tambahan (kecuali modul `proyek-*` yang diwajibkan proyek), skill, subagen,
  atau baris baru di `TASKS.md`. Tidak berlaku untuk perhitungan, pencatatan, dan angka harga atau tarif, login, data, keamanan, dan fungsi yang dipakai di banyak tempat. Diuji pada tiga bug lama Pochi yang menipu: ketiganya ditolak dari jalur cepat dengan
  alasan yang tepat. Penghematannya belum terukur.
- **Alat**:
  - `jalankan_regresi.py` menolak `git push`, juga lewat shell atau pembungkus (laporan Databeat). Sebelumnya push ke cabang kerja di balik alat
    ini berjalan tanpa dialog izin. Batas: skrip yang mem-push dari dalam berkasnya dan pembungkus yang tidak
    lazim tidak dikenali.
  - `cek_gerbang_push.py`: G3 dan G9 menyebut entri `Dokumen yang dibaca kode:` yang terbaca, dan memberi catatan bila labelnya ada tetapi tidak
    ada entri yang terbaca. Baris baru `Perintah regresi:` di `docs/PROJECT.md` (boleh tidak ada): G3 mengingatkan bila perintah itu tidak ada
    buktinya, misalnya hanya tes sebagian yang dijalankan (laporan Databeat). Tidak menggagalkan gerbang.
  - `cek_kit.py`: `ditunda sampai <syarat>` dikenali juga di tabel berkolom lebih dari dua dan pada label `Hook Git kit` (laporan Spectrack).

---

## AgentForge 1.7.1 — 24 Desember 2026

Status: **Uji cabang lulus (25 Desember 2026); diterima User lewat merge PR rilis ini.** Pochi, Databeat, dan Spectrack menguji 0eb04d4. Dari
laporan mereka sesudahnya: push di dalam `try`/`catch` satu baris tidak lagi salah ditolak, subfolder artefak build tidak lagi ditanya, satu uji
waktu tidak lagi salah dihitung gagal, dan teks. Uji ulang Pochi (c57d0db) dan Spectrack (c57d0db, 5cb858e) juga lulus; rinciannya ditulis di deskripsi PR. Isi di-ACC User 24 Desember 2026.
Dasar banding: v1.7.0. Butuh Claude Code 2.1.314 atau lebih baru.

- **Pagar, celah ditutup**:
  - Perintah yang hasilnya disimpan ke variabel PowerShell (juga `return`, pemanggilan dengan titik, dan di dalam blok
    `try`/`if`/`foreach`) kini dinilai seperti perintah biasa.
    Sebelumnya push ke default branch, push paksa, dan reset keras lolos dalam bentuk itu.
  - Folder rahasia milik proyek (`POLA_FOLDER_RAHASIA`) terlindung juga bila yang disebut hanya foldernya, di shell maupun alat Grep.
  - Skrip pagar yang kosong atau terpotong, dan `pagar_proyek.py` yang kosong, menahan perintah. Berlaku juga di adapter Antigravity dan di
    `jalankan_regresi.py`.
  - Kini DITANYA: hapus folder rekursif tanpa paksa di PowerShell dan Bash, juga lewat pipa, blok, daftar
    koma, dan perulangan, dan dari Node lewat fungsi yang tidak sinkron, bila sasarannya folder
    proyek, induknya, workspace, folder rumah, atau folder pagar; berkas aturan/pagar yang dihapus atau ditimpa lewat perulangan atau pipa; program penampil dan
    mode baca berkas terabaikan di `git grep`; umur riwayat pemulihan yang dipendekkan lewat `git config`;
    `yarn publish` walau diberi `--dry-run` (yarn 1 mengabaikannya; `yarn npm publish` tidak).
  - Kini DITANYA juga: hapus folder paksa di PowerShell lewat alias atau opsi singkat (`rm -Recurse -Force src`), kecuali folder sementara,
    artefak build, dan isi folder artefak di dalam proyek. Bentuk `Remove-Item -Recurse -Force` tetap selalu ditolak.
  - Kini DITOLAK: `node -pe`/`--print` yang mencetak seluruh environment, sama dengan `node -p`.
- **Pagar, dilonggarkan**: uji coba `npm publish` dengan `--dry-run=true`, dan pola `re` berawalan `id_` bila berkas yang dibuka bernama tetap dan
  kodenya hanya memakai modul teks biasa.
- **Batas** (langka atau terpulihkan lewat git, sengaja tidak dikejar): pola `re` yang memilih nama kunci atau sandi lewat bentuk
  yang tidak lazim; fungsi hapus yang diganti nama; penghapusan isi folder berkas demi berkas dari Python; pengemasan ulang objek Git; subfolder di dalam
  workspace; nama berkas pagar atau folder lebar yang datang dari berkas lain atau variabel yang diisi lebih dulu; folder INDUK dari folder rahasia
  proyek; perintah yang baru dirakit saat berjalan; berkas pagar yang ditimpa lewat bentuk salinan yang tidak lazim,
  atau yang ditimpa maupun dihapus lewat perulangan `while` yang masukannya bukan pipa; push di dalam susunan PowerShell yang tidak lazim (hook `pre-push` dan proteksi cabang, bila terpasang,
  tetap menahannya); perulangan atau pipa atas semua subfolder yang mengolah dulu nama variabelnya, atau yang syaratnya tidak benar-benar
  menyaring folder yang dihapus; hapus folder yang sasarannya dihitung perintah lain, termasuk nama dari `Get-ChildItem` atas folder biasa; isi folder bernama artefak di luar proyek bila perintahnya pindah folder dulu. Folder rahasia proyek yang namanya satu kata biasa bisa ikut menolak
  argumen bernama sama. `Get-ChildItem`, `Test-Path`, dan riwayat `git log` yang menyebut folder rahasia ikut ditolak walau tidak membuka isinya;
  pakai `ls` atau `git ls-files`. Isi berkas skrip pagar yang dipotong hanya dikenali bila
  bagian akhirnya hilang; `pagar_proyek.py` hanya diperiksa tidak kosong dan masih bisa dijalankan. Peluncurnya sendiri (`run_hook.sh`, `guard_antigravity.py`) tidak terjaga bila dikosongkan. Berkas `guard_bash.py`/`guard_files.py` yang HILANG ditahan `run_hook.sh`, tetapi
  `pagar_proyek.py` yang hilang tidak bisa dibedakan dari proyek yang memang tidak memakainya.
- **Alat**:
  - `pindai_rahasia.py`: teks yang meniru penanda komit, atau pemisah baris tidak biasa di isi berkas, tidak lagi menyembunyikan sisa baris dari
    pemindaian. Berlaku juga di pre-commit. Berkas yang dianggap biner oleh Git (termasuk teks UTF-16 dari PowerShell 5.1) disebut namanya, karena
    isinya tidak bisa dipindai. Uji mandiri baru: `--uji`.
  - `jalankan_regresi.py`: pola nama berkas dan daftar berkas di argumen tidak lagi dikembangkan diam-diam oleh program Git Bash di Windows, dan yang
    dinilai pagar sama dengan yang dijalankan. `--keluar` tidak menimpa berkas yang bukan bukti buatan alat ini, termasuk di `logs/`.
  - `cek_gerbang_push.py`: G3 hanya menganggap `.md` di akar repo dan `docs/` sebagai dokumen biasa, dan membaca `Dokumen yang dibaca kode:`. G9
    menerima review untuk SHA sebelumnya bila sesudahnya hanya dokumen biasa di luar `docs/standards/`; SHA itu dibaca dari baris lingkup
    hasil review. Entri daftar yang tidak cocok berkas mana pun membuat gerbang GAGAL, bukan diabaikan.
  - `banding_kit.py`: nilai mirip token atau sandi di entri izin yang dicetak kini disamarkan, juga di luar URL. Sandi yang ditulis tanpa nama
    (`mysql -psandi`) tidak dikenali.
  - `cek_kit.py`: mengenali `ditunda sampai <syarat>`, dan mengingatkan bila aplikasi pribadi selesai Go Live tetapi README belum LIVE.
- **Aturan** (ACC User 24 Desember 2026):
  - Aplikasi pribadi dianggap LIVE sejak dipakai dengan data asli; sesudah LIVE permintaan kecil masuk siklus `maint/YYYY-MM`, bukan sprint baru.
  - CI dan hook Git boleh `ditunda sampai <syarat>` di `docs/PROJECT.md`.
  - `.md` yang dibaca aplikasi atau tes didaftarkan di `Dokumen yang dibaca kode:` dan mewajibkan tes ulang. Komit `.md` biasa sesudah review tidak
    lagi mewajibkan review ulang (G9).
  - `docs/arsip/` lama boleh tetap bila dirujuk kode, tes, atau tampilan. `AGENTS.md` 19C menyebut `.htpasswd*` dan `*kredensial*`, yang sudah dijaga
    pagar sejak 1.7.0.
- **Panduan**: `CARA_PAKAI.md` "Pagar menahan semua perintah" (langkah PowerShell untuk User). Playbook P.2 dan AF menyebut task HIGH/CRITICAL selalu di
  task branch. Koreksi `KIT_UPDATE.md` 1.7.0 butir 9: bit executable bisa hilang saat komit ber-pathspec di Windows, dan `run_hook.sh` tidak membutuhkannya.
- **Templat CI**: `templates/ci/node.yml` (Node.js/Next.js), contoh database tes PostgreSQL di Python dan Node, cache Rust di Tauri. Belum pernah
  dijalankan di GitHub.
- **RESOURCES**: RustXNG dicatat sebagai "pantau", tidak dipasang.

---

## AgentForge 1.7.0 — 24 Desember 2026

Status: **Uji cabang lulus (24 Desember 2026); diterima User lewat merge PR rilis ini.** Pochi, Databeat, dan Spectrack menguji
266e709. Sesudahnya, dari review akhir: contoh nama rahasia baru, pengecualian keluaran `pagar_proyek*`, dan pola `git grep` tidak lagi
melonggarkan yang ditolak 1.6.0; dua pengetatan kecil di pagar (`tools/jalankan_regresi.py` terlindung, `git reflog drop` ditanya); dan
teks. Hasil uji ulang sesudah 266e709 ditulis di deskripsi PR. Dasar banding: v1.6.0. Keputusan di bawah di-ACC User 23 Desember 2026. Butuh Claude Code 2.1.314 atau lebih baru. Belum diuji: `onFailure` dan
pagar alat Monitor di sesi Claude Code sungguhan (periksa saat pemasangan pertama), dan templat CI di GitHub.

- **Pagar**:
  - Kini DITANYA karena tidak bisa dibatalkan: kode Python atau Node yang menghapus folder proyek, folder yang memuatnya, atau
    `<proyek>-workspace`, juga bila ditulis dengan jalur lengkap atau nama foldernya sendiri; `git reflog expire`/`delete`/`drop`,
    `git prune`, dan `git gc` yang membuang objek lepas berumur di bawah 2 minggu; `publish`/`unpublish` dengan `--dry-run` yang dimatikan.
  - Pola `re` yang menyebut nama folder kini dinilai dari nama berkasnya, dan pola berawalan nama kunci ssh ditolak bila kodenya
    membuka berkas. Pola nama rahasia tambahan proyek ikut diuji.
  - Hook pagar memakai `"onFailure": "block"`: bila hook gagal mulai atau melewati batas waktu, perintah ditahan, bukan diloloskan.
  - Pagar proyek (`pagar_*`) yang rusak kini menahan perintah, sama seperti pagar kit. Perintah alat Monitor dinilai seperti Bash.
  - Salah tangkap yang hilang: keluaran `.txt`, `.log`, atau `.json` bernama mirip pagar proyek di folder bernama `logs`, dan pola `git grep`
    sederhana seperti `'def .*(langganan|invoice)'` (hanya huruf, angka, spasi, kurung, `|`, dan `.*`, dengan spasi sebelum `.*`).
  - `test_guards.py` menerima hook milik proyek di samping lima hook kit; hook kit yang hilang tetap gagal.
  - Batas (`AGENTS.md` 19C butir 9): pola yang mencocokkan potongan di tengah nama, dibalik, atau dirakit dari beberapa teks;
    penghapusan folder yang jalurnya dari variabel; dan Monitor yang membaca WebSocket tidak terlihat pagar.
    Untuk 1.7.1: mode `git grep` yang ikut membaca berkas terabaikan dan program penampil hasilnya belum ditanya, dan setelan kedaluwarsa reflog yang disimpan
    lewat `git config` belum ditanya.
  - Batas dari uji cabang, semuanya sudah ada di 1.6.0 dan diusulkan untuk 1.7.1: folder rahasia tambahan proyek
    (`POLA_FOLDER_RAHASIA`) hanya terlindung bila perintah menyebut berkas di dalamnya, bukan foldernya; penghapusan folder
    rekursif lewat PowerShell tanpa opsi paksa; sebagian bentuk penghapusan folder dari Node (fungsi yang tidak sinkron, atau jalur di
    dalam backtick) dan fungsi hapus Python yang diganti nama; subfolder di dalam workspace; pengemasan ulang objek Git; dan pola
    `re` yang hanya menyebut akhiran nama kunci atau sandi. Setelan kedaluwarsa objek yang disimpan lewat `git config` juga belum
    ditanya, dan berkas `pagar_proyek.py` yang kosong tidak dianggap rusak. Berkas pagar yang namanya diambil perintah hapus dari
    putaran atau keluaran perintah lain juga tidak terlihat; bentuk langsungnya tetap ditolak.
  - Salah tangkap baru, jarang: kode Python yang memakai pola `re` berawalan `id_`, atau pola longgar yang memuat potongan nama
    `.htpasswd` dan `kredensial`, bisa ditolak (`KIT_UPDATE.md`, pembaruan ke 1.7.0 butir 8). Hal yang sama berlaku untuk glob di
    shell dan di alat Glob/Grep, mis. `*passw*`.
- **Kelompok produk** (modul `siklus-hidup-proyek.md` 50 B2): tujuan (pribadi, kantor, klien, komersial) dan bentuk (web, PWA,
  desktop, toko) menambah syarat di atas inti yang sama. Prompt proyek baru menanyakan keduanya dan lima pertanyaan sebelum PRD.
- **Produk komersial**: Playbook R.4 dari ide sampai terjual, tabel biaya per paket di `PRD.md`, dan tabel keadaan langganan di
  `APP_FLOW.md`.
- **Siap rilis**: skill baru `/cek-siap-rilis` (hanya menulis satu laporan di `logs/`). UAT oleh 3 sampai 5 orang yang bukan pembuatnya, tanpa dibantu.
  Butir baru di Playbook untuk jaringan lambat, halaman 500, verifikasi email, pengiriman email (SPF, DKIM, DMARC), dan permintaan
  hapus akun. Modul fitur AI mengatur masukan yang melebihi batas model.
- **CI**: task "Pasang CI minimum" di Sprint 1 dan templat `templates/ci/` untuk Python dan Tauri (stack lain disusun dari modul 50 C.1). Akun GitHub tanpa metode bayar tidak perlu ACC.
- **Bukti regresi**: gerbang G3 hanya menerima bukti dari `tools/jalankan_regresi.py` (perintah, SHA, keadaan pohon kerja, kode
  keluar). Selisih yang hanya berisi dokumen biasa tidak membuat bukti kedaluwarsa. Batas: `.md` yang dipakai kode
  (prompt AI, data tes) ikut dianggap dokumen biasa; ulangi tesnya bila berkas seperti itu berubah.
- **Arsip dokumen** pindah ke `<repo>-workspace/arsip/dokumen/`; `docs/arsip/` tidak dipakai lagi. LEBIH LONGGAR dari sebelumnya:
  dokumen lama yang sudah dikomit dan disalin ke arsip boleh dihapus dari repo tanpa ACC, lalu dilaporkan. Banyak berkas sekaligus
  dan penghapusan dari arsip tetap butuh ACC.
- **README** punya bagian MENJALANKAN APLIKASI: prasyarat, instal, dan jalankan, yang sudah dicoba dari salinan bersih.
- **Aturan yang diselaraskan**: task HIGH/CRITICAL selalu memakai task branch walau berjalan sendiri; installer desktop wajib
  ditandatangani hanya bila dibagikan; `worker-kuat` mengikuti aturan proyek yang lebih ketat; salinan Antigravity menyebut
  `model: pro`, bukan `opus`.
- **Alat**:
  - `jalankan_regresi.py` (baru) memeriksakan perintahnya ke pagar lebih dulu; yang ditolak atau ditanyakan pagar tidak dijalankan.
    `cek_gerbang_push.py --hasil-tes` boleh diulang untuk beberapa bukti, dan semuanya harus lolos.
  - `cek_kit.py` memperingatkan proyek berkode yang belum punya CI (`CI: Tidak berlaku: <alasan>` di `docs/PROJECT.md`
    mematikannya) dan tidak lagi mengira nama cabang sebagai jalur berkas yang usang.
  - `banding_kit.py` menyebut matcher tambahan proyek pada hook kit, menyamarkan URL di entri izin yang dicetak, dan menulis "timpa"
    (bukan "TINJAU") untuk berkas yang hanya tertinggal versi.
  - `cek_pembaruan.py` tidak lagi melaporkan plugin yang sama sebagai "berubah" di setiap cek bila commit-nya bukan heksadesimal,
    dan membersihkan nama yang dicetak.

## AgentForge 1.6.0 — 23 Desember 2026

Status: **Uji cabang lulus (23 Desember 2026); diterima User lewat merge PR rilis ini.** Pochi, Databeat, dan Spectrack
menguji f60c9fe; sesudahnya hanya `tools/banding_kit.py`, `KIT_UPDATE.md`, dan CHANGELOG yang berubah. Dasar banding: v1.5.1.
Keputusan di bawah di-ACC User 22 Desember 2026.

- **Pagar (`guard_bash.py`)**, 168 kasus uji baru:
  - Sebagian besar celah 1.5.1 ditutup (laporan Pochi, 22 Des 2026): kode Python yang menyaring nama berkas dengan pola
    `re` lalu membukanya bisa membaca berkas rahasia; di 1.5.0 ditolak. Kini pola yang juga terbaca sebagai glob berkas rahasia diuji: yang
    cocok dengan nama berkas rahasia tetapi tidak dengan nama biasa yang bentuknya sama DITOLAK. Pola teks biasa tetap
    lolos, kecuali beberapa yang diawali titik atau berisi potongan nama rahasia (`KIT_UPDATE.md`, pembaruan ke 1.6.0).
    Batas (`AGENTS.md` 19C butir 9): sebagian pola lolos sejak 1.5.0, pola nama rahasia tambahan proyek tidak ikut diuji,
    dan kode yang memilih berkas tanpa pola `re` tidak terlihat pagar. Beberapa bentuk yang memakai pola sebagai
    pengecualian, dan pola yang menyebut nama folder tertentu, ditolak di 1.5.0 tetapi lolos di 1.5.1 dan tetap lolos di
    sini; diusulkan untuk 1.7.0 (uji Pochi dan review independen, 23 Des 2026). Pola menurut akhiran umum seperti `.json`
    memang lolos walau bisa mengenai berkas kredensial.
  - Batas: kode Python lewat `uv run` dan sejenisnya diperiksa lebih ringan daripada `python -c` langsung.
  - Salah tangkap yang hilang (laporan Databeat, 22 Des 2026): `git commit` berkas pagar dengan alamat surel di `-m` kedua
    atau di kutip tunggal.
  - Kini DITANYA: `unpublish` lewat npm, pnpm, yarn, dan bun (kecuali `--dry-run`); perintah Vercel yang menghapus
    (`rm`, `remove`, `del`, `delete`, `delete-store`); `pnpx`, sama seperti `npx`; dan kode Python (`rmtree`) atau Node (`rmSync`) yang
    menghapus folder pagar, folder kerja, folder rumah dan isinya satu tingkat (mis. Documents), atau akar drive.
  - Kini DITOLAK: mencetak seluruh environment lewat `uv run python -c` (juga poetry, pipenv, pdm), dan lewat `python -c`
    yang sekaligus menyebut berkas pagar (sebelumnya hanya DITANYA).
  - Salah tangkap yang hilang: data unduhan yang hanya dibaca `python -c` atau `python -m json.tool` di dalam
    `for .. done` atau `if .. fi`.
  - Kini DITOLAK: unduhan yang dijalankan di baris sesudah unduhan lain yang hanya dibaca. Sebelumnya hanya pipa pertama
    yang diperiksa (sudah ada di 1.5.1).
  - Batas: penghapusan folder dari Python hanya dinilai bila jalurnya tertulis langsung (bukan variabel atau gabungan
    jalur), dan folder proyek biasa seperti `src` tidak ditanya. Folder kerja hanya dikenali dari bentuk relatifnya, belum
    dari jalur lengkap atau namanya, dan nilai sesudah `--dry-run` tidak dibaca (uji Databeat; diusulkan untuk 1.7.0).
    Data unduhan yang ditulis ke berkas lalu dijalankan terpisah tetap lolos, seperti di 1.5.1. Sesudah unduhan yang dibaca, baris `done | python ..` DITOLAK walau
    perulangannya tidak mengunduh. Sebagian bentuk `changeset publish` dibaca berbeda antar-manajer paket.
- **Model AI**: agen, skill, dan settings menulis nama keluarga model saja, sehingga selalu memakai versi terbaru yang
  dikenal Claude Code. `cek_kit.py` menandai nomor versi yang dipatok (GAGAL di kit, PERINGATAN di proyek). `fable` hanya
  diusulkan bila Opus gagal tiga kali, dan agent teams tetap mati. Langkah saat model baru rilis: modul `siklus-hidup-proyek.md` 50 D4.
- **Pembaruan alat** (`ESSENTIAL_STACK.md` 0B butir 2): plugin marketplace resmi boleh memperbarui diri, alat lain
  menunggu 3-7 hari dan diuji di satu proyek dulu. `cek_pembaruan.py` kini membaca catatan skill global, menyebut skill
  tanpa catatan, dan melaporkan plugin yang versinya berubah. Modern Web Guidance dipakai dengan versi tetap dan
  telemetrinya dimatikan.
- **Aturan yang saling bertentangan diselaraskan**:
  - Worktree hanya untuk kerja paralel dan task yang didelegasikan; task yang berjalan sendiri langsung di Sprint Branch
    (menggantikan keputusan 25 Nov 2026).
  - Library di folder proyek dan task HIGH tidak butuh ACC di playbook dan prompt proyek baru, sama dengan `AGENTS.md` 11.
  - Kode mati yang terbukti aman dihapus lalu dilaporkan; yang ragu menunggu ACC.
  - CI yang hanya menguji dipasang tanpa ACC; yang men-deploy, memakai rahasia, berbayar, memakai
    action pihak ketiga, `pull_request_target`, atau `permissions` tulis tetap ACC.
  - Mode otonom berhenti pada daftar `AGENTS.md` 11 dan perubahan CRITICAL, tidak lagi pada setiap task HIGH.
  - Playbook: 9 gerbang push (sebelumnya tertulis 8), pengaturan `nodeIntegration` Electron, dan gaya badge.
  - Tingkat risiko di `TASKS.md` dan modul siklus task: dependensi biasa MEDIUM, sama dengan `AGENTS.md` 7. Tingkat model di
    playbook dan modul Claude Code disamakan dengan tabel bagian 43 dan berkas agen (reviewer dan `worker-kuat` = sonnet; task
    keamanan memanggil `worker-kuat` dengan `model: opus`).
  - Playbook AG.5, gerbang rilis: tanda tangan artefak hanya wajib bila artefaknya dibagikan ke pihak lain, dan error
    budget alerting hanya bila proyek punya SLO (sebelumnya wajib untuk semua proyek).
- **Laporan dan PR**: permintaan ACC memakai kartu (apa, akibat, bisa dibatalkan atau tidak, biaya, saran). Laporan
  task tampilan menyebut skill UI yang dipakai. Judul dan deskripsi PR ditulis dengan kalimat biasa dan ringkas. `/mulai-sesi` menyebut model
  aktif dan versi Claude Code.
- **Superpowers** tetap terpasang utuh, tetapi dipanggil saat tugas membutuhkannya, bukan sebelum setiap jawaban
  (`CLAUDE.md`).
- **`test_guards.py`**: uji waktu yang lewat 10 detik di laptop lambat dilaporkan LAMBAT beserta waktunya, bukan GAGAL, asalkan
  pagar tetap menolak perintahnya dan selesai di bawah 13 detik (laporan Pochi dan Databeat). LAMBAT tetap perlu dilaporkan.
- **`banding_kit.py --uji-salin`** menyebut nama kasus yang gagal, bukan hanya jumlahnya.
- **`banding_kit.py`** menyebut hook milik proyek di `.claude/settings.json` yang tidak ada di kit; sebelumnya hilang tanpa
  peringatan bila versi kit diambil. Skrip salinnya memperingatkan agar tidak dijalankan sebagian, dan `KIT_UPDATE.md` punya
  langkah untuk proyek yang naik dari 1.7 atau 1.8 (laporan Spectrack, 23 Des 2026).
- **`cek_kit.py`** memberi PERINGATAN untuk isian templat yang masih kosong di PRD, ARCHITECTURE, dan TASKS.
- **Koreksi dokumen 1.5.x**: saran penghapusan folder bersaring, jumlah salah tangkap yang hilang di 1.5.1, dan satu
  contoh sintaks batas pagar yang diganti uraian umum.
- **Untuk pemelihara**: uji cabang boleh dari repo lokal sebelum push (`KIT_UPDATE.md` bagian 4 butir 3).

## AgentForge 1.5.1 — 22 Desember 2026

Status: **Uji cabang lulus (22 Desember 2026); diterima User lewat merge PR rilis ini.** Pochi dan Databeat menguji
d6df1d1; sesudahnya hanya CHANGELOG yang berubah. Rilis perbaikan pagar: menutup batas lama `find` penghapus tanpa
penyaring dan membuang sebagian besar salah tangkap dari uji cabang 1.5.0. Kode yang berubah hanya
`.claude/hooks/guard_bash.py`, tesnya, dan `tools/cek_kit.py`; sisanya dokumen dan templat. Dasar banding: v1.5.0.

- **Pagar, `find` yang menghapus** (`-delete`, `-exec rm {}` dan sejenisnya; di 1.5.0 umumnya lolos):
  - Tanpa penyaring nama (`-name`, `-path`, `-empty`) di tiap sisi `-o` sebelum penghapusnya, `find` dinilai seperti
    `rm -rf` atas folder awalnya. DITOLAK bila folder awalnya folder pagar, atau folder lebar (`.`, `..`, `~`, akar
    drive) tanpa pembatas lain (`-mtime`, `-size`, `-type l`); selain itu DITANYA. Folder sementara dan artefak build
    tetap lolos. Bila `find` juga mengikuti tautan, pembatas dan pengecualian artefak itu tidak berlaku.
  - Dengan penyaring nama di tiap sisi tetap lolos, termasuk negasi satu uji (`-name '*.tmp' ! -type d`) dan beberapa
    `-delete` dalam satu perintah (`find . -name '*.pyc' -delete -o -name '*.pyo' -delete`). Negasi berkurung (`! \(
    .. \)`) tidak dihitung sebagai bentuk aman. Penghapus yang mendahului penyaringnya (`find . -delete -name x`)
    DITOLAK karena penyaringnya tidak berlaku.
  - Bersaring tetapi mengikuti tautan (`-L`, `-H`, `-follow`) DITANYA, karena bisa menghapus isi di luar folder awal;
    berlaku juga di folder sementara dan artefak (`node_modules` berisi tautan `npm link`). Tanpa opsi itu, perintah
    yang sama lolos.
  - Folder awal folder pagar (`.git`, `.claude`, `.agents`, `.gemini`) dan bersaring: DITANYA; bila juga mengikuti
    tautan DITOLAK. Untuk bentuk yang mengikuti tautan, folder kerja sesudah `cd .claude` ikut dinilai. Huruf besar
    (`.CLAUDE`) dianggap folder yang sama.
  - `find .. | xargs rm` (juga `unlink`, `shred`, `parallel`) dinilai sama dengan `find .. -delete`. `sort`, `uniq`, `cat`,
    `tr`, `tee`, dan `grep -v` di antaranya ditembus; tahap lain dianggap menyaring, begitu juga `find -exec` tanpa
    `-print`. `xargs rm -rf` tetap DITOLAK walau bersaring (seperti di 1.5.0): pakai `xargs rm` untuk berkas.
    Untuk folder, `-exec rm -rf {} +` yang bersaring hanya lolos bila namanya artefak build (mis. `__pycache__`); folder
    lain (mis. `*.egg-info`) DITOLAK dan perlu ACC User.
- **Pagar, tindakan yang sulit dibatalkan kini DITANYA** (keputusan User 22 Des 2026): menghapus volume container
  (`docker volume rm`/`prune`, `docker compose down -v`, `docker system prune --volumes`; juga podman dan
  podman-compose), mengubah produksi Vercel (`--prod`, `--target=production`, `promote`, `rollback`), dan `publish` lewat
  npm, pnpm, yarn, bun, npx (kecuali `--dry-run`). Pagar condong bertanya: kata `publish` sebagai nama folder atau paket bisa
  ikut DITANYA; `npm run publish` lolos. Lewat `yarn run` dan `bun run`, `vercel --prod` dan
  `changeset publish` juga lolos, karena `run` dibaca sebagai skrip proyek. `podman-compose config` DITANYA seperti `docker-compose config`.
- **Pagar, salah tangkap teks** (laporan Pochi):
  - Backtick di heredoc Python berpenutup kutip (`python - <<'EOF'`) dibaca sebagai teks, jadi catatan yang memuat
    contoh perintah tidak ditolak. Kode yang bisa menjalankan perintah (`subprocess`, `os.system`, `eval`, dan
    sejenisnya), dan keluaran yang dialirkan ke shell, perl, ruby, php, at, batch, atau ssh, tetap diperiksa seperti di
    1.5.0.
  - `>` penutup alamat surel di akhir penugasan variabel (`T="X <a@b.c>"`) bukan lagi pengalihan ke berkas.
- **`tools/cek_kit.py`** (laporan Databeat): `.gitkeep`/`.keep` KOSONG di folder rahasia bukan lagi RAHASIA-TERLACAK (yang
  berisi tetap GAGAL), dan `--uji` tidak lagi gagal di proyek yang menyimpan templat `OPERATIONS.md` lama.
- **Pagar, salah tangkap regex** (pola pencarian dikira nama berkas rahasia):
  - Skrip `sed 's/regex/teks polos/'` di dalam `$(..)`/`<(..)` dan pola literal di `re.<fungsi>(` pada `python -c`
    atau heredoc tidak lagi dibaca sebagai glob. Pola yang memuat nama berkas rahasia, termasuk kelas satu huruf,
    tetap DITOLAK. Skrip sed yang meneruskan teks masukan (`&`, `\1`) dan kode Python yang juga mendaftar isi folder
    atau menjalankan perintah diperiksa seperti di 1.5.0.
  - Dari 14 salah tangkap Databeat yang tersisa di 1.5.0, 11 hilang (6 lolos, 5 menjadi ditanya).
- **Ukuran terhadap v1.5.0**: 40 perintah berbahaya tertahan 40; 54 perintah harian 0 ditolak, 2 ditanya (sama). Pada
  2600 kasus probe 46 putusan berubah dan pada 1368 kasus probe review 1.5.0 berubah 6, semuanya lebih ketat.
- **Lebih longgar dari 1.5.0**: salah tangkap regex dan teks di atas; `-empty` kini dihitung sebagai penyaring, jadi `find`
  ber-`-empty` dengan pengecualian nama lolos; pola `re` Python yang bisa mengenai nama rahasia tanpa menyebutnya
  utuh, atas daftar nama dari pipa atau isi arsip; dan nama rahasia yang disamarkan di dekat regex semacam itu. Dua
  yang terakhir dulu tertahan kebetulan karena regexnya; padanannya tanpa regex sudah lolos di 1.5.0 dan tetap
  dilarang (AGENTS.md 19C butir 8-9). Perulangan `for` yang menjalankan isi daftarnya (`$c`) dan memuat skrip sed kini
  DITANYA, bukan DITOLAK; bentuk yang sama tanpa sed sudah DITANYA di 1.5.0.
- **Temuan uji cabang yang sudah ada di 1.5.0** (sasaran: versi berikutnya, menunggu ACC User): `curl .. | python -c`
  dan `curl .. | python -m json.tool` yang hanya membaca data DITOLAK bila berada di dalam `for .. done` (sementara ini
  simpan dulu dengan `curl -o`, lalu baca); penghapusan folder dari dalam kode Python tidak dinilai pagar; pola
  titik-bintang atau `**` di heredoc Python kadang masih dikira nama berkas rahasia. `.gitkeep` kosong di folder
  rahasia sudah lulus uji kit, tetapi belum dicoba langsung di Databeat.
- **Batas yang diketahui**: penyaring nama yang lebar tetap dihitung sebagai penyaring; penghapus tidak langsung
  selain `| xargs rm` (shell lain, `while read`, `$(find ..)`, atau perintah selain `rm {}`) dan `find` bersaring sesudah
  `cd` ke folder pagar masih seperti di 1.5.0; opsi xargs gabungan bernilai terpisah (`xargs -0n 1`) tidak dikenali;
  perintah Vercel lain (`env rm`, `alias set`, `remove`) dan `npm unpublish` tidak ditanya;
  backtick di heredoc Python yang hasilnya dijalankan secara tidak lazim lolos; ribuan `-delete` dalam satu perintah melewati tenggat 10 detik dan ditahan; di proyek yang berada di
  bawah folder bernama `.claude`, `find -L` bersaring DITOLAK, bukan DITANYA.
- **Templat dan modul (permintaan User)**: `TASKS.md` fase Hardening dan modul `sprint-dan-siklus-task.md` 43B D
  memuat UAT sebelum rilis; `PRD.md` bagian 3 memuat batas anggaran.
- **Aturan (ACC User 20 dan 22 Des 2026)**: playbook O.4 dan modul `siklus-hidup-proyek.md` 50 C.1 melarang melonggarkan
  konfigurasi linter, type checker, atau tes supaya lulus; bila memang perlu diubah, alasannya ditulis di laporan.
- **Dokumen**: `ESSENTIAL_STACK.md` memuat variabel untuk mematikan cek pembaruan Playwright CLI dan agent-browser;
  `PITFALLS.md` P-023 (build Rust gagal di Git Bash); `KIT_UPDATE.md` 1.5.0 butir 2, 9, dan 11.

## AgentForge 1.5.0 — 20 Desember 2026

Status: **Diterima User (20 Desember 2026).** Uji cabang putaran 2 (b97459a): Pochi dan Databeat lulus; sesudahnya hanya
dokumen yang berubah. Pagar opsi B (keputusan User 16 Des 2026): kata perintah dibaca
seperti shell membacanya, bukan ditambal per bentuk penyamaran. Pemeriksaan lama tetap berjalan; lapisan baru hanya
menambah putusan. Setiap tahap dibuktikan merah di pagar 1.4.2 dan hijau di pagar baru, dan putusan pada korpus probe
lama (771 kasus) dibandingkan. Tahap 1: 17 putusan berubah, semuanya lebih ketat (allow menjadi deny atau ask). Keadaan
akhir, termasuk yang lebih longgar dari 1.4.2, ada di butir "batas yang dipilih". Satu di luar kelas sasaran: `eval eval eval "echo $(date)"` kini DITOLAK (batas kedalaman eval bertemu
substitusi yang kini dibuka; tulis perintahnya langsung).

- **Pagar, tahap 1 (lapisan kata shell)**:
  - Kata di posisi berkas dibaca seperti shell: kutip dibuang (termasuk kutip di tengah kata), escape dan `$'..'`
    (ANSI-C, `\x..`, oktal; kata terpotong di NUL seperti bash) didekode, ekspansi yang pasti kosong dibuang, `$IFS`
    tanpa kutip memisah kata. Hasilnya diperiksa seperti nama literal (DITOLAK bila rahasia atau berkas pagar).
    Berlaku untuk argumen perintah dan target pengalihan `>`, `>>`, `<`, `&>`, juga sesudah kata kunci shell
    (`if`, `then`, `do`, `else`, `while`, `until`, `!`, `time`, `{`).
  - Brace diekspansi seperti bash: koma `{a,b}`, urutan `{a..e}`/`{1..9..2}`, dan pasangan bersarang (`{x{y}z,.env}`).
    Hasil dibatasi 256 kata dan 16 KB per kata; di atas batas itu setiap alternatif tetap diperiksa sekali dan
    perintahnya DITANYA (tidak semua kombinasi bisa diperiksa).
  - Aturan kutip PowerShell (backtick sebagai escape termasuk `` `n `` dan `` `u{2e} ``, kutip tipografis, `''` di
    dalam kutip tunggal, blok skrip `{..}`), caret `cmd` (`^`), dan `%VAR%` cmd (dibaca sebagai bagian dinamis)
    ikut dibaca. Di alat PowerShell, `\"` bukan escape.
  - Kata yang baru diketahui saat jalan (variabel, substitusi `$(..)`, `${X:-..}`) dan mungkin menyasar berkas
    rahasia/pagar kini DITANYA (sebelumnya lolos). Kata yang seluruhnya variabel (`> "$OUT"`) tetap lolos: batas
    19C butir 9.
  - Glob di posisi tulis yang bisa mengenai berkas pagar (`>AGENTS.m?`, `.gi?/config`, `sed -i .. *.md`,
    `cd tools && echo x > sinkron*`) DITANYA; pemeriksaan target berikutnya tetap berjalan (`tee '*.md' AGENTS.md`
    tetap DITOLAK). Teks pengganti variabel (`"$OUT.md"` menjadi `*.md`) tidak dinilai sebagai glob.
  - `tee` di dalam rangkaian perintah: semua argumen diperiksa sebagai tujuan tulis lewat pemeriksa berkas pagar
    (sebelumnya hanya pola pengalihan teks).
  - Isi substitusi dibaca utuh termasuk yang bersarang dan berkurung (`$( (..) )`, `<(..)`, `>(..)`), juga di dalam
    aritmetika `$((..))` dan `${X:-$(..)}`.
  - Windows: nama pendek 8.3 (`SETTIN~1.JSO`, `CLAUDE~1`, `GIT~1`) diselesaikan ke nama panjang di `guard_bash`
    (berkas, folder pagar utuh, isi `.git`, tujuan ekstrak arsip) dan `guard_files`; jalur relatif-drive `C:nama`
    (juga `C:.git/config`) dibaca sebagai `nama`. Laporan penerapan 1.4.2 (Databeat).
  - Batas waktu: pemeriksaan berjalan di proses anak yang dihentikan setelah 10 detik (DITOLAK), jadi tenggat tidak
    lagi bergantung pada regex yang memegang GIL. Masukan brace x eval yang dulu melewati batas waktu hook 30 detik
    (dan diloloskan platform) kini selesai 2-5 detik.
  - Kinerja: hasil pemeriksaan nama rahasia dan `git` di-cache per pemanggilan; potongan kata yang sama diperiksa
    sekali.
- test_guards: kasus PowerShell (`KASUS_PS`) dikirim sebagai alat PowerShell; cek nama pendek 8.3 memakai berkas
  tiruan di folder sementara (dilewati dengan PERINGATAN bila 8.3 mati di volume uji); uji waktu brace x eval.
  Cek kelas pengalihan lambat kini menerima putusan sebenarnya bila selesai sebelum tenggat 10 detik (sebelumnya
  harus DITOLAK karena selalu kena tenggat); yang dicegah tetap: tidak pernah berakhir di batas waktu hook.
  1391 kasus.
- **Pagar, tahap 2 (temuan review putaran 2, 18 Des 2026)**, bukti merah di pagar e097a75 lalu hijau:
  - `time -p`/`time --`, `coproc [NAMA]`, dan `function NAMA` di depan perintah dibuang seperti kata kunci lain di
    kedua jalur (lama dan lapisan kata). Sebelumnya `time -p git push --force origin main`, `time -p rm AGENTS.md`,
    `coproc rm AGENTS.md`, dan `function f { rm $'AGENTS.md'; }; f` LOLOS.
  - Menyetel `ANTHROPIC_*BASE_URL` (`VAR=..`, `export`, `env`, `setx`) DITANYA (modul 47 C butir 7); bentuk
    PowerShell `$env:..=` dan `Set-Item env:..` ditolak pemeriksa lain (lebih ketat). Membaca nilainya (`echo $ANTHROPIC_BASE_URL`) tetap lolos. Putusan TANYA ini ditampung, jadi
    penolakan lain pada perintah yang sama tetap berlaku.
  - Potongan IFS (`cat${IFS:0:1}.env`, `${IFS%??}`) dibaca sebagai pemisah kata seperti `$IFS`.
  - Penutup `$(..)` dicari dengan sadar `$'..'` (escape `\'`), komentar `# ..` sampai akhir baris, dan pola `case`
    (`a)`, `(a)`, sesudah `;;`/`;&`). Sebelumnya `echo $(echo $'\'' ')' ; cat $'\x2eenv' )` dan
    `echo $(case a in a) cat $'\x2eenv';; esac)` LOLOS.
  - Heredoc: kutip dibaca berurutan seperti shell saat mencari `<<` (sebelumnya `echo $'\' <<EOF '` dianggap heredoc
    dan baris berikutnya, mis. `git push origin main`, dibuang sebagai isi). Isi heredoc kini diperiksa sebagai
    perintah juga untuk `source`/`.` dari stdin, `eval`, shell di belakang `env`/`exec`/`sudo` atau pipa (termasuk
    `pwsh`), interpreter lewat pipa tanpa nama skrip (`| python -`); sebagai argumen untuk `xargs CMD` dan
    `CMD $(cat <<EOF ..)`. Nilai opsi pesan (`-m`, `--body`, `--title`, dst.; BUKAN `-F`/`--body-file`, yang berupa
    jalur) tetap dibaca sebagai data, jadi `git commit -m "$(cat <<'EOF' .. EOF)"` tidak berubah.
  - `#` tepat sesudah ekspansi (`$()#`, `${IFS}#`) tidak lagi dibaca sebagai awal komentar (masih di tengah kata).
    Sebelumnya `echo $()#; cat $'\x2eenv'` LOLOS.
  - Nilai bawaan `${X:-kata}` (juga `-`, `:=`, `:+`) dibaca seperti shell (kutip, `$'..'`); target rahasia/pagar
    di dalamnya DITANYA (variabelnya bisa terisi). Sebelumnya `cat ${X:-$'\x2eenv'}` LOLOS.
  - Glob bash `[^x]` dan kelas POSIX `[[:alpha:]]` diterjemahkan sebelum dicocokkan (`tools/daftar_rahasia.py`
    `glob_bash`); sebelumnya `cat .[^x]nv` dan `cat .e[[:alpha:]]v` LOLOS.
  - Isi `.git/` dilindungi dari tulis/hapus/salin/pindah lewat perintah berkas shell (bukan kode interpreter, mis.
    `python -c "open('.git/config','w')"`; batas yang diketahui), termasuk sesudah `cd .git`
    (`cp x .git/config`, `sed -i .. .git/config`, `mv x .git/HEAD`). Folder kerja nama pendek 8.3 (`cd CLAUDE~1`,
    `cd GIT~1`) diselesaikan ke nama panjang. Membaca isi `.git` tetap boleh. Akibat yang disengaja: menghapus
    `.git/index.lock` lewat shell kini DITOLAK (minta User).
  - test_guards 1463 kasus. Korpus probe lama 771 kasus: 2 putusan berubah, keduanya lebih ketat dan sasaran
    (`cd .git && echo x > config`, `cd .git && find . -fprint config`).
- **Pagar, tahap 3 (review R2: independent-reviewer TIDAK LULUS, specialist-security TIDAK AMAN)**, bukti merah di
  pagar aff649a (58 dari 72 kasus baru) lalu hijau 72/72:
  - Regresi tahap 2 ditutup: `case`/`esac` hanya kata kunci di posisi perintah (`echo $(case b in a) echo esac ;;
    b) git push --force ..; esac)` LOLOS di aff649a); `#` di `$(..)` hanya komentar pada varian komentar
    (`echo $(echo $(echo)#b) ..`); kutip ganjil di isi pesan commit heredoc tidak lagi menyembunyikan baris
    sesudahnya; `python3 - eval <<EOF` kembali DITANYA.
  - Heredoc: status kutip berlanjut antarbaris (`echo "x`+LF+`<<EOF "` bukan heredoc); penerima ditentukan dari
    token pipa (`\bash`, `'bash'`, `timeout 5 bash`, `nice -n 5 bash`, `cmd`, `source /dev/fd/3 3<<EOF`, pipa yang
    berlanjut di baris berikutnya), penerima yang tidak dikenal = isi diperiksa sebagai perintah. Penutup TANPA kutip:
    `$(..)`/backtick di isi diperiksa apa pun penerimanya (`git commit -F- <<EOF` + `$(cat .env)` DITOLAK). Kepala
    heredoc bersambung `\`+LF, aritmetika `$[..]`/`$(( (1)<<E ))`, dan heredoc yang tidak pernah ditutup diperiksa
    gagal-tertutup. `xargs` di tahap pipa mana pun membuat isi menjadi argumen.
  - Glob `[[=e=]]`/`[[.e.]]` diterjemahkan; kelas `[[:punct:]]` dan kelas tak dikenal tidak lagi diawali `!`
    (negasi); `cat [a-z]*` tidak lagi DITOLAK (positif palsu), `cat [c]redentials.json` tetap DITOLAK.
  - Folder `.git` utuh dilindungi seperti folder pagar (`mv .git g`, `ln -s .git g`, `cp x .git`, `tar -C .git`).
    `curl -o`/`wget -O` ke berkas pagar, `.git`, atau rahasia DITOLAK. `winpty`, `setsid`, `busybox` dibaca sebagai
    pembungkus.
  - `claude <opsi> mcp add`/`plugin install` (opsi global di depan), `npm exec <paket>`, `--package=`, `npx.cmd`,
    `npm init <x>`/`create <x>` DITANYA. `ANTHROPIC_BASE_URL=` di dalam teks pesan commit tidak lagi DITANYA.
  - IFS: bentuk yang hasilnya spasi dibaca pemisah (`${IFS}`, `${IFS-}`, `${IFS[0]}`, potongan, `#`/`%`); selain
    itu setiap bentuk `${IFS..}` juga diperiksa dalam bacaan kedua sebagai pemisah (tahap 3c).
  - Batas yang semula dicatat kini ditutup: `cd .git.`/`cd .g?t`/`cd .[c]laude` (bentuk Win32 dan glob tujuan cd)
    DITOLAK untuk tulis; kode `python -c`/`node -e` yang menyebut `.git/` atau `.mcp.json` DITANYA; tulis
    `.mcp.json`/`.claude.json` lewat shell DITANYA; `ANTHROPIC_BA''SE_URL`, `+=`, `read`/`printf -v` DITANYA;
    extglob `+(..)`/`@(..)` didekati dengan `*` (`cat .+(e)nv` DITOLAK). Merah 12/16 di aff649a, hijau 16/16.
- **Pagar, tahap 3c (review R3: independent-reviewer TIDAK LULUS, specialist-security TIDAK AMAN)**, 209 kasus
  baru (merah 102/209 di aff649a, hijau 209/209). Klaim awal "tidak ada kasus yang lebih longgar dari aff649a"
  ternyata keliru: review R4 menemukan regresi (`${x:-"{"}` dan `EOF)` di dalam `$(` sebelum heredoc, `node`
  dengan opsi tak dikenal) yang ditutup di tahap 3d. Butir yang belum lengkap di bawah juga dilengkapi di tahap 3d:
  - Regresi tahap 3 ditutup: penerima heredoc kini juga memakai pemicu teks pagar aff649a (pada teks tersamar)
    sebagai lapis tambahan; grup/subshell `(bash; cat) <<EOF`, `{ ..; bash; }`, substitusi proses `>(bash)` = isi
    diperiksa sebagai perintah; `tee >(python3)` = kode interpreter. Interpreter dianggap membaca KODE kecuali argumen
    pertamanya berkas skrip berakhiran (`.py`, `.js`, ..); opsi bernilai (`-X utf8`, `-W ignore`) dilewati; `-m`/
    `-c`/`-e`/`-i` = kode. Glob rahasia dihitung bila tidak cocok nama berkas biasa (`*.[k]ey`, `*.pe?`,
    `i?_rs?`, `[[.period.]]` DITOLAK; `[a-z]*`, `*.md` tetap lolos).
  - Kepala heredoc berlanjut ke baris berikut bila kutip/`$(`/backtick yang dibuka sesudah `<<` belum ditutup
    (`cat <<EOF; echo "`+LF+`"; git push ..`), dan penerima di baris sambungan dihitung ulang (`\`+LF+`| xargs rm`).
    Isi heredoc tanpa kutip diperiksa SEKALI sebagai satu teks (substitusi lintas baris, `\`+LF). `#` sesudah
    `( .. )`/`(( .. ))` = komentar; isi `${..}` tidak dibaca sebagai `<<`. Here-string PowerShell hanya dikenali
    bila `@'` di awal kata dan di luar kutip/komentar.
  - xargs/parallel dikenali dari token (`x\args`, `"xa"rgs`) dan di pipa `$(cat <<'EOF' | xargs rm ..)`. Pesan
    `-m "$(cat <<..)"` hanya data untuk git commit/tag/merge/notes/stash dan gh/glab, bukan `git branch -m` atau
    `-t` (templat = jalur).
  - curl/wget: kluster opsi (`-sSLo X`, `-qO X`, `-o.claude/x`), `-O`/`--remote-name`/wget tanpa `-O` (nama dari
    URL), `--output-dir`/`-P`; isi permintaan dari berkas rahasia (`-d @.env`, `-F f=@.env`, `--data-binary @x`)
    DITOLAK.
  - Penulis berkas baru dikenali: `sort -o`, `iconv -o`, `uniq IN OUT`, `ed`/`ex`, `xxd -r IN OUT`. Pembungkus
    `taskset`, `flock`, `unbuffer`. `git branch -m main ..` DITOLAK, `git credential fill` DITOLAK,
    `git fast-import` dan `git credential approve/reject` DITANYA. `claude --mcp-config`, `plugin i/update/disable`
    DITANYA.
  - DITANYA (perilaku baru): teks dialirkan ke shell tanpa skrip (`echo 'rm X' | bash`, `rev <<EOF | sh`), awk
    `system()`/pipa perintah, sed perintah `e`/skrip dari stdin, dan skrip satu baris interpreter yang memanggil
    subprocess/system/exec. `ANTHROPIC_BASE_URL=` di pesan commit hanya diabaikan bila kutip gandanya sah menurut shell.
  - Positif palsu yang diterima: `MSG=$(cat <<'EOF' .. .env ..)` DITOLAK (isi menjadi nilai variabel yang
    menyebut berkas rahasia, sama dengan `x=.env`). Waktu: `_samar_aritmetika` berhenti pada pembuka tanpa penutup.
- **Pagar, tahap 3d (review R4: independent-reviewer TIDAK LULUS, specialist-security TIDAK AMAN)**. Kasus review
  independen: merah 38/47 di 2b47fdf, hijau 47/47. Kasus review keamanan: 69 kasus yang LOLOS di 2b47fdf kini
  DITOLAK/DITANYA. Kasus R3 (209) tidak berubah.
  - Heredoc: kata penutup dibaca menurut aturan kata bash (`<<\EOF`, `<<'E.X'`, `<<E-1`, `<<1`, `<<E\ X`);
    penutup tanpa kutip menggabung `\`+LF dulu (`EO\`+LF+`F`); di dalam `$(`, baris `EOF)` juga mengakhiri heredoc
    dan sisanya diperiksa sebagai perintah; `${..}`/`$[..]` lintas baris dilacak, kutip dan `\{` di dalam `${..}`
    tidak dihitung sebagai kurawal. Here-string `@'..'@` hanya dikenali di alat PowerShell (di bash itu kutip biasa).
  - Gagal-tertutup baru: bila pemindai kutip pagar berakhir dengan kutip/`$(`/`${`/backtick yang belum ditutup
    (bash sendiri akan menolak perintah itu), perintah DITANYA. Ini hanya menangkap salah-baca yang menyisakan kutip
    terbuka (`bash <<'EOF'`+LF+`echo it's`+LF+`EOF`+LF+`rm X`), bukan semua salah-baca batas heredoc (lihat tahap 3e).
  - Penulis berkas lapis cadangan untuk `sort`, `uniq`, `xxd`, `iconv`, `curl`, `wget`, `ed`, `split`, `csplit`:
    argumen atau nilai opsi (termasuk kluster `-uo`, `-D`, `--trace`, `--cookie-jar`, `wget -o/-a`) yang berupa
    berkas pagar atau `.git` DITOLAK; `curl -K` DITANYA; sed `w berkas` ke berkas pagar DITOLAK. Positif palsu yang
    diterima: `sort AGENTS.md | head` dan `curl -T AGENTS.md` DITOLAK (baca saja, tetapi tidak dibedakan).
  - Pipa ke shell DITANYA juga untuk `| bash -`, `| bash -x`, `| bash --norc`, `| bash /dev/stdin`, `| sh -s ..`,
    `| "bash"`, `| (bash)`, `| source /dev/stdin`, `bash <(..)`, `bash < <(..)`, `xargs -0 bash -c`. awk dengan `;`
    di skrip (`BEGIN{x=1; system(..)}`, `cmd | getline`) dan `flock -c` DITANYA. Unduhan ke shell yang namanya
    disamarkan (`curl .. | b\ash`, `| ba''sh`, `| "ba"sh`) DITOLAK seperti bentuk polosnya.
  - `run_hook.sh`: hook `guard_*` yang berhenti tidak wajar (crash, SyntaxError, exit selain 0/2) kini DITAHAN
    (exit 2); sebelumnya `exec` meneruskan exit 1 yang dibaca Claude Code sebagai galat non-blok (perintah LOLOS).
    Hook Stop/SessionEnd tidak berubah.
  - test_guards 1897 kasus; antigravity 117/117; cek_kit --kit LULUS, --uji 69/69. Korpus 771: 23 putusan berubah,
    semua lebih ketat dan sasaran. Log mentah di folder kerja pemelihara (di luar repo).
  - Positif palsu yang diterima (lapis cadangan baca = tulis): `sort`/`uniq`/`xxd`/`iconv` atas berkas pagar
    (`xxd AGENTS.md | head`) dan `curl -T AGENTS.md` DITOLAK; nama perintah dari variabel (`"$PYTHON" -m pytest`,
    `$(npm bin)/eslint`) DITANYA.
- **Pagar, tahap 3e (review R5: independent-reviewer TIDAK LULUS, specialist-security AMAN DENGAN CATATAN)**:
  - Regresi tahap 3d ditutup: kluster `-..c..` hanya untuk shell POSIX; PowerShell `-noninteractive`,
    `-executionpolicy` bukan `-Command` (dulu `powershell -noninteractive -command "Remove-Item AGENTS.md"` LOLOS).
    Semua singkatan `-EncodedCommand` (`-enco`, `-encoded`) DITOLAK.
  - Heredoc: penutup harus sama persis seperti bash (`EOF ` dengan spasi belakang bukan penutup; `<<-` hanya
    membuang tab depan); kata penutup `<<$(x)`/`${..}`/backtick dibaca utuh; kutip ganda bersarang di `"${x:-".."}"`
    dilacak; lebih dari satu heredoc di satu baris (`cat <<A <<B`) DITANYA.
  - Here-string ke shell/interpreter (`bash <<< '..'`, `command bash <<<`, `python3 <<<`) DITANYA.
  - sed: skrip dari `-eX` menempel, kluster `-ne`, `--expr=`; `w berkas` dicocokkan tumpang tindih (`/w/w F`,
    `s/w/x/w F`); flag `s///e` dan perintah `e` diurai per skrip (regex back-reference O(n^2) dibuang;
    `sed ` x3700 turun dari sekitar 7 s ke 1,8 s).
  - Biner `git-credential-*` dipanggil langsung: `get` DITOLAK, lainnya DITANYA. Editor `vim`/`ex`/`ed` dengan
    `-c 'w! F'` ke berkas pagar DITOLAK; heredoc ke `ed`/`ex` DITANYA.
  - `find -exec`: `{}` diganti nilai `-name`/`-path` (`-name __pycache__ -exec rm -rf {} +` kembali LOLOS,
    `-name AGENTS.md -exec rm {} \;` DITOLAK); `find -name AGENTS.md -delete` DITOLAK.
  - Bacaan penugasan memakai nilai TERAKHIR sebelum pemakaian; `$x = <berkas pagar/rahasia>` tetap DITANYA.
    Isi pesan commit tidak lagi dibaca sebagai pipa (`-m "docs: pakai | bash"` LOLOS). `_AWALAN_JALAN` tanpa
    tumpang tindih (`1=1`). `run_hook.sh` diuji meneruskan stdin.
  - `git credential-<helper> get` DITOLAK, perintah `git credential-<helper>` lain DITANYA. `find -exec` diperiksa
    penuh (`-exec rm AGENTS.md`, `-exec bash -c ..`). `bash -ce`, `bash -c -- ..`, `powershell -comm` dibaca sebagai
    perintah. `taskset -c N` dibaca sebagai pembungkus. Penerima heredoc bahasa lain (`sqlite3`, `lua`, `pythonw`,
    `ssh`, ..) DITANYA. `node` dengan opsi panjang tak dikenal dianggap membaca kode.
  - Variabel: penugasan literal sederhana di perintah yang sama ikut dibaca sebagai nilainya (`t=AGENTS.md; rm $t`
    DITOLAK); nama perintah berupa variabel/substitusi (`$x AGENTS.md`, `"$@"`) dan `alias x=..` DITANYA. Fungsi
    shell (`f(){ rm "$@"; }; f AGENTS.md`) tetap batas yang diketahui (19C butir 9).
  - Waktu: regex `_AWALAN_JALAN` dipersempit (ReDoS; masih tumpang tindih untuk `1=1`, ditutup di tahap 3e).
    Positif palsu awk `-F"|"`, sed `s/e /x/`, backtick di `node -e` ditutup. Nama perintah dinamis dengan `=`/`-gt`
    sesudahnya (sintaks PowerShell di alat Bash) tidak ditanya.
- **Uji cabang (ACC User 20 Des 2026)**:
  - Putaran 1 (af48add): Pochi lulus, Databeat tidak lulus karena salah tangkap harian. Putaran 2 (b97459a): keduanya
    lulus. test_guards 1961/1961, antigravity 117/117, cek_kit 69/69. Pada korpus Databeat berubah 18 putusan, semuanya
    kembali sama dengan 1.4.2; pada 84 perintah Pochi tidak ada yang berubah.
  - Format tanggal seperti `date "+%Y-%m-%d %H:%M"` tidak lagi dikira variabel cmd (dulu DITANYA), dan
    `find . -name '*.pyc' -not -path './.git/*' -delete` tidak lagi DITOLAK. Hanya bentuk sederhana yang
    lolos: penyaring `-name`/`-path` ada sebelum `-delete` dan di tiap sisi `-o`, satu `-delete`, tanpa negasi
    berkurung, folder awal bukan folder pagar. Selain itu `-not -path` ke folder pagar tetap ditolak. Batas: variabel cmd
    satu huruf (`%X%`) tanpa kata `cmd` tidak lagi dibaca (Bash dan PowerShell tidak mengembangkannya), dan format
    tanggal masih DITANYA bila perintahnya memuat kata `cmd` (mis. folder `cmd/` di proyek Go).
  - Batas lama, sama dengan 1.4.2: `find` ber-`-delete` yang tidak menyebut berkas atau folder pagar tidak ditahan,
    walau tanpa penyaring. (Ditutup di 1.5.1. Syarat "satu `-delete`" di atas tetap berlaku untuk
    pengecualian `-not -path` ke folder pagar.)
  - Pada 3125 perintah nyata Databeat, 152 putusan 1.5.0 berbeda dari 1.4.2 sebelum perbaikan. 18 salah tangkap di
    atas sudah hilang; sekitar 14 masih salah tangkap (pola regex di dalam `$(..)` atau heredoc dikira nama berkas
    rahasia; cara menghindarinya di KIT_UPDATE 1.5.0 butir 8; 11 di antaranya tidak lagi ditolak di 1.5.1); sisanya aturan 1.5.0 yang disengaja.
  - Modul UI 26 dan `ESSENTIAL_STACK.md`: agent boleh menyambung ke WebView aplikasi desktop uji yang ia luncurkan
    sendiri dengan data contoh (salinan database asli hanya atas izin User). Tiga sebutan nama proyek di modul aturan disamarkan.
  - PITFALLS P-018 sampai P-022 dan `OPERATIONS.md` 6A: dugaan ditulis sebagai dugaan; tambah kemungkinan VM tertahan
    di host penyedia. Playbook P.5.2 dan `CARA_PAKAI.md`: merge PR Revert bisa berarti deploy, migrasi tidak ikut batal.
  - `cek_kit.py`: pesan JALUR menyebut cara nyata menandai jalur rencana/riwayat (tulis tanpa kutip balik).
- **Pagar, batas yang dipilih (keputusan User 19 Des 2026)**: pagar 1.5.0 berhenti di tahap 3e. Tahap 4 sampai 5c
  ("yang tidak dikenal ditanya" dan daftar putih sempit; review R7-R12 tidak lulus) DIBATALKAN karena tiap tambalan
  membuka bentuk lain dan membuat perintah harian terlalu sering ditanya. Prinsipnya: pagar menahan bahaya dalam bentuk
  yang wajar; bentuk yang tidak lazim dicatat, bukan dikejar, dan yang rusak dipulihkan dari git.
  - Ukuran (folder kerja = akar proyek): 40 perintah berbahaya yang wajar (baca `.env`, push ke `main`, force push, hapus
    pekerjaan, tulis berkas pagar) tertahan 40; di 1.4.2 tertahan 38. 54 perintah harian buatan: 2 ditanya, 0 ditolak; di 1.4.2
    1 ditanya (bedanya `npx vitest run`, yang lolos bila paketnya sudah terpasang di proyek).
  - Lebih longgar dari 1.4.2: 39 dari 2600 kasus probe: 37 menjadi lolos, 2 menjadi ditanya. `sed` dengan flag `e`
    ke berkas pagar juga turun dari ditolak menjadi ditanya. Semua yang lolos adalah heredoc
    dengan kata penutup yang tidak lazim atau yang dibuka di dalam `$(case ..)`, `${x:-$(..)}`, atau backtick; heredoc biasa tetap ditolak bila isinya atau perintah sesudahnya berbahaya.
  - Temuan review R6-R12 TIDAK ditutup di versi ini. Batas yang perlu diketahui: hapus dari dalam folder pagar
    (`cd .claude` lalu hapus semua), nama berkas lewat pipa (`xargs`), pengaturan `git -c`/variabel lingkungan yang
    menjalankan program, kode interpreter yang merakit nama, dan skrip yang ditulis lalu dijalankan.
- **Perbaikan review R1-1.5.0-dok (independent-reviewer: TIDAK LULUS; specialist-security: AMAN DENGAN CATATAN)**:
  - Modul 48 "Uji urutan hook" kini HANYA di folder sandbox sekali pakai (repo baru, remote palsu `file://`, `.env`
    palsu buatan User), menguji juga perintah tersembunyi sesudah awalan aman dan menolak hook yang menulis ulang
    input (`updatedInput`). Sebelumnya uji itu menyuruh menjalankan `git add .`, membaca `.env`, dan force push di
    repo proyek (TINGGI).
  - `cek_kit` cek berkas rahasia terlacak: pencocok sama dengan pagar (`tools/daftar_rahasia.py` + tambahan
    proyek; templat `.env.example.local` tidak lagi GAGAL, `*.pem`/`*.key` dsb. kini RAHASIA-TERLACAK), nama berkas
    didekode UTF-8 (sebelumnya nama non-ASCII membuat cek_kit crash di Windows), galat git = PERINGATAN.
  - `cek_kit` TAUTAN: satu peringatan per berkas (dulu satu per tautan); `git check-ignore` memakai `--` dan galat
    git/habis waktu tidak lagi menghentikan cek (RENDAH).
    OPERATIONS bagian 6A di akhir berkas dikenali; `--uji` tidak crash di proyek (tanpa `templates/`).
  - `cek_pembaruan`: teks dari registri hanya dicetak bila berbentuk versi/sha (19F); pengalihan ke host lain
    ditolak, jawaban dibatasi 2 MB, jalur `..` dilewati; baris "Versi Claude Code" bukan versi alat; bentuk
    `git+...git@<commit>` dikenali; tag berawalan (`skill-v4.13.19`) dibandingkan nomornya saja.
  - Playbook D.3 (pill/badge) disamakan dengan modul UI 22: aturan merek proyek di `DESIGN_SYSTEM.md`.
  - ESSENTIAL_STACK: REA dipindah ke pola usul + ACC; `npx` selalu berversi; owasp dan Impeccable lewat `git clone`
    + checkout commit; codegraph TIDAK dipasang sampai #3731 jelas; URL resmi codegraph/Headroom; larangan sambung
    ke Chrome User untuk Chrome DevTools MCP dan agent-browser; lokasi setelan telemetri; daftar global dilengkapi;
    `.graphifyignore` disalin dari `tools/daftar_rahasia.py`; TokenEconomizer `microskills=off` dan catatan
    penyimpanan ringkasan.
  - Modul 47 C: `claude mcp add`/`claude plugin install` hanya sesudah ACC; daftar alat yang dijaga pagar
    dilengkapi; proxy mencakup Bedrock/Vertex, `apiKeyHelper`, `HTTPS_PROXY`. Modul 43F butir 8: loop tetap dengan
    pagar aktif. RESOURCES: label [BAHAYA] untuk context-mode, Ralph Loop, Claude Code Router. `/mulai-sesi`:
    langkah 10 menyebut akses jaringan dan berkas `logs/`.
  - Pagar: `npx <paket>` yang tidak ada di `node_modules/.bin` proyek DITANYA (diunduh dan langsung dijalankan;
    `npx tsc` tanpa TypeScript terpasang = paket npm `tsc` lain). `claude mcp add|add-json|remove` dan
    `claude plugin install|uninstall|marketplace|enable` DITANYA. Bukti merah: ketujuh contoh lolos di pagar
    63ff734. test_guards 1472 kasus; korpus 771: 4 putusan lebih ketat (2 `cd .git`, 2 `npx` tanpa node_modules).
  - Belum dikerjakan (dicatat untuk User): hook matcher `mcp__.*` (alat MCP tetap di luar pagar).
- **Kesiapan pulih dan "server down"** (usulan User dari kejadian satu proyek produksi, 2026: produksi mati lama,
  pemantau dan backup di server yang sama; ACC User 17 Des 2026):
  - Templat `OPERATIONS.md`: bagian 6A "Server down" (tabel bentuk galat -> letak masalah, urutan 7 langkah, isian
    proyek); bagian 5 memuat target RTO/RPO, volume berkas, kredensial backup terpisah, bahan bangun ulang, gladi.
    Data diselamatkan dulu HANYA bila backup luar terbaru lebih tua dari RPO; selain itu pemulihan layanan dulu
    (menyatukan usulan dengan 50 C.4).
  - Modul `siklus-hidup-proyek.md` 50 C.2: butir 7 "Kesiapan pulih" (RTO/RPO tertulis, backup 3-2-1-1-0 termasuk
    volume berkas, pemantau dan DNS di luar penyedia server, skrip operasional di repo, tahan tumbang, gladi bangun
    ulang) jadi syarat Sprint Hardening; fail2ban dan uji jalur konsol penyedia naik jadi wajib (butir 2).
  - `PITFALLS.md` P-018 sampai P-022. Playbook M.3 (fail2ban wajib, MaxStartups) dan W.2 (3-2-1-1-0, volume berkas,
    retensi, kredensial terpisah, gladi bangun ulang).
- **SEO dan akun cloud** (permintaan User 16 Des 2026; ACC 17 Des 2026; fakta dicek ke dokumentasi resmi Google
  17 Des 2026):
  - Hardening E: web publik tidak Go Live sebelum checklist SEO R.3 selesai dan Search Console terverifikasi atas
    nama akun bisnis. Hardening C: akun cloud aman (50 C.2 butir 8).
  - Playbook R.3.6 baru (gerbang, pemilik Search Console, halaman terbaca tanpa JavaScript, pindah domain 301/308 +
    Change of Address, hreflang, keputusan crawler AI di `robots.txt`); batas karakter judul/deskripsi ditandai
    heuristik (Google tidak menetapkan batas resmi); Core Web Vitals lapangan.
  - Playbook K.3 baru (tata kelola akun cloud: pemilik bisnis lebih dari satu, MFA, peran minimum, service account
    tanpa kunci JSON, pembatasan kunci API, OAuth consent screen) dan Z.2 baru (budget, alert TIDAK menghentikan
    biaya, kuota API berbayar). Kalender perawatan bulanan: Search Console dan tagihan cloud.
  - Daftar rahasia tidak ditambah pola nama kunci service account (nama bawaan tidak berpola tetap); pemindai isi
    rahasia sudah menangkap blok private key di dalamnya dan kunci API Google.
- **Checklist keamanan pra-rilis** (bahan User 17 Des 2026: "18 celah aplikasi vibe-coded"; 14 sudah wajib di kit;
  ACC 17 Des 2026):
  - Playbook I.7 ditambah: 10a cegah RCE (tanpa eval/exec pada input, shell dengan argumen terpisah, deserialisasi
    aman), 10b pengingat prompt injection dan izin alat AI (aturannya tetap di modul 49), 11 autentikasi bawaan
    tertutup (rute publik dikecualikan satu per satu), 20a object storage privat secara bawaan; tabel I.7.8 baris 13-14.
  - I.7 kini dirujuk dari Hardening C (modul sprint + TASKS), specialist-security (review rilis), dan checklist code
    review AR.9 butir 4 (mass assignment, RCE, storage publik). Sebelumnya I.7 tidak dirujuk dari mana pun.
- **Essential Stack: skill UI di Claude Code, alat baru, telemetri mati** (D1 16 Des 2026; keputusan User 18 Des 2026
  setelah riset lanjut; fakta versi dicek ke README/rilis resmi 18 Des 2026):
  - Skill UI blok E (Anti-Slop, ui-ux-pro-max, Emil, Modern Web Guidance) kini DIPASANG agent di Claude Code untuk
    proyek ber-UI; Avoid AI Writing dan skill di Claude Design tetap dipasang User. Modul UI 20, `/mulai-sesi`,
    `KIT_UPDATE.md` langkah 8, `CARA_PAKAI.md`, dan playbook AF.6 butir 31 disesuaikan.
  - Wajib bersyarat baru: Playwright CLI (verifikasi UI oleh agent, utama; profil di memori, tanpa `attach`/
    `--persistent`), agent-browser (cadangan; tanpa `--cdp`/`--auto-connect`; pengecualian keduanya: lihat "Uji cabang"), Impeccable (skill saja, tanpa hook,
    offline, telemetri mati), claude-code-owasp (panduan saat menulis kode). REA (bagian 3H: `--dry-run` dulu,
    salinan terpatok di `~/.agentforge/alat/rea`, registrasi MCP scope `local` per proyek) diusulkan agent dan
    dipasang sesudah ACC User per proyek (MCP pembaca berkas, tidak dijaga pagar; review 1.5.0). Semua `npx`
    dijalankan dengan versi (`npx <paket>@<versi>`); folder skill dari repo diambil dengan `git clone` + checkout
    commit, bukan `npx degit`. Playwright MCP tidak lagi "boleh dengan alasan".
  - Bagian 3I "siap pasang saat dibutuhkan" (satu ACC per proyek, konfigurasi aman tertulis): TokenEconomizer,
    codegraph, Chrome DevTools MCP, Headroom (library saja). Tidak dipasang: rtk, claude-mem, Craft Anything;
    context-mode ditahan sampai pagar mencakup alat MCP.
  - Aturan pilih di bagian 4: Playwright CLI vs agent-browser vs library; UI baru vs UI lama; owasp vs Cloudflare vs
    Semgrep; Graphify vs codegraph.
  - Bagian 0B butir 5: telemetri dan cek pembaruan otomatis dimatikan untuk semua alat.
  - SkillSpector (F1): perintah kit `skillspector scan <path> --no-llm` (tanpa itu isi skill dikirim ke penyedia
    model), pasang terpatok dengan `--python 3.13`, catatan OSV.dev. Playbook AK diperbarui lewat master.
  - Graphify (K-B): versi dipatok minimal 0.9.70 (GHSA-pcc4-rvhr-2pr8), `.graphifyignore` berisi Daftar Rahasia
    sebelum graf pertama, log kueri dimatikan, jangan mengindeks repo tak tepercaya di Windows.
- **Aturan agent dari riset alat** (F2-F7, F9, K-A, K-C; ACC User 17-18 Des 2026):
  - Modul 47 C butir 6 (K-A): alat MCP (`mcp__*`) tidak dijaga pagar kit; ACC pemasangan MCP wajib menyebut
    kemampuan baca/tulis/shell, MCP berkemampuan shell tidak dipasang di proyek yang menyimpan rahasia di folder
    proyek, tanpa auto-allow `mcp__*`.
  - Modul 47 C butir 7 (F3): proxy/gateway di jalur API model (`ANTHROPIC_BASE_URL`, OmniRoute, Headroom proxy,
    rtk-proxy, router berbayar) = ACC.
  - Modul 43F butir 8 (F4): loop agen otomatis wajib batas iterasi, waktu, biaya; berhenti setelah 3 gagal; tanpa push.
  - Modul 48 (F5, K-C): plugin yang menulis pengaturan agent atau menyetujui pemanggilan alat = ACC; uji urutan hook
    (3 perintah harus tetap DITOLAK, 1 DITANYA) sebelum alat ber-hook PreToolUse dipakai bersama pagar kit.
  - Modul 46D butir 6 (F2): skill di luar Essential Stack yang dipakai rutin dinilai dengan/tanpa skill pada 2-3 task
    nyata; dinilai ulang saat model utama diganti.
  - Modul 29 C3 (F6): penanda `[PERLU KLARIFIKASI: ..]`, `[ASUMSI: ..]`, `[DIKECUALIKAN: .. - disetujui User ..]`.
  - `PROMPT_PROYEK_BARU.txt` butir 7 (F7): `docs/PROJECT.md` memuat KONTRAK SCOPE (jalur boleh diubah, area
    baca-saja, tindakan terlarang khusus proyek). `KIT_UPDATE.md` bagian 3: "Pembaruan ke 1.5.0".
  - Playbook R (F9): halaman kebijakan pengembalian dana/pembatalan untuk produk berbayar. Butir F9 lain (kunci di
    riwayat chat agen, source map, password bawaan, tanda tangan webhook, rahasia di riwayat Git, batas biaya,
    404, og:image) sudah ada di playbook I.7/R.3/Z.
- **`cek_kit.py` mode proyek** (B, F6, I6; uji mandiri 48 -> 69 kasus; diuji baca-saja pada Pochi dan Databeat):
  - JALUR/TAUTAN (PERINGATAN): jalur di kode sebaris `docs/PROJECT.md`, `ARCHITECTURE.md`, modul `proyek-*` yang tidak
    ada di repo, dan tautan Markdown relatif yang rusak. Satu peringatan per berkas (jumlah + 5 contoh). Dilewati:
    nama cabang/paket (segmen pertama bukan folder repo), glob/placeholder, `berkas.py::simbol`, `berkas.py:12`,
    `modul.fungsi`, awalan nama (`db/migrations/003`), jalur yang diabaikan git, berkas opsional kit.
  - PENANDA (PERINGATAN): `[PERLU KLARIFIKASI:`, `[ASUMSI:`, `[DIKECUALIKAN:` di `docs/*.md` dan dokumen spesifikasi
    root (di luar kode).
  - ENV-TERLACAK (GAGAL): `.env`/`.env.*` selain templat terlacak git (19C butir 7; hanya nama, isi tidak dibaca).
  - PULIH (PERINGATAN): `OPERATIONS.md` bagian 5/6A masih isian templat atau belum ada, dan README berfase LIVE
    tanpa `OPERATIONS.md`. Fase dikenali dari baris tabel maupun butir `- **Fase**:`.
- **Modul UI** (D2-D4, ACC User 16 Des 2026):
  - "Larangan visual" (12 butir disaring dari playbook D.7.2) di bagian 20; boleh dilanggar hanya bila
    `DESIGN_SYSTEM.md` proyek memutuskannya sadar dengan alasan.
  - Bagian 22 (pill/badge tanpa warna latar) adalah aturan merek satu proyek (Databeat): kini dipindah ke
    `DESIGN_SYSTEM.md` proyek pemiliknya; bagian 22 kit hanya menjelaskan pemindahannya. `KIT_UPDATE.md` 1.5.0
    butir 5 untuk Databeat.
  - Bagian 26: Playwright (library dan CLI) dihitung sebagai pembungkus bila headless, profil sementara, tanpa
    `attach` (pengecualian WebView aplikasi uji: lihat "Uji cabang"); butir 2, 4, 6 tetap berlaku, lebar HP lewat
    viewport Playwright.
- **`tools/cek_pembaruan.py` (BARU, E/D5, ACC User 16 Des 2026)**: membaca `ASAL-PEMASANGAN.txt` proyek dan
  `~/.agentforge/alat/*`, membandingkan versi/commit terpasang dengan rilis terbaru GitHub, PyPI, npm, crates.io, dan
  hanya melapor (tidak memasang). Mingguan lewat `/mulai-sesi` (`--jika-jatuh-tempo`, HANDOVER_PROTOCOL 2.2 langkah
  10). Tanggal cek tidak dicatat bila semua kueri gagal, supaya
  pengingat muncul lagi. Uji mandiri 17 kasus, masuk CI. ESSENTIAL_STACK 7: langkah sekali User "Watch > Custom > Releases + Security
  alerts" di repo alat inti.
- **RESOURCES.md (H, bagian pertama; F8)**: tabel "Status alat hasil riset 1.5.0" sebelum BLOK A (27 alat: masuk
  Essential Stack, siap pasang 3I, ditahan, tidak dipasang, katalog, belum diriset; mengganti catatan lama bila
  berbeda). BLOK F ditambah 11 baris [BAHAYA] (Skillpedia, REA_Skill, craft-anything-overseer, hook rtk, Obscura,
  my-office, omp, skrip pengubah sistem, tema Antigravity auto-install, OSINT CCTV, pola "tempel tautan lalu
  install"); baris Craft Anything dan claude-mem diperbarui. Dokploy: advisory Nov 2026 dan 3 syarat.
- **RESOURCES.md dipilah (H, bagian kedua; keputusan User 16 Des 2026)**: tinggal katalog skill, plugin, MCP, rules, dan
  alat agent (BLOK A, B, E, F; 180 KB menjadi 93 KB).
  - Pindah ke playbook: pustaka UI, ikon, dan inspirasi (D.8), alat keamanan opsional (I.11), stack dan layanan (L.4),
    alat SEO (R.3.7), 3 syarat panel deploy (AI.4). Peta pindahan di awal `RESOURCES.md`.
  - BLOK G sampai J dan entri yang tidak dibawa diarsipkan pemelihara di luar repo; isinya tetap ada di riwayat git
    (tag sebelum 1.5.0).
  - Data Archify, Diagram Design, dan Anti-Slop diperbarui. BMAD, GSD, dan Task Observer dicatat "Tidak dipakai".
- **Panduan pemulihan (playbook P.5)**: berkas terhapus atau rusak, salah push atau merge, rahasia bocor. Ringkasannya
  untuk User di `CARA_PAKAI.md` "Bila ada yang rusak"; `HANDOVER_PROTOCOL.md` 4.5 merujuk ke sana. Aturan ACC tidak
  berubah. Yang diuji di repo buangan: `git show .. > berkas`, `git show :berkas`, `git fsck --lost-found`, `git reflog`,
  cabang pulih. Yang belum diuji jalan: `git restore`, `git revert`, push komit lama ke cabang baru. Langkah GitHub
  dicek ke dokumentasi resminya 20 Des 2026.
- **Alat kit (temuan uji akhir 20 Des 2026)**: `buat_pdf.py` gagal mencetak lewat Edge terbaru di Windows, karena Edge
  meluncurkan ulang dirinya dan kembali sebelum PDF selesai ditulis (cek diagram Mermaid ikut membaca DOM kosong).
  Ditutup dengan opsi `--edge-skip-compat-layer-relaunch`. Batas `test_guards` di `banding_kit.py --uji-salin` naik dari
  600 ke 1500 detik: dengan 1937 kasus, uji itu memakan 6,5 sampai 10 menit di Windows.
- **Nama proyek disamarkan** (keputusan User 20 Des 2026): `PITFALLS.md` dan playbook ikut tersalin ke setiap proyek, jadi
  asal pelajaran ditulis "proyek produksi", bukan nama proyeknya.

---

## AgentForge 1.4.2 — 16 Desember 2026

Status: **Diterima User (16 Desember 2026).** Rilis cepat: celah TINGGI hasil uji Windows (Pochi) dan laporan
penerapan 1.4.1 (Databeat), ditambah perbaikan kecil alat dan dokumen. Pagar berubah: setiap perubahan dibuktikan
merah di pagar lama dan hijau di pagar baru, lalu direview independent-reviewer dan specialist-security baru tiap
putaran (pelonggaran `find` yang sempat ditambahkan dicabut karena menjadi regresi). test_guards: 1253 kasus.

- **Pagar, celah yang ditutup** (hanya MENAMBAH penolakan dibanding 1.4.1):
  - Nama berkas bentuk Win32 dinormalkan sebelum dicocokkan ke daftar rahasia dan berkas pagar: titik dan spasi di
    akhir komponen jalur, akhiran `::$DATA` dan aliran NTFS `:<nama>`. Berlaku di `guard_bash` (Bash dan
    PowerShell) dan `guard_files`, juga untuk folder pagar utuh (`.claude`, `.agents`) dan folder `.git` (kini juga
    tidak peka huruf). Uji Windows Pochi membuktikan PowerShell 5 membaca atau menimpa berkas asli lewat bentuk itu
    (Git Bash tidak).
  - `git commit/tag/notes -F/--file/-t/--template <berkas>`, termasuk kluster pendek (`-sF<berkas>`): berkas pesan
    diperiksa terhadap daftar rahasia (hanya `-m/--message` yang dilewati, seperti sebelumnya). Laporan Databeat #1.
  - Target tulis `git archive -o/--output`, `format-patch -o/--output-directory`, `bundle create` (juga dengan
    `--version <n>`), dan `--output` pada `stash show`/`reflog` diperiksa sebagai berkas terlindung, juga relatif
    terhadap `git -C <folder>`. Laporan Databeat #2.
  - `cmd` yang dipanggil dari Git Bash dengan `//c`, `//k`, atau `//r`, bentuk menempel `/c<perintah>`, dan sakelar
    lain di depannya (`/d/c`), kini diperiksa seperti `cmd /c` (sebelumnya seluruh perintah lolos tanpa
    pemeriksaan). Shell yang perintahnya tidak bisa dipastikan (mis. `sh -v <berkas>`, yang mencetak isi berkas)
    tidak lagi dilewati: argumennya diperiksa seperti perintah biasa.
  - Batas waktu pemeriksaan: perintah Bash/PowerShell di atas 16 KB ditolak tanpa diperiksa, dan pemeriksaan yang
    belum selesai dalam 10 detik berakhir dengan TOLAK (sebelumnya perintah tertentu bisa membuat pemeriksaan
    melewati batas waktu hook). Berlaku juga lewat adapter Antigravity. Waktu pagar proyek
    (`pagar_proyek.py`) termasuk dalam tenggat itu; tenggat dihitung sejak pemeriksaan dimulai (waktu mulai `sh` dan
    Python di luarnya). `test_guards.py` mengulang sekali kasus yang kena tenggat dan melaporkannya terpisah (mesin
    lambat).
  - Batas waktu hook PreToolUse Claude Code di `.claude/settings.json` naik dari 15 ke 30 detik (sama dengan adapter
    Antigravity). Uji cabang membuktikan hook yang habis waktu DILOLOSKAN platform tanpa pemeriksaan; 15 detik terlalu
    tipis di mesin sibuk. `test_guards.py` memeriksa nilai ini (minimal 30).
  - Perintah bersarang melewati batas kedalaman pemeriksaan (termasuk `find -exec`) kini ditolak (sebelumnya
    dilewati tanpa putusan). Substitusi perintah yang ditulis dengan escape di dalam `eval` kini diperiksa.
  - `env -S`/`--split-string` (juga singkatannya) dan `env.exe`: string itu diperiksa sebagai perintah. Pembungkus
    dengan akhiran `.exe` dikenali.
  - Unduhan yang dialirkan ke shell atau interpreter kini dikenali juga lewat jalur penuh, nama berkutip,
    pembungkus, dan pipa bertingkat (sebelumnya hanya nama polos tepat sesudah pipa pertama). Pemeriksaannya
    berwaktu linear (ada uji waktu untuk masukan patologis). Jalur baca data `| python -c '<kode>'` tidak berlaku
    bila sesudahnya ada pipa lain, atau bila kodenya memuat `|`/`&` (salah tolak kecil yang diterima).
  - Target `find -fprint/-fprint0/-fprintf/-fls <berkas>` diperiksa sebagai target tulis (berkas pagar, rahasia,
    dan isi `.git/`).
- **Pagar, pelonggaran yang disengaja (satu):**
  - Unduhan yang dialirkan ke `python` dengan bendera sebelum `-c` (mis. `python -I -c '<kode baca data>'`) kini
    DITANYA, bukan ditolak. `python -i` tetap ditolak (REPL membaca unduhan sebagai kode).
- **Alat:**
  - `banding_kit.py`: saran "pindahkan isi khusus proyek" untuk `test_guards.py`, `AGENTS.md`, dan
    `daftar_rahasia.py` hanya muncul bila berkas proyek beda dari kit pada tag versi proyek (uji cabang 1.4.1:
    muncul walau berkas identik dengan kit lama).
  - `test_guards.py` dan alat `tools/` mencetak UTF-8: sebelumnya gagal `UnicodeEncodeError` saat keluaran
    dialihkan ke berkas di Windows (cp1252) dan ada label atau nama berkas non-ASCII. `cek_gerbang_push.py` membaca
    keluaran alat anaknya sebagai UTF-8 (tanpa itu gerbang push crash pada nama berkas non-ASCII).
  - Skill `/cek-produksi` mencari judul "Sinyal Produksi" tanpa peka huruf, di root maupun `docs/`, juga di berkas
    yang belum dikomit (lewat `rg`, yang tidak membaca `.env`).
- **Aturan dan dokumen:**
  - 19C butir 9: `.env` di laptop pengembang boleh ada asal isinya nilai pengembangan; kredensial produksi hanya
    di server.
  - 44 butir 2d dan templat delegasi: brief memuat daftar BACA (jalur persis, bila bisa bagian) dan JANGAN BACA.
  - `KIT_UPDATE.md`: Semgrep 1.38 ke atas tidak jalan lewat `python -m semgrep` setelah folder venv dipindah (buat
    ulang venv); jumlah kasus `test_guards.py` di proyek boleh beda dari angka kit asal 0 gagal.
  - `PITFALLS.md` P-013 sampai P-017 dari kandidat pelajaran Databeat: tes merah hanya di regresi penuh, kunci
    bersama yang basi, alat migrasi yang percaya catatan, galat mentah di log, pemeriksa kuota yang lolos saat
    status tidak terbaca.
  - Status 1.4.0 dan 1.4.1 di berkas ini: diterima User.
- **Celah yang dipindah ke 1.5.0** (keputusan User 16 Des 2026: pendekatan pagar baru, normalisasi nama plus
  tanya untuk kata dinamis, menggantikan tambal per kasus): semua butir "sasaran 1.4.2" di entri 1.4.1 selain yang
  ditutup di atas. Tetap dilarang 19C butir 8. Ditambah temuan review 1.4.2 (celah lama, bukan regresi; rincian
  disimpan pemelihara di luar repo): beberapa bentuk penulisan nama berkas dan cara memanggil perintah yang belum
  dinormalkan pagar (Windows dan shell), daftar hitam kata pada pembacaan data unduhan (sasaran: daftar putih
  sempit), dan stderr alat kit belum UTF-8.
- **Salah tolak yang diketahui (sasaran 1.5.0):**
  - `find` yang menyebut nama rahasia sebagai pola (`-name '.env*'`, `-not -path '*/.git*'`, `-newer .env`) tetap
    ditolak seperti 1.4.1 (laporan Pochi). Pengecualian yang sempat dibuat di 1.4.2 dicabut: di Windows `find` bisa
    dialihkan ke `find.exe` yang membaca ISI berkas, dan setiap batasan bisa dilewati dengan cara lain.
  - Pesan commit `-m` yang memuat teks unduhan dialirkan ke `python` ditolak sebagai pipe-to-shell (pemeriksaan
    teks mentah tidak sadar kutip; ditemukan 16 Des 2026).
  - Pengalihan `2>&1` ditolak sebagai tulis ke berkas pagar bila folder kerja sesi berada di dalam folder pagar
    (mis. `.claude/hooks`); ditemukan 16 Des 2026.
  - `git grep "\.env"` ditolak, padahal `rg "\.env"` diizinkan.
  - Pipa sesudah kata unduhan di mana pun dalam perintah ikut diperiksa (juga bila kata itu hanya pola pencarian).
  - Pemeriksaan nama rahasia per kata lebih lambat dari 1.4.1 (dibatasi tenggat 10 detik; dipercepat di 1.5.0).
  - Perintah sah di atas 16 KB (mis. heredoc pesan commit sangat panjang) kini ditolak (keputusan User): pecah
    perintahnya, atau tulis datanya ke berkas lalu rujuk berkasnya (mis. `git commit -F <berkas>`). Di mesin yang
    sangat lambat, perintah yang pemeriksaannya lewat 10 detik juga ditolak.

## AgentForge 1.4.1 — 15 Desember 2026

Status: **Diterima User (16 Desember 2026).** Perbaikan dari laporan penerapan 1.4.0 (Databeat), putaran uji
1.4.0, dan pindahan pemeliharaan kit ke Claude Code. Pagar berubah: setiap perubahan dibuktikan merah di pagar lama
dan hijau di pagar baru, lalu direview independent-reviewer dan specialist-security baru (7 putaran), ditambah
review independen atas seluruh diff di gerbang push.

- **Pagar, celah yang ditutup** (semua hanya MENAMBAH penolakan dibanding 1.4.0):
  - Target pengalihan yang menempel pada `)` atau `}`: `(echo x >AGENTS.md)`, `echo x > >(tee AGENTS.md)`,
    PowerShell `& {echo x >AGENTS.md}`, `{echo x >AGENTS.md}.Invoke()`, `& {echo x >AGENTS.md}#c`.
  - Nama dengan `$'..'` atau ekspansi kosong tanpa kutip (`$()`, `$( )`, `$''`, `$""`; `${}` yang di bash galat
    diperlakukan sama) di awal, tengah, atau akhir, pada pembacaan rahasia dan target pengalihan (belum pada
    argumen perintah tulis lain): `cat <$'.env'`, `cat $'.env'`, `cat .env$()`, `cat .e$()nv`, `echo x >AGENTS$().md`.
  - Pengalihan masukan berawalan digit (`cat 0<.env`).
  - `git log/show/diff --output=<berkas>` (dan singkatannya) diperiksa sebagai target tulis.
  - Backtick di dalam kutip ganda dengan `\"` (`echo "\`echo x > \"AGENTS.md\"\`"`).
  - Escape kutip di luar kutip (`echo \"x > AGENTS.md "y"`); pengalihan dipindai pada dua bentuk (cara 1.4.0 dan
    sadar-escape) dan ditolak bila salah satu menemukannya, termasuk PowerShell yang tidak mengenal `\` sebagai escape.
  - Trailer commit: pengecualian `>` di pesan `-m` kini gagal-tertutup bila perintah memuat `$(`, backtick, `${`,
    heredoc, `)#`, CR/VT/NBSP, atau `\`+baris baru; `#` hanya dianggap komentar sesudah spasi, tab, atau baris baru
    (celah lama sejak 1.2.6).
- **Pagar, pelonggaran yang disengaja (dua):**
  - Pengecualian trailer commit kini mengenali `git -C <folder>` dan `git -c <nilai>` sebelum `commit` (kejadian nyata:
    komit di folder kerja ditolak karena alamat email di trailer).
  - `git log/shortlog/rev-list/whatchanged`: nilai MENEMPEL `--grep=`, `--author=`, `--committer=` tidak dibaca sebagai
    berkas bila semua karakternya dalam daftar putih (huruf, angka, spasi, `. * + ? ^ [ ] = : / @ _ -`). Bentuk
    terpisah (`--grep "x"`) diperiksa seperti 1.4.0. Argumen berkas lain tetap diperiksa (`git log --grep=x .env` ditolak).
- **Pengecualian regex `node -e/-p` dibuang** (sempat ditambahkan di 1.4.1 lalu dibatalkan atas keputusan User karena
  bisa diakali): node kembali diperiksa seperti 1.4.0, jadi `node -e "...match(/a(.*?)b/)"` tetap ditolak.
- **Alat:** `cek_kit.py` dari dalam worktree mencari workspace milik repo utama (`akar_repo_utama`, sama dengan
  `siapkan_workspace.py`); `banding_kit.py` tidak membawa `CLAUDE.local.md` ke proyek, juga dari subfolder kit.
- **Dokumen:** `KIT_UPDATE.md` bagian 4: rilis lewat folder kerja worktree, PEMELIHARA yang push cabang rilis, proyek
  menguji cabang dari GitHub (alur bundle dihapus), dan syarat lulus putaran uji dibakukan. Bagian 3 (pembaruan ke
  1.4.0): tes proyek yang mengunci daftar hook di `settings.json`, dan peringatan bahwa memindah folder merusak
  peluncur `.exe` venv Python dan konfigurasi MCP. Skill `/cek-produksi` dan modul 50 D2 merujuk JUDUL "Sinyal
  Produksi" di `OPERATIONS.md`, bukan nomor bagian. `CARA_PAKAI.md`: baris rilis kit mengikuti alur baru.
- **Salah tolak yang tersisa (diketahui, aman karena gagal-tertutup):** `node -e` dengan regex `.*` (sengaja);
  `git log --grep "x"` bentuk terpisah; nilai `--grep=` dengan karakter di luar daftar putih; CR/NBSP di perintah
  commit bertrailer; `python -c` dengan teks non-ASCII; `(cat <.env.example)` dan `x=$(<.env.example)`; variabel
  yang namanya diawali nama rahasia (`echo $id_rsa_path`); `$.env` di teks berkutip (JSONPath `jq '$.env'`); bash
  `echo x >AGENTS.md#c` (di bash `#` di tengah kata bukan komentar); `cat .env.example$()`.
- **Celah lama yang belum ditutup, sasaran 1.4.2** (semua butuh pengelakan sengaja dan tetap dilarang 19C butir 8;
  rincian contoh disimpan pemelihara di luar repo karena repo ini publik):
  - TINGGI: semantik kutip dan backtick PowerShell saat membaca berkas rahasia, termasuk kutip tipografis.
  - SEDANG: kutip, escape, atau escape ANSI-C di dalam kata target pengalihan; ekspansi kosong di dalam target
    berkutip dan ekspansi kosong bersarang; ekspansi kosong dan `$'..'` di argumen perintah tulis selain pengalihan.
  - SEDANG: target pengalihan atau nama berkas yang dinamis (substitusi perintah, variabel tak terisi, glob, brace
    expansion, blok skrip PowerShell yang dibuat dari teks).
  - SEDANG: `tee` dengan lebih dari satu berkas tujuan.
  - PERLU DICEK di Windows: nama berkas dengan titik di akhir (normalisasi jalur Win32).
  - RENDAH: penutup `]`; `--output` di subperintah git lain dan relatif terhadap `git -C`; `archive -o`,
    `format-patch -o`, `bundle create`; nama interpreter yang dirakit; `NODE_OPTIONS`.
  - Batas yang tetap dibiarkan (19C butir 9): nama yang dirakit dari potongan, `mapfile` dari `ls -A`.

---

## AgentForge 1.4.0 — 14 Desember 2026

Status: **Diterima User (14 Desember 2026).** Rilis fitur besar dari pilot model cascade (36 sub-task nyata dan uji coba di
Pochi dan Databeat: 94% diselesaikan Haiku, 61% lolos percobaan pertama, 2 naik ke Sonnet), praktik tim besar
(review AI per PR, umpan balik produksi), dokumen untuk developer/engineer, workspace di luar repo, versi aplikasi,
dan jebakan umum lintas proyek.

- **Tabel model bagian 43 (final dari pilot):** `worker-ringan` (Haiku) menjadi pelaksana PERTAMA sub-task S/M risiko
  LOW/MEDIUM: bug, tes, refactor, konfigurasi, fitur tanpa tampilan, dan UI dengan syarat UI (kriteria letak yang
  diukur, teks terpanjang di lebar terkecil, tangkapan layar dilihat reviewer). Tes yang menjaga pengaman dibuktikan
  dengan mutasi. Ukuran L, migrasi, keamanan, pagar, rilis tetap di Main Agent (tingkat kuat). Templat delegasi
  mendapat PERTANYAAN WAJIB SPESIFIKASI (tes pengunci, langkah yang ditolak pagar, fakta vs dugaan, kapan data
  dimuat ulang, kriteria tampilan, mutasi, keputusan terbuka) dan aturan lapor sekali / hentikan proses latar.
- **G9 gerbang push: review AI seluruh diff cabang** (`cek_gerbang_push.py --review`): subagen independent-reviewer
  BARU mereview `<default>...<cabang>` pada SHA ujung; VERDICT lulus wajib sebelum menawarkan push. Skill
  `/gerbang-push` dan 36B diperbarui; "8 gerbang" menjadi "9 gerbang".
- **Putaran umpan balik produksi** (siklus-hidup-proyek 50 D2, `OPERATIONS.md` bagian 8, skill baru `/cek-produksi`):
  sinyal produksi yang diekspor User (bukan akses langsung agent) dikelompokkan menjadi usulan task; untuk proyek LIVE.
- **Dokumen untuk developer/engineer** (dokumentasi 29 F): templat Engineering Overview, Technical Design, Release
  Notes, Onboarding Developer (`docs/standards/templat-manusia/`), plus PRD dan Alur Aplikasi yang sudah ada; bahasa
  Indonesia, diagram Mermaid. Alat baru `tools/buat_pdf.py` (markdown -> PDF lewat Chrome/Edge yang sudah ada, tanpa
  alat baru; versi lama diarsipkan). Skill baru `/dokumen-manusia`.
- **Workspace di luar repo** (dokumentasi 29 G): folder pendamping `../<repo>-workspace/` dengan subfolder baku
  (desain, eksperimen, uji, bukti, cadangan, alat, worktree, rilis, arsip, tmp). Alat baru `tools/siapkan_workspace.py`.
  `cek_kit.py` memberi PERINGATAN bila workspace belum ada.
- **Versi aplikasi** (siklus-hidup-proyek 50 D3): baris `Versi aplikasi: x.y.z` di `docs/PROJECT.md` (diperiksa
  `cek_kit.py`), SemVer mulai 0.1.0, `-rc.N` untuk staging, tag anotasi per rilis.
- **Pagar:** `$env:JALUR` di `Get-ChildItem`/`Get-Item` tidak lagi dibaca sebagai mencetak seluruh variabel
  lingkungan (`Get-ChildItem env:` tetap ditolak); `run_hook.sh` membedakan pesan "nama kosong", "skrip tidak ada",
  "folder hook gagal ditentukan", dan "Python ada tetapi gagal dijalankan" (semua tetap fail-closed). Tes baru,
  terbukti merah dengan pagar sebelumnya.
- **Perbaikan dari uji bundle 1.4.0 (Pochi dan Databeat):** (1) TINGGI (dua putaran uji): pengecualian pola `.*`
  dipersempit menjadi HANYA teks kode sesudah `python -c` yang memakai modul `re`, tanpa pemanggil shell, daftar
  berkas, `sys.argv`, substitusi perintah (`$(...)`, backtick), atau penyamaran (`getattr`, `__import__`, `eval`). Argumen lain (mis. `.*` sebagai berkas) dan
  bahasa lain (perl, ruby, node, php) diperiksa seperti 1.3.4, karena shell mengembangkan `.*` menjadi `.env`.
  27 kasus baru; yang menolak terbukti merah di pagar sebelumnya. Batas yang diketahui: pemeriksa teks tidak bisa menangkap
  semua penyamaran kode; daftar penyamaran yang umum ikut menutup pengecualian. (2) `buat_pdf.py --arsipkan-lama` hanya memindahkan folder bernama
  `v<x.y.z>` dan hanya bila keluaran ada di `rilis/` (sebelumnya `venv` ikut pindah). (3) `buat_pdf.py` dan
  `siapkan_workspace.py` dari dalam worktree menunjuk workspace repo utama. (4) Mermaid dipatok 10.9.8 dengan hash
  integritas; diagram yang tidak tergambar memberi PERINGATAN dan kode keluar 3; `--no-sandbox` hanya di luar
  Windows; `--uji` mencoba menggambar Mermaid sungguhan. (5) Dasar pilot di modul 43 dikoreksi (61%, pola penolakan
  per proyek) dan ditambah kewajiban satu regresi penuh setelah sekelompok sub-task digabung. (6) Bundle rilis
  berisi riwayat penuh, jadi `git clone <bundle>` langsung berfungsi.
- **Pagar: nama/pola rahasia lewat variabel** (celah sejak 1.3.4, ditemukan di uji bundle putaran 3): nilai
  penugasan (`X=.env`, `X=.*`, `X=$(echo .*)`, `F=(.*)`, `export`/`declare`, PowerShell `$x = '.env'`) diperiksa saat
  penugasan, karena pemakaian `$X` sesudahnya tidak bisa dihubungkan ke nilainya. `X=.env.example` tetap boleh.
  Hanya penugasan di POSISI PERINTAH yang diperiksa, jadi teks berkutip (pola grep, pesan commit) tidak salah
  tangkap (temuan putaran 4 Databeat). Juga ditutup: `${X:-.env}`, `printf -v X .env`, dan nama rahasia yang
  dialirkan lewat pipa ke `xargs`/`ForEach-Object`/`while read`. 30 kasus baru; semua yang berubah terbukti
  berbeda dari pagar sebelumnya. Akibat yang disengaja: `ENV_FILE=.env <perintah>` ditolak; sebut
  `--env-file .env` langsung di perintahnya. Batas yang diketahui dicatat di 19C butir 9.
- **PITFALLS P-010..P-012** dari pilot (data layar basi, tes pengaman tanpa mutasi, kesalahan spesifikasi orkestrator).
- **`KIT_UPDATE.md`:** langkah sekali jalan pembaruan ke 1.4.0 (folder kit tanpa versi, hook catat_delegasi, workspace,
  Versi aplikasi); penomoran versi kit `MAYOR.MINOR.0` / `MAYOR.MINOR.PATCH`.

Bagian berikut ditulis lebih awal selama 1.4.0 ditahan:

- **Subagen baru `worker-ringan`** (haiku, effort high): satu sub-task LOW dengan brief lengkap (tujuan, berkas,
  cek `Selesai bila:`). Melapor "PERLU NAIK" untuk debugging tanpa petunjuk, database, keamanan, pagar, atau keputusan
  desain; gagal 2x pada cek yang sama -> naik ke `worker`, lalu Main Agent. Skill `/delegasi` dan bagian 43 diperbarui.
- **`pencari` memakai `omitClaudeMd`**: dijalankan tanpa CLAUDE.md/AGENTS.md supaya konteks Haiku kecil (tarif Haiku 5.5
  naik 5x untuk prompt di atas 100 ribu token). Pagar tetap aktif; aturannya ada di berkas subagen.
- **Hook baru `catat_delegasi.py`** (PreToolUse `Agent|Task`): setiap pemanggilan subagen dicatat ke
  `logs/delegasi.jsonl` (waktu, sesi, subagen, model efektif, deskripsi; tanpa isi prompt). Tidak pernah memblokir.
  Alat baru `tools/ringkas_delegasi.py` meringkas porsi per model dan per subagen.
- **`cek_kit.py`**: `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` di `.claude/settings.json` -> GAGAL (menimpa model setiap
  subagen); `CLAUDE_CODE_SUBAGENT_MODEL` di settings, atau variabel itu di lingkungan mesin -> PERINGATAN.
  `worker-ringan` masuk peta model subagen.
- **Pagar merge (`guard_bash`, temuan pilot Databeat):** `git switch -`, `git checkout -`, `@{-N}` (kembali ke cabang
  sebelumnya, yang bisa default branch) kini membuat cabang tujuan merge "tidak pasti" sehingga `git merge` berikutnya
  ditolak; `git symbolic-ref HEAD refs/heads/<cabang>` dicatat sebagai perpindahan cabang. Sebelumnya `git switch
  --detach HEAD && git switch - && git merge ...` lolos walau kembali ke main. Merge di HEAD terlepas (detached) tetap
  boleh (tidak mengubah cabang mana pun; pola worktree regresi). Tes baru, terbukti merah dengan pagar 1.3.4.
- **Pagar rahasia (`guard_bash`, laporan pilot Pochi):** pola regex `.*`, `.*?`, `.+` di dalam kode interpreter
  (python/node/ruby/perl/php/deno/bun, termasuk heredoc) tidak lagi dibaca sebagai glob ke berkas rahasia, selama kode
  itu tidak memakai API daftar berkas (glob, listdir, readdir, walk, dsb.). `cat .*`, `glob.glob('.*')`, dan nama
  berkas rahasia yang disebut langsung tetap ditolak. Tes baru, terbukti merah dengan pagar sebelumnya.
- **Jebakan umum lintas proyek: `PITFALLS.md` (baru)**, milik kit, disalin ke `docs/standards/PITFALLS.md` di setiap
  proyek (nomor `P-NNN`, 9 entri awal dari laporan Pochi/Databeat dan pilot). Agent mencari label area di
  `docs/LESSONS.md` DAN `docs/standards/PITFALLS.md` sebelum menyentuh area itu. Templat `LESSONS.md` mendapat field
  `Berlaku umum: ya | tidak`; alat baru `tools/kandidat_pelajaran.py` mendaftar kandidat untuk butir 8 laporan
  "UNTUK PEMELIHARA KIT". Pemelihara kit memeriksa dan menulis ulang kandidat secara umum sebelum masuk PITFALLS.
- Catatan penerapan: `.claude/settings.json` berkelas BANDING. Proyek menambahkan sendiri hook `catat_delegasi.py`
  (blok `PreToolUse` dengan matcher `Agent|Task`), lewat Edit dengan ACC User.

---

## AgentForge 1.3.4 — 12 Desember 2026

Status: **Diterima User (14 Desember 2026).** Perbaikan dari laporan penerapan 1.3.3 di Pochi dan Databeat. Pagar tidak berubah.

- **`cek_kit.py` (SEDANG, Pochi):** pemeriksaan versi kit di `docs/PROJECT.md` juga mengenali label lama "Versi AI
  Starter Kit" dan baris tabel (`| **Versi kit** | ... |`), serta label tebal `- **Versi kit**:`. Bila tidak ada satu
  pun baris berlabel, kini PERINGATAN "tidak punya baris" (sebelumnya diam, sehingga pemeriksaan tidak berjalan di
  Pochi). `PROMPT_PROYEK_BARU.txt` dan T011 memakai istilah yang sama: baris `Versi kit: AgentForge <versi>`.
  Tes baru, terbukti merah dengan versi lama.
- **`banding_kit.py` (RENDAH, Databeat):** entri `settings.json` yang pernah ada di tag kit mana pun lalu dihapus kit
  kini dikenali lewat riwayat semua tag `v*`, bukan hanya tag versi proyek, dan dilabeli "DIPERTAHANKAN PROYEK,
  dihapus kit di vX.Y.Z" (tag tempat entri itu hilang). Sebelumnya label hanya muncul pada satu pembaruan dan
  menyebut tag pembanding, bukan tag penghapusan. Tes baru, terbukti merah.
- **`test_guards.py` (RENDAH, Databeat):** batas waktu satu panggilan hook 120 detik (dapat diubah lewat
  `AGENTFORGE_BATAS_UJI`), dan panggilan yang habis waktu diulang sekali sebelum gagal; RINGKASAN menyebut berapa
  panggilan diulang. `test_pagar_proyek.py` yang gagal karena `TimeoutExpired` diulang sekali dengan keterangan
  TIMEOUT. Berkas `test_pagar_proyek.py` milik proyek: naikkan sendiri timeout di dalamnya ke 120 detik.
- **`cek_kit.py --proyek <folder>` (SEDANG, uji bundle Pochi dan Databeat):** cek_kit versi kit baru kini bisa
  dijalankan terhadap proyek sebelum berkasnya disalin (bawaan tetap folder induk skrip). Sebelumnya instruksi uji
  bundle diam-diam memeriksa folder kit itu sendiri. Tes baru.

---

## AgentForge 1.3.3 — 9 Desember 2026

Status: **Diterima User (14 Desember 2026).** Perbaikan dari laporan penerapan 1.3.2 di Pochi dan Databeat. Tidak ada
pelonggaran baru selain bentuk pengalihan pada `git pull --ff-only` yang memang sudah diizinkan.

- **`cek_kit.py` (SEDANG, Databeat):** peringatan "Versi kit" hanya memeriksa baris berlabel `Versi kit:` (boleh
  diawali `- ` atau `**`), bukan kalimat pertama yang menyebut "versi kit". Sebelumnya peringatan tidak pernah hilang
  bila kalimat pengantar menyebut "versi kit" sebelum baris versinya. Tes baru, terbukti merah dengan versi lama.
- **`banding_kit.py` (RENDAH, Databeat):** entri `settings.json` yang ada di kit versi proyek tetapi dihapus kit baru
  (mis. `ask` git push di 1.3.2) dilaporkan sebagai "DIHAPUS KIT (opsional dipertahankan)", bukan "izin milik proyek"
  yang disarankan dikembalikan. Tes baru, terbukti merah.
- **`guard_bash.py` (RENDAH, Pochi):** token pengalihan (`2>&1`, `> log`, `2> /dev/null`) tidak lagi dihitung sebagai
  argumen `git pull`, jadi `git -C <folder kit> pull --ff-only 2>&1 | tail -2` lolos seperti bentuk polosnya. Target
  pengalihan tetap diperiksa `cek_pengalihan`; pull tanpa `--ff-only` di default branch tetap ditolak. Tes baru (8 kasus),
  terbukti merah dengan pagar 1.3.2.
- **Modul platform-claude-code, "Gesekan yang diketahui" (RENDAH, Pochi):** teks perintah di dalam heredoc/string
  (mis. kalimat dokumen tentang `git stash`) dapat ditolak pagar karena isi heredoc sengaja diperiksa; jalan keluarnya
  menulis skrip ke berkas lalu menjalankannya. Pagar tidak diubah untuk ini (risiko celah lebih besar daripada gesekannya).

---

## AgentForge 1.3.2 — 9 Desember 2026

Status: **Diterima User (14 Desember 2026).** Perbaikan dari laporan penerapan 1.3.1 di dua proyek (Pochi dan Databeat),
ditambah pelonggaran izin yang diminta User (kurangi pertanyaan di tengah kerja, tetap lebih aman daripada mode
tanpa pagar). Pagar yang menolak (default branch, force push, rahasia, staging massal) tidak dilonggarkan.

- **Pelonggaran izin (Claude Code):**
  - `settings.json`: aturan `ask` untuk `git push` dihapus. Push ke default branch tetap ditolak `guard_bash` dan hook
    `pre-push`; aturan "push hanya setelah User mengetik push" (bagian 34 dan 36B) tetap berlaku sebagai aturan agent.
  - `guard_bash`: `git stash` biasa (push/pop/apply) tidak ditanyakan lagi; `stash drop` dan `stash clear` tetap
    ditanyakan; `git stash` di repositori ber-worktree paralel tetap ditolak (43F). `git branch -d` tidak ditanyakan
    lagi (git sendiri menolak cabang yang belum digabung). `-D` dan bentuk setaranya (`-d -f`, `-df`, `-fd`,
    `--delete --force`) ditolak; celah `-d` + force ditemukan review independen sebelum rilis dan ditutup dengan tes.
  - Yang tetap ditanyakan: DDL/migrasi database, pasang paket global atau unduh-lalu-jalan, tulis ulang histori,
    ubah remote/config git/login, perintah yang bisa membaca `.env`, dan edit berkas pagar.
  - Catatan penerapan: `settings.json` berkelas BANDING (tidak ditimpa kit). Proyek yang ingin ikut melonggarkan harus
    mengosongkan `permissions.ask` di `.claude/settings.json`-nya sendiri (berkas pagar: lewat Edit dengan ACC User).
  - Antigravity tidak diubah (masih menanyakan setiap push).
- **`banding_kit.py`:** berkas playbook pecahan (`docs/standards/playbook/*`) kini dicari di tag lama lewat peta jalur
  kit (sebelumnya selalu `[TIDAK BISA DIPASTIKAN]`); pesan "tag tidak ada di folder kit" dipisah dari "tag ada, berkas
  tidak ada di tag itu"; `[DIUBAH LOKAL]` menyebut jumlah baris beda dengan kit baru (terlihat bila perbaikan lokal
  sudah diadopsi kit). Tes baru, terbukti merah tanpa perbaikan.
- **`cek_gerbang_push.py --offline`:** tetap memakai ref remote-tracking `origin/<default>` bila ada (tanpa fetch),
  dan keluarannya menyebut basis yang dipakai. Sebelumnya default lokal yang basi membuat G2/G4/G5/G6 memeriksa
  ratusan berkas di luar cabang. Tes baru, terbukti merah dengan versi lama.
- **`cek_kit.py` mode proyek:** PERINGATAN bila baris "Versi kit" di `docs/PROJECT.md` tidak memuat versi dari
  `.agentforge-version`.
- **`test_guards.py`:** kasus `test_pagar_proyek.py` mencetak 30 baris terakhir keluarannya bila gagal.
- **`KIT_UPDATE.md`:** jalur folder kit pada `git -C ... pull` ditulis harfiah (variabel shell ditolak pagar).

---

## AgentForge 1.3.1 — 3 Desember 2026

Status: **Diterima User (14 Desember 2026).** Rilis perbaikan dari laporan penerapan 1.3.0 di proyek web (Databeat). Pagar
tidak disentuh; aturan always_on tidak bertambah.

- **`cek_gerbang_push.py` G5:** memanggil `cek_akhir_baris.py --diff <basis> --ref <cabang>` alih-alih mengirim seluruh
  daftar berkas sebagai argumen. Diff besar di Windows sebelumnya gagal dengan WinError 206 (baris perintah terlalu
  panjang). Tes baru: G5 lewat `--diff` menangkap berkas cabang ber-CRLF.
- **`banding_kit.py` melindungi perubahan lokal:** keterangan BEDA-ISI untuk TIMPA kini tiga macam: `[TERTINGGAL
  VERSI]`, `[DIUBAH LOKAL]`, `[TIDAK BISA DIPASTIKAN]` (tag versi proyek tidak ada di folder kit). Skrip PowerShell
  menulis dua yang terakhir sebagai komentar, jadi perbaikan lokal di berkas kit tidak tertimpa diam-diam. Opsi baru
  `--dasar <tag>` memilih tag kit pembanding.
- **`banding_kit.py` melaporkan "BAGIAN BARU"** bila `docs/PROJECT.md` belum punya bagian "Daftar Risiko" (berkas
  PROYEK tidak pernah ditimpa kit, jadi bagian baru sebelumnya tidak terlihat).
- **`cek_kit.py` mode proyek:** PERINGATAN bila `docs/DATABASE.md` atau `docs/CODE.md` masih memuat isian templat
  (`[mis.` / `[...]`).
- **Templat:** contoh entri `LESSONS.md` memakai `L-NNN`; `DATABASE.md` dan `CODE.md` meminta rujukan nama fungsi/tes,
  bukan nomor baris (AR.5); slot berkas besar di `CODE.md` memakai istilah AR.2 ("terlalu besar").
- **Aturan dan playbook:** 46B butir 8 (invarian proyek diuji bila task menyentuhnya); 19E butir 8 (`os.kill(pid, 0)`
  bukan cek proses hidup di Windows); 23B butir 8 (merge setelah tes membaca kode keluar dari berkas, bukan teks log);
  pengantar Block AQ tidak lagi menyebut butir praktik umum satu per satu (daftar lama tidak lengkap).
- **Perbaikan hasil review independen 1.3.1:** kasus tes G5 memaksa `core.autocrlf=false` di repo sementara (Git for
  Windows memasang `autocrlf=true` di config sistem sehingga tesnya tidak menguji apa-apa); `cek_kit.py` hanya
  menghitung slot templat berkutip balik (kode nyata seperti `params![...]` tidak lagi memicu peringatan);
  skrip PowerShell tidak mengomentari BEDA-NAMA dan menghitung terpisah berkas yang disalin dan yang dikomentari;
  `--dasar` yang tidak sah ditolak dengan pesan jelas; 19E butir 8 menjelaskan perilaku pasti `os.kill` di Windows;
  23B butir 8 memberi padanan PowerShell (`$LASTEXITCODE`).

---

## AgentForge 1.3.0 — 2 Desember 2026

Status: **Menunggu penerimaan User.** Rilis fitur: panduan desain database dan desain kode untuk semua stack, serta
catatan pelajaran per proyek. Isinya disusun dari laporan baca-saja dua proyek yang memakai kit (aplikasi desktop
SQLite dan aplikasi web PostgreSQL: masalah nyata, konvensi yang terbukti) dan riset praktik AGENTS.md, penamaan, dan
migrasi. Sebagian besar aturan Block AQ/AR ditandai "Contoh nyata"; sisanya praktik umum yang diringkas, dan butir yang
sudah ada di aturan inti (16, 23B, 25, 46C) hanya dirujuk. Pagar tidak disentuh; aturan always_on tidak
bertambah (semua dibaca hanya bila task menyentuh database atau kode).

- **Playbook Block AQ (desain database, semua stack):** cek skema nyata sebelum menulis query; klaim perilaku database
  dibuktikan dulu; satu konvensi dan satu kolom satu makna; uang bulat/NUMERIC dengan batas atas di server; satu
  helper zona waktu bisnis dan "sekarang" disuntikkan; integritas lewat constraint; invarian data diuji; kebijakan
  hapus per tabel dan arti "dihapus pengguna" untuk catatan otomatis; operasi multi-langkah satu transaksi; fungsi baca
  tidak menulis; satu sumber aturan batas hak; migrasi (bernomor, tidak diubah setelah jalan, hanya menambah, satu
  transaksi, pelacak berbukti, cadangan, uji dari skema lama berisi data, tanpa efek samping saat impor, deploy
  menolak migrasi tertunda); database tes dijaga di kode dan satu pintu; operasi berkas destruktif dengan jalan mundur
  teruji; kunci dedup diuji data nyata; masa simpan data pribadi di jejak audit.
- **Playbook Block AR (desain kode, semua stack):** cari dan pakai ulang yang ada (anti-duplikasi, anti-pergeseran
  arsitektur); lapisan tipis di batas masuk; galat tidak ditelan dan disensor di satu tempat; validasi berwenang di
  server; konstanta bernama; helper tanggal lokal; desain tes (impor kode produksi, tiruan memeriksa aturan yang sama,
  normalisasi waktu, tes invarian/konkurensi/semua-atau-tidak); **metode debugging** tujuh langkah; **checklist code
  review** yang kini dipakai reviewer independen (`.claude/agents/independent-reviewer.md`).
- **Playbook AP.7:** versi aplikasi (SemVer, tag) dan catatan rilis untuk pengguna.
- **Templat proyek baru** (root kit -> `docs/` proyek): `DATABASE.md` (konvensi, tipe baku, kamus data, invarian,
  kebijakan hapus, batas hak, migrasi/database tes), `CODE.md` (lapisan, pola galat, validasi, konstanta/waktu, pola
  tes, pola yang dihindari), `LESSONS.md` (masalah yang sudah selesai: penyebab, solusi, aturan pencegah, bukti, label
  area; kapan wajib ditulis; dicari per label, tidak dibaca utuh; kenaikan ke aturan hanya atas persetujuan User).
  Nama `LESSONS.md` dipilih karena paling umum dipakai di repo yang dikerjakan agent dan "lessons learned" adalah
  istilah baku.
- **Disambungkan ke alur kit:** peta task -> blok (standar-rekayasa 46); tabel dokumen B3 + **Daftar Risiko** di
  `PROJECT.md` (modul dokumentasi-dan-laporan, termasuk bagian C lokasi templat); langkah 6B akhir sesi
  (HANDOVER_PROTOCOL 2.3); butir 8 laporan pemelihara (kandidat pelajaran untuk kit); tabel bootstrap; Gate Sprint 0
  di modul DAN di templat `TASKS.md` (task baru T017 + butir checklist); peta task -> blok termasuk sisi BACA
  `LESSONS.md` (cari per label sebelum menyentuh area), uang/waktu/impor/pemulihan; checklist AR.9 di reviewer
  independen, modul delegasi, dan templat prompt review; padanan dokumen populer (playbook AD.3); `ARCHITECTURE.md` bagian 2 merujuk
  `docs/DATABASE.md`; `KIT_UPDATE.md` 8B butir 10 dan `PROMPT_PERBARUI_PROYEK.txt` 3B (buat dokumen baru dari kode
  nyata); `banding_kit.py` melaporkan "DOKUMEN BARU" bila templat belum ada di `docs/` proyek.
- **Koreksi dokumen:** `KIT_UPDATE.md` 8B butir 9: menu `/memory` hanya menampilkan auto-memory, bukan berkas aturan;
  bukti modul termuat diganti (agent menyebut isi khas `proyek-identitas.md` tanpa membuka berkas). Catatan baru:
  ISI skrip pagar berlaku seketika setelah tersalin (terbukti); perubahan pendaftaran hook di `settings.json` belum
  terbukti tanpa sesi baru, jadi diuji di sesi baru.
- Perbaikan hasil review independen sebelum push: AR.2 tidak lagi menyuruh menghapus util (ikut AGENTS.md 10/18);
  duplikasi dengan aturan inti diganti rujukan; templat `DATABASE.md` menampung migrasi otomatis aplikasi desktop,
  perilaku database terbukti, dan operasi berkas destruktif; contoh di `CODE.md` dinetralkan; pola pencarian
  `LESSONS.md` tidak lagi cocok dengan baris legenda; "galat" di AR.3 diperjelas sebagai kegagalan (hasil kosong yang
  sah tetap boleh).
- Master playbook disusun ulang dari pecahan (bukti bolak-balik SINKRON) lalu ditambah; master baru diserahkan ke
  User untuk disimpan di luar kit. Uji: banding_kit --uji 42.

## AgentForge 1.2.7 — 27 November 2026

Status: **Menunggu penerimaan User.** Patch karena KEJADIAN NYATA saat 1.2.5 dan 1.2.6 diterapkan di Databeat.

- **Salah tolak pada alur resmi diperbaiki:** `git -C <folder kit> pull --ff-only origin main` ditolak di Databeat
  dengan pesan yang menyarankan perintah itu sendiri. Sebab: nama remote (`origin`) diperiksa di repo PROYEK, padahal
  `-C` menunjuk folder kit; remote Databeat tidak bernama `origin`. Kini remote untuk `pull`/`fetch` diperiksa di repo
  tujuan `-C` (diterapkan berurutan seperti git). Folder `-C` yang tidak bisa dipastikan (mis. `$VAR`) tetap ditolak.
- **`banding_kit.py`:** saran untuk berkas BEDA-ISI memberi keterangan bila bisa dipastikan dari tag versi proyek di
  folder kit: `[TERTINGGAL VERSI ...]` untuk TIMPA yang identik dengan kit versi proyek (aman ditimpa), dan
  `[KIT TIDAK BERUBAH ...]` untuk BANDING yang bedanya hanya tambahan proyek. Status tidak berubah.
- **`KIT_UPDATE.md`:** pola baku cabang pembaruan kit (cabang baru dari sprint, gabung dari repo utama; merge/cherry-pick
  di worktree lain dijalankan User); jalankan `banding_kit.py` dari folder kit; peringatan junction sebelum menghapus
  worktree. **`HANDOVER_PROTOCOL.md` 2.2:** cek proses latar yatim setelah sesi tertutup tiba-tiba.
- Uji: test_guards 801 (3 kasus baru merah di 1.2.6), banding_kit --uji 41.
- Dicatat tanpa diubah (pagar tidak disentuh selain butir pertama): positif palsu `git grep`/`sed` dengan pola `.*`,
  pesan `git add $VAR`; catatan review 1.2.6 (trailer + komentar berapostrof, `>& tee`).

## AgentForge 1.2.6 — 27 November 2026

Status: **Menunggu penerimaan User.** Patch karena KEJADIAN NYATA saat 1.2.5 diterapkan di Pochi. Dua draf gagal
review: 6d116df mengganti deteksi, 2893817 mengganti karakter khusus di target sehingga komentar berapostrof meloloskan
`echo x >AGENTS.md`. Versi ini memakai deteksi 1.2.5 utuh dan hanya MENGURANGI satu kasus.

- **Commit dengan trailer surel tidak lagi salah ditolak.** `git commit -m "... Co-Authored-By: X <a@b.com>" -- <berkas>;
  echo "selesai"` sempat ditolak sebagai "menulis ke berkas pagar" (`>` penutup alamat surel dipasangkan dengan kutip
  berikutnya). Satu-satunya pengecualian: `>` diabaikan HANYA bila tepat sebelumnya ada `<nama@domain`, perintahnya
  `git commit`, dan `>` berada di dalam argumen `-m/--message` berkutip ganda.
- **Lebih ketat, tidak ada yang lebih longgar:** pencarian target berkutip kini tumpang-tindih (`echo "<a@b>" > ".env"`
  sebelumnya lolos karena `>` di dalam kutip menelan pengalihan sesudahnya); isi target diperiksa utuh termasuk
  `& ; | < >` lewat pemeriksaan langsung (`> "R&D/.git/config"`); `>& "berkas"` ikut diperiksa. Penggabungan target ke
  pemeriksaan kedua kembali persis ke bentuk 1.2.5 (hanya spasi diganti).
- **Bukti perbandingan per kasus** (semua kasus test_guards dijalankan pada d436553, 2893817, dan versi ini): dibanding
  1.2.5 hanya dua kasus trailer commit yang berubah menjadi lolos; dibanding 2893817 tidak ada. Regresi kedua draf
  (komentar berapostrof, backslash, PowerShell `\`/backtick, `/usr/bin/tee`, komentar berapostrof + `>AGENTS.md` /
  `>CLAUDE.md` / `>.git/config` / `>.env`) menjadi kasus uji dan DITOLAK. Klaim ini terbatas pada kasus yang diuji.
- Masih salah tolak (arah aman, tidak diubah; pakai `git commit -F <berkas>`): `git commit -m "ganti x -> 'AGENTS.md'"`;
  trailer surel di argumen `-m` kedua; `git -C <folder> commit -m "... <a@b>"`; pesan berkutip tunggal; opsi gabungan
  `-sm`/`-qm`.
- Teks: docstring `periksa_refspec_ambil` tidak lagi menyebut `. origin/main:main`; rujukan pesan menjadi 36B; jumlah
  kasus di entri 1.2.5 dikoreksi (12).
- Uji: test_guards 794.

## AgentForge 1.2.5 — 27 November 2026

Status: **Menunggu penerimaan User.** Patch kecil hasil review 1.2.4; tidak ada perubahan lain.

- **Menulis ke berkas terlindung lewat nama berkutip kini ditolak** (lubang lama sejak 1.2.1, bisa terjadi tanpa
  sengaja karena mengutip nama berkas itu kebiasaan normal): `echo x > ".env"`, `> '.env'`, `> "AGENTS.md"`,
  `>> ".claude/settings.json"`, `>> ".git/config"`, `tee "AGENTS.md"`, termasuk jalur berspasi. Penyebab: nama
  berkutip diambil tetapi ditambahkan tanpa tanda `>`, sehingga pemeriksaan sesudahnya tidak pernah melihatnya.
- **Kelonggaran sisa 1.2.3 dihapus:** `git fetch . origin/main:main` (juga `+origin/main:main`, `-f`, bentuk
  `refs/remotes/...`) kembali ditolak seperti 1.2.2; sinkron sah tetap `git pull --ff-only origin main` atau
  `git fetch origin main:main`.
- Dua pesan penolakan pagar yang masih menyebut cara lama 1.2.3 diperbarui.
- Uji: test_guards 768 (12 kasus baru merah di 1.2.4: 8 pengalihan + 4 refspec).
- Dicatat tanpa diperbaiki (RENDAH): beberapa positif palsu langka; kasus `-j`/`--depth` belum mengunci semua bentuk;
  kalimat "remote terdaftar" di entri 1.2.4 terlalu luas (pemeriksaan memakai daftar `git remote`).

## AgentForge 1.2.4 — 27 November 2026

Status: **Menunggu penerimaan User.** Rilis pengganti 1.2.3 (1.2.3 gagal review independen dan tidak pernah
di-push). Berisi semua perbaikan pagar teks 1.2.3, TANPA git hook `reference-transaction`, ditambah perbaikan temuan
review 1.2.3.

**Tujuan pagar (keputusan User 27 Nov 2026):** mencegah KECELAKAAN agent (salah ketik, perintah keliru), bukan kebal
terhadap pengelakan yang disengaja. Pagar dan hook berjalan di komputer yang sama dengan agent, jadi tidak bisa
dijamin tanpa celah. Gerbang yang sesungguhnya untuk default branch: semua perubahan masuk lewat PR yang di-merge
User sendiri.

- **Hook `reference-transaction` (dari 1.2.3) dihapus.** Review membuktikan hook itu memblokir `git gc`/`git pack-refs`,
  menambah sekitar 900 ms per commit di Windows, dan tetap bisa dielakkan. Sinkron pasca-merge (`git-dan-push.md`
  butir 9) kembali ke `git fetch <remote> <default>:<default>`.
- **Regresi 1.2.3 diperbaiki (G1):** `switch -C x -f`, `switch -C x --discard-changes`, `checkout -f -B x`, dan kluster
  `-fB`/`-fC` kembali ditolak (pemeriksaan buat-paksa cabang sempat melewati cek buang-perubahan).
- **Tambalan murah (G2):** kluster dan singkatan ke default branch (`checkout -qB main`, `switch -Cmain`,
  `branch -cf x main`, `branch --copy --forc x main`); `core.hooksPath` lewat `git config set|unset` (git >= 2.46) dan
  `git config --file`; variabel `DEVAGENT_*`/`GIT_DIR` lewat `export` berantai atau berkutip, `Set-Item`/`New-Item Env:`,
  dan `[Environment]::SetEnvironmentVariable`; menulis ke isi folder `.git` lewat pengalihan shell (`> .git/...`);
  `git update-ref --stdin`, `git fetch --stdin`, `git fetch --refmap`.
- **Positif palsu diperbaiki:** nilai opsi yang ditulis terpisah (`git fetch --depth 1 origin main:main`, `-j 4`) tidak
  lagi dibaca sebagai nama remote.
- Dari 1.2.3 (tetap ikut): nama default branch tanpa peka huruf, refspec glob, `remote.*.fetch/url` dan `url.*`,
  `git remote add/set-url` ditanyakan, `env -C`/`chdir` dilacak, sumber fetch/pull harus remote terdaftar, salinan
  remote tidak boleh ditulis dari sumber lain, `checkout -B`/`switch -C` ke default, `--exec-path=`, positif palsu
  `git fetch me@host:master`, `git -C <kit> pull --ff-only` dikunci tes, `cek_kit` pagar kode terpisah, uji
  `ps_literal`.
- Uji: test_guards 755 (25 kasus baru merah di 1.2.3), test_git_hooks 16, cek_kit --uji 32, banding_kit --uji 40.

**Koreksi klaim lama:** entri 1.2.2 dan 1.2.3 serta pesan sesi kit pernah menyebut default branch di GitHub juga
dijaga aturan GitHub. Untuk repo PRIVAT di paket GitHub Free itu salah: branch protection dan ruleset hanya tersedia
di repo publik, atau repo privat dengan GitHub Pro/Team/Enterprise. Di repo privat Free, pelindungnya hanya pagar
agent, git hook pre-push, dan User yang me-merge PR.

**Batas yang diketahui (tidak ditambal, butuh pengelakan sengaja):** menulis ref/config lewat skrip (mis. Python yang
membuka berkas `.git`), `--work-tree=<lain> commit`, alias shell, dan cara lain yang tidak memakai bentuk perintah
yang dikenali pagar. Default branch lokal yang rusak dipulihkan dari GitHub atau `git reflog`.

## AgentForge 1.2.3 — 27 November 2026 (TIDAK DIRILIS)

Gagal review independen (hook `reference-transaction` memblokir `git gc`, memperlambat commit, regresi G1). Tidak
pernah di-push; isinya tanpa hook masuk 1.2.4.

## AgentForge 1.2.2 — 26 November 2026

Status: **Menunggu penerimaan User.** Perbaikan dari penerapan 1.2.1 di Pochi dan Databeat dan sisa catatan review
1.2.1; dirilis lewat cabang `rilis/1.2.2` + PR. Proyek menerapkan 1.2.2 langsung.

- **`test_guards.py`: kasus umum diuji tanpa pagar proyek.** Sebelumnya 12 kasus Databeat gagal karena pagar proyek
  (yang memang boleh menambah larangan) aktif saat menguji kontrak kit (592/604). Kini kasus umum berjalan di salinan
  sementara tanpa `pagar_proyek*`, `daftar_rahasia_proyek.py`, dan `test_pagar_proyek*`; pagar proyek diuji lewat
  `test_pagar_proyek.py`. Kasus dijalankan paralel (8 pekerja): sekitar 26 detik di Linux, dari sekitar 6 menit
  (Pochi) dan 6,7 menit (Databeat) di Windows. Ada uji regresi bahwa proyek yang menambah larangan tidak lagi
  menggagalkan kasus umum.
- **`guard_bash.py` (pagar push/pull ke default branch diperketat):** pengecualian `git -C <folder kit> pull` yang
  dicoba di rilis ini DIHAPUS setelah dua putaran review independen menemukan total tujuh jalan untuk mengubah
  `main` proyek lewat pengecualian itu (`-C` ganda, `cd`/`env -C`/`chdir` lalu `-C`, jalur `/c/`, worktree,
  `GIT_COMMON_DIR`, `-c include.path`); perilaku kembali seperti 1.2.1 dan folder kit ditarik User sendiri. Celah lama
  (sudah ada di 1.2.1) ikut ditutup: refspec `<src>:<default>` pada `pull` dan `fetch` dinormalkan (`+`, `refs/`,
  `heads/`) dan hanya `src == dst` yang diizinkan (mis. `x:heads/main`, `+task/x-main:main` kini ditolak); opsi global
  git yang tidak dikenal ditolak (`git --attr-source HEAD push origin main` sebelumnya lolos); `GIT_COMMON_DIR` dan
  `-c include.*`/`includeIf.*` ditolak. Semua serangan dari review jadi kasus uji (merah pada guard 1.2.1 dan draf
  1.2.2, hijau sekarang).
- **Anggaran always_on:** garis pemisah dekoratif `# ====` dibuang dari `AGENTS.md` dan dua berkas inti (isi aturan
  tidak berubah): total always_on 50.807 menjadi 43.708 byte, sisa untuk proyek 9.193 menjadi 16.292 byte. Kit kini
  dibatasi 45.000 byte (`cek_kit.py --kit` GAGAL bila lebih; proyek selalu punya sisa minimal 15.000 byte).
  `cek_kit.py` menampilkan sisa byte untuk proyek. Dijelaskan di `KIT_UPDATE.md` bagian 1.
- **`banding_kit.py`:** (a) melaporkan "ISI PROYEK DI BERKAS KIT" untuk berkas markdown kelas TIMPA: bagian (judul)
  yang tidak ada di kit dan bagian dengan baris tambahan (mis. blok `# D1.` di modul kit). Pembanding = kit pada tag
  versi proyek bila folder kit punya tag itu, supaya perubahan kit yang sah tidak dihitung sebagai isi proyek.
  (b) `--skrip-powershell` mencetak skrip PowerShell untuk User: salin berkas TIMPA yang baru/beda dan ganti nama
  modul proyek ke `proyek-*.md` (baris komentar). (c) pola isi tambahan proyek ditampilkan sebagai nama + panjang
  regex, bukan regex utuh.
- **`KIT_UPDATE.md` dan `PROMPT_PERBARUI_PROYEK.txt`:** berkas berpagar (`daftar_rahasia.py`, `cek_kit.py`,
  `test_guards.py`, modul aturan), ganti nama modul, dan penghapusan berkas lama dikerjakan USER lewat skrip
  PowerShell; agent hanya mencocokkan dengan `cmp`. Koreksi: `daftar_rahasia_proyek.py` tidak sah mengunci semua alat
  agent termasuk Edit, jadi hanya User yang memperbaikinya dengan editor biasa (sebelumnya tertulis "lewat alat Edit").
  Folder kit acuan ditarik User (`git pull` di folder kit); agent hanya memeriksa baca-saja.
- **`daftar_rahasia.py`:** nama pola isi proyek yang bentrok dengan pola bawaan (atau ganda) kini ditolak dengan
  pesan (sebelumnya dibuang diam-diam); `TypeError`/`RecursionError`/`MemoryError` saat membaca berkas proyek
  dibungkus menjadi pesan "tidak sah". `cek_gerbang_push.py` menangani daftar rahasia tidak sah (G2 GAGAL dengan
  pesan, bukan jejak galat).
- **`cek_kit.py`:** import `@x.md` dikenali di mana saja pada baris (mis. `@x.md (catatan)`) dan diabaikan di dalam
  blok kode/kode sebaris (sesuai perilaku Claude Code); aturan kunci INTI-19E-23B juga menangkap judul "14 SAMPAI
  19F"; judul bagian inti `AGENTS.md` diperbaiki. `HANDOVER_PROTOCOL.md`: contoh nama session log berurutan.
- Uji: test_guards 659, cek_kit --uji 31, banding_kit --uji 39 (+ --uji-salin 4). Uji baru: end-to-end `guard_files`,
  `pindai_rahasia`, `cek_gerbang_push` dengan berkas proyek tidak sah; pola berkas/jalur huruf besar; nama pola isi
  bentrok; `TypeError`; satu kasus ALLOW di ROOT asli (pagar proyek rusak tidak lagi tersembunyi); `banding_kit`:
  skrip PowerShell berkutip tunggal, berkas TIMPA berisi isi proyek disalin hanya setelah tanda `#` dihapus, versi
  proyek divalidasi sebelum `git show`; `cek_kit` mengabaikan import di blok `~~~`; `daftar_rahasia` membungkus
  galat apa pun menjadi "tidak sah".

## AgentForge 1.2.1 — 26 November 2026

Status: **Menunggu penerimaan User.** Perbaikan kecil di atas 1.2 dari catatan review ulang agent Pochi (Opus);
dirilis lewat cabang `rilis/1.2.1` + PR. Proyek menerapkan 1.2.1 langsung (tidak perlu menerapkan 1.2 dulu).

- `tools/daftar_rahasia_proyek.py` yang tidak sah tetap menahan semua perintah (fail-closed), tetapi pesannya kini
  jelas: "daftar_rahasia_proyek.py tidak sah (...)" beserta contoh format sah, di `guard_bash.py`, `guard_files.py`,
  dan `pindai_rahasia.py` (sebelumnya menyesatkan: "daftar_rahasia.py tidak ditemukan"). Berkas ber-BOM (editor
  Windows) diterima; pola berkas/jalur/folder proyek dinormalkan ke huruf kecil supaya benar-benar cocok.
  `KIT_UPDATE.md` bagian 3 memuat contoh format sah.
- `cek_kit.py` mode proyek: modul `proyek-*.md` yang always_on wajib diimpor di `proyek-identitas.md` (tanpa itu
  Claude Code tidak memuatnya). `KIT_UPDATE.md` 8B butir 9: User memastikan lewat `/memory`.
- `banding_kit.py` menampilkan regex pola isi tambahan proyek.
- CI kit (`.github/workflows/uji-kit.yml`): pada event pull_request langkah "Ambil kode" gagal (`GITHUB_SHA` = komit
  merge `refs/pull/<n>/merge` tidak ikut `git clone`; PR #1). Kini `GITHUB_REF` diambil eksplisit sebelum checkout
  (tetap tanpa action pihak ketiga). Disimulasikan lokal untuk ref PR dan ref cabang.
- `cek_kit.py`: baris import juga dikenali sebagai butir daftar (`- @proyek-x.md`); uji mode proyek untuk
  `daftar_rahasia_proyek.py` sah dan tidak sah.
- Uji: test_guards 601 (pesan galat diperiksa, `+=`, BOM + huruf besar, uji ujung ke ujung guard_bash dengan berkas
  proyek tidak sah); cek_kit --uji 24.
- Teks: judul berkas inti menyebut 19E/23B di `standar-rekayasa.md`, GLOSSARY tanpa "diadaptasi", contoh nama
  session log tanpa Cursor, `ESSENTIAL_STACK.md` tanpa nama proyek, `AGENTS.md` menyebut `ponytail.md`.

## AgentForge 1.2 — 26 November 2026

Status: **Menunggu penerimaan User.** Rilis pertama lewat cabang `rilis/1.2` + PR di repo
https://github.com/fllviad/AgentForge. Semua butir di bawah adalah keputusan User 26 Nov 2026.

**Update kit tanpa penggabungan manual**
- Isi khusus proyek tidak lagi ditulis di berkas kit. Berkas proyek bernama tetap: `.agents/rules/proyek-identitas.md`
  (BARU, templat; nama proyek dan daftar modul proyek), `.agents/rules/proyek-*.md` (aturan khusus proyek),
  `.claude/hooks/pagar_proyek.py`, `.claude/hooks/test_pagar_proyek.py`, `tools/daftar_rahasia_proyek.py` (BARU,
  dibaca otomatis oleh `daftar_rahasia.py`; hanya menambah, berkas rusak = pagar menolak).
- `AGENTS.md` tanpa placeholder `[NAMA PROYEK]`; `CLAUDE.md` mengimpor `proyek-identitas.md` (yang mengimpor modul
  proyek always_on). `init_prompt.txt` tanpa placeholder.
- `banding_kit.py`: `AGENTS.md`, `CLAUDE.md`, semua `.agents/`, `.claude/`, `tools/` kini kelas TIMPA; BANDING hanya
  `.claude/settings.json` (izin tambahan proyek disebut satu per satu) dan `.gitattributes`. Temuan baru: isi khusus
  proyek di `AGENTS.md`/`daftar_rahasia.py`/`test_guards.py` beserta tujuan pindahnya, modul proyek tanpa awalan
  `proyek-`, import proyek di `CLAUDE.md`.
- Struktur standar wajib: opsi lama "AGENTS.md tetap satu berkas" (1D opsi a) dan pengecualian "SAMPAI HABIS" di
  `test_antigravity.py` dihapus; proyek existing memindah aturan khususnya ke `proyek-*.md` (modul
  `bootstrap-dan-kit.md` 1D, satu tempat; salinan prosedurnya di `PROMPT_PROYEK_BARU.txt`, `TASKS.md`, modul sprint
  diganti rujukan).

**Aturan yang dipaksa, bukan hanya ditulis**
- `tools/cek_kit.py` (BARU, menggantikan `tools/cek_rujukan.py`): `--kit` = rujukan + ukuran + `ATURAN_KUNCI`
  (HIGH mandiri, batas 10 subagen, platform hanya Claude Code/Antigravity, struktur standar, nama proyek hanya di
  `proyek-identitas.md`) + model subagen + versi = CHANGELOG; mode proyek = ukuran + identitas terisi + git hook aktif
  + `tools/perintah-cek` + "Status pengaturan kit". Dipakai CI kit, `KIT_UPDATE.md` langkah 6/8B, dan `/mulai-sesi`.
  Saat pertama dijalankan, alat ini menemukan 5 sisa penyebutan adapter Cursor yang terlewat (sudah dibersihkan).
- Penjaga ukuran: GAGAL di atas 24.000 byte per berkas aturan atau 60.000 byte total always_on, PERINGATAN di 90%.
- Uji pagar baru: push ke `main` dari folder lain (`cd <folder> && git push origin main`, `git -C <folder> ...`)
  ditolak; tambahan rahasia proyek dibaca sebagai data dan berkas proyek yang tidak sah ditolak. test_guards 598 kasus.

**Pangkas dokumen (satu aturan satu tempat)**
- `init_prompt.txt` bagian 3-6 (salinan aturan git/keamanan/prinsip/serah terima yang sudah basi, mis. "menambah
  dependensi apa pun = ACC") diganti tabel rujukan: 12,9 KB menjadi 8,6 KB.
- 19E (pelajaran database/biaya) dan 23B (pelajaran pengujian) dipindah APA ADANYA dari modul inti ke
  `standar-rekayasa.md` (nomor bagian tetap): total always_on turun dari 55,3 KB (di atas ambang 90%) ke 50,2 KB,
  menyisakan ruang untuk modul proyek.
- Cursor dan Copilot dihapus sebagai platform agent (HANDOVER_PROTOCOL, prompt serah terima, modul platform, bootstrap,
  README, GLOSSARY, TASKS, PROMPT_PROYEK_BARU); riwayatnya tetap di CHANGELOG.

**Perbaikan hasil review independen (agent Pochi, Opus, 26 Nov 2026; sebelum push)**
- Import modul proyek di `proyek-identitas.md` memakai jalur RELATIF terhadap berkas itu (`@proyek-x.md`), sesuai
  cara Claude Code menghitung jalur import; `cek_kit.py` mode proyek memeriksa setiap baris import menunjuk berkas
  yang ada; saran `banding_kit.py` ikut dibetulkan.
- Rujukan "inti 14-19F dan 22B-45" di 8 berkas disesuaikan dengan pindahnya 19E/23B; polanya masuk `ATURAN_KUNCI`
  (`INTI-19E-23B`). Teks "modul lain = model_decision" diperbarui (modul `proyek-*` boleh always_on).
- `tools/daftar_rahasia_proyek.py` dibaca sebagai DATA (ast, hanya penugasan literal ke empat nama), tidak lagi
  dijalankan sebagai kode; "hanya menambah" kini dipaksa; berkas yang tidak sah ditolak (fail-closed).
  `banding_kit.py` dan `cek_kit.py` menampilkan isinya untuk ditinjau.
- 19C, `platform-claude-code.md`, dan docstring `daftar_rahasia.py` tidak lagi menulis "daftar ditulis SEKALI di
  sini, proyek menambah"; tambahan proyek ada di `daftar_rahasia_proyek.py`.
- `PROMPT_PROYEK_BARU.txt`: aturan lama proyek existing dipindah ke `proyek-*.md`; kalimat "AGENTS.md gabungan
  jangan ditimpa ulang" dihapus.
- Rendah: penyebutan Cursor di playbook (master direkonstruksi dari pecahan, diedit, pecahan dibuat ulang; master
  baru dikirim di luar kit), nama proyek di `CARA_PAKAI.md`/`KIT_UPDATE.md`/`ESSENTIAL_STACK.md` diganti umum,
  "diadaptasi" di modul sprint dan T006, `ponytail.md` (alat Essential Stack) tidak disarankan diganti nama,
  pemeriksaan rujukan diperketat, CRLF dikenali, `test_guards.py` menjalankan `test_pagar_proyek.py` bila ada,
  `KIT_UPDATE.md` 4.3 menyebut gerbang push repo kit dan cara menimpa ref lokal bundle lama.

**Lain-lain**
- `ESSENTIAL_STACK.md` 0B butir 4: alat dipasang di luar folder proyek/worktree (`~/.agentforge/alat/<nama>`);
  `KIT_UPDATE.md` 8B butir 7-8 memindahkannya dan menjalankan `cek_kit.py`.
- Nomor versi `MAYOR.MINOR` (fitur) dan `MAYOR.MINOR.PATCH` (perbaikan); penanda kepala berkas tanpa nomor versi.
- `KIT_UPDATE.md` bagian 4 (BARU): alur rilis kit (bundle -> cabang `rilis/<versi>` -> PR -> merge commit), review
  lintas berkas sebelum rilis, templat laporan agent proyek ke pemelihara kit (`templates/laporan.md`).
- Folder kit acuan = clone repo AgentForge; pembaruan diawali `git -C <folder kit> pull` (KIT_UPDATE langkah 1,
  `PROMPT_PERBARUI_PROYEK.txt`, `CARA_PAKAI.md`).

## AgentForge 1.1 — 25 November 2026

Paket tanpa duplikat (keputusan User 25 Nov 2026): di kit playbook HANYA berupa pecahan `playbook/` (berkas utuh
disimpan User di luar kit; `tools/pecah_playbook.py` jadi alat pemelihara kit, tidak ikut ke proyek, dengan `--sumber`
dan `--tujuan`); `TUGAS_USER_AGENTFORGE_1.1.md` dikirim terpisah di luar kit; laporan lama tidak ikut. `banding_kit.py`
melaporkan berkas utuh/alat pecah di proyek sebagai tidak dipakai lagi. Penanda versi di berkas kit disamakan ke 1.1
(label asal-fitur "(AgentForge 1.0)" dan riwayat tetap).

**Putaran laporan Pochi dan Databeat (26 Nov 2026, ACC User atas semua butir):**
- Selaras aturan HIGH: `CLAUDE.md` dan modul `platform-claude-code.md` masih menulis HIGH "tunggu ACC"
  (bertentangan dengan `AGENTS.md` 7). Kini: HIGH mandiri + review independen wajib; CRITICAL/daftar 11 = ACC.
- Hapus kode/berkas (`inti-keamanan-dan-operasional.md`): yang terbukti aman 100% dengan alat deterministik dihapus
  lalu dilaporkan; yang ragu atau menyentuh data/skema/API publik/daftar 11 tetap ACC.
- `guard_bash.py`: membaca `git config core.hooksPath` (tanpa nilai) tidak lagi ditolak (positif palsu, laporan
  Databeat); mengubah/menghapus tetap ditolak. 3 kasus uji baru.
- `tools/pindai_rahasia.py`: mode `--range` memindai patch SETIAP komit (perbaikan Databeat AUD-02b), jadi rahasia
  yang ditambah lalu dihapus di dalam rentang tetap tertangkap; temuan memuat SHA komit.
- `KIT_UPDATE.md` langkah 8B (BARU): pengaturan per proyek yang dulu tugas User (uji pagar, git hook, perintah-cek,
  proteksi default branch, fitur keamanan GitHub, sandbox, PATH alat) kini dijalankan agent dan dicatat di
  `docs/PROJECT.md` "Status pengaturan kit"; `/mulai-sesi` memeriksa butir yang kosong. Repo privat GitHub Free =
  bawaan ADR risiko diterima tanpa bertanya (modul `platform-claude-code.md` 48C).
- `KIT_UPDATE.md` langkah 10: setiap calon rekomendasi dicocokkan dengan `ESSENTIAL_STACK.md` bagian 6; alat
  Dicoret/Dilarang tidak pernah diusulkan (Pochi sempat mengusulkan Serena yang sudah dicoret).
- Tugas User dipisah: `TUGAS_USER_AGENTFORGE_1.1.md` (hanya yang butuh akun/peramban User) dan
  `TUGAS_AGENT_AGENTFORGE_1.1.md` (uji sekali kit + push kit ke repo GitHub `fllviad/AgentForge`), keduanya di luar
  folder kit.

Status: **Diterima User (26 November 2026)**; diterapkan di Pochi dan Databeat, repo kit https://github.com/fllviad/AgentForge (tag v1.1). Naik versi karena AgentForge 1.0 sudah diterapkan di Pochi dan Databeat
(keputusan User 25 Nov 2026), sehingga `banding_kit.py` perlu membedakan versi lama dan baru.

**Lebih sedikit ACC, agent memutuskan sendiri (keputusan User 25 Nov 2026):**
- `AGENTS.md` bagian 11 ditulis ulang: ACC HANYA untuk push, merge default branch, git destruktif, migrasi/ubah data
  penting, deploy/produksi/server/layanan berbayar, rahasia dan `ssh`/`scp`/`sftp`, mengubah pagar/aturan agent,
  alat di luar Essential Stack, ganti stack/library inti/upgrade mayor. Selain itu agent memutuskan dan melaporkan.
- Bagian 7: task HIGH dikerjakan mandiri dengan analisis dampak + review independen wajib; hanya CRITICAL yang
  berhenti minta ACC (rincian contoh dipindah ke modul `siklus-task-dan-prioritas.md`). Bagian 8, 12, 13 selaras.
- Dependensi: `guard_bash.py` meloloskan pemasangan paket di FOLDER PROYEK (npm/pnpm/yarn/bun add, uv/poetry add,
  cargo add, pip di `.venv`). Tetap ASK: global/sistem (`-g`, `cargo install`, `go install`, `uv tool install`,
  `gem install`, winget/brew/...), `pip install` di luar virtualenv, `npx -y`/`dlx`/`uvx`. Bagian 14 dan 46D:
  cek rantai pasok wajib sebelum memasang, dicatat di laporan; mencurigakan = baru bertanya. 21 kasus uji baru.
- Essential Stack dipasang langsung tanpa ACC per alat (daftarnya sudah di-ACC); laporan pemasangan menggantikan
  daftar ACC (`ESSENTIAL_STACK.md`, `/mulai-sesi`, `KIT_UPDATE.md`, `PROMPT_PERBARUI_PROYEK.txt`, TUGAS).
- Anti-gesekan (bagian 12): jangan berhenti menunggu tanpa ACC yang dibutuhkan, cek fakta sendiri sebelum bertanya,
  laporan ringkas, ingatkan `/clear` lebih awal.

**Model per peran:** Opus HANYA untuk setup (proyek baru, pembaruan kit, `/mulai-sesi` pertama) dan keamanan
(Specialist Security, review yang menyentuh auth/rahasia/payment/data pribadi). `independent-reviewer` dan
`worker-kuat` sekarang Sonnet effort high; aturan "akhir pekan naik satu tingkat" dihapus. Prompt setup dan
`/mulai-sesi` memperingatkan bila sesi tidak memakai Opus.

**Kerja paralel dan worktree (keputusan User 25 Nov 2026):** PARALEL jadi bawaan untuk task yang tidak bentrok
(Main Agent 1 task + 1 subagen per task lain; plafon MUTLAK 10 subagen, jumlah dipilih agent dan umumnya jauh di
bawah 10, menimbang bentrok, beban review/penggabungan, sumber daya komputer, dan batas kecepatan). SETIAP task, termasuk milik Main Agent, di worktree sendiri; regression penuh di WORKTREE REGRESI terpisah
pada ujung Sprint Branch yang sudah digabung (modul delegasi 43/44, `git-dan-push.md` 32, skill `/delegasi`).

**Alur push (laporan Pochi 25 Nov 2026):** `tools/buka_tautan.py` (BARU) membuka hanya tautan compare/PR forge
dikenal, diizinkan di `.claude/settings.json` (satu-satunya aturan allow), sehingga tidak tersendat pengklasifikasi
mode otomatis; bila tetap gagal agent berhenti dan memberi berkas HTML + tautan polos (36B butir 5, `/gerbang-push`).
`curl ... | python -m json.tool` / `| python -c '<kode literal>'` diloloskan untuk membaca JSON (kode berisi
exec/eval/system/ekspansi tetap ditolak); pengecualian commit penutup merge di bagian 34; catatan heredoc.

**Perbaikan struktur (butir 1-11):** repo git kit + `.github/workflows/uji-kit.yml` (tanpa action pihak ketiga);
`.agentforge-version` dibaca `banding_kit.py`; `tools/cek_rujukan.py` (rujukan berkas antardokumen, prinsip satu
aturan satu tempat); `AGENTS.md` dirampingkan 22,4 KB -> sekitar 16,8 KB (rincian bagian 7, 9, 10 ke modul,
bagian 1-6 dan indeks dipadatkan); playbook dipecah per bagian (`playbook/` + `INDEKS.md`, `tools/pecah_playbook.py`
dengan `--cek`); panduan sandbox dan proteksi server (modul platform, TUGAS 6 dan 8); hook `SessionEnd`
`catat_sesi.py` menulis jejak sesi ke `logs/sesi/`; templat laporan `templates/laporan.md` (bagian 8B); contekan
User `CARA_PAKAI.md`; metrik sprint di `SPRINT_LOG.md` (modul sprint). `banding_kit.py` memetakan berkas baru
(playbook terpecah, laporan, contekan, penanda versi) dan tidak menyalin `cek_rujukan.py`.

---

## AgentForge 1.0 — 24 November 2026

> **PERINGATAN KEAMANAN untuk proyek berjalan (DevAgentCore 1.8 atau lebih lama, terbukti Pochi dan Databeat):**
> perintah lewat alat PowerShell TIDAK terjaga pagar kit (matcher hook `Bash` saja dan/atau `guard_bash.py` yang
> hanya memeriksa alat `Bash`). Perbarui `.claude/hooks/guard_bash.py` + matcher `Bash|PowerShell` di
> `.claude/settings.json` SEGERA, walau bagian lain kit ditunda: langkah minimal di `KIT_UPDATE.md` bagian 3.

Status: **Digantikan AgentForge 1.1 sebelum diterima** (sudah diterapkan di Pochi dan Databeat). Versi pertama dengan nama AgentForge (ACC User 24 Nov 2026: "kita mulai dari awal 1.0"). Isinya adalah lanjutan langsung DevAgentCore 1.8 (semua perubahan di bagian DevAgentCore 1.8 di bawah, termasuk restrukturisasi `RESOURCES.md` dan `ESSENTIAL_STACK.md`). Nomor versi dimulai ulang: folder `AgentForge_1.0`, paket `AgentForge_1.0_paket.zip`, `TUGAS_USER_AGENTFORGE_1.0.md`. Rujukan "kit 1.x" lama di dokumen ditulis ulang menjadi "DevAgentCore 1.x" (riwayat), rujukan versi berjalan menjadi "AgentForge 1.0". Bagian di bawah ini adalah riwayat DevAgentCore dan tidak diubah isinya.
- **Ganti nama kit (24 Nov 2026, ACC User)**: DevAgentCore menjadi **AgentForge** (folder `AgentForge_1.0`, paket `AgentForge_1.0_paket.zip`, pesan pagar "PAGAR AgentForge", nama hook Antigravity `agentforge-pagar`/`agentforge-cek-selesai`). Penyebutan "DevAgentCore" di entri CHANGELOG lama dibiarkan sebagai riwayat.

**Perbaikan sebelum penerimaan, 24 Nov 2026** (laporan proyek Pochi dan Databeat; keputusan final User atas 6 butir; tetap versi 1.0 karena belum dipakai proyek mana pun):
- **Bug alat (dari Pochi, baris perbaikan saja)**: `bukti_review.py` memakai rentang tiga titik untuk diff/daftar/pindai (`git log` tetap dua titik), sama dengan `cek_akhir_baris.py`/`cek_gerbang_push.py`; `pindai_rahasia.py` mengenali header diff hanya sampai `@@`, sehingga baris isi berawalan `++` ikut dipindai, plus `core.quotePath=false`; `cek_akhir_baris.py` menangani nama non-ASCII dan mencatat berkas yang gagal dibaca (tidak dilewati diam-diam); `cek_gerbang_push.py` memakai `--diff-filter=ACMR` (berkas dihapus tidak dihitung mencurigakan) dan nama non-ASCII; `daftar_rahasia.py` dan `test_git_hooks.py` tidak lagi memicu pemindai kit sendiri (penanda `pindai-rahasia: abaikan`, DSN uji dirakit dari potongan).
- **Pagar (dari Databeat)**: `guard_bash.py` membolehkan `rm -rf logs/<sub>` (fullmatch, tanpa ekspansi; `logs` sendiri tetap ditolak); kunci `-i <kunci>` pada ssh/scp/sftp tidak lagi DENY (hanya berkas berbentuk kunci; tetap ditolak bila kunci ikut disalin). `daftar_rahasia.py`: `.htpasswd*`, `*kredensial*`, mekanisme `POLA_FOLDER_RAHASIA` (kosong di kit, diisi proyek). `.gitattributes`: gambar, zip, pem = biner (jalur vendor sebagai contoh). `test_antigravity.py`: jalur keluar untuk proyek yang tidak memecah `AGENTS.md` (mitigasi GEMINI.md "SAMPAI HABIS").
- **ssh/scp/sftp = ASK** (keputusan 3): bawaan kit menanyakan ketiganya. Lolos otomatis baca-saja hanya lewat pagar proyek.
- **Kontrak `.claude/hooks/pagar_proyek.py`** (keputusan 3d-3e, 6): dijalankan oleh `guard_bash.py` (jadi juga di Antigravity); DENY kit selalu menang; pagar proyek boleh menambah deny/ask dan hanya boleh mengubah ASK berkode `jarak-jauh` menjadi allow lewat penanda `allow-ssh-bacasaja`; galat/keluaran tidak sah = ditahan. `pagar_proyek*` masuk berkas pagar (Edit/Write = ACC, tulis lewat shell = tolak). Templat `templates/pagar_proyek.contoh.py` (cocok persis dengan daftar putih). Panduan celah daftar putih dari Databeat di `platform-claude-code.md`. 17 kasus uji kontrak (13 Claude Code + 4 templat) dan 4 kasus Antigravity.
- **Alat PowerShell ikut diperiksa**: matcher `Bash|PowerShell`, dan `guard_bash.py` kini memeriksa `tool_name` PowerShell (sebelumnya dilewati; salinan Databeat juga melewatinya).
- **Hook tetap `sh run_hook.sh`** (keputusan 5); bentuk exec hanya alternatif Windows dengan peringatan (python3 di macOS/Linux; galat non-exit-2 dapat membuat pagar terbuka).
- **`.env.*` di `settings.json`** (keputusan 4b): deny Read untuk varian umum (`.env.local`, `.production`, `.staging`, `.test`, dll., `.env.*.local`, `.htpasswd*`) tanpa pola penangkap semua, sehingga `.env.example` (hanya nama variabel) tetap terbaca; jaminan penuhnya tetap `guard_files.py`. Pesan penolakan `.env` dibuat netral.
- **B2**: riwayat bertanggal 23 Nov yang terganti jadi "sejak AgentForge 1.0" dikembalikan menjadi "sejak DevAgentCore 1.8" (32 baris di 17 berkas, mis. `AGENTS.md` bagian 9-10, 19C, 19F, 25, `daftar_rahasia.py`).
- **B3 + B4 di `ESSENTIAL_STACK.md`**: wajib inti (Superpowers, Ponytail, I Have ADHD, gitleaks, SkillSpector) dan wajib bersyarat (Graphify + Context7: proyek besar/banyak library; skill UI + Playwright: ber-UI; Semgrep + Cloudflare security-audit + Strix: web/backend/deploy; Agent Reach: perlu membaca web; Claude Code Setup + find-skills: menyiapkan proyek/mencari alat). Bagian 0B: versi/commit dipatok + `ASAL-PEMASANGAN.txt` (14B), `@latest` dihapus. Superpowers dipasang utuh, tiga skill bentrok (`finishing-a-development-branch`, `using-git-worktrees`, `subagent-driven-development`) tidak dipakai; "satu repo utuh" berlaku untuk semua alat. Matt Pocock Skills dan Playwright MCP: boleh bila proyek mencatat alasannya.
- **B5 `KIT_UPDATE.md` (BARU)** + `tools/banding_kit.py` (BARU, baca-saja, `--uji` 11 kasus): daftar kepemilikan berkas (TIMPA / BANDING / PROYEK), prosedur bandingkan -> laporkan -> timpa atas ACC, kasus khusus (pagar.py lama, nama lama, nama subagen, AGENTS.md utuh, daftar rahasia gabungan, hook exec). Disambungkan ke `AGENTS.md`, `README.md`, `bootstrap-dan-kit.md`, `PROMPT_PROYEK_BARU.txt`, `GLOSSARY.md`, `TUGAS_USER_AGENTFORGE_1.0.md`.
- **B6** (rujukan `TUGAS_USER_KIT_1.8.md`) sudah benar sebelum laporan; tidak ada perubahan.

**Perbaikan putaran 2, 24 Nov 2026** (laporan cacat gabungan Pochi + Databeat atas hasil `banding_kit.py`):
- `banding_kit.py`: `GLOSSARY.md` dipindah ke kelas PROYEK (berisi istilah domain proyek); status `BEDA` dipecah jadi `BEDA-NAMA` (isi sama setelah nama/versi kit dinormalkan) dan `BEDA-ISI` (tinjau dulu, juga untuk kelas TIMPA); status `GANTI-NAMA` untuk padanan nama subagen (`reviewer-independen`/`independent-reviewer`, `spesialis-keamanan`/`specialist-security`), sehingga tidak ada dua reviewer berdampingan; temuan warisan baru: matcher tanpa PowerShell dan `guard_bash.py` yang hanya memeriksa Bash (ditandai "KEAMANAN SEGERA"), serta daftar deny `.env` yang belum lengkap. Uji mandiri 18 kasus.
- `KIT_UPDATE.md`: penjelasan status, kasus khusus "KEAMANAN SEGERA: perintah PowerShell tidak terjaga" dengan 4 langkah minimal, dan uji regresi migrasi `pagar.py` -> `pagar_proyek.py` (terjemahan kontrak, jalankan kasus lama, perilaku gagal = ditolak).
- Kontrak `pagar_proyek`: 2 kasus uji baru (gagal diimpor karena sintaks rusak / modul hilang = ditolak).
- `.env.*`: 19C dan modul platform menyatakan `guard_files.py`/`guard_bash.py` penjamin utama semua varian kecuali templat; `permissions.deny` lapis kedua dan sengaja tanpa `.env.*` (keputusan User 4b tetap). 3 kasus uji varian bebas (`.env.cadangan`, `.env.xyz`).
- Aturan izin `Bash(...)` dicatat sebagai lapis kedua khusus Bash; untuk PowerShell satu-satunya lapis `guard_bash.py` (sintaks izin PowerShell belum diverifikasi, tidak ditambahkan).
- `sh` di Windows: `test_guards.py` mencetak PERINGATAN bila `sh` tidak ada di PATH; `/mulai-sesi` langkah 10 mengeceknya (keputusan User 5 tetap: `run_hook.sh` bawaan).
- Temuan uji kit sendiri: penanda `allow-ssh-bacasaja` kini hanya berlaku untuk SATU perintah utuh. Sebelumnya `ssh host uptime && <perintah lain yang lolos kit>` bisa ikut lolos bila pagar proyek hanya memeriksa awalan. 3 kasus uji baru.
- Putaran 3 (laporan Databeat atas putaran 2): temuan "KEAMANAN SEGERA" PowerShell kini menyarankan MENGGABUNGKAN perbaikan minimal (penerimaan `tool_name` PowerShell + matcher), bukan menimpa `guard_bash.py` utuh bila BEDA-ISI; `KIT_UPDATE.md` 3 memuat langkah gabung minimal + kasus uji, cara menangani pengecualian lokal di berkas pagar, dan catatan perubahan perilaku disengaja (ssh/scp/sftp kini ASK). `banding_kit.py` melaporkan perubahan perilaku itu sebagai temuan warisan. Uji mandiri 20 kasus.
- Putaran 4 (laporan implementasi Pochi): (1) `test_guards.py` gagal di proyek karena `templates/pagar_proyek.contoh.py` tidak ikut tersalin: templat kini dipetakan ke `docs/standards/pagar_proyek.contoh.py` (kelas TIMPA) dan uji mencarinya di `templates/` atau `docs/standards/`, dengan PERINGATAN dan 4 kasus dilewati bila tidak ada; (2) `sinkron_adapter.py --cek` gagal karena skill pihak ketiga: kini hanya salinan berkepala "DIBUAT OTOMATIS ... sinkron_adapter.py" yang dianggap yatim, skill pihak ketiga dilaporkan INFO; (3) `guard_bash.py` positif palsu pada skrip sed/awk (`s|/.*||` dianggap glob rahasia): skrip sed/awk kini hanya diperiksa terhadap nama berkas rahasia literal (`sed 'r .env'`, `getline < ".env"` tetap ditolak), argumen berkas tetap diperiksa penuh; 13 kasus uji. Baru: `banding_kit.py --uji-salin` menyalin kit ke proyek sementara sesuai peta (plus skill pihak ketiga) lalu menjalankan keempat uji wajib di sana: 4/4 lulus.
- Putaran 5 (keputusan User 24 Nov 2026): AgentForge diterapkan PENUH ke proyek. `RESOURCES.md` (katalog alat milik User) TIDAK masuk repo proyek: tetap di folder kit acuan, lokasinya dicatat di `docs/PROJECT.md`, dan menjadi tempat pertama mencari skill/alat di luar daftar wajib (`AGENTS.md`, `PROMPT_PROYEK_BARU.txt`, `ESSENTIAL_STACK.md`). `KIT_UPDATE.md` langkah 7 menegaskan semua berkas kit wajib di-commit ke repo proyek; langkah 8 pasang Essential Stack; langkah 9 audit kepatuhan playbook (daftar celah berbukti -> `docs/TASKS.md` setelah ACC -> dikerjakan per sprint; hasil di `docs/audit/`).
- Putaran 6 (keputusan User 24 Nov 2026): `PROMPT_PERBARUI_PROYEK.txt` (BARU) dengan pemicu satu kalimat `<jalur folder AgentForge> baca semua dan implementasikan`: agent proyek membaca SEMUA berkas kit (termasuk yang sudah diterapkan), menjalankan `KIT_UPDATE.md` langkah 1-10, dan memberi satu laporan akhir dengan titik ACC terkumpul. `KIT_UPDATE.md` langkah 10 (BARU): rekomendasi alat dari seluruh `RESOURCES.md` sesuai kebutuhan proyek (tanpa [BAHAYA]; ACC per alat, SkillSpector, versi dipatok, dicatat di `docs/PROJECT.md`). Disambungkan ke `PROMPT_PROYEK_BARU.txt`, `bootstrap-dan-kit.md`, `README.md`, `TUGAS_USER_AGENTFORGE_1.0.md`; `banding_kit.py` tidak menyalin prompt ini ke proyek.
- Putaran 7 (koreksi User saat implementasi di 2 proyek): skill blok E (Anti-Slop, ui-ux-pro-max, Emil Kowalski, Modern Web Guidance, Avoid AI Writing) HANYA di Claude Design dan dipasang User; agent proyek tidak memasangnya di Claude Code/Antigravity, cukup mengingatkan. Playwright tetap dipasang agent per proyek. Diperbarui: `ESSENTIAL_STACK.md` (bagian 1, 2, E, 3G, 5), `ui-desain-dan-visual.md`, `/mulai-sesi` langkah 10, `KIT_UPDATE.md` langkah 8.
- Putaran 8 (koreksi User): setiap platform mengurus dirinya sendiri. Agent Claude Code tidak lagi mengecek/memasang/menguji hal khusus Antigravity (`agy`, `~/.gemini/`, `test_antigravity.py`, ESSENTIAL_STACK 3G); itu dikerjakan agent Antigravity (Gemini), dan sebaliknya. Berkas `.agents/`/`.claude/` di repo tetap disalin keduanya. Diperbarui: `ESSENTIAL_STACK.md` bagian 1, `KIT_UPDATE.md` (prinsip + langkah 6), `PROMPT_PERBARUI_PROYEK.txt`, `/mulai-sesi` langkah 10.
- `ESSENTIAL_STACK.md`: Avoid AI Writing menjadi wajib bersyarat sendiri ("proyek yang menerbitkan tulisan panjang"). Asumsi Claude Code Setup + find-skills sebagai wajib bersyarat dikonfirmasi User.

---

## DevAgentCore 1.8 (ver.claude) — 23 November 2026

Status: **Menunggu penerimaan User.** Disusun di folder baru `DevAgentCore_1.8` (sebelumnya bernama `DevAgentCore_ver.claude`; diganti nama 23 Nov 2026 karena kini melayani Claude Code DAN Antigravity); folder `DevAgentCore` 1.7 tidak diubah. Sifat perubahan: **PERLUASAN**, bukan perombakan. Alur dasar (Main Agent, Independent Reviewer sesi baru, larangan staging massal, aturan kata "push" + 8 gerbang, Sprint 0 tanpa kode, Sprint N Hardening) tidak diubah. Tidak ada nomor bagian lama yang bergeser; bagian baru memakai nomor 19F dan 46-50. Pasangan: playbook `SOFTWARE_ENGINEERING_PLAYBOOK_ver.claude.md` **v4.0** (berkas mandiri; salinan di root kit identik byte-per-byte; di proyek disalin ke `docs/standards/`).

**Restrukturisasi `RESOURCES.md` + playbook (24 Nov 2026, instruksi User "resources.md aku mau jadiin pure isi nya skill, plugin, rules, mcp"; putaran pertama, bahan berikutnya menyusul):**
- `RESOURCES.md` menjadi katalog murni: skill, plugin, MCP, rules, alat, pustaka, layanan, situs referensi. Ditambah sekitar 100 entri dari 168 unggahan Instagram User (URL + penjelasan + label status + sumber), BLOK A 1.3 penghemat token dan router model, BLOK F daftar BAHAYA, BLOK G di luar pengembangan software, BLOK I indeks 168 unggahan beserta lokasi tiap isinya. Entri lama dipertahankan utuh; AnyPS5 dan karakter 3D desktop dipindah ke BLOK G.
- Checklist, tips, konsep, istilah, dan prompt dipindah ke playbook dan digabung dengan isi unggahan (duplikat digabung): D.7 kualitas UI, E.4 pola backend + ide otomasi, I.7 sampai I.10 checklist keamanan gabungan, J.4 rate limit/DDoS, L.3 istilah sistem, M.3 hardening SSH, R.3 peluncuran/SEO/GEO + 5 prompt pra-rilis, AD.3 padanan dokumen populer, AF.6 sampai AF.10 praktik kerja agen (butir 1 sampai 15 lama utuh + 16 sampai 23 baru), prompt, multi-agen, alur ide-rilis, istilah AI, AI.4 pola over-engineering, AK.6 memeriksa skill sebelum dipasang, AL.4 peta control plane. Kedua salinan playbook identik.
- Rujukan diperbarui: `DESIGN_SYSTEM.md` (tanda vibecoded ke playbook D.7.2), modul `bootstrap-dan-kit.md` (control plane ke playbook AL.4), `HANDOVER_PROTOCOL.md` 6.1 dan 6.4 (pembagian katalog vs playbook).
- Tidak ada aturan `AGENTS.md` yang berubah.
- **Bahan kedua (24 Nov 2026, "nih tambahan ... masukin ke resources.md semuanya")**: 112 unggahan Threads/TikTok diproses. `RESOURCES.md`: sekitar 150 entri/pembaruan dengan label sumber "B2-#n" di BLOK A, A 1.2, A 1.3, B, C, D, E 9, F, G, dan BLOK J (indeks 112 unggahan). Pembaruan entri lama: Security Audit Skill Cloudflare, FigCraft (URL ditemukan), Konoha (laporan pengguna menghapus riwayat Antigravity), REA, Archify, Anatomy, HyperFrames, Impeccable, Taste, angka RTK. Playbook: AF.6 butir 24 sampai 32, J.4 algoritma rate limiter, AF.10 istilah tambahan, D.7.6 memilih font, R.3.3 profil Google Maps, I.7 butir 29 Dependabot.
- **`ESSENTIAL_STACK.md` (BARU, 24 Nov 2026, ACC User)**: daftar alat wajib setiap proyek, satu repo utuh per alat, dipanggil otomatis. Blok: perilaku agen (Superpowers, Ponytail, I Have ADHD), memori (Graphify, Context7), browser/tes (Agent Reach, Playwright sebagai library tes), keamanan (Cloudflare security-audit-skill, Semgrep, gitleaks, SkillSpector, Strix sebelum deploy), UI di Claude Design (Anti-Slop, ui-ux-pro-max, Emil Kowalski, Modern Web Guidance, Avoid AI Writing), perkakas (Claude Code Setup, find-skills). Hasil adu bentrok: Matt Pocock dan Karpathy dicoret (Superpowers dan inti kit menutup fungsinya), Huashu Design dicoret, aturan kit menang atas alur merge/PR Superpowers. Disambungkan ke `AGENTS.md`, `CLAUDE.md`, `/mulai-sesi` langkah 10, `HANDOVER_PROTOCOL.md` 2.2 langkah 10, `bootstrap-dan-kit.md`, `platform-claude-code.md` (hook plugin pihak ketiga, Graphify `--strict` dilarang), `ui-desain-dan-visual.md` (urutan prioritas skill UI), `README.md`, `TUGAS_USER_KIT_1.8.md` bagian 5, `GLOSSARY.md`, playbook C (E2E) dan AF.6 butir 29, `RESOURCES.md` (UI UX Pro Max, I Have ADHD, Graphify, Karpathy diperbarui). Antigravity: bagian 3G (cara pasang tiap alat di Antigravity, Ponytail selalu-aktif lewat modul `.agents/rules/ponytail.md` tanpa menimpa `AGENTS.md` kit, Claude Code Setup khusus Claude Code) dan catatan di `platform-antigravity.md`. Anti-Slop dipasang lewat plugin, bukan `npx antislop-ai`.
- **Verifikasi ulang (24 Nov 2026)**: 16 entri yang sebelumnya belum pasti dicek lagi; 14 kini `PARTIALLY VERIFIED` dengan URL resmi (Godogen, Huashu Design, tapflow, Ruflo, gbrain, T3 Code, Wondel.ai Skills, Thermos, Serena, Bklit UI, AnyModelBot, ai-employees, Avoid AI Writing, Teardown, awesome-reverse-engineered). Koreksi: Godogen mendukung Babylon.js (bukan three.js), pemilik Teardown "elvarofficial". Tetap tidak ditemukan: Safe-Anything, The Kitchen (diberi padanan terverifikasi).

**Perubahan teks lama (selain penambahan) — semuanya ber-ACC User 23 Nov 2026:**
- `AGENTS.md`: bagian 12 tiga label otonomi tanpa ikon emoji; 19C daftar rahasia ditambah `*.p12`, `*.pfx`, `*.jks`, `*.keystore`, `.netrc` + kalimat salinan teknis; daftar "Bagian yang tetap di inti" ditambah 19F. *Analisis risiko*: tidak ada aturan yang dilonggarkan; 19C dan 19F hanya menambah larangan. Risiko: agent menolak instruksi sah di berkas pihak ketiga; mitigasi: 19F butir 1 menegaskan dokumen tata kelola proyek tetap sumber kebenaran (bagian 5).
- Modul `delegasi-dan-subagen.md` (43, 44): ikon emoji diganti teks (`TARGET:` tanpa ikon; "berhenti & lapor"), kepala modul mencatat perubahan. Makna aturan sama.
- `RESOURCES.md` (katalog): penanda peringatan emoji diganti teks `PERINGATAN`/`[BAHAYA]` (bagian dari instruksi User "update semuanya"; dapat dikembalikan bila User tidak menghendaki).
- Baris yang diperpanjang/diperbarui: contoh versi README 1.7 -> 1.8, daftar fase README (+ LIVE - Maintenance), dua baris pohon folder README, kriteria T014 dan T011 di `TASKS.md`.

**Tambahan pada berkas lama:** `AGENTS.md` (5 baris indeks modul 46-50, rujukan playbook, bagian 19F), `README.md` (navigator + pohon), `PROMPT_PROYEK_BARU.txt` (FILE WAJIB/SKIP + langkah salin), `TASKS.md` (Fase FM Maintenance), `HANDOVER_PROTOCOL.md` (2.2 fase Maintenance, 4.4 rujukan pagar), `init_prompt.txt` (butir 7-8, C2 Maintenance), `GLOSSARY.md` (15 istilah di bagian tambahan).

**Berkas baru (38; 2 terakhir dari tambahan hasil riset):**
- 5 modul `.agents/rules/`: `standar-rekayasa.md` (46 peta task->blok playbook, 46B baseline keamanan per task, 46C data pribadi UU PDP + PP 33/2026, 46D anti-slopsquatting), `keamanan-agent-dan-konteks.md` (47, 47B), `platform-claude-code.md` (48-48C), `fitur-ai-dalam-produk.md` (49), `siklus-hidup-proyek.md` (50: peran User sebagai vibe software engineer, peta fase ide->maintenance, CI minimum, infra minimum, Mode Maintenance bulanan, insiden & hotfix, kalender perawatan).
- `CLAUDE.md` (adapter `@AGENTS.md`; Claude Code tidak membaca AGENTS.md otomatis menurut dokumentasi resmi).
- `.claude/`: `settings.json`; `hooks/run_hook.sh` (peluncur lintas OS: python3/python/py, tahan bila Python tidak ada), `guard_bash.py`, `guard_files.py`, `test_guards.py`; 5 subagen (`independent-reviewer`, `worker`, `worker-kuat`, `specialist-security`, `pencari`); 6 skill (`/mulai-sesi`, `/tutup-sesi`, `/gerbang-push`, `/review-independen`, `/delegasi`, `/audit-kembali`).
- `tools/`: `daftar_rahasia.py`, `pindai_rahasia.py`, `cek_akhir_baris.py`, `bukti_review.py`, `cek_gerbang_push.py`, `git-hooks/pre-commit`, `git-hooks/pre-push`, `git-hooks/test_git_hooks.py`.
- `.agents/prompts/` (3 templat), `templates/OPERATIONS.md` (runbook + kalender perawatan), `.gitignore`, playbook v4.0.

**Tambahan hasil riset (ACC User 23 Nov 2026, "kalau memang ini membuat lebih bagus aku acc"):** ide diambil lalu ditulis ulang, tanpa menyalin teks pihak ketiga.
- `AGENTS.md` bagian 9 (+4 butir: tanpa fleksibilitas tak diminta, tanpa abstraksi sekali-pakai, tanpa penanganan error mustahil, uji "engineer senior"), bagian 10 (+blok "Perubahan bedah": tiap baris terlacak ke permintaan, ikuti gaya berkas, kode mati tak terkait dilaporkan bukan dihapus, bersihkan sisa akibat perubahan sendiri, rencana `[Langkah] -> cek:`), bagian 25 (+debugging sistematis: satu hipotesis per kali, tes reproduksi dulu, berhenti setelah 3 percobaan gagal). Sumber ide: pedoman perilaku coding Karpathy (repo multica-ai/andrej-karpathy-skills), obra/superpowers (MIT: systematic-debugging, verification-before-completion).
- Skill baru `/cek-spesifikasi` (baca-saja): pindai ambiguitas maks 10 pertanyaan dengan rekomendasi bawaan, konsistensi PRD/APP_FLOW/DESIGN_SYSTEM/ARCHITECTURE/TASKS berperingkat, checklist mutu requirement. Sumber ide: GitHub Spec Kit (MIT: clarify, analyze, checklist).
- Hook `Stop` baru `.claude/hooks/stop_check.py` + berkas opsional `tools/perintah-cek` (ubah lewat Edit/Write = ask; tulis lewat shell = ditolak): agent tidak bisa mengakhiri giliran selama perintah cek proyek gagal. Sumber: dokumentasi resmi Claude Code "Best practices" (code.claude.com/docs/en/best-practices). Uji `test_guards.py` +5 kasus (333).
- Playbook AM.1/AM.2 dan modul 48 diperbarui untuk hal di atas.

**Dukungan Antigravity (Gemini), satu kit untuk dua platform (User: "Antigravity", "Satu kit", 23 Nov 2026):**
- **Temuan (berlaku juga untuk kit 1.7):** Antigravity membuang berkas `.agents/rules/*.md` tanpa frontmatter `trigger:` dan memotong berkas aturan di atas 24.000 byte. `AGENTS.md` 1.7/1.8 sekitar 54 KB, sehingga di Antigravity bagian 19B ke bawah (termasuk 19C rahasia dan 34-36 Git) tidak termuat otomatis, dan semua modul tidak termuat.
- **Perbaikan:** bagian 14-19F dan 22B-45 dipindah APA ADANYA (diverifikasi baris per baris) ke `.agents/rules/inti-keamanan-dan-operasional.md` dan `inti-verifikasi-git-dan-perilaku.md` (`trigger: always_on`, status INTI, nomor bagian tetap); `AGENTS.md` kini sekitar 22 KB. 43C-43E dipindah ke `siklus-task-dan-prioritas.md`. Semua modul diberi frontmatter (`model_decision` + `description`). `CLAUDE.md` meng-import kedua berkas inti; `init_prompt.txt` dan `/mulai-sesi` mewajibkan membacanya.
- **Adapter Antigravity:** `.agents/hooks.json` + `.agents/hooks/guard_antigravity.py` (memakai mesin pagar `.claude/hooks/` yang sama; setiap `git push` = `force_ask`) + `stop_antigravity.py` (maks 3 kali lanjut) + `test_antigravity.py`; `.agents/skills/` dan `.agents/agents/` dibuat otomatis oleh `tools/sinkron_adapter.py` (sumber tunggal `.claude/`; `--cek` di uji); `templates/antigravity-izin.json`; modul baru `platform-antigravity.md` (bagian 51). Pagar berkas/perintah juga menjaga `.agents/hooks*`, `.agents/skills/`, `.agents/agents/`, `tools/sinkron_adapter.py`.
- Dokumen: indeks `AGENTS.md`, README, PROMPT_PROYEK_BARU (FILE WAJIB + langkah salin), HANDOVER 4.4, T014, modul bootstrap (opsi (a) 1D tidak cocok untuk Antigravity), playbook AM.4, GLOSSARY, TUGAS_USER.

**Review independen putaran 4 (reviewer baru, 23 Nov 2026; lingkup: pemecahan AGENTS.md + adapter Antigravity): TIDAK LULUS (3 TINGGI, 5 SEDANG, 10 RENDAH). Pemecahan AGENTS.md dinyatakan bersih (0 baris hilang/ganda). Semua temuan diperbaiki:**
- TINGGI: sambungan baris (`\` atau backtick PowerShell + baris baru) melewati pagar shell (ada sejak sebelumnya) -> digabung sebelum diperiksa; `manage_task` send_input (perintah ke terminal persisten) kini diperiksa seperti `run_command`; perintah hook `python` polos (tidak ada di macOS/Linux bawaan) -> rantai `python3 || python || py -3`, uji memeriksa interpreter ada di PATH, uji langsung per komputer.
- SEDANG: mesin pagar & `tools/perintah-cek` selalu dari proyek tempat skrip berada (bukan `workspacePaths[0]`); `~/.gemini/`, `GEMINI.md`, `.agents/workflows/` dijaga; hook Stop hanya bertindak bila `fullyIdle` dan selesai normal, batas waktu total 280 detik; anggaran token inti dinyatakan sebagai perkiraan + uji batas 60.000 byte; `cek_proteksi_branch.py` kini mewajibkan tanpa jalan pintas admin (`enforce_admins` / `current_user_can_bypass: never`) dan TUGAS_USER meminta Bypass list kosong.
- RENDAH: `sinkron_adapter.py` mengurangi `disallowedTools`, menolak frontmatter multi-baris, pesan jelas bila `name` hilang; deteksi push Antigravity memakai pengurai token guard_bash (`DEVAGENT_PLATFORM=antigravity`, hanya memperketat); pola `hooks.json`/`stop_*.py` dijangkarkan ke folder hook (tidak salah tolak `src/hooks.json`); argumen URL (`file://`) dan bertingkat dipindai; klaim modul 51 yang tidak tertulis di dokumentasi ditandai pengamatan; keterbatasan templat izin ditulis; `.stop_state.json` masuk langkah `.gitignore`; description modul sprint diperbaiki. Uji: `test_guards.py` 356, `test_antigravity.py` 91, `cek_proteksi_branch.py --uji` 12.

**Review independen putaran 5 (reviewer baru, 23 Nov 2026; lingkup: perbaikan putaran 4): TIDAK LULUS (2 TINGGI regresi, 2 SEDANG, 4 RENDAH). Terverifikasi tuntas: T2, T3, S1, S2, S3, S4, R1, R2. Semua temuan diperbaiki:**
- TINGGI N1 (regresi T1): penggabungan sambungan baris yang naif menyembunyikan perintah sesudah heredoc berpagar markdown, `\\` genap, dan komentar -> heredoc dibuang lebih dulu (operator heredoc ikut dibuang agar pemrosesan ulang tidak menelan perintah), penggabungan paham kutip/komentar/backslash genap, pemecah segmen membuang komentar, dan perintah diperiksa dalam DUA bentuk (digabung dan apa adanya; tolak menang).
- TINGGI N2 (regresi R3): berkas pagar bisa ditimpa lewat jalur relatif setelah `cd` atau dari cwd lain, serta lewat `//` / `./` -> target dinormalkan dan dicocokkan terhadap semua folder kerja yang mungkin (cwd + setiap tujuan `cd`).
- SEDANG: `cek_proteksi_branch.py` menilai ruleset dan proteksi klasik terpisah dan menolak memberi LULUS bila detail ruleset gagal dibaca (logika dipisah ke `evaluasi()` dan diuji dengan API palsu); `manage_task` memperlakukan cwd terminal sebagai tidak pasti (nama berkas pagar polos ditolak).
- RENDAH: percent-encoding URL didekode; `max_steps_exceeded` tidak memaksa lanjut; uji interpreter benar-benar menjalankan Python >= 3.8; `guard_files.py` menormalkan jalur. Uji: `test_guards.py` 374, `test_antigravity.py` 105, `cek_proteksi_branch.py --uji` 18.

**Review independen putaran 6 (reviewer baru, 23 Nov 2026; lingkup: perbaikan putaran 5): TIDAK LULUS tanpa TINGGI (6 SEDANG, 4 RENDAH). N3-N8 terverifikasi tuntas. Semua temuan diperbaiki:**
- SEDANG B1 (regresi): pembuang komentar `#` menyembunyikan perintah bila `#` sebenarnya bukan komentar (`x\ #`, di dalam backtick, `$'...'`, cmd.exe) -> perintah diperiksa dalam TIGA bentuk (digabung, apa adanya, dan apa adanya tanpa membuang komentar dengan `\`+LF sebagai pemisah); kutip ANSI-C `$'...'` dikenali.
- SEDANG B2: tujuan `cd` kini tanpa peka huruf (`Set-Location`, `CD`, `Push-Location`), opsi dilewati (`-P`, `--`, `-Path`), dan folder `git -C` ikut dihitung. B3: `\`+LF dihapus tanpa spasi seperti bash. B4: `guard_files.py` selalu menormalkan jalur Read/Edit/Write dan mencocokkan pola tanpa peka huruf. B5: here-string `<<<` dan `$((1 << X))` tidak lagi dianggap heredoc. B6: cmdlet PowerShell (`Remove-Item`, `del`, `Clear-Content`, `New-Item`, `Set-Content -Path`, dst.) dan jalur `\` gaya Windows dikenali.
- RENDAH: isi heredoc yang diumpankan ke shell diperiksa sebagai perintah, ke interpreter diperiksa sebagai skrip; docstring tanpa SyntaxWarning (+uji); folder pagar utuh tidak bisa di-symlink/dipindah/dihapus, skrip interpreter yang menyebut berkas pagar ditanya; komentar blok PowerShell `<# #>` dibuang. Uji: `test_guards.py` 431, `test_antigravity.py` 108.

**Review independen putaran 7 (reviewer baru, 23 Nov 2026; lingkup: perbaikan putaran 6 + korpus sekitar 110 perintah sehari-hari untuk salah tolak): TIDAK LULUS tanpa TINGGI (3 SEDANG, 7 RENDAH). B2-B9 terverifikasi. Semua temuan diperbaiki:**
- SEDANG-1 (regresi B1, salah tolak): varian ketat membaca isi komentar akhir baris sebagai argumen (`rm -rf node_modules # reinstall` ditolak) -> di varian itu `#` dianggap komentar sampai pemisah berikutnya (`;` `&` `|` baris baru).
- SEDANG-2: `Select-String -Path .env` kini ditolak (opsi tanpa peka huruf, nilai `-Path` = berkas). SEDANG-3: menyalin ke FOLDER pagar (`cp x .claude/`, `cp -r a/. .agents/`) dan mengekstrak arsip ke folder pagar (`tar -C`, `unzip -d`) ditolak.
- RENDAH: `<<` di komentar, sesudah `\`, dan di `(( ))` bukan heredoc; `cat` dikeluarkan dari penggantian `\` gaya Windows; pembuangan `<# #>` jadi varian tambahan (bukan pengganti teks asli); `env -C` dihitung dan `cd $VAR` membuat cwd tidak pasti; salah tolak `rm src/settings.json` dan `cd src && rm -r tools` dihapus (folder efektif dilacak per segmen); `Copy-Item -Destination`, `Get-Item env:`, `GetEnvironmentVariables()`, `[IO.File]::ReadAllText('.env')`; here-string PowerShell `@' '@` diperlakukan sebagai data. Uji: `test_guards.py` 471, `test_antigravity.py` 108.

**Penutupan butir terbuka (User: "kerjakan", 23 Nov 2026):**
- `AGENTS.md` 19C + `tools/daftar_rahasia.py` + `settings.json` (deny Read) + `.gitignore`: `~/.aws/credentials`, `~/.git-credentials`, `~/.docker/config.json`. Pola jalur baru `POLA_JALUR_RAHASIA` supaya `config.json` / `credentials` biasa di proyek TIDAK ikut terblokir (diuji). `test_guards.py` 343 kasus saat itu.
- `tools/perintah-cek.contoh` (contoh per stack: Node, Python, PHP/Laravel, Go); butir baru di Quality Gate Sprint 0; `/mulai-sesi` langkah 10 mengingatkan bila Sprint 1+ dan berkasnya belum ada.
- `tools/cek_proteksi_branch.py` (baca-saja, `gh api` GET): verifikasi lapis 3 (wajib PR, blokir force push, larang hapus; status CI = saran) lewat ruleset atau proteksi klasik; `--uji` 7 kasus. Kriteria T014 ditambah bukti lapis 3.
- **Koreksi:** modul 48C sebelumnya menyebut `git push --dry-run` sebagai bukti proteksi server; salah, karena dry-run tidak mengirim apa pun ke server. Diganti `cek_proteksi_branch.py` / tangkapan layar.
- **Batas yang kini ditulis:** ruleset/proteksi branch GitHub untuk repo PRIVAT hanya ada di paket Pro/Team/Enterprise (repo publik: tersedia di Free). Repo privat di paket Free = risiko terbuka yang diputuskan User dan dicatat di ADR (48C, playbook AM.3, skrip melaporkannya).

**Review independen putaran 1 (reviewer baru, baca-saja, 23 Nov 2026): TIDAK LULUS (3 TINGGI, 13 SEDANG, 9 RENDAH). Semua temuan diperbaiki:**
- TINGGI: push ke default branch lewat refspec `HEAD`/`@` kini ditolak; daftar default branch selalu `main`+`master` ditambah `tools/default-branch` (env tidak dipakai; menyetel `DEVAGENT_*` dan menulis berkas pagar lewat pengalihan `>`/`tee` ditolak — perluasan ke `cp`/`mv`/`rm`/`sed -i` di putaran 2); pagar membaca stdin sebagai UTF-8 dan gagal-tertutup untuk galat apa pun.
- SEDANG: `git -c core.hooksPath/alias.*` dan `git config alias.*` ditolak; singkatan opsi panjang (`--forc`, `--no-verif`, `--al`) dikenali; pembungkus `bash -lc`, `timeout`, `nice`, `env -u`, `xargs`, `find -exec` diperiksa; pathspec magic, substitusi perintah, `--pathspec-from-file` ditolak; keputusan dikumpulkan dari semua segmen (tolak menang atas tanya); glob/`<rev>:<path>` ke berkas rahasia ditolak dan false positive umum diperbaiki (`echo .env >> .gitignore`, pesan commit, `grep .env .gitignore`, `git rm --cached .env`, `--env-file`, `printenv VAR` = tanya); pola rahasia tanpa kutip, URL berkredensial, ID chat; G4 = PERLU-TINJAU bila berkas konfigurasi berubah; G5 membaca blob yang akan di-push; pembanding = default branch remote terbaru, cek Git >= 2.38; subagen `worker-kuat`; `/mulai-sesi` 12 langkah penuh; uji git hook memeriksa bit executable berkas asli + instruksi `git update-index --chmod=+x`; klaim CHANGELOG/LAPORAN disamakan dengan diff.
- RENDAH: rujukan modul di playbook (46D, 46C) dan isi `settings.json` diperbaiki; flag `disable-model-invocation` skill yang dipakai Main Agent diselaraskan; skill/prompt/berkas pagar diberi ask di `guard_files.py`; `rm -rf` dengan `..` ditolak; `sudo` ditanyakan; `--default` di templat review; `--tes` lewat shell (Windows); label "Gate DoD"; `__pycache__` dibersihkan.

**Review independen putaran 2 (reviewer baru): TIDAK LULUS (1 TINGGI, 9 SEDANG, 9 RENDAH). Semua temuan diperbaiki:**
- TINGGI: push/merge ke default branch lewat perintah gabungan (`git checkout main && git push`, `cd`/`-C` lalu push, `$(...)`/`$VAR` di refspec, `feat:heads/main`) kini ditolak: pagar melacak cabang efektif antar-segmen, menolak tujuan yang tidak pasti, menolak refspec berisi variabel, dan menormalkan `refs/`/`heads/`.
- SEDANG: `GIT_CONFIG_*`/`GIT_DIR`/`GIT_WORK_TREE` ditolak; `cp`/`mv`/`rm`/`sed -i`/`chmod -x`/`update-index --chmod=-x` ke berkas pagar ditolak; `git stage` = `git add`; pathspec massal pada `git commit` ditolak; pemecah perintah paham tanda kutip, subshell `( )`/`{ }`, kata kunci `if/then`, `&` tunggal, dan mengabaikan isi heredoc (pesan commit tidak lagi salah tolak); substitusi `$(...)` diperiksa sebagai perintah; dump env lewat pipe ditolak; `grep -r` atas root proyek ditanyakan; modul 50 & playbook AP: peringatan port Docker melewati UFW, akun migrasi terpisah dari akun runtime.
- RENDAH: rujukan 50 D di `/mulai-sesi`; pemicu CI mencakup `maint/*`/`hotfix/*` + `fetch-depth: 0`; `maint/*`/`hotfix/*` dinyatakan "cabang rilis" 36B; ID task maintenance `M-YYYY-MM-NNN`; `rm -rf .venv` diizinkan; `.env` dibuat User sendiri (48C); Grep/Glob dengan `*.env*`/brace ditolak; pengalihan masukan `cat<.env` ditolak; `.gitignore` kit memuat semua pola 19C.

**Review independen putaran 3 (reviewer baru, buru bypass): TIDAK LULUS (3 TINGGI, 6 SEDANG, beberapa RENDAH + false positive). Diperbaiki:**
- TINGGI: edit in-place `sed -Ei/-ri/--in-place=`, `perl -pi` ke berkas pagar ditolak; tulis `.claude/settings.local.json` (dan `.husky/`, `.git/hooks/`) kini ditanyakan; `docker compose config` ditanyakan, `docker/kubectl exec|run ... env` ditolak.
- SEDANG: refspec `*`, `-c`/`git config` untuk kunci tujuan push (`remote.*.push`, `push.default`, `branch.*.merge` dll.), `branch -u origin/<default>`, `subtree push`/`send-pack` ke default ditolak; `git rm/mv/checkout <rev>/restore --source/update-index --assume-unchanged` pada berkas pagar ditolak, `git apply`/`patch` dan skrip satu baris yang menyebut berkas pagar ditanyakan, `dd of=`, `>|`, `tee` dengan opsi apa pun ditangani; `core.hooksPath` hanya boleh ke `tools/git-hooks` (lainnya dan `--unset` ditolak); `git add/commit ..`, `$PWD`, `**`, variabel dalam loop ditolak; `pull`/`cherry-pick`/`reset --soft` di default branch, `branch -f`, `update-ref`, `fetch . x:<default>` ditolak (kecuali `pull --ff-only` pasca-merge 36B butir 8); `rg -uu/--hidden/--no-ignore` tanpa `-g '!.env*'` ditanyakan; skrip yang mencetak dotenv/seluruh environment ditolak.
- False positive diperbaiki: `>` di dalam pesan commit, `cd <folder-literal> && git push` (cabang dihitung di folder itu), idiom `git push -u origin "$(git branch --show-current)"` (dievaluasi ke cabang sebenarnya), `cp .env.example .env.example.bak`.
- **Keputusan desain**: pagar perintah tidak pernah bisa lengkap, jadi jaminan dibagi **tiga lapis**: pagar agent, git hook, dan **proteksi default branch di server (wajib, dipasang User begitu remote dibuat)**. Ditulis di modul 48C, modul 50 (Sprint 1), PROMPT Langkah 5, T014, playbook AM.3/AP.3. Sisa bypass yang membutuhkan niat sengaja (mis. menulis skrip ke berkas lalu menjalankannya) dinyatakan sebagai batas di 48C.
- Belum diubah: `~/.aws/credentials`, `~/.git-credentials`, `~/.docker/config.json` disarankan reviewer masuk daftar 19C; menunggu ACC User (perubahan daftar kebijakan).

**Bukti uji (23 Nov 2026, Linux, Python 3):** `test_guards.py` 328/328 sesuai harapan (semua repro putaran 1-3, encoding cp1252, masukan rusak, peluncur tanpa Python); `test_git_hooks.py` 16/16 (termasuk upaya override env dan default branch kustom). Gerbang push diuji di repo sementara (blob vs working tree, basis `origin/main`, berkas konfigurasi -> PERLU-TINJAU).

**Butir terbuka:** (a) uji langsung di Claude Code Windows milik User (modul 48C butir 3) sebelum `DONE`; (b) pasang proteksi default branch di server begitu remote dibuat (48C lapis 3); (e) keputusan User atas 3 pola rahasia tambahan yang diusulkan reviewer; (c) commit perubahan kit dengan pathspec spesifik setelah diterima; (d) istilah GLOSSARY baru dipindah ke urutan alfabetis setelah diterima.

---

## DevAgentCore 1.7 — 11 November 2026

Status: **Diterima User (User Accepted)** lewat chat, 14 November 2026 ("Terima 1.7 sekarang"). Perubahan berikutnya masuk versi 1.8. Perbaikan sebelum penerimaan masuk versi yang sama (`HANDOVER_PROTOCOL.md` 6.4 butir 4), jadi tambahan 14 Nov 2026 ada di subbagian "Tambahan sebelum penerimaan" di bawah. Awalnya struktur + satu butir 36B baru (butir 9): tidak ada aturan lain yang ditambah, dihapus, atau diubah isinya. Mengikuti pemecahan `AGENTS.md` yang sudah berjalan di sebuah proyek pembanding sejak 9 November 2026 (komit pemecahan di repositori proyek itu), versi universal tanpa bagian khusus proyek.
- **`AGENTS.md` dipecah**: inti 1.037 baris (sebelumnya 2.298) plus 6 modul baru di `.agents/rules/`: `git-dan-push.md` (32, 33, 36B), `sprint-dan-siklus-task.md` (43B, 43C, 43D, 43E), `delegasi-dan-subagen.md` (43, 43F, 44), `dokumentasi-dan-laporan.md` (28, 29, 30, 31), `ui-desain-dan-visual.md` (20, 21, 22, 26, 27), `bootstrap-dan-kit.md` (1B, 1C, 1D). Bagian dipindah APA ADANYA, NOMOR BAGIAN tidak berubah (rujukan seperti "AGENTS.md 36B" tetap benar). Pemeriksaan otomatis: setiap baris `AGENTS.md` versi 1.6 masih ada di inti atau modul (0 baris hilang). Bagian yang tetap di inti ditulis di tabel indeks modul di bagian atas `AGENTS.md`; bila inti dan modul bertentangan, inti menang. Task HIGH/CRITICAL, Specialist Security, dan Independent Reviewer membaca inti DAN semua modul terkait (bagian 44).
- **Satu-satunya perubahan teks di dalam bagian yang dipindah**: bagian 1B (di `bootstrap-dan-kit.md`) sebelumnya menyatakan folder `.agents/` belum ada secara fisik di kit; kini `.agents/rules/` ada dan wajib ikut disalin saat bootstrap, sementara `HANDOVER_PROTOCOL.md` dan `init_prompt.txt` tetap di root kit.
- **Dokumen yang disesuaikan strukturnya**: `README.md` (tabel navigasi dan pohon folder), `PROMPT_PROYEK_BARU.txt` (daftar berkas wajib, langkah membaca, struktur folder, kriteria selesai), `init_prompt.txt` (urutan baca dan dokumen acuan), `HANDOVER_PROTOCOL.md` (penjelasan Layer 1 dan 6.3).
- **Bagian 36B butir 9 baru (modul `git-dan-push.md`)**: alur push, log PR HTML, buka tautan di browser User, lalu User yang Create dan Merge berlaku untuk SEMUA remote (pribadi maupun origin); ACC User 11 Nov 2026.
- **Sengaja TIDAK dibawa dari proyek pembanding**: modul khusus proyek (mis. `struktur-<proyek>.md`) dan blok D1 s/d D10 (aturan khusus proyek itu).
- **`RESOURCES.md` (katalog, bukan kebijakan; 14 Nov 2026, ACC User)**: entri Emil Kowalski ditulis ulang (satu repo, 18 skill, daftar per kelompok, isi dan keamanan, cara mengemas zip untuk claude.ai dengan jalur `/`); entri RTK, CodeGraph, Headroom ditambah beserta peringatan 14B. Catatan pemasangan khusus satu proyek DIBUANG dari kit (kit bersifat umum); salinan lengkapnya disimpan di luar kit.
- **Belum diubah (sengaja)**: isi bagian aturan lainnya. (`GLOSSARY.md` dan `TASKS.md` kemudian disentuh oleh tambahan 14 Nov 2026 di bawah.)
- **Sinkronisasi gate 43B (review ketiga, 14 Nov 2026)**: checklist 43B di `sprint-dan-siklus-task.md` disamakan dengan gate `TASKS.md` (sub-butir 2a untuk opsi (a) dan (b)); opsi (a) mendapat prosedur 3 langkah (peta, tambah bagian yang belum ada, bukti pencarian judul); T004 Approval/Risiko diselaraskan dengan `AGENTS.md` bagian 11; pilihan (a)/(b) dicatat dulu di `SPRINT_LOG.md`, disalin ke `PROJECT.md` saat T011; `delegasi-dan-subagen.md` 44 butir 2a memakai "database tes terisolasi".
- **Tambahan sebelum penerimaan (14 Nov 2026)**: tambahan kecil di modul dan `HANDOVER_PROTOCOL.md`, bersumber dari perbandingan kit dengan praktik nyata sebuah proyek pada 13-14 November 2026, ditambah koreksi atas audit baca-saja kit 14 Nov. Tidak ada nomor bagian atau butir lama yang bergeser.
  - **`ui-desain-dan-visual.md` (A1-A4)**: bagian 27 butir 4 (ukur CSS global di Chrome dengan harness + tes penjaga spesifisitas) dan butir 5 (penerapan massal nilai desain lewat skrip deterministik + perbandingan byte); alat desain kanvas (cadangan, tabel penghapusan, hitung ulang dari metadata) kini butir 2 di ujung bagian 20 (bagian 20 butir 2; sebelumnya sempat ditaruh di bagian 27 butir 6, salah tempat karena bukan topik pengukuran DOM); bagian 20 ditambah tabel keputusan dan tahap terpisah untuk penerapan mockup.
  - **`delegasi-dan-subagen.md` (B1-B5)**: reviewer tanpa shell menerima bukti berupa berkas mentah; 43F butir 4 (contoh nyata + alat cek), butir 5 (kode keluar pembungkus yang berarti slot dipegang; nilainya ditetapkan di proyek), butir 3 (nilai bawaan, perkiraan jam selesai, daftar berhenti); bagian 44 butir 2b diselaraskan dengan indeks `AGENTS.md` (inti DAN semua modul terkait).
  - **`git-dan-push.md` (C1-C2)**: hitung CR/LF dengan Python pada byte; gerbang 36B butir 2 ditambah sinkronisasi semua .md proyek dengan bukti.
  - **`HANDOVER_PROTOCOL.md` (D1-D2)**: bagian 4.4 (jangan akali perintah yang ditolak hook, alternatif aman); hitungan CR lewat Python pada byte.
  - **`AGENTS.md` inti (ACC User 14 Nov 2026, risiko TINGGI karena inti)**: 23B butir 5 (perubahan hasil skrip dibuktikan dengan `cmp` byte demi byte; golden boleh menormalkan nomor versi aset dengan bukti) dan 22B (keterangan UI yang menyebut angka atau batas hanya bila angkanya dari konstanta atau data nyata). Hanya kalimat tambahan; tidak ada nomor yang bergeser.
  - **`AGENTS.md` inti (lanjutan)**: butir baru bagian 34, 11, 19C, 16, 19E, 23B butir 3 (dikerjakan terpisah), disetujui User 14 Nov 2026; audit baca-saja oleh subagen dilakukan 14 Nov; belum ada review independen; `RESOURCES.md` berisi perubahan belum terkomit dari sesi lain dan tidak disentuh.
  - **Kepala modul**: baris 2 modul yang diubah kini menyatakan "isi diubah 14 Nov 2026 sebelum penerimaan, lihat CHANGELOG" (sebelumnya "isi bagian TIDAK diubah").
  - **Alur proyek existing dan gate (review kedua)**: opsi (a) tetap satu berkas dan opsi (b) pola modul diberi pengecualian eksplisit di gate Sprint 0, T004, PROMPT, dan 1B; opsi (b) mendapat prosedur tiga langkah (peta, salin dan pindah, bukti tanpa selisih) dan butir gate 2a (Tata kelola; label lama diganti karena butir 9 di 43B adalah ACC User); T004 diberi ACC sesuai bagian 11; penyalinan kit dipindah ke akhir Langkah 5 (butir baru 5); ACC borongan mode otonom tidak berlaku untuk API berbayar (17) dan pentest (19B); bagian 23B butir 2-3 diawali "bila proyek memakai database tes"; bagian 11 butir 3 dilengkapi.
  - **`HANDOVER_PROTOCOL.md` 4.3**: daftar gerbang push yang disalin diganti satu kalimat ringkas + rujukan ke `git-dan-push.md` 36B butir 2 sebagai sumber tunggal.
  - **`delegasi-dan-subagen.md` bagian 44**: butir 2 menyebut nomor bagian DAN nama modul; butir 3 batas jumlah task jadi maksimal 5 per prompt (satu rantai berkas yang sama maksimal 3); butir 4 dasar delegasi "ujung <cabang> saat mulai, WAJIB keturunan <SHA>; berkas sasaran tidak berbeda dari <SHA>", merah hanya bila SHA bukan leluhur ATAU berkas sasaran berbeda.
  - **`TASKS.md` dan `PROMPT_PROYEK_BARU.txt`**: T004, T006, dan kriteria gate Sprint 0 "Tata kelola lengkap" mewajibkan penyalinan `.agents/rules/` utuh (semua modul, kecuali proyek existing opsi (a)) dan tabel indeks `AGENTS.md`; daftar butir gate tidak disalin ke PROMPT supaya checklist TASKS satu-satunya daftar resmi (tabel FILE WAJIB PROMPT tetap memuat nama keenam modul); PROMPT juga menambah butir 13 di Langkah 6, catatan jalur kit di Langkah 1, dan rujukan bagian yang ada di modul ditulis dengan nama modulnya.
  - **`init_prompt.txt`**: penanda "(Keputusan NNN)" yang rujukannya menggantung dibuang dari judul bagian; ditambah kalimat "sebelum push atau merge, baca modul `git-dan-push.md`".
  - **Contoh versi**: "kit 1.2" di README, PROMPT, TASKS, dan `bootstrap-dan-kit.md` menjadi "mis. 1.7"; README memberi catatan jalur `.agents/init_prompt.txt` (setelah bootstrap vs akar kit); catatan "proyek existing yang sudah punya `AGENTS.md` memilih opsi (a) tetap satu berkas tanpa menyalin modul, atau opsi (b) menyalin `.agents/rules/` dan tabel indeks" juga dicatat di PROMPT Langkah 3B butir 4 dan `bootstrap-dan-kit.md` 1D.
  - **`git-dan-push.md`**: 36B butir 1 (agent boleh MENGUSULKAN push bila tumpukan komit besar/lama atau ada tenggat; memasang ATAU login ke alat baru butuh ACC terpisah), butir 2 (cakupan pemindaian rahasia), dan bagian 33 (`git worktree remove` untuk worktree bersih dan sudah digabung boleh oleh Main Agent; hapus cabang tetap ACC; jangan akali `git branch -d` dengan `-D`).
  - **`dokumentasi-dan-laporan.md`**: bagian 30 butir 5-6 (cap waktu dari jam sistem; arsip bukan status aktif) dan bagian 31 (bedakan "ada di kode", "sudah digabung", "sudah dites"; tanpa klaim angka tes yang tidak dijalankan). **`GLOSSARY.md`**: entri baru cmp, Golden Test, Harness, Slot Database Tes; entri Tes Pengunci diberi sebutan "locked test".
  - **`ui-desain-dan-visual.md` bagian 27 butir 6-7**: tempel ringkasan stderr pembungkus di laporan sebelum log dihapus, screenshot bukti tidak ikut terhapus; jebakan `<details>` tertutup (`::details-content` dengan `content-visibility:hidden`) lolos dari pengukuran DOM biasa.
- **Catatan untuk proyek yang sudah memakai kit**: dua opsi. (a) Tetap satu berkas: modul `.agents/rules/` tidak disalin dan `AGENTS.md` proyek tidak memakai tabel indeks modul. (b) Pola modul: salin `.agents/rules/` dan tabel indeks DAN hapus bagian yang sama dari `AGENTS.md` proyek (atas ACC User), lalu periksa dengan alat deterministik bahwa tidak ada baris yang hilang dan tidak ada aturan ganda.

---

## DevAgentCore 1.6 — 9 November 2026

Status: **Diterima User (User Accepted)** lewat chat, 9 November 2026 ("terima 1.6"). Perubahan berikutnya masuk versi 1.7. `RESOURCES.md` (katalog referensi, bukan kebijakan) berubah menyeluruh; `AGENTS.md` hanya diubah pada bagian 44 (dua butir di bawah, ACC User 9 Nov 2026 atas dua usulan penggabungan di `RESOURCES.md` tips butir 15), berkas lain TIDAK diubah. Catatan jujur: teks bagian 44 ditulis SESUDAH User mengetik "terima", jadi dapat ditinjau ulang oleh User. Bahan berasal dari kumpulan unggahan komunitas yang ditempel User. Pada hari yang sama halaman publik tiap entri dibaca lewat pembaca web (README, lisensi, bintang, advisory) dan dokumentasi resmi Claude Code dicocokkan: entri naik ke `PARTIALLY VERIFIED`, kecuali yang tidak ditemukan atau hanya dari hasil pencarian (`UNVERIFIED`). Kode internal TIDAK diaudit, SKILL.md mentah belum dibaca, dan tanggal komit terakhir tidak tampil.
- **`AGENTS.md` bagian 44 (Standar Prompt Eksekusi & Delegasi)**:
  - Butir 2 diubah: sub-agent membaca `TASKS.md` dan bagian `AGENTS.md` yang relevan (nomor bagian disebut di prompt), TIDAK wajib seluruh berkas, dengan pengaman: (a) setiap prompt memuat Blok Aturan Keras Baku (rahasia, database, API berbayar, push dan staging massal, daftar berkas yang boleh disentuh); (b) task HIGH/CRITICAL, Specialist Security, dan Independent Reviewer tetap membaca `AGENTS.md` utuh; (c) situasi di luar brief = berhenti dan lapor, bukan menebak.
  - Butir 10 baru: setiap task memuat baris `Selesai bila:` berisi cek yang dapat dijalankan atau dilihat; eksekutor melampirkan keluarannya dan Main Agent menjalankan ulang cek yang menentukan sebelum menerima hasil.
- **Koreksi atas klaim lama/unggahan hasil verifikasi**: Anti-Slop sekarang 40 aturan (bukan 38); Konoha BUKAN skill anti-halusinasi tetapi orkestrasi multi-agen MCP berbendera bahaya (jangan dipasang); Scion hanya SEBAGIAN benar (internal Anthropic, tidak dirilis); TurboJet dan ui.knowns.dev tidak ditemukan; Agentic Bug Hunter ternyata punya mode serang aktif dan password spray, dan klaim `/scope` tidak terbukti; Dokploy dan Coolify keduanya punya banyak advisory serius Jun s/d Jul 2026; Chrome DevTools MCP telemetri hidup bawaan dan bisa menyambung ke Chrome yang berjalan; claude-mem, context-mode, dan beads mengubah konfigurasi agen atau merekam percakapan di luar repositori (beads bahkan mengubah `AGENTS.md`).
- **Cocok dengan dokumentasi resmi Claude Code**: `CLAUDE_CODE_AUTO_COMPACT_WINDOW` ada (100000 s/d 1000000); `--dangerously-skip-permissions` = `bypassPermissions` (deny tetap ditegakkan, hook tidak dinyatakan eksplisit); model dan effort per subagen bisa dipatok di frontmatter.

- **`RESOURCES.md` BLOK A 1.1**: entri baru unslop, replica, Superior Skills, Konoha, RYUX Design Intelligence, resep UI UX Pro Max + Taste Skills, dan Spec Kit, masing-masing dengan perbandingan terhadap entri/aturan yang sudah ada. Entri lama Anti-Slop, Impeccable, Taste Skill, dan Superpowers DIPERTAHANKAN (lebih rinci dan berlabel).
- **BLOK A 1.2**: peringatan baru pada Chrome DevTools MCP (bentrok dengan aturan verifikasi visual headless; berdasarkan keputusan proyek pembanding 18 dan 27 Okt 2026); entri figma-console-mcp (dengan peringatan unggah ke layanan publik) dan entri memori antar sesi (claude-mem, context-mode, beads) dibandingkan dengan pendekatan berkas kit (`HANDOVER.md`, `TASKS.md`), yang dipertahankan.
- **BLOK A 2 (tips)**: butir 9 s/d 13: pembagian model per peran (tabel `AGENTS.md` 43 dipertahankan karena lebih tepat), batas auto-compact, pecah tugas + skrip loop, PERINGATAN terhadap `--dangerously-skip-permissions`, konteks/arah desain yang jelas, model/effort per subagen (butir 14), dan pola "Omega" orkestrator + subagen murah (butir 15; sebagian dipinjam, sebagian bentrok dengan `AGENTS.md` 43).
- **BLOK C 1**: Agentic Bug Hunter (alat uji serang, dengan guardrail isolasi yang sama seperti Strix; Strix dipertahankan sebagai pilihan pertama) dan AiSOC.
- **BLOK D 2**: Dokploy sebagai pembanding Coolify, catatan advisory keamanan keduanya dan anti over-engineering; TurboJet dicatat sebagai tidak ditemukan.
- **BLOK E 7 (baru)**: Antrean Tinjau untuk tautan yang belum dinilai (Vintrix, Be Ambitious, Agent Graph Component, Scion, auth-pddikti dengan peringatan data pribadi).
- **BLOK F**: tabel padanan "6 dokumen vibe coding" populer (PRD, TRD, AFD, DBD, BSD, IPD) dengan dokumen kit; struktur kit dipertahankan. Daftar isi diperbarui (termasuk koreksi label "Peta 6 Dokumen" yang sebelumnya tidak sesuai isinya).
- **BLOK H (baru): Matriks Ringkas Bahan Komunitas**: satu baris per bahan (jenis, label, penilaian Cocok/Opsional/Hati-hati/Tidak cocok/Belum bisa dinilai, alasan, lokasi detail). Bahan yang tidak cocok TETAP dicatat agar keputusannya jelas dan tidak dinilai ulang dari nol. Tips butir 15 (pola Omega) kini berisi tabel perbandingan efisiensi terhadap aturan kit, kesimpulan, dan usulan penggabungan (usulan, bukan aturan; masuk `AGENTS.md` hanya dengan ACC User).
- **Belum diubah (sengaja)**: `AGENTS.md` di luar bagian 44 (butir tips hanya merujuk bagian yang sudah ada), `GLOSSARY.md` (istilah baru seperti "auto-compact" bisa menyusul), `README.md`, `HANDOVER_PROTOCOL.md`, `PROMPT_PROYEK_BARU.txt`, `TASKS.md`.

---

## DevAgentCore 1.5 — 3 November 2026

Status: **Diterima User (User Accepted)** — ACC User 3 November 2026 lewat chat, setelah ringkasan isi dibaca. Perubahan berikutnya masuk versi 1.6. Menjalankan rencana 1.5: pelajaran nyata dari proyek yang sudah memakai kit, ditulis umum tanpa data kantor (tanpa nama klien, URL internal, ID, kunci, isi database). Hanya `AGENTS.md` yang berubah; tidak ada berkas baru dan tidak ada aturan lama yang diubah atau dinomori ulang.

- **`AGENTS.md` 19E (baru): Pelajaran operasional database, keamanan & perubahan berbiaya**
  - Akun aplikasi sengaja tanpa hak membuat database; hak dan sandi administrator dikerjakan pemilik, agent hanya memverifikasi dengan SELECT.
  - Reset sandi administrator: satu perintah per langkah, ditutup dengan verifikasi isi berkas konfigurasi login terhadap cadangannya.
  - Migrasi ke database utama: cadangan dulu, satu transaksi, idempoten, verifikasi sesudahnya.
  - Saklar fitur berbiaya bawaan mati dan langsung aktif saat layanan dijalankan.
  - Perubahan kebijakan keamanan peramban (CSP): host dari data nyata, wildcard sebatas satu domain CDN.
  - Sisa data uji: fixture try/finally; penghapusan sisa lama butuh ACC.
- **`AGENTS.md` 23B (baru): Pelajaran pengujian**
  - Regresi kapan saja dengan pohon dibekukan; kode keluar dibaca dari berkas hasil.
  - Slot database tes paralel: skema semua slot HARUS identik dengan slot referensi sebelum dipakai (sidik jari skema).
  - Tes tidak memuat literal nama lingkungan/versi; golden test direkam ulang hanya dengan bukti; merah-lalu-hijau dengan log mentah; cari pengunci tersembunyi.
- **`AGENTS.md` 43F (baru): Pelajaran kerja paralel & subagen**
  - Dilarang `git stash` di repositori ber-worktree paralel; satu pemegang berkas panas; satu task berisiko tinggi per waktu.
  - Mode otonom: catat blocker dan lanjut; ACC dikumpulkan di depan.
  - Laporan subagen bukan bukti; notifikasi "menunggu" bukan laporan akhir; konflik dokumen disatukan, bukan dipilih satu sisi.
  - Panduan langkah antarmuka grafis untuk pemilik pemula.
- **Belum diubah (sengaja)**: `PROMPT_PROYEK_BARU.txt`, `HANDOVER_PROTOCOL.md`, `TASKS.md`, `GLOSSARY.md`, `README.md`. Entri glosarium untuk istilah baru ("Slot Database Tes", "Golden Test") bisa masuk 1.6 bila diinginkan.

---

## DevAgentCore 1.4 — 2 November 2026

Menjalankan rencana 1.4 (semua sudah di-ACC User 2 November 2026) KECUALI "pelajaran proyek pembanding", yang dipindah ke rencana 1.5. Urutan diubah atas permintaan User 2 November 2026: kit 1.4 dikerjakan SEBELUM adopsi ke proyek pembanding (rencana awal: sesudahnya), supaya proyek pembanding langsung memakai 1.4.

Status: **Diterima User (User Accepted)** — ACC User 2 November 2026 lewat chat, setelah audit sempit 1.4-d PASS. Perubahan berikutnya masuk versi 1.5.

- **Alur konsolidasi dokumen** (`AGENTS.md` 29 E baru; `PROMPT_PROYEK_BARU.txt` Langkah 3B butir 4; `README.md` peta + struktur folder `docs/arsip/`; `GLOSSARY.md` entri "Konsolidasi Dokumen"):
  - Satukan md yang tumpang-tindih ke SATU md, md lama ke `docs/arsip/` apa adanya, arahkan rujukan, hapus hanya setelah tidak dirujuk + ACC User. Berlaku untuk semua jenis md, kecuali session log.
  - Pemindahan banyak berkas sekaligus diusulkan dulu; penghapusan lewat pemeriksaan bagian 18.
- **Adapter platform hanya bila perlu** (`AGENTS.md` 1B, 1C, 43B C dan gate; `TASKS.md` T004, T011, gate; `PROMPT_PROYEK_BARU.txt` FILE WAJIB, Langkah 6 butir 7 dan 11, Langkah 8; `HANDOVER_PROTOCOL.md` 2.1 butir 5 baru; `README.md`; `GLOSSARY.md` Thin Adapter):
  - Adapter dibuat hanya untuk platform yang TIDAK membaca `AGENTS.md` otomatis.
  - Cara tahu: (a) `init_prompt.txt` di sesi pertama mewajibkan membaca `AGENTS.md`; (b) agent lama memeriksa dokumentasi resmi platform tujuan dan menyiapkan adapter SEBELUM pindah, ragu = buat; (c) uji tanya-aturan di sesi KEDUA tanpa `init_prompt.txt` (keputusan User 2 November 2026 atas temuan audit: di sesi pertama uji ini tidak membuktikan apa-apa).
  - Tabel Platform (berkas yang dibaca otomatis, adapter, kunci rahasia) di `docs/PROJECT.md`.
- **Paritas kunci rahasia** (`AGENTS.md` 19C subbagian baru, 43B C dan gate; `TASKS.md` T014 + gate; `HANDOVER_PROTOCOL.md` 2.1 butir 5 dan 4.4; `GLOSSARY.md` entri "Paritas Kunci Rahasia"):
  - Daftar pola rahasia ditulis SEKALI di `AGENTS.md` 19C (daftar bawaan: `.env*` kecuali `.env.example`, kunci privat, berkas kredensial layanan, berkas konfigurasi bertoken).
  - Setiap platform wajib punya kunci teknis yang menutup seluruh daftar; daftar berubah = semua kunci diperbarui dan diuji; platform tanpa kunci tidak boleh diberi akses repo; teks aturan platform yang menduplikasi dibuang lewat alur 29 E (arsip + ACC User).
  - T014 kini mewajibkan kunci baca rahasia di setiap platform (sebelumnya hook "opsional").
  - Aturan transisi bootstrap (keputusan User 2 November 2026 atas temuan audit): proyek existing memasang/memverifikasi kunci baca platform yang sedang dipakai SEBELUM audit isi repo (`PROMPT_PROYEK_BARU.txt` Langkah 3B butir 0, `AGENTS.md` 19C Daftar Rahasia butir 4), diuji singkat di tempat sebelum audit (`HANDOVER_PROTOCOL.md` 4.4 pengecualian; uji lengkap di T014) dan ikut commit pertama `sprint/sprint-0`; proyek baru cukup di T014.
- **Model & effort per peran** (`AGENTS.md` 43 subbagian baru; `TASKS.md` T011 dan `PROMPT_PROYEK_BARU.txt` Langkah 6 butir 7: pemetaan tingkat → nama model di `docs/PROJECT.md`; `GLOSSARY.md` entri "Effort"): tabel per tingkat murah/sedang/kuat, aturan hari kerja/akhir pekan, effort sangat tinggi hanya setelah cek kuota, keamanan/DB/payment/deploy minimal high, jangan mengganti model semua subagen sekaligus.
- **Pola pakai subagen** (`AGENTS.md` 43 subbagian baru; `HANDOVER_PROTOCOL.md` 2.4): reviewer independen selalu BARU per review; pekerja 1 subagen baru per task, dilanjutkan hanya untuk task yang sama; subagen bernama hanya bila perlu pembatasan alat.
- **Peringatan /clear** (`AGENTS.md` 43 subbagian baru; `HANDOVER_PROTOCOL.md` 2.5 baru; `GLOSSARY.md` entri "Clear Konteks" + catatan di "Context Window"): pemicu dan 4 syarat; membersihkan konteks tetap keputusan User.
- **Ritme bersih-bersih kode usang** (`AGENTS.md` 43B G baru, 43B D cakupan Hardening, 33 worktree; `TASKS.md` bagian Tech Debt + Fase FN):
  - Temuan saat kerja → task `[DEBT]`, tidak dihapus di tengah task lain.
  - Akhir tiap sprint satu task bersih-bersih ringan (±10% kapasitas), termasuk worktree/cabang/skrip sekali-pakai.
  - Audit besar kode usang di Hardening & Go Live.
- **Pemeriksaan sebelum menghapus** (`AGENTS.md` 18; tambahan di luar rencana yang dibutuhkan butir ritme dan konsolidasi, ACC User 2 November 2026): cari semua rujukan (termasuk pemakaian dinamis), utamakan alat deterministik, tabel `Nama | Alasan | Aman 100%? | Menunggu ACC` + ACC User, lalu tes. Cabang dan worktree tetap mengikuti bagian 33 dan 35.
- **Penyelarasan ikutan** (hasil audit 1.4 pertama): larangan membaca isi di `AGENTS.md` 19C butir 3 dan `init_prompt.txt` bagian 4 kini mencakup seluruh daftar rahasia; konsolidasi 29 E tidak berlaku untuk session log; teks aturan platform dibuang lewat alur 29 E (arsip + ACC); `init_prompt.txt` menegaskan `AGENTS.md` WAJIB dibaca di awal setiap sesi (dasar butir adapter (a)); baris T011, 43B C, dan ringkasan gate Langkah 8 menyebut tabel Platform.
- Audit independen 1.4 pertama: FAIL (7 MEDIUM, 0 HIGH) → 5 MEDIUM + LOW diperbaiki; 2 MEDIUM (uji tanya-aturan, akses repo sebelum kunci dipasang saat bootstrap) diperbaiki sesuai keputusan User 2 November 2026.
- Audit sempit 1.4-b (reviewer baru): M1, M2, M5, M6, M7 tuntas; 3 MEDIUM sisa (butir 0 Langkah 3B bertentangan dengan pemasangan kunci sebelum Git; HANDOVER 2.1/4.4 belum merujuk transisi bootstrap; larangan baca di aturan keselamatan `PROMPT_PROYEK_BARU.txt` masih hanya `.env`) → diperbaiki, plus 3 LOW (T014 hook, penjelas akhir pekan, ringkasan CHANGELOG).
- Audit sempit 1.4-c (reviewer baru): ketiga MEDIUM 1.4-b tuntas; 1 MEDIUM baru (kunci bootstrap dipasang tanpa uji, bertentangan dengan aturan uji hook `HANDOVER_PROTOCOL.md` 4.4) → diperbaiki: uji singkat di tempat sebelum audit + pengecualian di 4.4, uji lengkap tetap T014. Plus LOW: rujukan "19C Daftar Rahasia butir 4" dan konfigurasi kunci ikut commit pertama `sprint/sprint-0` (Langkah 5 butir 4).
- Audit sempit 1.4-d (reviewer baru): **PASS** (0 HIGH, 0 MEDIUM). Dua LOW ikut diterapkan: uji singkat kunci memakai nama yang cocok pola tetapi bukan berkas rahasia asli (`PROMPT_PROYEK_BARU.txt` 3B butir 0, `HANDOVER_PROTOCOL.md` 4.4); uji lengkap di branch terisolasi khusus untuk kunci berbentuk hook.

---

## DevAgentCore 1.3 — 2 November 2026

Penyempurnaan kecil: menyelesaikan 5 butir "Belum Dikerjakan (Backlog untuk 1.3)" dari versi 1.2 (keputusan User 2 November 2026).

Status: **Diterima User (User Accepted)** — ACC User 2 November 2026 lewat chat, setelah audit sempit 1.3-b dan 1.3-c PASS. Perubahan berikutnya masuk versi 1.4.

- **Proyek existing tanpa Git** (`PROMPT_PROYEK_BARU.txt` Langkah 3B butir 0): kasus "sudah memakai Git" dan "belum memakai Git" kini dipisah.
  - Yang belum memakai Git tidak menjalankan perintah Git di butir 0.
  - Git diinisialisasi (Langkah 5 butir 2) setelah butir 2 dan sebelum butir 3, yaitu butir pertama yang mengubah berkas (menulis `docs/SPRINT_LOG.md`).
  - Cara mendeteksi: ada tidaknya folder `.git` di root proyek (tanpa perintah Git); bila ragu, tanya User.
  - Untuk proyek yang sudah memakai Git, `sprint/sprint-0` dibuat DARI default branch (sama dengan T002).
- Audit sempit 1.3 pertama: butir 2-5 OK; satu MEDIUM (salah menyebut butir 4 sebagai butir pertama yang mengubah berkas, padahal butir 3) → diperbaiki. Audit sempit atas perbaikan itu: PASS.
- **Istilah kunci jadi bahasa Inggris** (keputusan User 2 November 2026; isi penjelasan tetap bahasa Indonesia):
  - Katalog Fitur → **Feature Catalog** (tabel "FEATURE CATALOG" di `docs/PROJECT.md`).
  - Utang Teknis → **Tech Debt** (bagian "TECH DEBT (UTANG TEKNIS)" di `docs/TASKS.md`; label task tetap `[DEBT]`).
  - Keputusan Teknis & Trade-off → **Decision Log (ADR)** (`ARCHITECTURE.md` bagian 7).
  - Diganti di semua berkas kit.
  - Entri `GLOSSARY.md` dipindah sesuai abjad: "Feature Catalog (Katalog Fitur)" dan "Tech Debt (Utang Teknis)".
  - Riwayat versi lama di berkas ini tidak diubah.
- **T002**: menyebut kasus proyek existing yang sudah memakai Git (tidak di-init ulang; cukup membuat `sprint/sprint-0` dari default branch atas ACC User).
- **Baris tabel T011** kini menyebut Feature Catalog, sama dengan acceptance criteria-nya.
- **Tabel `AGENTS.md` 29 A**: label sifat `APP_FLOW.md` dan `ARCHITECTURE.md` menyebut bagian yang terus bertambah (rincian fitur rumit, catatan ADR).
- **Contoh `[DEBT]` dan ADR** kini nyambung: contoh D001 merujuk ADR-002 baru di templat `ARCHITECTURE.md` (validasi sisi klien sebagai utang teknis).

---

## DevAgentCore 1.2 — 2 November 2026

Dasar: keputusan User 2 November 2026 (TECH_DEBT digabung; Katalog Fitur ditambahkan) dan backlog 1.2 dari audit 1.1. (Keputusan "semua nama berkas proyek mengikuti kit" berlaku saat kit diterapkan ke proyek, bukan perubahan isi kit.)

Status: **Diterima User (User Accepted)** — ACC User 2 November 2026 lewat chat, setelah audit sempit 1.2-b PASS. Perubahan berikutnya masuk versi 1.3.
- Audit independen 1.2 pertama: TECH_DEBT dan GLOSSARY OK; tiga MEDIUM (gate TASKS belum memeriksa Katalog Fitur; `main` masih kaku untuk proyek existing tanpa Git; dua klaim CHANGELOG belum benar) → diperbaiki.
- Audit sempit 1.2-b atas perbaikan itu: **PASS** (tidak ada HIGH/MEDIUM terbuka; riwayat di `AI_Starter_Kit_audit/AUDIT-KIT-2026-11-02.md`).

### Belum Dikerjakan (Backlog untuk 1.3) — semuanya diselesaikan di versi 1.3
- Proyek existing TANPA Git: Langkah 3B butir 0 menyuruh `git status` dan membuat `sprint/sprint-0` sebelum Langkah 5 menjalankan `git init`; urutannya perlu dibedakan untuk kasus tanpa Git.
- T002 belum menyebut kasus proyek existing yang sudah memakai Git (Langkah 5 butir 1 sudah).
- Baris tabel T011 belum menyebut Katalog Fitur (acceptance criteria-nya sudah).
- Tabel 29 A masih melabeli APP_FLOW/ARCHITECTURE "jarang berubah", walau pengecualian ADR/rincian fitur sudah ditulis tepat di atasnya.
- Contoh D001 (validasi sisi klien) merujuk ADR-001 yang contohnya "Pakai PostgreSQL"; kedua contoh belum nyambung.

### Dokumen inti jadi 7 (TECH_DEBT.md dihapus dari struktur)
- Alasan: `TECH_DEBT.md` tidak punya templat di kit, dan isinya tumpang tindih dengan `TASKS.md` (pekerjaan) dan `ARCHITECTURE.md` (alasan keputusan).
- Pekerjaan utang teknis kini menjadi task berlabel `[DEBT]` di bagian baru "UTANG TEKNIS" `docs/TASKS.md`, dengan kolom dan status yang sama seperti task lain.
- Alasan/trade-off-nya dicatat di bagian baru `ARCHITECTURE.md` "7. KEPUTUSAN TEKNIS & TRADE-OFF (ADR)". README kit sudah lama merujuk "bagian ADR" yang sebelumnya tidak ada.
- T013 diubah: mengisi bagian Utang Teknis + ADR dengan kondisi awal yang jujur.
- Disesuaikan di `AGENTS.md` (1C, 12, 29, 30, 43B), `TASKS.md`, `HANDOVER_PROTOCOL.md`, `README.md`, `PROMPT_PROYEK_BARU.txt`, dan `GLOSSARY.md` (entri baru "Utang Teknis").

### Katalog Fitur (baru)
- Checklist resmi Quality Gate Sprint 0 (`docs/TASKS.md`) dan salinannya di `AGENTS.md` 43B sama-sama memeriksa Katalog Fitur.
- Tabel "KATALOG FITUR" di `docs/PROJECT.md`, wajib untuk SEMUA fitur. Kolomnya: Nama Fitur, Status, Deskripsi Singkat, Cara Kerja / Pemicu, Lokasi UI / Tombol, Rujukan Detail.
- Fitur rumit mendapat rincian tambahan di `APP_FLOW.md`; Main Agent yang menilai, dan bila ragu memakai format berat.
- Wajib diperbarui setiap task fitur `DONE`, masuk Gate 4 dan bukti DONE di `TASKS.md`, serta saat fitur diubah atau dihapus.
- Proyek existing wajib mendata fitur yang sudah ada.
- Aturan di `AGENTS.md` bagian 29 B2; entri baru "Katalog Fitur" di `GLOSSARY.md`.

### Backlog 1.2 yang diselesaikan
- Default branch disebut di tempat-tempat yang merinci isi `PROJECT.md`: T011 (baris + acceptance criteria), checklist gate `TASKS.md`, `AGENTS.md` 43B, tabel FILE WAJIB, dan deskripsi `PROJECT.md` di `TASKS.md` bagian 1.
- Kalimat "(main/master)" pada aturan merge/push diganti "nama yang tercatat di `docs/PROJECT.md`, mis. `main`/`master`" (`AGENTS.md`, `HANDOVER_PROTOCOL.md`, `init_prompt.txt`, `PROMPT_PROYEK_BARU.txt`).
- Proyek existing tanpa Git: Langkah 5 dan T002 memakai penanda `<default-branch>` (`main` untuk repositori baru, nama yang dikonfirmasi User untuk proyek existing).
- Gerbang push, kasus "belum ada catatan": catatan di-commit dulu, lalu gerbang diulang dari awal.
- Contoh versi diperbarui ke 1.2 (`AGENTS.md` 1D, T011, Langkah 6, `README.md`).
- Rapi-rapi: contoh `[DEBT]` merujuk ADR-001; task `[DEBT]` yang dijadwalkan dipindah (bukan disalin) ke tabel sprint; kewajiban mendata fitur yang sudah ada ditulis juga di `AGENTS.md` 29 B2; pengecualian commit awal kosong mencakup proyek existing tanpa Git; ADR dan rincian fitur dinyatakan sebagai bagian dokumen spesifikasi yang memang terus bertambah.

---

## DevAgentCore 1.1 — 2 November 2026

Penyempurnaan: menyelesaikan seluruh 9 butir "Belum Dikerjakan (Backlog untuk 1.1)" dari versi 1.0 (keputusan User 2 November 2026).

Status: **Diterima User (User Accepted)** — ACC User 2 November 2026 lewat chat, setelah audit sempit PASS. Perubahan berikutnya masuk versi 1.2.
- Audit independen 1.1 pertama: 8 dari 9 butir OK; satu MEDIUM (cara menentukan default branch proyek lama berputar-putar) → diperbaiki.
- Audit sempit atas perbaikan itu: **PASS** (tidak ada HIGH/MEDIUM terbuka; 6 catatan LOW masuk backlog 1.2 di bawah).

### Belum Dikerjakan (Backlog untuk 1.2)
- Default branch belum ikut disebut di semua tempat yang merinci isi `PROJECT.md` (baris tabel T011, checklist gate, `AGENTS.md` 43B/43C, tabel FILE WAJIB `PROMPT_PROYEK_BARU.txt`).
- Beberapa kalimat lama masih menulis "(main/master)" seolah hanya dua pilihan; gerbang 36B sudah menerima nama apa pun yang dikonfirmasi User.
- Proyek existing tanpa Git: Langkah 5 selalu `git init -b main`, padahal Langkah 3B butir 0 menanyakan nama default branch; bila User menjawab lain, catatan dan cabang bisa tidak cocok.
- Kasus "belum ada catatan default branch" di gerbang push meminta agent mencatat ke `PROJECT.md` di tengah gerbang; belum disebut bahwa catatan itu harus di-commit dulu sebelum gerbang diulang.
- Contoh versi di `AGENTS.md` 1D masih "AI Starter Kit 1.0".

- **Default branch `main`/`master`**: pengecualian push pertama di `AGENTS.md` bagian 32 kini menyebut "default branch (`main`, atau `master` pada repositori lama)".
- **Default branch dicatat di `docs/PROJECT.md`**:
  - Proyek baru = `main`; proyek lama = dikonfirmasi User sekali saat kit diterapkan.
  - Ditambahkan ke T011, Langkah 3B butir 0, dan Langkah 6 `PROMPT_PROYEK_BARU.txt`.
- **Gerbang push 36B** membandingkan catatan itu dengan default branch di remote:
  - Remote belum punya default branch → berhenti; User yang mem-push.
  - Remote menunjuk cabang lain → berhenti, jangan push; User mengganti di pengaturan repositori (agent tidak mengubah pengaturan repositori).
  - Belum ada catatan → berhenti dan tanya User.
  - Daftar gerbang di `HANDOVER_PROTOCOL.md` 4.3 ikut merujuk pemeriksaan ini.
- **Force push** (`AGENTS.md` 35): alur kata "push" tidak pernah memakai `--force`. Force push hanya di luar alur itu, dengan ACC per perintah, dan tetap dilarang ke default branch.
- **Contoh risiko HIGH vs CRITICAL** (`AGENTS.md` 7 dan 43D, `TASKS.md`):
  - Skema database baru yang belum berisi data, serta konfigurasi keamanan aplikasi (header/CORS/aturan akses) = HIGH.
  - Skema database aktif (berisi data), serta secret/credential/arsitektur keamanan inti = CRITICAL.
  - Bila ragu antara dua kelas, pilih yang lebih tinggi.
- **Bukti proporsional** (`TASKS.md` 7): daftar bukti per jenis task berlaku penuh untuk risiko MEDIUM ke atas; task LOW boleh membawa bukti yang proporsional asalkan nyata.
- **Kapasitas sprint** (keputusan 008; `AGENTS.md` 43E, `TASKS.md` 4):
  - Total estimasi dibandingkan dengan durasi sprint dan hasil sprint sebelumnya.
  - Bila melebihi: kurangi lingkup atau tanya User.
  - Task yang tidak selesai dicatat di `SPRINT_LOG.md` dan dibawa ke sprint berikutnya (*carry-over*).
- **`HANDOVER_PROTOCOL.md` 4.5 (baru)**: ringkasan aturan insiden keamanan, berkas asing, dan layanan eksternal, merujuk `AGENTS.md` 19C/19D. Bagian 4.4 kini merinci cara uji hook (perintah yang harus ditolak/lolos + diperiksa Reviewer).
- **"Tidak berlaku: <alasan>"** kini tertulis di aturan pengisian `PRD.md`, `APP_FLOW.md`, `DESIGN_SYSTEM.md`, dan `ARCHITECTURE.md`.
- **Label `ARCHITECTURE.md`**: `[Undecided]` diganti `[OPEN]` (terhubung ke bagian 6); daftar label lengkap memuat `[NOT IMPLEMENTED]` dan `[OPEN]`.
- **`GLOSSARY.md`**: tiga entri dipindah ke urutan abjad yang benar (Core Web Vitals sebelum CORS, PAT sebelum Path Traversal, Tail Latency sebelum TCP vs UDP).
- Rapi-rapi kecil:
  - Label `[OPEN]` ditambahkan ke daftar label di `PROMPT_PROYEK_BARU.txt`.
  - Nama bagian 6 `ARCHITECTURE.md` disamakan.
  - Aturan *carry-over* di `TASKS.md` disamakan dengan `AGENTS.md`, plus catatan bahwa estimasi XS–XL dibandingkan kasar, bukan dikonversi ke jam.
  - Baris kosong ganda di `GLOSSARY.md` dihapus.

---

## DevAgentCore 1.0 — 2 November 2026

Rilis besar pertama dengan penomoran resmi. Penomoran lama ("v2.1"/"v2.3" di laporan-laporan sebelumnya) tidak dipakai lagi.

Dasar perubahan:
- Audit independen 2 November 2026 (`AI_Starter_Kit_audit/AUDIT-KIT-2026-11-02.md`, di luar folder kit): status FAILED dengan 9 temuan HIGH dan 24 MEDIUM.
- Keputusan User 2 November 2026, butir 1–10.

Status: **Diterima User (User Accepted)** — ACC User 2 November 2026 lewat chat, setelah audit sempit 7 PASS (tidak ada temuan HIGH/MEDIUM terbuka). Perubahan berikutnya masuk versi 1.1 (`HANDOVER_PROTOCOL.md` 6.4).

Riwayat audit (ringkasan di `AI_Starter_Kit_audit/AUDIT-KIT-2026-11-02.md`, di luar folder kit):
- Audit ulang 1 (2 pemeriksa baca-saja) atas perbaikan pertama: semua HIGH lolos, ada temuan baru → diperbaiki di putaran 2.
- Audit ulang 2 (1 pemeriksa baca-saja) atas putaran 2: lima temuan MEDIUM baru → diperbaiki di putaran 3.
- Audit akhir 3 (1 pemeriksa baca-saja, aturan berhenti: hanya HIGH/MEDIUM) atas putaran 3: butir A, B, C, E OK; butir D (kebenaran CHANGELOG) gagal karena 2 klaim tidak akurat; dua MEDIUM baru (daftar T014 tanpa `git add *`, repo baru tanpa cabang `main`) → diperbaiki di putaran 4.
- Audit sempit 4 atas putaran 4: T014 dan klaim staging OK; dua MEDIUM tersisa soal cabang `main` (`git init` bisa menghasilkan `master`; siapa yang push `main` pertama ke remote) → diperbaiki di putaran 5.
- Audit sempit 5 atas putaran 5: dua MEDIUM sisa di skenario pinggiran (baris `git init` polos masih ada; remote yang dibuat di tengah proyek) → diperbaiki di putaran 6.
- Audit sempit 6 atas putaran 6: butir 1-4 OK; satu MEDIUM (gerbang push menulis `main` secara kaku, padahal repositori lama bisa memakai `master`) → diperbaiki di putaran 7.
- Audit sempit 7 atas putaran 7: **PASS** (tidak ada HIGH/MEDIUM terbuka; 4 catatan LOW/INFO masuk backlog 1.1).

### Keamanan
- **Prosedur insiden (Contain → Protect → Analyze → Report → Remediate with Approval)**: dibuat non-destruktif.
  - Disamakan di `AGENTS.md`, `ARCHITECTURE.md`, `init_prompt.txt`, dan `GLOSSARY.md`. `RESOURCES.md` hanya memuat aturan rotasi kunci.
  - Agent tidak lagi mencabut/merotasi kunci, mematikan layanan, atau membuat backup tanpa ACC User.
- **Larangan staging massal**: kelima bentuk (`git add .`, `-A`, `-u`, `-f`, `git commit -a`) ada di semua berkas yang memuat larangan, dan ditambahkan ke `PROMPT_PROYEK_BARU.txt`.
  - Bentuk panjang (`--all`, `--update`, `--force`, `git add *`, `git commit -am`) dirinci di `AGENTS.md` (acuan), daftar hook `HANDOVER_PROTOCOL.md` 4.4, dan T014; berkas lain cukup menyebut lima bentuk singkat.
- **Satu kebijakan `.env`**: agent hanya boleh mengecek keberadaan berkas dan NAMA variabel. Membaca ISI hanya dengan ACC User per kejadian.
  - Disamakan di `AGENTS.md`, `init_prompt.txt`, `PROMPT_PROYEK_BARU.txt`, `GLOSSARY.md`, dan daftar hook `HANDOVER_PROTOCOL.md`.
- **Merge ke default branch**: agent TIDAK PERNAH me-merge, meski disetujui; merge hanya dilakukan User lewat Pull Request. Disamakan di daftar ACC semua berkas.
  - Proyek tanpa remote: `sprint/sprint-1` dibuat dari ujung `sprint/sprint-0` atas ACC User.
- Templat `ARCHITECTURE.md` tidak lagi menandai `.gitignore`/`.env.example` sebagai `[IMPLEMENTED]` sebelum ada buktinya.
- Isi minimal `.gitignore` dan `.gitattributes` dirinci.

### Bootstrap & Sprint 0
- **Urutan langkah `PROMPT_PROYEK_BARU.txt`**: setup Git kini Langkah 5, sebelum dokumen ditulis. Dokumentasi 6, Sprint Calendar 7, Quality Gate 8, transisi 9.
- **Semua dokumen proyek WAJIB ada dan WAJIB berisi** (keputusan User 2). Tabel "file pertimbangkan" dihapus. Quality Gate memeriksa isi, bukan hanya keberadaan berkas.
- **Checklist resmi Quality Gate Sprint 0** (9 butir) ada di `docs/TASKS.md`.
  - `AGENTS.md` 43B memuat salinan RINGKAS 9 butir yang sama (rincian seperti isi minimal `.gitignore` dan aturan "Tidak berlaku" hanya di `docs/TASKS.md`); keduanya wajib disinkronkan bila salah satunya diubah.
  - `HANDOVER_PROTOCOL.md` dan `PROMPT_PROYEK_BARU.txt` hanya memuat ringkasan + rujukan.
  - *Placeholder* (teks contoh templat) didefinisikan terpisah dari label resmi seperti `[OPEN]`/`[PLANNED]`, supaya dokumen yang benar tidak gagal gate.
- Sprint 0 kini punya task menyusun 4 dokumen fondasi (T001: Main Agent menyusun, User ACC); sebelumnya tidak ada task penulisnya.
- Templat `DESIGN_SYSTEM.md` dan `ARCHITECTURE.md` mendapat bagian PERTANYAAN/OPEN.
- Struktur minimal `PROJECT.md`, `SPRINT_LOG.md`, dan `TECH_DEBT.md` ditetapkan di acceptance criteria T011–T013.
- Task Sprint 0 tidak memakai aturan REVIEW/TESTING berbasis risiko; penggantinya Quality Gate Sprint 0 + ACC User.
  - Pengecualian: T014 (hook keamanan) tetap wajib diuji (perintah yang harus ditolak dan yang harus lolos) dan diperiksa Independent Reviewer.
- Repositori tanpa Git (baru, atau proyek existing yang belum memakai Git): `git init -b main` + commit awal kosong di `main` (atas ACC User) dibuat sebelum `sprint/sprint-0`, supaya cabang default `main` ada. Ada cara alternatif untuk Git versi lama; identitas Git diisi User sendiri.
  - Bila ada remote, push pertama `main` dilakukan User sendiri sebelum cabang lain di-push; agent tidak pernah push ke `main`.
  - Gerbang push (`AGENTS.md` 36B) memeriksa default branch proyek (`main`, atau `master` pada repositori lama) sudah ada di remote, termasuk bila remote baru dibuat di tengah proyek. Remote dibuat kosong (tanpa README bawaan).
- Proyek existing: Git diamankan dulu (cabang `sprint/sprint-0`) sebelum berkas apa pun diubah.
  - Folder kosong diberi `.gitkeep`.
  - `.gitignore`/`.env.example` diperbarui setelah tech stack final.
  - Sesi bootstrap menulis session log pertama.
- `.env.example`, adapter platform tipis (mis. `CLAUDE.md`), dan struktur `sessions/<platform>/` masuk langkah bootstrap.
- **T002 (git init / remote)** kini butuh ACC User. Status awal task Sprint 0 disesuaikan: hanya task tanpa dependensi yang `READY`.
- **Versi kit dicatat** di `docs/PROJECT.md` (T011) dan di Navigator `README.md`.

### Peran & Serah Terima
- **Peran "Final Auditor = Claude Code" dihapus.** Penggantinya aturan **Audit Kembali** (keputusan User 4): platform utama yang kembali aktif wajib mengaudit pekerjaan platform pengganti sebelum mengambil task baru.
  - Ditulis di `HANDOVER_PROTOCOL.md` 2.4, `AGENTS.md` 43, `init_prompt.txt`, dan `GLOSSARY.md`.
  - Status tambahan "PENDING ..." dihapus.
  - Task yang belum `DONE` diaudit dengan `REVIEW`. Task yang sudah `DONE` tetap `DONE`; temuannya dijadikan task perbaikan baru.
  - Prosedur takeover (`HANDOVER_PROTOCOL.md` 2.2) kini punya langkah membuka session log dan mengecek Audit Kembali.
- Contoh di `README.md` tidak lagi memisahkan platform Main Agent dan Independent Reviewer.
- Aturan pindah platform bersama kini juga tertulis di `AGENTS.md` (Layer 1).
- Isi folder `.agents/` dan isi minimal adapter platform didefinisikan di `AGENTS.md` 1B. Istilah "Layer" di `RESOURCES.md` diganti "Lapisan A–E" supaya tidak bentrok.

### Siklus Task & Quality Gates
- **REVIEW/TESTING adaptif** (keputusan User 3), disamakan di `AGENTS.md` 43C dan `HANDOVER_PROTOCOL.md` 5.1/5.3:
  - LOW: verifikasi mandiri + bukti.
  - MEDIUM: minimal salah satu dari REVIEW atau TESTING.
  - HIGH/CRITICAL: keduanya.
- Regresi penuh wajib sebelum push/rilis dan setelah menggabungkan task HIGH/CRITICAL, bukan setelah setiap integrasi.
- **`DONE` ≠ diterima User** didefinisikan di `TASKS.md` dan `AGENTS.md` 43C.
- `HANDOVER.md` hanya mencatat ID task yang perlu perhatian, tidak menyalin status.
- Format pencatatan `BLOCKED` ditetapkan di kolom Bukti.

### Dokumentasi & Konsistensi
- **Session log WAJIB** (keputusan User 6), tidak boleh dihapus/ditimpa, dan masuk daftar tindakan mandiri agent.
- **Status sprint** dipisah dari status task: `BELUM MULAI` / `AKTIF` / `SELESAI`.
  - Sumber utama Sprint Calendar adalah `docs/TASKS.md`; `README.md` hanya salinan ringkas.
- Durasi sprint Hardening & Go Live: minimal 1 minggu (5 hari kerja), disarankan 2 minggu.
- Rujukan mati ke `KAMUS.md` di `PRD.md`, `APP_FLOW.md`, dan `DESIGN_SYSTEM.md` diganti ke `GLOSSARY.md`.
- Klaim keliru dikoreksi:
  - `AGENTS.md` mengklaim berkas pelacak ada di root kit.
  - `init_prompt.txt` merujuk berkas yang tidak dibawa ke proyek.
  - Daftar ACC di `init_prompt.txt` dilengkapi; `AGENTS.md` 11 tetap acuan.
- `README.md` dinormalisasi ke akhir baris LF.

### Dipindahkan Keluar dari Kit (keputusan User 7, 8)
- `MEGA_REPORT_AI_STARTER_KIT.md`, `AI_STARTER_KIT_COMPARISON_REPORT.md`, dan `Claude prompt.md` dipindah ke `AI_Starter_Kit_audit/arsip-sebelum-1.0/`.
  - Angka dan rujukan baris di kedua laporan tidak diverifikasi. Berkas ini menggantikannya sebagai catatan perubahan.

### Perbaikan Putaran 2 (hasil audit ulang independen, 2 Nov 2026)

Selain yang sudah tercantum di bagian-bagian di atas:
- **L6**: otonomi MEDIUM diperjelas. Boleh diputuskan sendiri hanya bila tidak memengaruhi fungsionalitas yang ada.
- **L16**: Sprint Goal dibaca dari `docs/TASKS.md`.
- **L3**: Reviewer tidak lagi tercatat sebagai aktor pembaruan dokumen atau penerima laporan Specialist.
- **L4**: prinsip lama "Prompt Bukan Kode" diganti "Pelaksana Wajib Memverifikasi".
- **L12**: baris contoh di templat `ARCHITECTURE.md` (tech stack dan integrasi) tidak lagi diawali `[IMPLEMENTED]`.
- **L23**: `init_prompt.txt` punya baris identitas proyek; idempotensi disebut di Langkah 5.
- **L29**: larangan Sprint 0 memakai "kode aplikasi/fitur" atau "kode aplikasi apa pun" (maknanya sama), ditambah penegasan bahwa setup teknis bukan coding.
- Rujukan `RESOURCES.md` di berkas proyek dijelaskan sebagai katalog milik kit acuan.
- Wording "pilih yang relevan" diselaraskan dengan keputusan dokumen wajib.
- Pola versi `MAYOR.MINOR` ditetapkan; `HANDOVER_PROTOCOL.md` 6.4 mewajibkan entri `CHANGELOG.md` + audit independen untuk tiap perubahan kit.

### Belum Dikerjakan (Backlog untuk 1.1)
- **Push pertama default branch**: `AGENTS.md` bagian 32 (pengecualian commit awal) masih menulis "push pertama `main`"; untuk repositori lama ber-`master` seharusnya "default branch".
- **Gerbang push 36B**: belum ada langkah khusus bila remote sudah punya default branch yang SALAH (mis. cabang sprint terlanjur jadi default); belum dijelaskan cara agent menentukan default branch proyek (`main` atau `master`).
- **L11**: `HANDOVER_PROTOCOL.md` tidak memuat SOP insiden/berkas asing sendiri; tetap merujuk `AGENTS.md`.
- **L20**: contoh risiko HIGH vs CRITICAL masih tumpang tindih (skema database, konfigurasi keamanan).
- **L24**: jenis bukti per tipe task masih kaku, belum disesuaikan tingkat risiko.
- **Kapasitas sprint (keputusan 008)**: belum ada aturan yang menghubungkan estimasi dengan kapasitas sprint.
- **Force push**: `AGENTS.md` 35 (boleh dengan ACC) vs 36B (alur kata "push" tidak pernah memakai `--force`). Tidak bertentangan langsung, tetapi bisa diperjelas.
- **GLOSSARY**: tiga entri lama belum urut alfabet (CORS/Core Web Vitals, PAT/Postmortem, Tail Latency/Throughput).
- **Bagian yang tidak berlaku**: aturan "Tidak berlaku: <alasan>" baru tertulis di checklist gate `docs/TASKS.md`, belum di tiap templat dokumen.
