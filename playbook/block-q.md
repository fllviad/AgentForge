<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK Q — PERFORMANCE ENGINEERING, LATENCY BUDGETS & CAPACITY PLANNING

## Q.1 Performance metrics
- Latensi API: p50, p95, dan p99. Target p95 < 200ms untuk API umum.
- Throughput: Requests per Second (RPS) atau Queries per Second (QPS).
- Resource Saturation: penggunaan CPU, Memory, Disk IOPS, dan Network Bandwidth.
- Connection Pool Utilization: persentase koneksi database yang aktif dibanding batas kapasitas pool.

## Q.2 Structured optimization workflow
Measure (profiling/APM) -> Identify Bottleneck -> Formulate Hypothesis -> Implement & Benchmark -> Monitor Regressions. Hindari premature optimization.

---

