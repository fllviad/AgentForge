---
name: delegasi
description: 'Susun prompt delegasi sesuai AGENTS.md bagian 44 lalu jalankan lewat subagen worker baru di worktree terpisah. Bisa dipanggil User (/delegasi) atau dipakai Main Agent sendiri saat mendelegasikan task.'
---
<!-- DIBUAT OTOMATIS dari `.claude/skills/delegasi/SKILL.md` oleh `tools/sinkron_adapter.py`. Jangan diedit di sini;
     edit sumbernya lalu jalankan `python tools/sinkron_adapter.py`. -->

Catatan Antigravity: subagen dipanggil lewat `invoke_subagent` dengan nama di `.agents/agents/`; pagar ada di `.agents/hooks.json` (modul `platform-antigravity.md` bagian 51).

Baca modul `.agents/rules/delegasi-dan-subagen.md` (43, 43F, 44) dan `git-dan-push.md` (32, 33) dulu.

Task: (teks yang User tulis setelah /delegasi; kosong bila tidak ada)

1. Periksa kelayakan: task READY, berkas tidak beririsan dengan task lain yang berjalan, tidak menyentuh
   berkas panas yang sedang dipegang, bukan HIGH/CRITICAL dalam batch. Sub-task LOW dengan brief lengkap dan cek
   `Selesai bila:` yang bisa dijalankan -> subagen `worker-ringan` (uji coba; naik ke `worker` bila gagal 2x atau
   lapor PERLU NAIK); task LOW/MEDIUM lain -> subagen `worker`;
   task HIGH/CRITICAL (keamanan, database, payment, deploy) -> subagen `worker-kuat` (Sonnet, effort high), SATU task per eksekusi;
   bila task itu menyentuh keamanan (auth/otorisasi, rahasia, payment, konfigurasi keamanan, data pribadi), panggil
   `worker-kuat` dengan parameter `model: pro` (tabel model modul 43);
   HIGH dengan analisis dampak di rencana + review independen wajib, CRITICAL setelah ACC User (AGENTS.md 7, 11).
   Maksimal 5 task per prompt (satu rantai berkas sama maksimal 3).
   PARALEL bawaan: petakan semua task READY yang tidak bentrok, lalu jalankan BERSAMAAN (Main Agent 1 task,
   sisanya 1 subagen per task; tanpa batas angka selama membantu, yang menjalankan tes atau build mengikuti RAM bebas
   dan slot database tes, modul 43). Sekadar mencari atau merangkum: jalur ringan baca-saja (43), langkah 2-3 dilewati.
2. Setiap task yang didelegasikan atau berjalan bersamaan (termasuk task Main Agent) di worktree terisolasi
   `git worktree add --no-track -b task/<id>-<deskripsi> <folder-worktree> <sprint-branch>`.
3. Isi templat `.agents/prompts/delegasi-worker.md` lengkap: TARGET, basis (ujung cabang + SHA leluhur
   wajib), daftar BACA DULU (jalur persis, bila bisa bagian) dan JANGAN BACA (44 butir 2d), daftar berkas
   yang boleh disentuh, tes pengunci terkait (cari dulu dengan subagen `pencari`,
   23B butir 7), acceptance criteria, baris `Selesai bila:` per task, Blok Aturan Keras Baku.
4. Panggil subagen `worker-ringan`, `worker`, atau `worker-kuat` BARU per task (sesuai risiko dan kelengkapan brief).
5. Setelah laporan akhir (bukan notifikasi "menunggu"): jalankan ulang cek `Selesai bila:` yang menentukan
   sendiri (laporan subagen bukan bukti), periksa `git merge-tree`, `merge-base --is-ancestor`, diff, lalu
   integrasi `git merge --no-ff` ke sprint branch satu per satu, tes terkait di pohon gabungan, lalu regression
   penuh (di worktree regresi `git worktree add --detach <folder-regresi> <sprint-branch>` bila task lain masih
   berjalan), bersihkan worktree yang bersih dan sudah digabung (cabang yang belum digabung: ACC User).
6. Perbarui `docs/TASKS.md` dan laporkan dalam format multi-task (HANDOVER_PROTOCOL 5.4), tanpa emoji.
