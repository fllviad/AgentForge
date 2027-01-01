---
name: mulai-sesi
description: 'Buka sesi Main Agent AgentForge - jalankan 12 langkah Prosedur Takeover HANDOVER_PROTOCOL 2.2 lalu konfirmasi pemahaman ringkas (init_prompt bagian 7). Dipanggil User di awal sesi atau setelah /clear. HANYA dipanggil User lewat /mulai-sesi; agent tidak memanggilnya sendiri.'
---
<!-- DIBUAT OTOMATIS dari `.claude/skills/mulai-sesi/SKILL.md` oleh `tools/sinkron_adapter.py`. Jangan diedit di sini;
     edit sumbernya lalu jalankan `python tools/sinkron_adapter.py`. -->

Catatan Antigravity: subagen dipanggil lewat `invoke_subagent` dengan nama di `.agents/agents/`; pagar ada di `.agents/hooks.json` (modul `platform-antigravity.md` bagian 51).

Baca `.agents/HANDOVER_PROTOCOL.md` bagian 2.2 (di kit: `HANDOVER_PROTOCOL.md` di root) UTUH, lalu jalankan
ke-12 langkahnya berurutan. Langkah 1-10 hanya membaca; jangan mengubah berkas apa pun sebelum langkah 11.
Pengecualian di langkah 10: pemasangan alat Essential Stack dan `tools/cek_pembaruan.py` (mengakses jaringan
registri publik, ACC User 16 Des 2026, dan menulis dua catatan di `logs/`).

1. Baca `README.md` (status, fase, Sprint Calendar, peta dokumen). Pastikan `AGENTS.md` dan dua berkas
   inti `.agents/rules/inti-*.md` sudah termuat utuh (Claude Code: lewat import `CLAUDE.md`; platform lain: baca).
2. `docs/PROJECT.md` memuat `Jalur: ringkas`: baca modul `jalur-ringkas.md`, ambil statusnya dari `docs/TASKS.md`, dan lewati langkah yang menunjuk
   dokumen yang tidak dipakai jalur itu. Selain itu: deteksi fase dari `README.md` + `docs/TASKS.md` bagian Sprint Calendar: Sprint 0 (dilarang kode aplikasi, kecuali prototipe yang diminta User),
   Sprint 1..N-1, Sprint N Hardening, atau Mode Maintenance pasca Go Live (modul `siklus-hidup-proyek.md`
   bagian 50). Fase tidak jelas = BERHENTI dan tanya User.
3. Baca `docs/agent-operations/HANDOVER.md`.
4. Baca session log terakhir yang relevan di `docs/agent-operations/sessions/<platform>/`.
5. `git status` - kebersihan working tree.
6. `git branch --show-current`, `git worktree list`, `git log -n 5 --oneline`, perubahan belum di-commit, diff.
7. Cocokkan status task di `docs/TASKS.md` dengan keadaan repo (repositori adalah kebenaran fisik).
8. Periksa Sprint Goal aktif (`docs/TASKS.md`) dan riwayat di `docs/SPRINT_LOG.md`.
9. Periksa bukti testing dan catatan review yang ditinggalkan sesi sebelumnya.
10. Petakan task IN PROGRESS, BLOCKED, risiko teknis, dan langkah berikutnya. Di Mode Maintenance: cek juga
    jadwal perawatan yang jatuh tempo (bagian 50 D). Bila fase Sprint 1 ke atas dan `tools/perintah-cek` belum
    ada: sebut di langkah 12 sebagai butir yang belum dilakukan dan usulkan isinya dari `tools/perintah-cek.contoh`.
    Cek juga `ESSENTIAL_STACK.md` bagian 1-2 (wajib inti + bersyarat sesuai jenis proyek, HANYA untuk platform
    tempatmu berjalan: Claude Code 3A-3F, Antigravity 3G; skill UI blok E dipasang agent HANYA di
    Claude Code, Avoid AI Writing dan skill di Claude Design dipasang User; alat 3H dan 3I hanya diusulkan): alat yang
    belum terpasang langsung dipasang tanpa menunggu ACC (daftar sudah di-ACC User), diverifikasi, dicatat
    versinya di session log, dan dilaporkan di langkah 12. Alat yang dicatat "ditunda" atau "tidak dipakai" di
    `docs/PROJECT.md` dilewati tanpa ditanyakan lagi, kecuali syarat penundaannya sudah terpenuhi. Jalankan juga `python tools/cek_pembaruan.py
    --jika-jatuh-tempo` (mingguan, baca-saja): alat yang punya versi baru dilaporkan di langkah 12, TIDAK dipasang.
    Baris `PLUGIN BERUBAH` = plugin sudah memperbarui diri: periksa menurut `ESSENTIAL_STACK.md` 0B butir 2.
    Jalankan `python tools/cek_kit.py` (identitas proyek, git hook, perintah-cek, status pengaturan, ukuran berkas
    aturan). Setiap GAGAL = butir `KIT_UPDATE.md` langkah 8B (di proyek: `docs/standards/KIT_UPDATE.md`) yang
    dikerjakan sekarang (yang butuh User: beri tautannya); PERINGATAN ukuran = usulkan pecah modul; `ditunda
    sampai <syarat>` = cek syaratnya, sudah terpenuhi = pasang sekarang. Laporkan di langkah 12.
    Bila ini `/mulai-sesi` PERTAMA di proyek (belum ada session log) atau setelah pembaruan kit, ini langkah SETUP:
    sebut di langkah 12 bila sesi tidak memakai Opus (modul delegasi-dan-subagen, tabel model).
    Claude Code: sebut di langkah 12 model aktif dan versi Claude Code (`claude --version` untuk terminal; ekstensi editor
    punya versi sendiri, lihat daftar ekstensinya). Bila salah satunya di bawah "Versi minimum Claude Code" di
    `docs/PROJECT.md`, ingatkan User memperbaruinya: tanpa itu nama keluarga model menunjuk versi lama.
    Bila session log/HANDOVER sesi sebelumnya kosong, pakai jejak otomatis terbaru di `logs/sesi/` (hook
    SessionEnd, Claude Code) sebagai bahan, lalu lengkapi HANDOVER.
    Di Windows, cek juga `sh` ada di PATH (`where sh`); bila tidak, sebut di langkah 12: hook `sh run_hook.sh`
    tidak jalan sehingga pagar tidak aktif; saran: pasang Git for Windows, atau bentuk exec (modul
    `platform-claude-code.md`, "Bentuk hook dan matcher").
11. Buat session log baru `docs/agent-operations/sessions/<platform>/YYYY-MM-DD_<platform>_<urut>.md`
    (format HANDOVER_PROTOCOL 3.3; cap waktu dari jam sistem). Bila sesi ini di platform utama yang baru
    kembali setelah digantikan: jalankan `/audit-kembali` sebelum task baru.
12. Konfirmasi pemahaman ke User.

Format langkah 12 (RINGKAS, tanpa emoji, langsung ke inti; init_prompt bagian 7): bila ada perbedaan
HANDOVER/TASKS vs repo, sebut paling atas. Lalu: peran, fase aktif, kondisi & task aktif, perawatan jatuh
tempo (bila Maintenance), dokumen yang dibaca (sebut modul `.agents/rules/` yang dibuka), batasan & risiko
kunci, informasi tertunda.

Catatan User: (teks yang User tulis setelah /mulai-sesi; kosong bila tidak ada)
