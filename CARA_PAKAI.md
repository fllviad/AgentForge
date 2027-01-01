# CARA PAKAI AGENTFORGE (contekan satu halaman untuk User)

## Kalimat yang kamu ketik

| Situasi | Ketik di sesi agent | Yang terjadi |
|---|---|---|
| Proyek BARU | tempel isi `PROMPT_PROYEK_BARU.txt` + ide proyek | Agent menyusun dokumen Sprint 0, memasang kit dan alat wajib. Pakai model Opus |
| Aplikasi KECIL: beberapa orang yang dikenal, satu laptop atau Wi-Fi setempat, tidak dibuka ke internet | tempel isi `PROMPT_PROYEK_KECIL.txt` + ide proyek | Agent bertanya sekali, memasang kit, lalu membuat aplikasinya sampai bisa kamu coba. Dokumennya sedikit, pagarnya tetap penuh. Masih uji coba |
| Ada calon klien UMKM, belum ada brief | `<jalur folder AgentForge>/templates/usaha/INDEKS.md, siapkan pertanyaan untuk owner <jenis usaha>` | Agent menyiapkan pesan siap kirim ke WhatsApp: daftar fitur, lalu pertanyaan bertahap. Jawabannya diubah menjadi PRD |
| Proyek BERJALAN, kit ada versi baru | `<jalur folder AgentForge> baca semua dan implementasikan` | Agent menarik versi kit terbaru (folder kit = hasil clone repo AgentForge), membaca yang berubah sejak versi kit proyek, membandingkan, menerapkan, memasang alat wajib, merekomendasikan alat dari RESOURCES, dan mengaudit playbook. Pakai model Opus |
| Rilis kit baru (sesi pemelihara kit) | ketik `push` di sesi pemelihara, lalu tempel blok uji cabang ke agent proyek | Pemelihara push cabang `rilis/<versi>`; agent proyek menguji cabang itu dari GitHub dan melapor; setelah lulus pemelihara membuka tautan PR, kamu Create PR lalu Merge (pilih "Create a merge commit") |
| Mau lihat bentuknya dulu sebelum memutuskan | `bikin contohnya dulu: <ide>` | Agent membuat prototipe berdata palsu di `prototipe/`, tanpa PRD atau sprint. Bukan untuk dipakai orang lain; kalau lanjut, kodenya ditulis ulang. Masih uji coba |
| Mulai/lanjut kerja harian | `/mulai-sesi` | Agent membaca HANDOVER, TASKS, cek alat, lalu melanjutkan task |
| Selesai sesi | `selesai dulu, siapkan /clear` | Agent menyimpan pekerjaan, menulis HANDOVER, lalu memberi tahu bila sudah aman untuk `/clear` |
| Siap kirim ke GitHub | `push` | Agent menjalankan gerbang push G1-G9, push cabang sprint, lalu membuka tautan PR di peramban |
| Kembali dari platform lain | `/audit-kembali` | Agent mengaudit pekerjaan platform pengganti |
| Rilis aplikasi / butuh dokumen untuk developer | `/dokumen-manusia` (atau `/dokumen-manusia semua`) | Agent menyusun Engineering Overview, Release Notes, dll. dari dokumen proyek dan mengekspor PDF ke `<proyek>-workspace/rilis/v<versi>/` |
| Aplikasi baru di-deploy, atau mau tahu apa yang harus dicek dan dirawat | `tuntun aku cek sesudah deploy` atau `tuntun aku cek rutin` | Agent memakai `OPERATIONS.md` bagian 0: apa yang dicek, di mana, angka normalnya, dan kapan bertindak. Belum ada bagian itu: agent membuatnya dulu |
| Aplikasi sudah dipakai pengguna (live), cek mingguan | ekspor log/keluhan ke `logs/produksi/` (samarkan dulu nama, nomor HP, dan data pelanggan lain), lalu `/cek-produksi` | Agent mengelompokkan masalah produksi dan mengusulkan task |
| Ingin tahu aturan uang, hak akses, dan batas paket yang benar-benar berjalan (ambil alih proyek, sebelum fitur besar atau Go Live) | `/peta-bisnis` | Agent mencocokkan kode dengan keputusan lamamu, lalu menyebut yang bertentangan dan paling banyak 7 pertanyaan. Masih uji coba |
| Mau rilis atau Go Live | `/cek-siap-rilis` | Agent mencocokkan daftar cek rilis dengan bukti di repo, lalu menyebut siap atau belum dan tiga perbaikan pertama. Hanya menulis satu laporan di `logs/` |

## Kapan kamu perlu bertindak (ACC)

Hanya untuk: push, migrasi/ubah data penting, deploy/server, rahasia (`.env`, kunci), perintah `ssh`/`scp`,
mengubah pagar/aturan agent, alat baru di luar daftar wajib, ganti stack/library inti atau upgrade mayor.
Selain itu agent memutuskan sendiri dan melapor (termasuk memasang library di folder proyek).

### Mau meninggalkan laptop saat agent mengubah berkas aturan (tidur, rapat, di jalan)

1. Minta agent menuliskan perintahnya dengan jalur lengkap: `python "<folder kerja>/tools/izin_pagar.py" buka 8 "<folder kerja>"` (angka = jam,
   paling banyak 12; di macOS/Linux `python3`).
2. Jalankan di PowerShell atau Terminal sendiri (bukan di sesi agent), lalu ketik kode yang tampil. Berhasil bila tampil "Izin dibuka."
3. Colokkan charger dan matikan mode tidur laptop. Bila laptop tidur, agent berhenti sedangkan waktu izin terus berjalan.
4. Pakai mode auto di sesi agent (sudah bawaan sejak Claude Code 2.1.283, kecuali kamu mengaturnya lain). Mode accept edits masih menanyakan perintah tes. Jangan membuka sesi lain di folder itu.
5. Saat kembali, minta agent menampilkan berkas aturan yang berubah, terutama sebelum membuka izin lagi. Skill dan subagen: minta juga
   ditampilkan bagian pengaturan di atas berkasnya dan skrip di foldernya, karena daftar alat subagen (`tools`) tidak ikut dijaga. Mengakhiri lebih cepat:
   perintah yang sama dengan `tutup` sebagai pengganti `buka 8`; ini mengakhiri izin di SEMUA folder.

Yang tidak ditanyakan bila diubah lewat alat Edit/Write: `AGENTS.md`, `CLAUDE.md`, modul (termasuk `proyek-*.md`), skill, subagen, prompt, dan
alat cek di folder itu (termasuk pemeriksa gerbang push). Yang tetap dijaga: rahasia, push, hapus paksa, settings, git hook, cabang utama,
skill dan subagen yang mengatur hook (perintah yang jalan otomatis), server MCP, mode izin, atau `allowed-tools`, dan berkas pagar yang sedang dipakai sesi itu. Pagar di folder itu
ikut terbuka hanya bila sesi agent dibuka dari folder lain. Izin ini hanya menghentikan pertanyaan berulang untuk pekerjaan yang sudah kamu
setujui, bukan persetujuan untuk pekerjaan baru.

## Yang kamu kerjakan sendiri (agent tidak bisa)

- Klik "Create pull request" lalu "Merge pull request" di GitHub setelah push (proyek dan repo kit).
- Memasang skill UI di Claude Design bila desain juga dikerjakan di sana (Anti-Slop, ui-ux-pro-max, Emil, Modern
  Web Guidance, Impeccable, Avoid AI Writing). Di Claude Code skill UI dipasang agent.
- Memberi satu ACC per proyek saat agent mengusulkan alat "siap pasang saat dibutuhkan" (`ESSENTIAL_STACK.md` 3I).
- Login sekali bila diminta (mis. Context7), menyiapkan akun kedua untuk Agent Reach.
- Memilih model sesi (`/model`): Opus (effort medium, atau high untuk kerja berat/berisiko) sebagai sesi utama.
  Sejak 1.4.0 Opus membagi kerja ke subagen: Haiku (`worker-ringan`) mengerjakan lebih dulu, naik ke Sonnet bila
  gagal 2 kali. Kamu tidak perlu mengganti model di tengah sesi.
- Menyetujui pembaruan kit di proyek: satu klik untuk menyalin berkas dan satu klik untuk `settings.json`. Sejak 1.11.0 agent yang menarik folder kit dan
  menyalin berkasnya, tanpa PowerShell.
- Menjalankan skrip PowerShell yang disiapkan agent untuk berkas di luar repo (mis. memindahkan isi folder kerja
  lama ke `<proyek>-workspace`, folder pendamping repo untuk desain, uji, bukti, cadangan, PDF rilis).

## Cara membaca laporan agent

Baris pertama adalah hasilnya, baris terakhir adalah satu langkah untukmu atau "tidak ada". Bila ditutup dengan
pertanyaan ya/tidak, balas "acc" atau koreksi. Blok kode hanya untuk teks yang perlu kamu salin.

## Bila ada yang rusak

Jangan menjalankan banyak perintah sendiri. Ketik ke agent apa yang terjadi; langkah lengkapnya di playbook P.5.

| Kejadian | Yang kamu lakukan |
|---|---|
| Berkas terhapus atau rusak | Ketik "pulihkan <nama berkas>". Yang pernah dikomit bisa diambil lagi dari git |
| Berkas aturan atau pagar rusak (`AGENTS.md`, `.claude/`, `tools/`) | Jalankan sendiri di terminal: `git restore <berkas>` (perubahan yang belum dikomit di berkas itu hilang). Masih rusak: minta agent menuliskan perintah untuk mengambil versi lama |
| PR yang salah sudah di-merge | Buka PR itu di GitHub, tekan **Revert**, lalu merge PR baru yang dibuatnya. Bila proyekmu deploy otomatis dari `main`, merge itu juga mengubah aplikasi yang dipakai orang; perubahan database TIDAK ikut batal, jadi tanya agent dulu |
| Cabang terhapus di GitHub | Buka PR-nya, tekan **Restore branch** |
| Cabang tertimpa force push | Jangan push lagi. Minta agent mencari komit lama dan mengirimnya sebagai cabang baru |
| Kunci atau sandi bocor | SEGERA cabut atau ganti kunci itu di situs penyedianya, baru lapor ke agent: sebut nama kuncinya saja, jangan tempel nilainya. Menghapus chat atau komit tidak cukup |
| Server mati (bila proyek punya server) | Ikuti `OPERATIONS.md` bagian 6A |
| Semua perintah agent ditahan pagar, termasuk `ls` | Lihat bagian di bawah |

### Pagar menahan semua perintah

Agent tidak bisa memperbaikinya sendiri, jadi langkah ini kamu yang jalankan. Jangan mematikan hook.

1. Baca pesan yang berawalan `PAGAR AgentForge`. Mesin sangat sibuk = tunggu sebentar, lalu coba sekali lagi.
2. Buka PowerShell di folder proyek, tempel:
   ```powershell
   # UNTUK USER: hanya memeriksa, tidak mengubah apa pun
   $sh = "$env:ProgramFiles\Git\bin\sh.exe"
   Test-Path $sh
   & $sh -lc 'python3 --version || python --version || py --version'
   git status --short .claude tools
   '{"tool_name":"Bash","tool_input":{"command":"ls"}}' | & $sh -l .claude/hooks/run_hook.sh guard_bash.py; $LASTEXITCODE
   ```
   Angka terakhir 0 tanpa pesan = pagar normal. Ulangi blok ini sesudah tiap perbaikan.
3. `False` = Git for Windows tidak ada di tempat biasanya: pasang ulang. Python tidak muncul atau di bawah 3.8: pasang Python. Sesudah
   memasang, tutup lalu buka lagi editor.
4. Ada berkas `.claude` atau `tools` yang berubah atau hilang: kembalikan dengan `git restore <berkas>`. Perubahan yang belum dikomit di berkas itu hilang.
5. Pesannya menyebut `daftar_rahasia_proyek.py` atau `pagar_proyek.py`: perbaiki berkas itu di editor, atau kembalikan seperti langkah 4.
6. Sudah normal: mulai sesi agent baru.
7. Masih ditahan: buka sesi agent di folder lain, tempel pesan pagarnya, dan minta langkah perbaikannya.

## Bila ada yang aneh

- Agent minta ACC untuk hal di luar daftar di atas: tegur, minta ia mengikuti `AGENTS.md` bagian 11.
- Agent berhenti menunggu padahal tidak ada ACC: ketik "lanjut".
- Konteks penuh/lambat: biarkan agent memperbarui HANDOVER, lalu `/clear` dan `/mulai-sesi`.
