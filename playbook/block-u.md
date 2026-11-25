<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK U — MAINTENANCE, DEPENDENCY LIFECYCLE & UNIFIED TECH DEBT TRACKING

## U.1 Dependency lifecycle & Patching policy
Rutin memantau pengumuman End-of-Life (EOL). Audit dependensi berkala (minimal 1 bulan sekali). Patch keamanan berstatus CRITICAL / HIGH wajib diaplikasikan dalam waktu maksimal 7x24 jam setelah rilis patch resmi.

## U.2 Technical debt tracking (AgentForge Standard)
- Dilarang membuat file utang teknis yang tercecer dan terbengkalai.
- **Pencatatan Terpadu:** Seluruh item utang teknis dicatat secara resmi sebagai task berlabel `[DEBT]` di bagian "TECH DEBT" pada dokumen `docs/TASKS.md`.
- Alasan, trade-off, dan konsekuensi mengapa utang teknis tersebut diambil wajib dicatat di `ARCHITECTURE.md` (bagian Decision Log / ADR).
- Setiap sprint perencanaan disarankan mengalokasikan 10–20% kapasitas untuk melunasi utang teknis prioritas tinggi.

---

