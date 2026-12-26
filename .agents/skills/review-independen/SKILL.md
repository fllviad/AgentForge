---
name: review-independen
description: 'Siapkan bukti mentah lalu panggil subagen independent-reviewer BARU (baca-saja) untuk satu task. Dipakai Main Agent sebelum task HIGH/CRITICAL menjadi DONE, untuk task MEDIUM yang memilih Review, dan untuk uji pagar T014; User juga bisa memanggil /review-independen.'
---
<!-- DIBUAT OTOMATIS dari `.claude/skills/review-independen/SKILL.md` oleh `tools/sinkron_adapter.py`. Jangan diedit di sini;
     edit sumbernya lalu jalankan `python tools/sinkron_adapter.py`. -->

Catatan Antigravity: subagen dipanggil lewat `invoke_subagent` dengan nama di `.agents/agents/`; pagar ada di `.agents/hooks.json` (modul `platform-antigravity.md` bagian 51).

Argumen: (teks yang User tulis setelah /review-independen; kosong bila tidak ada)  (urutan: ID task, basis, perintah tes opsional dalam tanda kutip)

1. Siapkan bukti (pekerjaan task sudah di-commit):
   `python tools/bukti_review.py --id <ID> --basis <basis> --default <default branch dari docs/PROJECT.md> --tes "<perintah tes>"`
2. Panggil subagen `independent-reviewer` yang BARU dengan templat `.agents/prompts/review-independen.md`
   (model: tabel bagian 43; task yang menyentuh keamanan memakai `model: pro` dan memanggil `specialist-security` juga).
3. Simpan jawabannya apa adanya ke `logs/review/<ID>/HASIL.md`. Verdict reviewer tidak disunting;
   catat verdict dan jalur berkasnya di kolom Bukti `docs/TASKS.md`. Temuan TINGGI/SEDANG diperbaiki sebelum task DONE.
