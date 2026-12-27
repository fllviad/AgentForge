<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK A — SOFTWARE ENGINEERING FUNDAMENTALS & HYBRID SPRINT MANAGEMENT

## A.1 Definisi
Software Engineering adalah penerapan pendekatan sistematis, disiplin, dan terukur dalam pengembangan, pengoperasian, dan pemeliharaan perangkat lunak.

## A.2 Core engineering principles
1. **Correctness:** memenuhi requirement dan business rules tanpa cacat tersembunyi.
2. **Simplicity:** desain paling sederhana yang memenuhi kebutuhan fungsional dan non-fungsional.
3. **KISS (Keep It Simple, Stupid):** hindari lapisan abstraksi dan konfigurasi yang tidak bernilai.
4. **DRY (Don't Repeat Yourself):** kurangi duplikasi pengetahuan bisnis; jangan memaksakan abstraksi untuk dua blok kode yang kebetulan mirip secara sintaksis.
5. **YAGNI (You Aren't Gonna Need It):** jangan membangun fitur spekulatif untuk masa depan yang belum pasti.
6. **SOLID:** terapkan SRP, OCP, LSP, ISP, dan DIP secara pragmatis dan kontekstual.
7. **Separation of Concerns (SoC):** pisahkan UI/presentasi, domain logic, data persistence, dan infrastruktur.
8. **High Cohesion / Low Coupling:** modul berfokus pada satu tanggung jawab dengan dependensi minimal.
9. **Least Privilege:** akses seminimal mungkin untuk pengguna, service accounts, dan AI Agent.
10. **Defense in Depth:** proteksi berlapis; kegagalan satu lapisan tidak langsung meruntuhkan sistem.
11. **Secure by Default:** postur awal selalu memilih opsi paling aman (deny by default, HTTPS only).
12. **Fail Safely:** kegagalan tidak boleh merusak data atau membuka celah otorisasi.
13. **Observability:** sistem memancarkan telemetri (logs, metrics, traces) agar kondisinya dapat dipahami dari luar.
14. **Reversibility:** setiap perubahan konfigurasi, skema, dan kode harus dapat di-rollback dengan aman.
15. **Evidence over claims:** klaim sukses wajib didukung bukti mentah (exit code 0, commit SHA, raw test logs).

## A.3 SDLC & Hybrid Sprint Management (AgentForge Standard)
Mengadopsi model **Hybrid Scrum + Kanban** dengan perencanaan timeline di awal:
1. **Sprint 0 — Foundation Phase (Setup & Fondasi):**
   - Fokus 100% pada penyiapan repositori, tooling, dan penyusunan 4 dokumen spesifikasi di root (`PRD.md`, `APP_FLOW.md`, `DESIGN_SYSTEM.md`, `ARCHITECTURE.md`) serta dokumen pelacak di `docs/` (`TASKS.md`, `PROJECT.md`).
   - **DILARANG KERAS menulis kode aplikasi produksi di Sprint 0.**
   - Seluruh quality gate Sprint 0 wajib PASSED dan di-ACC User sebelum masuk Sprint 1.
2. **Sprint 1 s/d N-1 — Core Feature Cycles:**
   - Eksekusi fitur terencana secara inkremental melalui siklus Kanban: `BACKLOG -> READY -> IN PROGRESS -> REVIEW -> TESTING -> DONE` (dan status khusus `BLOCKED`).
   - Terapkan Dynamic WIP Limit untuk mencegah bottleneck.
3. **Sprint N — Hardening & Go Live Phase:**
   - Sprint terakhir wajib dialokasikan khusus untuk stabilisasi (minimal 1 minggu / 5 hari kerja, disarankan 2 minggu).
   - Dilarang menambahkan fitur baru; fokus pada security audit, disaster recovery drills, load tests, migrasi data produksi, dan deployment setup.
4. **Timeline Proyek:** pendek, supaya fokus delivery MVP terjaga (anjuran angka: modul `sprint-dan-siklus-task.md` 43B A butir 4).

## A.4 Engineering mindset & AI collaboration
Engineer dan Agent **MUST** memahami masalah sebelum menyentuh kode, memeriksa kondisi fisik repositori, menyatakan ketidakpastian secara transparan, dan tidak menyamarkan error. AI Agent bertindak sebagai mitra diskusi kritis (*critical thinking partner*), bukan tukang angguk yang menyetujui rencana berisiko.

---

