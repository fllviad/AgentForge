<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK AL — CONTEXT ENGINEERING & ANGGARAN KONTEKS AGENT (BARU)

## AL.1 Prinsip
Kualitas kerja agent turun bila konteksnya penuh aturan yang tidak relevan, riwayat panjang, atau keluaran tool mentah yang besar. Context engineering = memilih apa yang masuk ke konteks, kapan, dan dalam bentuk apa.

## AL.2 Aturan praktis
1. **Inti kecil, modul sesuai kebutuhan:** aturan yang wajib setiap saat ada di inti `AGENTS.md`; sisanya di modul `.agents/rules/` yang dibuka sesuai tabel indeks (pola DevAgentCore 1.7, diteruskan ver.claude). Adapter `CLAUDE.md` dijaga di bawah ±200 baris (rekomendasi dokumentasi resmi Claude Code) dan hanya berisi import + catatan khusus platform.
2. **Bacaan berat didelegasikan:** pencarian luas dan perangkuman dokumen panjang dikerjakan subagen pencari (model murah) yang mengembalikan kesimpulan + jalur berkas, bukan isi berkas.
3. **Bukti sebagai berkas, bukan tempelan:** diff, log tes, dan keluaran pemeriksa disimpan di `logs/` (diabaikan Git) dan ditunjuk lewat jalur. Reviewer membaca berkas mentah (baris pertama = perintah persis).
4. **Prompt delegasi ringkas + Blok Aturan Keras Baku** (`AGENTS.md` 44 butir 2) daripada menyuruh subagen membaca seluruh aturan.
5. **Kompaksi & /clear:** saat platform meringkas otomatis, aturan yang tidak ada di berkas instruksi bisa hilang. Simpan keputusan penting ke `HANDOVER.md`/`TASKS.md` sebelum konteks penuh; peringatan /clear mengikuti HANDOVER_PROTOCOL 2.5.
6. **Batas sesi:** tetapkan batas langkah (mis. 10–20 iterasi per subtask), waktu, dan biaya. Melewati batas = berhenti dan lapor (AF.5).
7. **Satu ruang chat = satu tugas** (preferensi User): pekerjaan lain dibuka di sesi terpisah, bukan dicampur.

## AL.3 Pemetaan tingkat model
Tabel tingkat model di `AGENTS.md` 43 (murah/sedang/kuat) tetap berlaku. Contoh pemetaan untuk Claude Code (dicatat per proyek di `docs/PROJECT.md`, nama model dapat berubah): murah = `haiku`, sedang = `sonnet`, kuat = `opus`; `fable` hanya diusulkan ke User bila `opus` gagal 3 kali pada masalah yang sama. Effort: `medium` untuk pencari/pekerja LOW–MEDIUM, `high` untuk pekerja HIGH/CRITICAL, Specialist Security, dan Independent Reviewer. Keamanan, database, payment, dan deploy tidak pernah di bawah `high`.

## AL.4 Peta "control plane" agen (BARU 24 Nov 2026)
*Dipindah dari `RESOURCES.md` BLOK A0. Referensi konsep: pola penyusunan instruksi agen modular (Claude Code 101 #02 / HackProduct).*

*Referensi Konsep: Pola penyusunan instruksi agen modular (Claude Code 101 #02 / HackProduct).*
Pola ini membantu menyusun instruksi agar agen tidak mengalami *context window bloat* atau amnesia:

*(Catatan istilah: tabel ini memakai "Lapisan A-E" untuk konfigurasi agen. "Layer 1-3" di `AGENTS.md` bagian 1B adalah lapisan INSTRUKSI dan yang berlaku bila ada perbedaan.)*

| Lapisan | Penempatan | Isi & Karakteristik | Kapan Dimuat |
|---|---|---|---|
| **Lapisan A: Entry Point** | `AGENTS.md` (root proyek) | Doktrin utama, batasan izin, alur kerja universal, konvensi | Selalu aktif (*Always On*) |
| **Lapisan B: Modular Rules** | `.agents/rules/*.md` | Aturan spesifik domain: database, security, frontend | Saat menyentuh area terkait |
| **Lapisan C: Skills** | `.agents/skills/<nama>/` | Langkah kerja berulang: audit keamanan, pengujian visual | Saat task relevan dipanggil |
| **Lapisan D: Sub-Agents** | Sesi terpisah / subagent | Eksekusi sementara: Worker, Specialist QA, Reviewer | Saat task butuh konteks terisolasi |
| **Lapisan E: Hooks** | Konfigurasi platform / CI | Skrip penegak: blokir perintah berbahaya, proteksi .env | Otomatis tereksekusi tanpa lupa |

> **Prinsip:** *Context tells, skills teach, agents delegate, hooks enforce.*

---

