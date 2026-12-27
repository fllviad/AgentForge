<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK P — GIT VERSION CONTROL, HYBRID GIT WORKFLOW & ATURAN KATA "PUSH"

## P.1 Hybrid Git workflow (AgentForge Standard)
1. **Default Branch (`main` / `master`):**
   - Merepresentasikan stabilitas produksi.
   - **DILARANG KERAS melakukan commit langsung atau push langsung ke default branch.**
   - Penggabungan ke default branch HANYA dilakukan melalui Pull Request (PR) yang telah di-review dan di-merge oleh Project Owner.
2. **Sprint Branch (`sprint/<nomor-sprint>`):**
   - Pusat integrasi seluruh pekerjaan selama satu sprint aktif berlangsung.
   - Pekerjaan serial yang dilakukan oleh Main Agent dikomit secara lokal di branch ini dengan checkpoint commit terverifikasi, kecuali task HIGH/CRITICAL: selalu di task branch, digabung sesudah review independen lulus.
3. **Task Branch (`task/<id>-<deskripsi-singkat>`) & Git Worktree:**
   - Seluruh pekerjaan paralel atau tugas yang didelegasikan kepada Worker/Specialist WAJIB dikerjakan pada task branch terpisah di dalam `git worktree` yang terisolasi.
   - DILARANG menggunakan branch yang sama pada beberapa worktree secara bersamaan.
   - Setelah pekerjaan selesai dan diintegrasikan oleh Main Agent, worktree dibersihkan (`git worktree remove`).

## P.2 Aturan staging: Larangan staging massal (AgentForge Standard)
- **DILARANG STAGING MASSAL:** Dilarang keras menggunakan perintah staging sapu-jagad (`git add .`, `git add -A`, `git add -u`, `git commit -a`, atau `git add -f`).
- Setiap penambahan ke staging wajib menggunakan **pathspec spesifik** (contoh: `git add src/auth/login.ts tests/auth/login.test.ts`) untuk mencegah file sampah, temporary logs, credential lokal, atau perubahan yang tidak diinginkan masuk ke repositori.
- Pesan commit wajib ringkas dan menjelaskan maksud perubahan, dengan format konvensional (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`).

## P.3 Aturan kata "push" (9 Pre-Push Quality Gates) (AgentForge Standard)
- **Pemicu Eksplisit:** AI Agent DILARANG melakukan push remote secara otomatis. Push ke remote HANYA dieksekusi ketika User secara eksplisit mengetik atau memerintahkan kata `"push"`.
- **Pre-Push Quality Gates (9 Gerbang Wajib Sebelum Push):**
  Sebelum mengeksekusi push, agent wajib memverifikasi bahwa:
  1. Cabang yang di-push adalah Sprint Branch atau release branch, BUKAN default branch.
  2. Cakupan `git diff` bersih dari file sampah/lokal yang tidak relevan.
  3. Seluruh pengujian regresi berstatus hijau (PASS).
  4. Pemindaian secret pada diff bersih 100% (tidak ada token, API key, webhook URL, connection string).
  5. Line endings (CR/LF) konsisten sesuai `.gitattributes`; hitung byte-level line ending secara deterministik.
  6. Dokumen Markdown proyek (`README.md`, `PROJECT.md`, `TASKS.md`, dll.) sudah diperbarui; tidak ada kalimat usang yang bisa membuat orang salah bertindak (ukurannya di 36B butir 2).
  7. Pemeriksaan simulasi penggabungan (`git merge-tree`) terhadap **default branch** bersih tanpa konflik. *(Koreksi ver.claude: v3.5 menulis "terhadap basis cabang"; AgentForge 36B memeriksa terhadap default branch, karena PR akan di-merge ke sana.)*
  8. Default branch proyek sudah ada di remote dan sesuai catatan di `docs/PROJECT.md` (cek `git ls-remote --symref origin HEAD`). Remote belum punya default branch, atau menunjuk cabang lain: BERHENTI dan lapor; agent tidak pernah mem-push default branch dan tidak mengubah pengaturan repositori.
  9. Review AI atas seluruh diff cabang oleh reviewer independen baru, tanpa temuan yang menghalangi.

- **Sumber tunggal gerbang:** daftar resmi dan rincian kesembilan gerbang ada di AgentForge modul `.agents/rules/git-dan-push.md` Bagian 36B butir 2. Playbook ini hanya meringkas; bila berbeda, modul itu yang berlaku.
- **Bukti wajib sebelum menawarkan push (ver.claude):** hasil `git grep` kalimat usang per fitur yang berubah, SHA komit dokumen, hasil regresi pada pohon yang sama, dan laporan pemeriksa otomatis. AgentForge menyediakan `tools/cek_gerbang_push.py` yang menjalankan gerbang deterministik (1, 2, 4, 5, 7, 8) dan menulis laporan ke `logs/`. Gerbang 3 (regresi), 6 (sinkron dokumen), dan 9 (review AI) tetap butuh penilaian dan bukti dari agent.
- **Setelah push (AgentForge 36B butir 4–9):** agent membuat log PR HTML berisi tautan compare yang judul/deskripsinya sudah terisi, membukanya di browser User, dan menyebut judul + deskripsi di chat. User sendiri yang menekan *Create pull request* dan *Merge*. Agent DILARANG membuat, me-merge, atau menutup PR lewat API/CLI.
- **Tautan wajib (preferensi User):** setiap permintaan agar User me-review, push, atau pull WAJIB menyertakan tautan yang bisa dibuka (compare URL, URL PR, atau URL commit), bukan hanya deskripsi tertulis.

## P.4 Dangerous Git operations
DILARANG force push (`--force`, `--force-with-lease`), hard reset (`git reset --hard`), penghapusan branch remote, atau penulisan ulang histori Git tanpa persetujuan eksplisit User. Jika ada uncommitted changes saat pergantian branch/worktree, BERHENTI dan peringatkan User.

*Tambahan ver.claude (selaras AgentForge 43F dan HANDOVER_PROTOCOL 4.4):*
- DILARANG `git stash` di repositori yang memakai worktree paralel (stash dipakai bersama semua worktree).
- DILARANG `--no-verify` pada commit/push: melewati git hook sama dengan mematikan pagar pengaman.
- DILARANG push dengan refspec berawalan `+` (bentuk lain force push) dan `git push --mirror`/`--delete`.
- Perintah yang ditolak hook TIDAK diakali (shell lain, alias, `eval`, base64, memecah perintah). Bila pesannya menyebut bentuk aman, pakai bentuk itu; bila tidak, berhenti dan lapor.

## P.5 Pemulihan saat terjadi kesalahan (BARU 1.5.0)
*Prinsip: berhenti dulu, jangan menumpuk perintah perbaikan. Hampir semua yang pernah dikomit masih bisa diambil. Aturan ACC tidak berubah (`AGENTS.md` 11, 19D, 35): panduan ini tidak mengizinkan force push, `git reset --hard`, atau agent merotasi kunci. Server atau data produksi: `OPERATIONS.md` bagian 5 dan 6A.*

### P.5.1 Berkas terhapus atau rusak
Sebelum memulihkan, agent menjalankan `git status` dan `git diff -- <berkas>`:
- Berkas memang hilang: boleh langsung dipulihkan.
- Berkas masih ada dan isinya berbeda dari komit terakhir: JANGAN ditimpa. Pulihkan ke nama lain (`<berkas>.pulih`), tunjukkan bedanya, dan minta ACC User. Suntingan yang belum dikomit tidak bisa dikembalikan git (`AGENTS.md` 11 butir 3 dan 35).
- Tulis hasil ke `<berkas>.pulih` dulu, periksa isinya, baru ganti nama. `>` mengosongkan berkas tujuan walau jalur atau komitnya salah.

| Keadaan | Cara memulihkan |
|---|---|
| Pernah dikomit, perlu isi terakhir | `git show HEAD:<berkas> > <berkas>.pulih` di Bash |
| Perlu versi lebih lama | `git log --oneline -- <berkas>`, pilih komit, lalu `git show <komit>:<berkas> > <berkas>.pulih` |
| Terhapus di suatu komit | `git log --diff-filter=D --oneline -- <berkas>`, lalu ambil isi dari komit SEBELUMNYA: `git show <komit>~1:<berkas> > <berkas>.pulih` |
| Sudah di-`git add`, belum dikomit | `git show :<berkas> > <berkas>.pulih` (titik dua di depan = isi yang di-stage) |
| Pernah di-`git add`, lalu dikeluarkan dari stage atau ditimpa `git add` lain | `git fsck --lost-found`, lalu cari isinya di `.git/lost-found/other/` |
| Belum pernah di-`git add` | Git tidak menyimpannya. Coba riwayat lokal editor (VS Code: Timeline) atau `/rewind` Claude Code (hanya suntingan lewat alat Edit/Write, bukan lewat shell) |
| Komit hilang (amend, rebase, cabang terhapus) | `git reflog`, lalu `git branch pulih-<nama> <komit>` |
| Berkas aturan/pagar (`AGENTS.md`, `.claude/`, `tools/`) | Dipulihkan User: `git restore <berkas>`. Bila kerusakannya sudah di-stage atau dikomit: `git restore --source=<komit yang benar> --staged --worktree <berkas>`. Pagar menolak agent menulisnya lewat shell |

- `git show ... > berkas` dijalankan di Bash. Di Windows PowerShell 5, `>` menulis UTF-16 dan merusak berkas; User memakai `git restore`.
- `git restore` menimpa isi sekarang. Bila isi sekarang masih perlu, salin dulu ke nama lain.

### P.5.2 Salah push atau salah merge
| Keadaan | Cara memulihkan |
|---|---|
| Komit salah terkirim ke cabang kerja | `git revert <komit>` (komit merge: `git revert -m 1 <komit>`), lalu push biasa setelah User mengetik "push". Riwayat tidak ditulis ulang |
| PR keliru sudah di-merge | User membuka PR itu dan menekan **Revert**. GitHub membuat PR baru berisi pembatalannya; User me-merge PR itu. Di proyek dengan deploy otomatis, merge itu = deploy produksi. Migrasi database TIDAK ikut batal: cek dulu apakah kode lama masih cocok dengan skema sekarang |
| Cabang remote terhapus | User membuka PR-nya (sudah ditutup atau di-merge) dan menekan **Restore branch**, atau komitnya dikirim ulang dari laptop |
| Cabang tertimpa force push | Jangan force push balik. Cari tahu dulu alasannya: bila force push itu untuk membuang rahasia atau data pribadi, JANGAN kirim ulang komitnya. Cari komit lama di `git reflog` laptop yang pernah memuatnya, atau telusuri halaman Activity repo di GitHub. Kirim sebagai cabang BARU: `git push origin <komit>:refs/heads/pulih-<nama>` (ACC User), lalu bandingkan dan gabungkan lewat PR |

Jangan menjalankan `git gc` atau `git prune` sebelum pemulihan selesai: komit yang tidak lagi ditunjuk cabang bisa ikut terbuang.

### P.5.3 Rahasia bocor (ter-push, tertempel di chat, atau tercetak di log)
1. Agent berhenti, tidak menyalin nilainya ke mana pun, dan melapor: nama variabel, lokasi, sejak kapan (`AGENTS.md` 19D). User yang melapor cukup menyebut nama kuncinya, jangan menempel nilainya ke chat.
2. User mencabut atau merotasi kunci di penyedianya SEKARANG, sebelum merapikan Git. Anggap kunci sudah dipakai orang lain.
3. User memeriksa log pemakaian dan tagihan penyedia sejak waktu bocor. Data pribadi ikut terbuka: aturan 3 x 24 jam (UU PDP, blok V).
4. User memasang kunci baru di tempat yang benar (`.env` server atau secret manager) dan menghapus nilai lama dari berkas, lalu cari pintu masuknya (I.5).
5. Menulis ulang riwayat Git biasanya tidak perlu lagi setelah kunci dicabut, dan tidak menggantikan pencabutan: komit lama masih bisa dibuka lewat clone, fork, atau alamat komitnya. Bila yang bocor tidak bisa dicabut (mis. data pribadi), ikuti panduan resmi GitHub "Removing sensitive data from a repository"; itu force push, ACC User khusus.

*Langkah GitHub dicek ke docs.github.com 20 Des 2026.*

---

