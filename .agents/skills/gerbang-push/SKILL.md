---
name: gerbang-push
description: 'Jalankan 9 gerbang push (modul git-dan-push 36B butir 2) dengan bukti mentah, TANPA mem-push. Dipakai Main Agent sebelum menawarkan push atau saat User mengetik "push"; User juga bisa memanggil /gerbang-push.'
---
<!-- DIBUAT OTOMATIS dari `.claude/skills/gerbang-push/SKILL.md` oleh `tools/sinkron_adapter.py`. Jangan diedit di sini;
     edit sumbernya lalu jalankan `python tools/sinkron_adapter.py`. -->

Catatan Antigravity: subagen dipanggil lewat `invoke_subagent` dengan nama di `.agents/agents/`; pagar ada di `.agents/hooks.json` (modul `platform-antigravity.md` bagian 51).

Baca modul `.agents/rules/git-dan-push.md` bagian 36B utuh lebih dulu. Skill ini TIDAK mem-push.

1. Tentukan default branch dari `docs/PROJECT.md`. Belum tercatat = BERHENTI dan tanya User (36B butir 2).
2. Regresi (G3) pada pohon yang PERSIS akan di-push: komit dulu sampai `git status` bersih, lalu jalankan lewat
   alat pencatat bukti (log buatan tangan ditolak):
   `python tools/jalankan_regresi.py --keluar logs/regresi.txt -- <perintah regresi proyek>`
   Perintahnya dari `docs/PROJECT.md` baris `Perintah regresi:` bila ada; catatan `PERHATIKAN` di G3 berarti ada yang belum dijalankan.
   Beberapa perintah: satu berkas bukti per perintah, dan `--hasil-tes` diulang di langkah 4 (rantai `a && b` juga
   bisa ditulis di skrip proyek). Perintah yang ditahan alat ini karena pagar: jangan diakali; lapor ke User.
   Tes berjalan di worktree lain: jalankan alat ini dari DALAM worktree itu dan beri `--hasil-tes` ke berkas di sana.
   Variabel lingkungan: `-- env NAMA=nilai <perintah>` (di Windows: dari Git Bash).
   Sesudah tes, bukti itu tetap sah bila tambahannya hanya `.md` biasa (di akar repo atau `docs/`) atau CI (`.github/`).
   Berkas tes (`tests/` di akar, `test_*.py`, `*.test.*`, `*.spec.*`) dan berkas kit juga boleh, asal ada berkas bukti KEDUA di SHA
   ujung: penjalan tes (bukan lint) atas tes yang berubah atau foldernya, tanpa penyaring (`-k`, `--ignore`), dan uji kit;
   G3 menyebut yang kurang. `conftest.py` dan data tes: jalankan seluruh `tests/`; tes yang dihapus: foldernya. Perubahan lain, termasuk
   `GEMINI.md` dan yang tercatat di `docs/PROJECT.md` baris `Dokumen yang dibaca kode:`, = ulangi regresi penuh.
   Review di langkah 3 lebih ketat: hanya `.md` biasa (bukan berkas aturan atau `docs/standards/`) yang tidak
   mewajibkan review ulang. Jangan membaca exit code lewat pipa `tee`/`tail` (23B butir 1).
3. Review AI seluruh diff cabang (G9): `python tools/bukti_review.py --id sprint --basis <remote>/<default>
   --ujung <cabang> --default <default>`, lalu panggil subagen `independent-reviewer` BARU dengan templat
   `.agents/prompts/review-independen.md` untuk rentang itu (SHA ujung ditulis lengkap). Simpan jawabannya apa
   adanya ke `logs/review/sprint/HASIL.md`. TIDAK LULUS: perbaiki dan ulangi dari langkah 2.
4. Jalankan pemeriksa mesin:
   `python tools/cek_gerbang_push.py --default <default> --remote <remote> --hasil-tes logs/regresi.txt --review logs/review/sprint/HASIL.md`
   (tambah `--cabang (teks yang User tulis setelah /gerbang-push; kosong bila tidak ada)` bila diberikan; `--offline` hanya bila jaringan tidak ada).
5. Lengkapi G6: untuk tiap fitur yang berubah, jalankan `git grep -n "<kalimat lama/usang>"` di seluruh
   berkas .md dan tempel hasil mentahnya; sebut SHA komit dokumen. Hanya kalimat usang yang bisa membuat orang salah bertindak
   (perintah, keamanan, data, status rilis, cara memakai fitur) yang menahan push; sisanya satu task di `docs/TASKS.md`.
   Sejak push terakhir, adakah bug yang lolos ke pengguna atau masalah yang terulang tanpa entri di `docs/LESSONS.md`? Bila ada, tulis dulu.
6. Laporkan sebagai teks biasa: tabel G1-G9 + jalur laporan di `logs/`.
   - Ada GAGAL: BERHENTI, jangan menawarkan push, usulkan perbaikan.
   - PERLU-TINJAU (G4 berkas konfigurasi) / PERLU-BUKTI (G6, G8 offline): lengkapi dulu.
   - Semua lengkap: tawarkan push dan tunggu kata "push" dari User.
7. Setelah User mengetik "push": `git push <remote> <sprint-branch>` (tanpa `--force`), lalu langkah 36B
   butir 4-6 dan 9: buat `logs/buka_pr_<id>.html` berisi tautan compare dengan judul (maks 72 karakter)
   dan deskripsi terisi (gaya tulisan: 36B butir 4), buka di browser bawaan User dengan `python tools/buka_tautan.py logs/pr_url_<id>.txt`
   (bila ditolak/gagal: jangan coba ulang, beri jalur berkas HTML + tautan polos), dan tulis di chat: judul, deskripsi, TAUTAN compare,
   nama cabang, SHA, jumlah commit/berkas, serta 3 langkah User (cek Able to merge, Create pull request,
   Merge pull request). Agent tidak membuat/me-merge PR lewat CLI.
