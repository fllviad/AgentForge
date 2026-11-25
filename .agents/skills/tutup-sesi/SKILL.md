---
name: tutup-sesi
description: 'Tutup sesi Main Agent AgentForge dengan 12 langkah HANDOVER_PROTOCOL 2.3 (checkpoint, TASKS, SPRINT_LOG, HANDOVER, session log CLOSED) sebelum /clear atau pindah platform. HANYA dipanggil User lewat /tutup-sesi; agent tidak memanggilnya sendiri.'
---
<!-- DIBUAT OTOMATIS dari `.claude/skills/tutup-sesi/SKILL.md` oleh `tools/sinkron_adapter.py`. Jangan diedit di sini;
     edit sumbernya lalu jalankan `python tools/sinkron_adapter.py`. -->

Catatan Antigravity: subagen dipanggil lewat `invoke_subagent` dengan nama di `.agents/agents/`; pagar ada di `.agents/hooks.json` (modul `platform-antigravity.md` bagian 51).

Jalankan HANDOVER_PROTOCOL bagian 2.3 (12 langkah) secara berurutan:

1. Pastikan tidak ada tugas latar (proses, tes, subagen) yang masih berjalan. Bila ada, tunggu hasil
   akhirnya; notifikasi "menunggu" bukan laporan akhir (43F butir 5).
2. Checkpoint commit lokal untuk pekerjaan yang sudah terverifikasi (pathspec spesifik, bagian 34).
   Pekerjaan yang belum terverifikasi TIDAK di-commit sebagai "selesai"; catat keadaannya.
3. `git status` bersih atau setiap sisa perubahan dijelaskan.
4. Catat cabang, worktree, dan SHA checkpoint terakhir.
5. Catat tes yang BENAR-BENAR dijalankan sesi ini beserta hasilnya (bedakan "ada di kode", "sudah
   digabung", "sudah dites", bagian 31).
6. Catat temuan Independent Reviewer (bila ada).
7. Perbarui `docs/TASKS.md` (jangan mengubah ke DONE tanpa bukti).
8. Perbarui Sprint Calendar di `README.md` + `docs/TASKS.md` bila status sprint berubah.
9. Perbarui `docs/SPRINT_LOG.md` untuk progres penting.
10. Perbarui `docs/agent-operations/HANDOVER.md` (fase aktif, task yang perlu perhatian, ACC yang
    menggantung, risiko, langkah berikutnya).
11. Tutup session log: ringkasan + `Status: CLOSED`.
12. Lapor ke User secara ringkas. Bila ada perubahan dokumen yang perlu dicek User, sertakan tautan
    (URL commit/compare bila ada remote; bila belum ada remote, sebut jalur berkas + SHA).

Bila semua syarat HANDOVER_PROTOCOL 2.5 terpenuhi, akhiri dengan satu baris: `WAKTUNYA /clear`.
