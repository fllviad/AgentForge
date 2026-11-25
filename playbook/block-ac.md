<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK AC — ENGINEERING GOVERNANCE & 4-TIER RISK MATRIX GUARDRAILS

## AC.1 Tingkat risiko perubahan & Matrix guardrails (AgentForge Standard)

| Tingkat Risiko | Karakteristik & Contoh Pekerjaan | Wewenang & Batas Otonomi AI Agent |
|---|---|---|
| **LOW (Rendah)** | Perubahan teks UI minor, koreksi typo, styling CSS non-struktural, penambahan test case baru, pembaruan dokumentasi rutin. | Otonom penuh; dapat dikerjakan mandiri tanpa persetujuan awal selama dalam scope task. |
| **MEDIUM (Sedang)** | Modifikasi struktur komponen yang ada, penyesuaian logika query internal, perubahan alur data antar-komponen tanpa mengubah kontrak API. | Mandiri dalam scope; wajib dilaporkan di rencana & log sesi; memerlukan konfirmasi jika berpotensi memengaruhi fungsi yang ada. |
| **HIGH (Tinggi)** | Penambahan dependensi baru, perancangan skema database baru (belum berisi data produksi), refactoring multi-file, perubahan logika auth/security headers/CORS. | BERHENTI; wajib susun analisis dampak (*blast-radius*), usulkan mitigasi, dan minta persetujuan User sebelum implementasi. |
| **CRITICAL (Kritis)** | Eksekusi database migration pada database aktif, modifikasi/penghapusan data persisten, perubahan deployment produksi, operasi Git destruktif (force push, reset hard, hapus branch), modifikasi secret. | DILARANG LANJUT tanpa persetujuan eksplisit User; wajib verifikasi berlapis dan backup sebelum eksekusi. |

*Catatan ver.claude:* penanda warna emoji di v3.5 dihapus sesuai preferensi User (tanpa emoji di keluaran). Bila tampilan butuh pembeda visual, pakai teks label di atas atau ikon dari library ikon.

*Tambahan baris (ver.claude):*
| Tingkat Risiko | Contoh tambahan | Wewenang |
|---|---|---|
| **HIGH** | Memasang/mengubah server MCP, plugin, skill, atau hook agent; mengubah `.claude/settings.json` atau aturan izin platform agent; mengubah prompt/model fitur AI produksi. | BERHENTI, analisis dampak, ACC User (konfigurasi agent adalah konfigurasi keamanan). |
| **CRITICAL** | Menjalankan agent dengan mode tanpa izin (`bypassPermissions` / `--dangerously-skip-permissions`) di luar kontainer terisolasi; memberi agent akses kredensial produksi. | DILARANG kecuali di sandbox sekali pakai tanpa kredensial asli dan atas ACC User per kejadian. |

---

