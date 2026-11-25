<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK C — SYSTEM ARCHITECTURE, DDD & ISO/IEC 25010:2023 QUALITY MODEL

## C.1 Pengertian
System Architecture menjelaskan komponen, hubungan, batas kepercayaan (*trust boundaries*), aliran data, teknologi, dan topologi eksekusi sistem.

## C.2 Architecture concerns
Frontend, backend, persistence, background worker, third-party integrations, data ownership, trust boundaries, network segmentation, failure modes, timeouts, scaling, backup, observability, dan Total Cost of Ownership (TCO).

## C.3 Architecture styles
- **Modular Monolith (Rekomendasi Default):** modul domain terisolasi dengan batas tegas di dalam satu runtime; memberikan kesederhanaan deployment dengan modularitas tinggi.
- **Clean / Hexagonal Architecture:** memisahkan core business logic dari detail framework, database, dan I/O eksternal.
- **Event-Driven Architecture:** async event bus untuk proses decoupling dan antrean beban kerja tinggi.
- **Microservices:** HANYA bila skala tim dan kebutuhan decoupling runtime terbukti menuntut pemisahan proses. Hindari microservices prematur.
- **CQRS & Event Sourcing:** hanya bila kebutuhan audit mendalam atau asimetri read/write benar-benar membenarkan kompleksitasnya.

## C.4 Domain-Driven Design (DDD) — Kesadaran Konseptual
DDD bermanfaat untuk domain bisnis kompleks:
- **Ubiquitous Language:** istilah bisnis yang konsisten di kode, dokumen, dan komunikasi.
- **Bounded Context:** batas model yang terdefinisi tegas; jangan memaksakan satu model global raksasa.
- **Aggregate & Aggregate Root:** kumpulan entity dan value object dengan invariant bisnis yang dijaga dalam satu transaksi.
- **Domain Event:** representasi fakta bisnis yang telah terjadi untuk integrasi longgar antar modul.
- *Anti-pattern:* DILARANG menerapkan tactical DDD yang rumit untuk aplikasi CRUD sederhana.

## C.5 ISO/IEC 25010:2023 Product Quality Model
Evaluasi arsitektur berdasarkan sembilan karakteristik mutu ISO 25010:
1. *Functional Suitability* (kelengkapan, kebenaran, kesesuaian).
2. *Performance Efficiency* (perilaku waktu, utilisasi kapasitas).
3. *Compatibility* (koeksistensi, interoperabilitas).
4. *Interaction Capability* (kemudahan dipelajari, usability, proteksi kesalahan user).
5. *Reliability* (kematangan, ketersediaan, toleransi kesalahan, pemulihan).
6. *Security* (kerahasiaan, integritas, nir-penyangkalan, akuntabilitas, otentisitas).
7. *Maintainability* (modularitas, reusabilitas, analitabilitas, kemudahan modifikasi, testabilitas).
8. *Flexibility* (adaptabilitas, skalabilitas, portabilitas).
9. *Safety* (pencegahan risiko bahaya terhadap manusia dan lingkungan operasional).

## C.6 Architecture Decision Records (ADR)
Setiap keputusan arsitektur penting wajib dicatat di `ARCHITECTURE.md` (bagian Decision Log / ADR): ID, Judul, Tanggal, Status, Konteks, Alternatif yang Dievaluasi, Keputusan & Alasan Teknis, serta Konsekuensi Positif/Negatif.

---

