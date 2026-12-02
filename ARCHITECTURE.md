# ARCHITECTURE.md (Technical Architecture Document)

Dokumen ini mencatat kondisi arsitektur teknis sistem yang **sebenarnya dan terverifikasi dari kode**, bukan sekadar rencana atau asumsi. Dokumen ini menjadi peta fondasi bagi AI Agent dan pengembang dalam memahami susunan teknologi, struktur data, integrasi, dan postur keamanan sistem.

---

### Prinsip Utama & Aturan Pengisian:
- **Berbasis Fakta Kode (Evidence-Based)**: Dokumentasikan apa yang benar-benar ada di dalam kode sumber, berkas konfigurasi, dan skrip migrasi. Jika suatu fitur atau arsitektur masih berupa rencana, tandai secara eksplisit sebagai `[PLANNED]`; bila belum diputuskan, tandai `[OPEN]` dan catat di bagian 6. Bagian yang memang tidak berlaku diisi "Tidak berlaku: <alasan>"; jangan dikosongkan.
- **Status Verifikasi Terstandarisasi**:
  - `[IMPLEMENTED]`: Sudah diterapkan dan terbukti dengan berkas/kode aktual.
  - `[PARTIAL]`: Sudah diterapkan sebagian (cantumkan bagian yang belum selesai).
  - `[PLANNED]`: Disetujui dalam rencana teknis, namun belum diimplementasikan.
  - `[NOT IMPLEMENTED]`: Dibutuhkan, tetapi belum ada di kode dan belum dijadwalkan.
  - `[NOT APPLICABLE]`: Tidak relevan atau sengaja tidak digunakan dalam arsitektur produk ini.
  - `[NOT VERIFIED]`: Belum diperiksa atau belum dapat dipastikan kebenarannya.
  - `[OPEN]`: Belum diputuskan; wajib dicatat di bagian 6 (Pertanyaan & Keputusan Teknis Tertunda).
- **Perlindungan Rahasia (Zero Secret Exposure)**: **Dilarang keras mencatat nilai kunci API, kata sandi, token akses, atau webhook secret** di dalam dokumen ini. Cukup catat nama variabel lingkungannya (misal: `DATABASE_URL`, `STRIPE_SECRET_KEY`).
- **Katalog Referensi vs Kebijakan**: Rekomendasi teknologi di `RESOURCES.md` bersifat katalog referensi, bukan kewajiban mutlak. Pemilihan teknologi harus mengikuti kebutuhan produk di `PRD.md` dan keputusan pengguna/stakeholder.

---

## 1. TECH STACK

Daftar komponen teknologi yang benar-benar digunakan dalam proyek beserta status penerapannya:

| Komponen Arsitektur | Teknologi Terpilih | Versi (Bila Terverifikasi) | Status Implementasi | Catatan / Alasan Pemilihan |
|---|---|---|:---:|---|
| **Frontend Framework** | *[Misal: React / Next.js / Vue / HTML polos]* | *[Misal: v15.x]* | `[NOT VERIFIED]` | *[Render sisi klien/server, UI dinamis]* |
| **Styling & UI Library** | *[Misal: Tailwind CSS / CSS Modules]* | *[Misal: v4.x]* | `[NOT VERIFIED]` | *[Konsistensi token dari DESIGN_SYSTEM.md]* |
| **Backend / API Engine** | *[Misal: Node.js / FastAPI / Go / Hono]* | *[Versi]* | `[NOT VERIFIED]` | *[Penanganan logika bisnis & API routes]* |
| **Database Utama** | *[Misal: PostgreSQL / SQLite / Supabase]* | *[Versi]* | `[NOT VERIFIED]` | *[Penyimpanan data relasional berindeks]* |
| **ORM / Query Builder** | *[Misal: Prisma / Drizzle / Kysely / SQL murni]* | *[Versi]* | `[NOT VERIFIED]` | *[Pengelolaan skema & migrasi terstruktur]* |
| **Hosting & Deployment** | *[Misal: Vercel / Cloudflare / VPS Ubuntu]* | `-` | `[PLANNED]` | *[Infrastruktur peladen & penyajian aplikasi]* |
| **Reverse Proxy / Edge** | *[Misal: Nginx / Cloudflare Edge]* | `-` | `[PLANNED]` | *[Terminasi SSL, kompresi, proteksi awal]* |

*(Catatan: Jangan mengarang nomor versi atau menambahkan teknologi yang tidak ditemukan dalam berkas paket dependensi seperti `package.json`, `requirements.txt`, atau `go.mod`).*

---

## 2. DATA MODELS (SCHEMA)

Konvensi, kamus data, invarian, dan kebijakan hapus dicatat lengkap di `docs/DATABASE.md` (playbook Block AQ); bagian ini hanya ringkasan entitas utama.

Gambaran struktural entitas data utama yang tersimpan di dalam sistem.  
*(Ringkas tabel-tabel utama yang penting untuk memahami arsitektur; skema lengkap tetap merujuk pada berkas migrasi database aktual).*

### Struktur Entitas Pokok:
- **Users**:
  - Kolom Kunci: `id (PK, UUID)`, `email (Unique)`, `password_hash`, `role (enum: admin, user)`, `created_at`
  - Relasi: Memiliki banyak (*one-to-many*) entitas data terkait.
- **[Entitas Inti Produk, misal: Notes / Tasks / Orders]**:
  - Kolom Kunci: `id (PK)`, `user_id (FK -> Users.id)`, `title`, `content / status`, `updated_at`
  - Relasi: Merujuk ke `Users.id` dengan aturan penghapusan bertingkat (*cascade* atau *restrict*).
- **[Entitas Pendukung]**:
  - Kolom Kunci: `...`

### Aturan Perubahan Skema Database:
1. **Wajib Menggunakan Migrasi**: Seluruh perubahan skema (penambahan tabel, pengubahan kolom, atau pembuatan indeks) **wajib dicatat melalui berkas migrasi resmi**, bukan diubah secara langsung di konsol database.
2. **Kewenangan Eksekusi Migrasi (Keputusan 012)**: AI Agent diperbolehkan menganalisis skema dan menyusun berkas skrip migrasi secara mandiri, namun **eksekusi perintah migrasi terhadap database langsung wajib memerlukan persetujuan eksplisit dari pengguna**.
3. **Pencadangan Wajib (Backup First)**: Sebelum mengeksekusi migrasi yang berpotensi merusak data (*destructive change* seperti *drop column*), cadangan data (backup) harus dipastikan telah dibuat.

---

## 3. SYSTEM FLOW / PIPELINE

Aliran data sistem dari awal permintaan (*request*) masuk hingga data disimpan dan respons dikembalikan kepada pengguna:

```text
[Klien / Browser] ──── HTTP Request ────► [Reverse Proxy / CDN]
                                                  │
                                          Validasi Header & SSL
                                                  │
                                                  ▼
[Database / Storage] ◄── Kueri / Simpan ── [Backend Server]
                                                  │
                                          (Bila butuh proses berat)
                                                  │
                                                  ▼
                                       [Background Job Worker]
```

### Tahapan Pemrosesan Utama:
1. **Penerimaan Permintaan**: Klien mengirimkan request (HTTP/HTTPS) ke rute API tertentu.
2. **Penyaringan & Autentikasi**: Middleware server memverifikasi token sesi/JWT dan memeriksa hak akses pengguna terhadap data yang diminta.
3. **Validasi Masukan**: Sistem memvalidasi struktur data (*payload*) menggunakan skema ketat (misal: Zod, Pydantic) sebelum data disentuh oleh logika bisnis.
4. **Eksekusi Logika Bisnis & Penyimpanan**: Server memproses data dan mengeksekusi kueri transaksi ke database.
5. **Respons Klien**: Sistem mengembalikan status HTTP yang sesuai (200 OK, 201 Created, 400 Bad Request, 403 Forbidden, 500 Server Error) beserta format payload terstandarisasi.

### Pemrosesan Latar Belakang & Tugas Terjadwal (Background Jobs & Cron):
*(Catatan Arsitektur: Istilah "Worker" di bagian ini merujuk pada **proses komputasi teknis aplikasi** (misal: antrean Redis/BullMQ atau background processor), BUKAN peran Worker AI Agent pada alur orkestrator).*

- **Background Worker**: *[Deskripsikan jika ada proses asinkron yang membutuhkan waktu lama, misal: pengiriman email massal atau kompresi gambar]*.
- **Pekerjaan Terjadwal (Cron Job)**:
  - *Jadwal Eksekusi*: *[Misal: Setiap hari pukul 02:00 UTC]*
  - *Fungsi*: *[Misal: Sinkronisasi data eksternal atau pembersihan sesi kadaluwarsa]*
  - *Estimasi Beban / Biaya API*: *[Catat jika proses cron memanggil API luar berbayar; jangan mengarang angka]*

---

## 4. THIRD-PARTY INTEGRATIONS

Inventaris seluruh layanan eksternal atau API pihak ketiga yang terhubung dengan sistem. Seluruh integrasi eksternal tunduk pada protokol izin akses data (Keputusan 013).

| Nama Layanan / Vendor | Peruntukan & Komponen Pemanggil | Status Integrasi | Model Biaya & Kuota (Bila Diketahui) | Data Sensitif yang Dikirim / Diakses | Nama Variabel Lingkungan (.env) |
|---|---|:---:|---|---|---|
| *[Misal: Stripe / Midtrans]* | *[Pembayaran tagihan via Backend API]* | `[PLANNED]` | *[Biaya per transaksi; rate limit 100 req/min]* | *[ID Tagihan, Nominal, Email Pelanggan]* | `PAYMENT_API_KEY`, `WEBHOOK_SECRET` |
| *[Misal: Resend / SendGrid]* | *[Pengiriman email transaksional]* | `[NOT VERIFIED]` | *[Kuota gratis 3000 email/bulan]* | *[Alamat email tujuan, Nama]* | `EMAIL_API_KEY` |
| *[Misal: OpenAI / Claude API]* | *[Pemrosesan inferensi AI di Backend]* | `[PLANNED]` | *[Biaya per 1M token]* | *[Konteks teks dokumen yang diproses]* | `AI_SERVICE_API_KEY` |

### Protokol Akses Layanan Luar (Keputusan 013):
1. **Persetujuan Pengguna**: Sebelum menghubungkan sistem atau mengirim data ke layanan eksternal baru, AI Agent wajib menjelaskan nama layanan, tujuan, rincian data yang ditransmisikan, serta potensi dampak biaya dan privasi. Persetujuan satu layanan tidak berlaku otomatis untuk layanan lain.
2. **Kerahasiaan Mutlak**: Nilai kredensial API Key hanya disimpan di berkas `.env` lokal pengguna atau manajer rahasia peladen awan; dilarang keras dicatat di dalam dokumen ini.

---

## 5. KEAMANAN & KETAHANAN SISTEM (Security & Resilience Checklist)

Pemeriksaan postur keamanan berbasis bukti aktual di dalam kode sumber.  
*(Gunakan label status: `[IMPLEMENTED]`, `[PARTIAL]`, `[PLANNED]`, `[NOT IMPLEMENTED]`, `[NOT APPLICABLE]`, `[NOT VERIFIED]`, atau `[OPEN]`. Isi tabel di bawah hanya CONTOH; label `[IMPLEMENTED]` hanya boleh dipakai bila buktinya ada di repositori).*

| Fokus Pemeriksaan Keamanan | Status | Bukti Implementasi / Lokasi Berkas | Catatan Teknis & Mitigasi Risiko |
|---|:---:|---|---|
| **1. Autentikasi & Verifikasi Kepemilikan Data** | `[NOT VERIFIED]` | *[Misal: middleware/auth.ts]* | Pemeriksaan hak milik data wajib dilakukan di server (mencegah celah IDOR). |
| **2. Pembatasan Laju (Rate Limiting)** | `[NOT VERIFIED]` | *[Misal: middleware/rateLimit.ts]* | Membatasi percobaan login per IP dan pembatasan kueri per pengguna pada endpoint berat. |
| **3. Validasi Input & Sanitasi Skema** | `[NOT VERIFIED]` | *[Misal: schemas/noteSchema.ts]* | Menggunakan validasi skema ketat; menolak kolom masukan liar (*anti-mass-assignment*). |
| **4. Tata Kelola Rahasia (.env Management)** | `[NOT VERIFIED]` | `.gitignore`, `.env.example` | Berkas `.env` dipastikan masuk `.gitignore`; template variabel tersedia tanpa membocorkan nilai. |
| **5. Verifikasi Webhook & Idempotency** | `[NOT APPLICABLE]` | *[Misal: api/webhooks/route.ts]* | Tanda tangan kriptografi webhook diverifikasi; transaksi menggunakan ID idempotensi unik. |
| **6. Validasi Transaksi Keuangan di Sisi Server** | `[NOT APPLICABLE]` | *[Lokasi kode]* | Nilai nominal pembayaran dihitung dan diverifikasi di server, bukan mempercayai input klien. |
| **7. HTTPS & Security Headers** | `[PLANNED]` | *[Konfigurasi proxy / edge]* | Header proteksi aktif (`HSTS`, `CSP`, `X-Content-Type-Options`, `X-Frame-Options`). |
| **8. Strategi Cadangan (Backup) & Pemulihan** | `[PLANNED]` | *[Skrip / Jadwal database]* | Jadwal snapshot otomatis. *(Memiliki backup tidak sama dengan proses pemulihan yang teruji).* |
| **9. Proteksi DDoS, Bot, & Terminasi Edge** | `[PLANNED]` | *[Cloudflare / WAF]* | Penyaringan lalu lintas botnet dan serangan DDoS di lapisan terluar jaringan. |

---

### Protokol Penanganan Insiden Keamanan (Security Incident Response):
Apabila di tengah pengembangan ditemukan kerentanan kritis, kebocoran kredensial, atau aktivitas mencurigakan, AI Agent dan pengembang wajib mengikuti protokol 5 tahap berurutan:
1. **Contain (Isolasi)**: Hentikan proses milik agen sendiri yang sedang mengekspos risiko. Mencabut/merotasi kunci, mematikan server, atau membatasi akses jaringan BUKAN tindakan mandiri; ajukan sebagai usulan di tahap Remediate.
2. **Protect (Lindungi)**: Hanya tindakan lokal yang tidak merusak dan bisa dibatalkan (mis. memastikan berkas rahasia masuk `.gitignore`, tidak meng-commit/push berkas terdampak). Backup darurat atau menghentikan layanan publik wajib persetujuan pengguna.
3. **Analyze (Analisis)**: Telusuri akar masalah kerentanan, data apa saja yang sempat terpapar, dan riwayat perubahannya.
4. **Report (Laporkan)**: Laporkan temuan objektif kepada pengguna secara transparan tanpa menyembunyikan risiko.
5. **Remediate with Approval (Perbaikan Berizin)**: Ajukan rencana perbaikan dan jalankan remediasi hanya setelah mendapatkan persetujuan pengguna. Rotasi/pencabutan kunci dilakukan pengguna atau atas instruksi eksplisitnya.

---

## 6. PERTANYAAN & KEPUTUSAN TEKNIS TERTUNDA (OPEN)

Catat di sini keputusan teknis yang belum diambil (bagian yang ditandai `[OPEN]` di atas), jangan menebak. Bila semua sudah diputuskan, tulis "Tidak ada pertanyaan terbuka per <tanggal>".

| No | Pertanyaan / Keputusan Tertunda | Opsi & Rekomendasi | Dampak Jika Ditunda | Status |
|---|---|---|---|---|
| 1 | *[Misal: Hosting di VPS atau layanan terkelola?]* | *[Opsi A/B + rekomendasi]* | *[Misal: jadwal deploy belum pasti]* | `[OPEN]` |

---

## 7. DECISION LOG (ADR) — Keputusan Teknis & Trade-off

Catatan keputusan teknis penting beserta alasannya (*Architecture Decision Record*). Termasuk jalan pintas yang sengaja diambil: konsekuensinya dicatat di sini, sedangkan pekerjaan perbaikannya dicatat sebagai task `[DEBT]` di `docs/TASKS.md` bagian "TECH DEBT". Keputusan yang sudah lewat tidak dihapus; bila diganti, tandai statusnya "Digantikan oleh ADR-xxx". Bila belum ada, tulis "Belum ada keputusan teknis tercatat per <tanggal>".

| ID | Tanggal | Keputusan | Alasan & Alternatif yang Ditolak | Konsekuensi / Tech Debt yang Diterima | Task Terkait | Status |
|---|---|---|---|---|---|---|
| ADR-001 | *[YYYY-MM-DD]* | *[Misal: Pakai PostgreSQL]* | *[Misal: butuh relasi kuat; MongoDB ditolak karena ...]* | *[Misal: perlu migrasi terkelola]* | *[Misal: T101]* | `[FINAL]` / `[USUL]` |
| ADR-002 | *[YYYY-MM-DD]* | *[Misal: Validasi input modul X sementara hanya di sisi klien]* | *[Misal: kejar demo; validasi server ditunda]* | *[Misal: utang teknis — wajib ditambah validasi server]* | *[Misal: D001]* | `[FINAL]` |
