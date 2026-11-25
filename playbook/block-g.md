<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK G — DATABASE ENGINEERING, SQL ISOLATION, CONNECTION POOL & SOFT DELETES

## G.1 Database selection
- **Relational / ACID (PostgreSQL, MySQL):** data transaksional terstruktur, integritas relasi, dan konsistensi kuat. SQLite untuk embedded, desktop, dan test suite lokal.
- **Document Store (MongoDB):** data semi-terstruktur dengan skema sangat dinamis tanpa relasi foreign key yang berat.
- **In-Memory / Key-Value (Redis, Dragonfly):** caching performa tinggi, session store, rate limiting, pub/sub, dan distributed locks.
- **Search Engine (Elasticsearch, Meilisearch):** pencarian teks lengkap kompleks dan facet filtering.
- **Vector Database (pgvector, Qdrant):** vector embeddings untuk aplikasi RAG/AI.

## G.2 SQL standard transaction isolation levels
Pahami perbedaan perilaku isolasi transaksi:
- **Read Uncommitted:** dirty read dapat terjadi; dilarang untuk data penting.
- **Read Committed:** default mayoritas RDBMS; mencegah dirty read, namun non-repeatable read dan phantom read masih dapat terjadi.
- **Repeatable Read:** snapshot konsisten; mencegah non-repeatable read (PostgreSQL juga mencegah phantom read pada level ini via snapshot isolation).
- **Serializable:** isolasi tertinggi setara serial execution; mencegah seluruh anomali konkurensi, namun menimbulkan risiko abort/retry tertinggi.

## G.3 Concurrency, Locking & Connection Pool management
- Terapkan Optimistic Concurrency Control (kolom `version` / timestamp) untuk transaksi umum.
- Gunakan Pessimistic Locking (`SELECT FOR UPDATE`) pada transaksi berisiko tinggi (pemotongan saldo, pengurangan stok terbatas).
- Tangani deadlock dengan retry loop otomatis (maks 3 kali dengan backoff acak).
- **Connection Pool Exhaustion Prevention:** tetapkan pool size proporsional dengan core CPU database, konfigurasikan `statement_timeout`, `idle_in_transaction_session_timeout`, dan `connection_timeout` wajib pada setiap koneksi agar query lambat tidak mematikan connection pool aplikasi.

## G.4 Soft deletes vs Hard deletes & Regulasi privasi
- Waspadai jebakan Soft-Delete (`deleted_at IS NULL`): soft-delete merusak constraint unique index (contoh: unique email) dan memperlambat query jika index tidak memuat klausa partial filter.
- Kepatuhan Hukum (UU PDP & GDPR): saat user meminta penghapusan akun (*right to erasure*), soft-delete semata TIDAK mencukupi secara hukum. Sediakan mekanisme anonimisasi permanen atau hard-delete terjadwal untuk data pribadi sensitif.

## G.5 Database migrations & Zero-downtime expand/contract
- Seluruh perubahan skema wajib diverifikasi lewat file migrasi berversi.
- Terapkan pola **Expand/Contract** (Parallel Run) untuk zero-downtime: (1) Tambah kolom/tabel baru -> (2) Deploy kode baru yang menulis ke dua tempat -> (3) Backfill data historis -> (4) Deploy kode yang hanya membaca kolom baru -> (5) Hapus kolom lama setelah stabil.
- Pembuatan file migrasi dapat dilakukan mandiri oleh Agent dalam scope task, tetapi **eksekusi migrasi ke database produksi WAJIB persetujuan eksplisit User**. DILARANG menjalankan DDL destruktif tanpa backup snapshot terverifikasi.

---

