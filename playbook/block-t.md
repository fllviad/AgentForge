<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK T — INCIDENT RESPONSE (SEV-1/2/3) & BLAMELESS POST-MORTEM

## T.1 Incident lifecycle
1. *Detect & Declare:* deklarasikan insiden sesuai tingkat keparahan (SEV-1 Critical, SEV-2 Major, SEV-3 Minor).
2. *Triage & Roles:* tunjuk Incident Commander dan Communications Lead.
3. *Containment & Mitigation:* utamakan pemulihan layanan pengguna terlebih dahulu (maintenance mode, failover, rollback); jangan menganalisis root cause mendalam saat layanan masih down.
4. *Evidence Preservation:* amankan snapshot log, memory dump, dan metrik saat kejadian.
5. *Resolution & Verification:* pastikan metrik sistem kembali normal dan integritas data terverifikasi.
6. *Blameless Post-Mortem:* rapat retrospektif tanpa menyalahkan individu; susun Action Items untuk mencegah insiden berulang.

---

