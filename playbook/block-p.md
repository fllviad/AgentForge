<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK P — GIT VERSION CONTROL, HYBRID GIT WORKFLOW & ATURAN KATA "PUSH"

## P.1 Hybrid Git workflow (AgentForge Standard)
1. **Default Branch (`main` / `master`):**
   - Merepresentasikan stabilitas produksi.
   - **DILARANG KERAS melakukan commit langsung atau push langsung ke default branch.**
   - Penggabungan ke default branch HANYA dilakukan melalui Pull Request (PR) yang telah di-review dan di-merge oleh Project Owner.
2. **Sprint Branch (`sprint/<nomor-sprint>`):**
   - Pusat integrasi seluruh pekerjaan selama satu sprint aktif berlangsung.
   - Pekerjaan serial yang dilakukan oleh Main Agent dikomit secara lokal di branch ini dengan checkpoint commit terverifikasi.
3. **Task Branch (`task/<id>-<deskripsi-singkat>`) & Git Worktree:**
   - Seluruh pekerjaan paralel atau tugas yang didelegasikan kepada Worker/Specialist WAJIB dikerjakan pada task branch terpisah di dalam `git worktree` yang terisolasi.
   - DILARANG menggunakan branch yang sama pada beberapa worktree secara bersamaan.
   - Setelah pekerjaan selesai dan diintegrasikan oleh Main Agent, worktree dibersihkan (`git worktree remove`).

## P.2 Aturan staging: Larangan staging massal (AgentForge Standard)
- **DILARANG STAGING MASSAL:** Dilarang keras menggunakan perintah staging sapu-jagad (`git add .`, `git add -A`, `git add -u`, `git commit -a`, atau `git add -f`).
- Setiap penambahan ke staging wajib menggunakan **pathspec spesifik** (contoh: `git add src/auth/login.ts tests/auth/login.test.ts`) untuk mencegah file sampah, temporary logs, credential lokal, atau perubahan yang tidak diinginkan masuk ke repositori.
- Pesan commit wajib ringkas dan menjelaskan maksud perubahan, dengan format konvensional (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`).

## P.3 Aturan kata "push" (8 Pre-Push Quality Gates) (AgentForge Standard)
- **Pemicu Eksplisit:** AI Agent DILARANG melakukan push remote secara otomatis. Push ke remote HANYA dieksekusi ketika User secara eksplisit mengetik atau memerintahkan kata `"push"`.
- **Pre-Push Quality Gates (8 Gerbang Wajib Sebelum Push):**
  Sebelum mengeksekusi push, agent wajib memverifikasi bahwa:
  1. Cabang yang di-push adalah Sprint Branch atau release branch, BUKAN default branch.
  2. Cakupan `git diff` bersih dari file sampah/lokal yang tidak relevan.
  3. Seluruh pengujian regresi berstatus hijau (PASS).
  4. Pemindaian secret pada diff bersih 100% (tidak ada token, API key, webhook URL, connection string).
  5. Line endings (CR/LF) konsisten sesuai `.gitattributes`; hitung byte-level line ending secara deterministik.
  6. Seluruh dokumen Markdown proyek (`README.md`, `PROJECT.md`, `TASKS.md`, dll.) telah sinkron dengan kondisi kode aktual.
  7. Pemeriksaan simulasi penggabungan (`git merge-tree`) terhadap **default branch** bersih tanpa konflik. *(Koreksi ver.claude: v3.5 menulis "terhadap basis cabang"; AgentForge 36B memeriksa terhadap default branch, karena PR akan di-merge ke sana.)*
  8. Default branch proyek sudah ada di remote dan sesuai catatan di `docs/PROJECT.md` (cek `git ls-remote --symref origin HEAD`). Remote belum punya default branch, atau menunjuk cabang lain: BERHENTI dan lapor; agent tidak pernah mem-push default branch dan tidak mengubah pengaturan repositori.

- **Sumber tunggal gerbang:** daftar resmi dan rincian kesembilan gerbang ada di AgentForge modul `.agents/rules/git-dan-push.md` Bagian 36B butir 2. Playbook ini hanya meringkas; bila berbeda, modul itu yang berlaku.
- **Bukti wajib sebelum menawarkan push (ver.claude):** hasil `git grep` kalimat usang per fitur yang berubah, SHA komit dokumen, hasil regresi pada pohon yang sama, dan laporan pemeriksa otomatis. AgentForge menyediakan `tools/cek_gerbang_push.py` yang menjalankan gerbang deterministik (1, 2, 4, 5, 7, 8) dan menulis laporan ke `logs/`. Gerbang 3 (regresi) dan 6 (sinkron dokumen) tetap butuh penilaian dan bukti dari agent.
- **Setelah push (AgentForge 36B butir 4–9):** agent membuat log PR HTML berisi tautan compare yang judul/deskripsinya sudah terisi, membukanya di browser User, dan menyebut judul + deskripsi di chat. User sendiri yang menekan *Create pull request* dan *Merge*. Agent DILARANG membuat, me-merge, atau menutup PR lewat API/CLI.
- **Tautan wajib (preferensi User):** setiap permintaan agar User me-review, push, atau pull WAJIB menyertakan tautan yang bisa dibuka (compare URL, URL PR, atau URL commit), bukan hanya deskripsi tertulis.

## P.4 Dangerous Git operations
DILARANG force push (`--force`, `--force-with-lease`), hard reset (`git reset --hard`), penghapusan branch remote, atau penulisan ulang histori Git tanpa persetujuan eksplisit User. Jika ada uncommitted changes saat pergantian branch/worktree, BERHENTI dan peringatkan User.

*Tambahan ver.claude (selaras AgentForge 43F dan HANDOVER_PROTOCOL 4.4):*
- DILARANG `git stash` di repositori yang memakai worktree paralel (stash dipakai bersama semua worktree).
- DILARANG `--no-verify` pada commit/push: melewati git hook sama dengan mematikan pagar pengaman.
- DILARANG push dengan refspec berawalan `+` (bentuk lain force push) dan `git push --mirror`/`--delete`.
- Perintah yang ditolak hook TIDAK diakali (shell lain, alias, `eval`, base64, memecah perintah). Berhenti dan lapor.

---

