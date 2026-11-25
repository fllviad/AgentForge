<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK AH — ENGINEERING DECISION FRAMEWORK (DECISION MATRICES)

Gunakan tabel keputusan berikut sebagai titik awal pemilihan arsitektur dan teknologi.

## AH.1 Database selection matrix
| Kebutuhan Karakteristik Data | Pilihan Awal yang Wajar | Solusi yang Harus Dihindari |
|---|---|---|
| Relasi kuat, transaksi ACID, integritas constraint ketat | PostgreSQL / MySQL | Document DB dipaksa menangani relasi foreign key berat |
| Skema sangat dinamis, dokumen hierarki bersarang | MongoDB / Document DB | RDBMS dipaksa menyimpan seluruh data dalam kolom JSON untyped |
| Cache cepat, session store, rate limiting, distributed lock | Redis / Dragonfly | Menjadikan Redis sebagai single system of record tanpa persistensi teruji |
| Full-text search kompleks, autocomplete, facet filter | PostgreSQL FTS / Meilisearch / Elasticsearch | Menggunakan SQL `LIKE '%query%'` pada tabel berukuran jutaan baris |
| Data time-series, log metrik telemetri bervolume tinggi | TimescaleDB / ClickHouse | Tabel monolitik raksasa tanpa partisi waktu dan retensi otomatis |
| Graph relationship kompleks (social network, fraud graph) | Neo4j / Memgraph | Recursive JOIN berlapis berlebihan pada RDBMS tradisional |
| Vector embeddings untuk semantic search / RAG | pgvector / Qdrant / Pinecone | Melakukan brute-force cosine similarity di memori aplikasi |

## AH.2 Architecture style selection matrix
| Konteks Organisasi & Skala Proyek | Pilihan Arsitektur Awal | Pola yang Harus Dihindari |
|---|---|---|
| Tim kecil (1–5 engineer), domain belum stabil, tahap MVP | Modular Monolith | Microservices dini yang menambah overhead network & CI/CD |
| Domain bisnis kompleks, banyak bounded context terpisah | Modular Monolith -> Ekstraksi bertahap ke Services bila terbukti perlu | Distributed Monolith (microservices yang saling bergantung erat) |
| Beban kerja komputasi sporadis / event-driven tidak teratur | Serverless / Managed Workers (FaaS / Cloudflare Workers) | Mengelola cluster Kubernetes multi-node untuk beban traffic rendah |
| Kebutuhan deployment independen skala besar (>30 engineer) | Microservices dengan Platform Engineering matang | Mengadopsi microservices tanpa observability terpusat dan CI/CD otomatis |
| Audit trail kepatuhan hukum / riwayat state absolut mutlak | Event Sourcing / Append-Only Ledger terbatas | Menerapkan Event Sourcing untuk aplikasi CRUD sederhana |

## AH.3 Caching, queue & messaging selection matrix
| Kebutuhan Beban Kerja | Pilihan Solusi Awal | Catatan Kritis Rekayasa |
|---|---|---|
| Mempercepat pembacaan query berulang | Cache-Aside (Redis) | Wajib tetapkan TTL dan strategi invalidasi yang jelas |
| Tugas asinkron latar belakang (email, PDF generation) | Queue Worker (BullMQ, Celery, SQS) | Desain job wajib Idempotent dan miliki Dead-Letter Queue (DLQ) |
| Streaming event throughput tinggi & replay log historis | Apache Kafka / AWS Kinesis | Gunakan hanya bila volume data dan tim operasional mendukung |
| Cron job terjadwal sederhana | Managed Scheduler / Background Worker | Hindari cron lokal tanpa alerting dan centralized logging |

## AH.4 Deployment topology matrix
| Kebutuhan Availability & Toleransi Downtime | Strategi Deployment Awal |
|---|---|
| Proyek internal / MVP kecil, downtime singkat dapat diterima | Single Server (Docker Compose) + Automated Backup + Uptime Alert |
| Aplikasi produksi standar dengan target downtime mendekati nol | Rolling Deployment atau Blue-Green Deployment |
| Layanan kritis dengan risiko tinggi saat update | Canary Release dipadukan dengan Feature Flags |
| Beban traffic berfluktuasi tajam secara dinamis | Autoscaling Group + Application Load Balancer |
| Kepatuhan bencana ekstrim / multi-datacenter | Multi-Region Active-Passive (hanya bila RTO/RPO membenarkan biaya) |

---

