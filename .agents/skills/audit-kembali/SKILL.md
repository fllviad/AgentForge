---
name: audit-kembali
description: 'Audit Kembali (Return Audit) HANDOVER_PROTOCOL 2.4 - platform utama memeriksa fisik seluruh pekerjaan platform pengganti sebelum mengambil task baru. HANYA dipanggil User lewat /audit-kembali; agent tidak memanggilnya sendiri.'
---
<!-- DIBUAT OTOMATIS dari `.claude/skills/audit-kembali/SKILL.md` oleh `tools/sinkron_adapter.py`. Jangan diedit di sini;
     edit sumbernya lalu jalankan `python tools/sinkron_adapter.py`. -->

Catatan Antigravity: subagen dipanggil lewat `invoke_subagent` dengan nama di `.agents/agents/`; pagar ada di `.agents/hooks.json` (modul `platform-antigravity.md` bagian 51).

Titik awal masa platform pengganti: (teks yang User tulis setelah /audit-kembali; kosong bila tidak ada)
(bila kosong: cari di `docs/agent-operations/HANDOVER.md` dan session log platform pengganti; ragu = tanya User)

1. Daftar commit sejak titik awal: `git log --oneline --no-decorate <awal>..HEAD` (semua cabang terkait:
   sprint branch + task branch yang belum digabung).
2. Daftar task yang disentuh platform pengganti dari `docs/TASKS.md` (kolom Bukti menyebut nama platform
   pengganti) dan session log mereka.
3. Untuk setiap kelompok perubahan: siapkan bukti dengan `python tools/bukti_review.py --id AUDIT-<task>
   --basis <awal> ...`, lalu panggil subagen `independent-reviewer` BARU. Audit bersifat fisik (diff, berkas,
   hasil tes yang dijalankan ULANG), bukan menyetujui laporan platform pengganti.
4. Status: task yang belum DONE diaudit dengan status `REVIEW`; task DONE tetap DONE dan hasil audit
   dicatat di kolom Bukti; setiap temuan menjadi task perbaikan baru. Tidak membuat status baru.
5. Catat hasil di session log dan `docs/agent-operations/HANDOVER.md`, lalu lapor ke User (ringkas,
   temuan dulu, tautan commit bila ada remote). Pekerjaan platform pengganti belum "diterima User"
   sebelum audit ini selesai, kecuali User memutuskan lain.
