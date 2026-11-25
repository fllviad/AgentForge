---
name: cek-spesifikasi
description: 'Periksa mutu dan konsistensi dokumen spesifikasi (PRD, APP_FLOW, DESIGN_SYSTEM, ARCHITECTURE, TASKS) SEBELUM kode ditulis - cari bagian yang ambigu, saling bertentangan, atau belum lengkap. Dipakai di gerbang Sprint 0, sebelum sprint baru, dan sebelum fitur besar. Baca-saja; hasilnya daftar pertanyaan dan perbaikan untuk User.'
---
<!-- DIBUAT OTOMATIS dari `.claude/skills/cek-spesifikasi/SKILL.md` oleh `tools/sinkron_adapter.py`. Jangan diedit di sini;
     edit sumbernya lalu jalankan `python tools/sinkron_adapter.py`. -->

Catatan Antigravity: subagen dipanggil lewat `invoke_subagent` dengan nama di `.agents/agents/`; pagar ada di `.agents/hooks.json` (modul `platform-antigravity.md` bagian 51).

Diadaptasi dari pola Spec-Driven Development (GitHub Spec Kit: clarify, analyze, checklist). Skill ini
BACA-SAJA: tidak mengubah dokumen. Perbaikan dikerjakan setelah User menjawab.

Lingkup: (teks yang User tulis setelah /cek-spesifikasi; kosong bila tidak ada) (kosong = seluruh dokumen fondasi + task sprint aktif)

1. **Baca utuh:** `PRD.md`, `APP_FLOW.md`, `DESIGN_SYSTEM.md`, `ARCHITECTURE.md`, `docs/TASKS.md` (sprint aktif /
   task terkait), dan `docs/PROJECT.md` bila ada.

2. **Pindai ambiguitas** (maksimal 10 pertanyaan paling berdampak, urut dari yang paling memengaruhi
   arsitektur/data/keamanan). Kategori yang diperiksa:
   - Pengguna & peran: siapa boleh melihat/mengubah apa (otorisasi per objek).
   - Data: entitas, kolom wajib, data pribadi/spesifik (modul 46C), retensi, penghapusan.
   - Alur & state: Loading / Empty / Error / Success tiap layar; apa yang terjadi saat gagal.
   - Kasus tepi: data kosong, duplikat, batas angka, zona waktu, uang & pembulatan (Playbook AN).
   - Non-fungsional: target kinerja, jumlah pengguna, ketersediaan, backup (RPO/RTO kasar).
   - Integrasi: layanan pihak ketiga, webhook, biaya, apa yang terjadi bila layanan itu mati.
   - Di luar lingkup: apa yang SENGAJA tidak dibuat.
   Setiap pertanyaan disertai **rekomendasi jawaban bawaan** + alasan singkat (modul 50 A: User bukan ahli
   teknis mendalam), supaya User cukup menjawab "setuju" atau mengoreksi.

3. **Analisis konsistensi antar-dokumen:**
   - Fitur di PRD yang tidak punya alur di APP_FLOW, tidak punya task di TASKS, atau sebaliknya.
   - Istilah yang berbeda untuk hal yang sama (mis. "pelanggan" vs "member").
   - Keputusan di ARCHITECTURE yang bertentangan dengan PRD/APP_FLOW (mis. offline vs real-time).
   - Komponen UI di APP_FLOW yang tidak ada di DESIGN_SYSTEM.
   - Task tanpa acceptance criteria atau tanpa baris `Selesai bila:` yang bisa dijalankan.
   Beri tingkat: KRITIS (memblokir implementasi) / TINGGI / SEDANG / RENDAH.

4. **Checklist mutu requirement** ("unit test untuk requirement"): menguji TULISAN requirement, bukan kode.
   Contoh: "Apakah PRD menyebut apa yang terjadi bila pembayaran gagal?", "Apakah batas jumlah item per
   pesanan ditulis?", "Apakah setiap peran punya daftar izin?". Tandai LULUS / KURANG / TIDAK ADA.

5. **Laporan** dalam SATU blok kode, baris pertama `UNTUK USER`, tanpa emoji:
   ```
   RINGKASAN: <siap diimplementasikan | perlu jawaban dulu | ada temuan KRITIS>
   PERTANYAAN (maks 10, masing-masing dengan rekomendasi bawaan):
   TEMUAN KONSISTENSI (berperingkat):
   CHECKLIST MUTU REQUIREMENT:
   USULAN PERBAIKAN DOKUMEN (berkas + bagian):
   ```
   Temuan KRITIS = gerbang Sprint 0 / sprint berikutnya belum boleh lolos (43B C). Setelah User menjawab,
   Main Agent memperbarui dokumen terkait (dengan ACC sesuai risiko) dan mencatat keputusan penting di ADR.
