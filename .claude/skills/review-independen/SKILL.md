---
name: review-independen
description: Siapkan bukti mentah lalu panggil subagen independent-reviewer BARU (baca-saja) untuk satu task. Dipakai Main Agent sebelum task HIGH/CRITICAL menjadi DONE, untuk task MEDIUM yang memilih Review, dan untuk uji pagar T014; User juga bisa memanggil /review-independen.
disable-model-invocation: false
argument-hint: "<ID task> <basis SHA/cabang> [perintah tes]"
---

Argumen: $ARGUMENTS  (urutan: ID task, basis, perintah tes opsional dalam tanda kutip)

1. Pastikan pekerjaan task sudah di-commit (reviewer membaca rentang commit, bukan working tree).
2. Kumpulkan bukti mentah:
   `python tools/bukti_review.py --id <ID> --basis <basis> --default <default branch dari docs/PROJECT.md> --tes "<perintah tes>"`
3. Susun prompt dari templat `.agents/prompts/review-independen.md`: isi ID, acceptance criteria dan
   baris `Selesai bila:` dari `docs/TASKS.md`, tingkat risiko, modul/bagian `AGENTS.md` dan blok playbook
   yang relevan, serta jalur folder bukti `logs/review/<ID>/`.
4. Panggil subagen `independent-reviewer` yang BARU (jangan melanjutkan reviewer sebelumnya, bagian 43).
   Model: bawaan Sonnet effort high. Bila task menyentuh KEAMANAN (auth/otorisasi, rahasia/kredensial, payment,
   konfigurasi keamanan, data pribadi), panggil dengan model Opus (parameter `model: opus` pada pemanggilan
   subagen) dan sertakan juga `specialist-security` (bagian 43, tabel model).
5. Terima laporannya. Jangan menyunting verdict reviewer. Catat ringkasan + verdict di kolom Bukti
   `docs/TASKS.md` dan session log. Temuan TINGGI/SEDANG menjadi pekerjaan perbaikan (subagen `worker`
   yang sama boleh dilanjutkan untuk task yang sama), lalu review ulang dengan reviewer BARU.
6. Lapor ke User ringkas; bila User perlu melihat perubahan, sertakan tautan commit/compare.
