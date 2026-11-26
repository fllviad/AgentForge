# Templat Serah Terima Pindah Platform (HANDOVER_PROTOCOL 2.1-2.4)

Dipakai agent LAMA sebelum pindah (mis. kuota Claude Code habis -> Gemini/Antigravity, atau sebaliknya),
SETELAH `/tutup-sesi` (atau 12 langkah HANDOVER_PROTOCOL 2.3) selesai. Main Agent dan Independent
Reviewer pindah BERSAMA. Agent lama menyiapkan dua blok: satu untuk Main Agent baru, satu untuk Reviewer
baru di platform tujuan. Bila tidak ada yang perlu ditempel ke salah satunya, tulis eksplisit
"tidak ada untuk <agen>".

Cek sebelum pindah (agent lama):
- Platform tujuan membaca `AGENTS.md` otomatis? (dokumentasi resmi; ragu = siapkan adapter tipis, bagian 1B)
- Platform tujuan punya kunci baca rahasia yang menutup daftar 19C? Belum = platform belum boleh diberi
  akses repo; lapor User. Git hook kit (`core.hooksPath tools/git-hooks`) aktif = kunci commit/push setara.
- Tabel Platform di `docs/PROJECT.md` diperbarui.

```
UNTUK <NAMA PLATFORM TUJUAN> - MAIN AGENT BARU
Kamu mengambil alih peran Main Agent proyek <nama> dari <platform lama> (alasan: <kuota habis/...>).
1. Tempel isi .agents/init_prompt.txt lebih dulu bila ini sesi pertama di platform ini.
2. Jalankan Prosedur Takeover .agents/HANDOVER_PROTOCOL.md bagian 2.2 (12 langkah). Repositori adalah
   kebenaran fisik; HANDOVER.md hanya panduan.
3. Kondisi terakhir menurut agent lama (verifikasi sendiri):
   - Fase: <...>  Sprint branch: <...>  SHA terakhir: <...>  Worktree aktif: <...>
   - Task perlu perhatian: <ID IN PROGRESS/REVIEW/BLOCKED> (status resmi di docs/TASKS.md)
   - ACC yang menggantung: <...>
   - Risiko / berkas panas: <...>
4. Catat semua task yang kamu kerjakan di kolom Bukti docs/TASKS.md dengan nama platform ini.
   Jangan mengklaim pekerjaanmu sudah diaudit platform utama.
```

```
UNTUK <NAMA PLATFORM TUJUAN> - INDEPENDENT REVIEWER BARU
Peran: Independent Reviewer, baca-saja, di sesi terpisah dari Main Agent, di platform yang SAMA.
Baca AGENTS.md inti + modul terkait, docs/agent-operations/HANDOVER.md, dan session log terakhir.
Setiap review memakai sesi reviewer BARU dan templat .agents/prompts/review-independen.md.
```
