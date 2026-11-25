<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK S — OBSERVABILITY (OPENTELEMETRY) & GOOGLE SRE MULTI-BURN-RATE ALERTS

## S.1 Observability pillars & OpenTelemetry (OTel)
- **Structured Logs:** format JSON terstruktur dengan timestamp UTC ISO-8601, log level, correlation/trace ID, span ID, service name, dan context aman.
- **Metrics:** counter, gauge, dan histogram untuk memantau request rate, error rate, durasi latensi, serta utilisasi resource.
- **Distributed Tracing:** propagasi konteks trace lintas layanan (W3C TraceContext: header `traceparent` dan `tracestate`) dari frontend, gateway, services, database, hingga message queue.
- **Privasi di telemetri (BARU ver.claude):** log, trace, dan pesan error DILARANG memuat password, token, isi cookie, header `Authorization`, nomor kartu, NIK, atau isi data pribadi spesifik. Terapkan redaksi di logger (allowlist field yang boleh dicatat, bukan blocklist). Log dan backup yang berisi data pribadi tetap tunduk pada UU PDP (retensi, akses, notifikasi kebocoran). Untuk debugging, catat ID internal, bukan isi data.

## S.2 Service Level Objectives (SLI / SLO / SLA) & Burn-rate alerts
- SLI: rasio pengukuran nyata keberhasilan layanan.
- SLO: target internal keandalan (misal: 99.9% request sukses selama 30 hari).
- SLA: komitmen formal kepada pelanggan dengan konsekuensi finansial.
- **Multi-Window Multi-Burn-Rate Alerting (Google SRE Standard):** hindari alert noise berbasis threshold sesaat. Gunakan sistem alert berbasis laju pembakaran error budget (*Error Budget Burn Rate*) yang mengevaluasi jendela waktu ganda (singkat vs panjang) untuk membedakan insiden parah yang cepat menghabiskan budget dari anomali sesaat.

## S.3 Operational runbooks
Setiap service kritis wajib memiliki Runbook operasional di `OPERATIONS.md`: Service Owner, tautan dashboard APM/logging, arti setiap alert kritis, langkah mitigasi cepat (restart, failover, scaling, rollback), dan kontak eskalasi darurat.

---

