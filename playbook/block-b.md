<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK B — PRODUCT DISCOVERY, REQUIREMENT ENGINEERING & ADAPTIVE DOD

## B.1 Pengertian
Requirement Engineering mengubah kebutuhan bisnis menjadi spesifikasi teknis yang jelas, terukur, dapat diuji, dan dapat diprioritaskan.

## B.2 Requirement categories
Business, User, Functional, Non-functional (Security, Performance, Accessibility, Reliability), Technical, Operational, dan Compliance requirements.

## B.3 Discovery & Scope Boundaries
Dokumentasikan dalam `PRD.md`: problem statement, target personas, use cases, alur perjalanan (*user journeys*), in-scope, out-of-scope / non-goals, asumsi teknis, dan kriteria penerimaan (*Acceptance Criteria*).

## B.4 User stories & Adaptive Definition of Done (DoD)
Format story: *"As a [role], I want [capability], so that [benefit]."*
Acceptance criteria wajib mencakup: Happy Path, Edge Cases, Negative Path, Authorization Boundaries, dan Failure/Fallback States.

**Adaptive DoD:** Task tidak boleh berstatus `DONE` hanya karena kodenya selesai. DoD wajib mencakup: lolos unit & integration tests, verifikasi visual/manual, security scan bersih, dokumentasi tersinkronisasi, dan ulasan Independent Reviewer disetujui.

## B.5 Prioritization (P0–P3)
- **P0 (Critical/Blocker):** menghentikan rilis atau memblokir pengguna.
- **P1 (High):** fitur inti MVP atau perbaikan bug fungsional utama.
- **P2 (Medium):** fitur pendukung atau peningkatan kenyamanan UX.
- **P3 (Low):** kosmetik minor atau eksplorasi teknis.

---

