<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK L — DISTRIBUTED SYSTEMS, CONCURRENCY, SAGAS & TRANSACTIONAL OUTBOX

## L.1 Distributed principles
- CAP Theorem (Consistency vs Availability saat Network Partition). Eventual consistency harus diakomodasi dalam desain UI dan proses bisnis.
- Jaringan tidak pernah 100% andal, latensi tidak pernah nol, dan bandwidth tidak pernah tak terbatas (*Fallacies of Distributed Computing*).

## L.2 Data consistency patterns
- **Transactional Outbox Pattern:** untuk mencegah inkonsistensi dual-write (menulis ke database dan mem-publish event ke broker secara bersamaan), simpan event ke dalam tabel outbox di database yang sama dalam satu transaksi database atomik, lalu gunakan background relay process (CDC atau poller) untuk mem-publish ke message broker.
- **Saga Pattern:** gunakan saga compensation transaction untuk mengelola transaksi bisnis lintas-layanan yang tidak dapat menggunakan transaksi ACID database tunggal.
- **Distributed Locks & Fencing Tokens:** gunakan distributed lock (Redis Redlock atau etcd) secara hati-hati. Wajib menggunakan **Fencing Token** (nomor versi inkremental yang divalidasi oleh storage) untuk mencegah proses lambat yang bangun setelah lock timeout merusak data proses lain.

## L.3 Istilah sistem ringkas (BARU 24 Nov 2026)
*Dipindah dari `RESOURCES.md` BLOK G dan BLOK D 4, ditambah daftar #91 (rate limiting, caching, load balancing, reverse proxy, API gateway, CI/CD, Docker, Kubernetes, idempotency, N+1, CORS, deadlock dan race condition). Definisi lengkap di `GLOSSARY.md`.*

**1. Database & Kinerja Data**
- **Database Indexing**: Struktur data pendukung (B-Tree/Hash) pada kolom tabel untuk mempercepat waktu pencarian data.
- **N+1 Query Problem**: Mode kegagalan di mana 1 query dijalankan untuk mengambil daftar induk, diikuti N query terpisah untuk setiap item detail. *Solusi: Eager loading / JOIN.*
- **Connection Pooling**: Mempertahankan sekumpulan koneksi database aktif untuk digunakan kembali tanpa overhead pembukaan koneksi baru setiap request.
- **Database Migration**: Skrip versioning skema database yang dapat dieksekusi maju (*up*) atau mundur (*down*) secara terkelola.
- **Optimistic vs Pessimistic Locking**: Pendekatan deteksi tabrakan saat penyimpanan data (optimistic) vs penguncian baris data sejak dibaca (pessimistic).
- **Idempotency**: Jaminan bahwa pengiriman request yang sama berulang kali menghasilkan status akhir sistem yang sama tanpa efek samping ganda.

**2. Antrean & Komunikasi Terdistribusi**
- **Webhook**: Mekanisme komunikasi asinkron satu arah di mana sistem pengirim otomatis mengirim payload HTTP POST ke URL target saat suatu peristiwa terjadi.
- **WebSocket**: Protokol komunikasi dua arah (*full-duplex*) berlatensi rendah yang menjaga koneksi TCP tetap terbuka antara client dan server.
- **Server-Sent Events (SSE)**: Aliran data satu arah dari server ke browser melalui koneksi HTTP standar (sangat cocok untuk streaming respons AI/LLM).
- **Message Queue**: Penampung antrean pesan asinkron yang memisahkan pengirim tugas dan pemroses (*worker*) untuk menjaga ketahanan sistem saat lonjakan beban.

**3. Keandalan & Observabilitas Sistem**
- **Memory Leak**: Kegagalan sistem melepas alokasi memori yang sudah tidak digunakan, mengakibatkan konsumsi RAM membengkak hingga server crash.
- **Observability (Log, Metrik, Jejak)**: Kemampuan memahami perilaku internal sistem dari data output eksternal (*structured logs, runtime metrics, distributed tracing*).
- **Graceful Shutdown**: Prosedur penutupan aplikasi di mana server menyelesaikan request yang sedang berjalan sebelum proses benar-benar dihentikan.
- **Tail Latency (P99 Latency)**: Waktu respons untuk 1% pengguna yang mengalami pengalaman terlambat; indikator kritis kesehatan sistem terdistribusi.

**4. Jaringan & Protokol**
- **DNS**: Sistem penamaan domain yang memetakan nama domain ramah manusia ke alamat IP server.
- **TCP vs UDP**: Protokol berorientasi koneksi yang menjamin urutan data (TCP untuk web/API) vs protokol cepat tanpa jaminan pengiriman (UDP untuk streaming/game).
- **HTTP/2 & HTTP/3**: Protokol web modern yang mendukung multiplexing request dalam satu koneksi TCP/QUIC untuk performa aset yang jauh lebih cepat.
- **API Versioning**: Strategi penamaan endpoint (mis. `/api/v1/`, `/api/v2/`) untuk menjaga kompatibilitas mundur saat kontrak API diperbarui.

**Server dan deploy**
- **Reverse Proxy**: Server pintu depan (Nginx/Caddy) yang menerima request publik, menangani SSL, rate limiting, dan meneruskan traffic ke aplikasi internal.
- **Idempotency**: Jaminan bahwa pengiriman request yang sama berulang kali menghasilkan efek samping yang sama seperti pengiriman sekali. Sangat krusial pada transaksi pembayaran dan webhook.
- **Health Check (Liveness & Readiness)**: Pemeriksaan otomatis untuk memastikan apakah aplikasi masih hidup dan siap menerima traffic.
- **Docker**: Pembungkusan aplikasi beserta seluruh dependensinya dalam container portabel yang berjalan identik di berbagai lingkungan.
- **CI/CD**: Otomasi pipeline pengujian kode dan rilis deployment setiap ada perubahan baru.
- **Feature Flag**: Saklar kode untuk mengaktifkan/menonaktifkan fitur secara dinamis tanpa perlu deploy ulang.
- **Rollback**: Prosedur cepat mengembalikan versi aplikasi ke rilis sebelumnya saat terjadi kegagalan produksi.
- **Caching**: menyimpan hasil yang sering diminta agar tidak dihitung ulang; butuh aturan kedaluwarsa (lihat AH.3).
- **API gateway**: pintu masuk tunggal untuk banyak layanan (autentikasi, rate limit, routing).
- **Kubernetes**: orkestrasi banyak container di banyak server; jarang perlu di skala awal (AI.4).
- **Deadlock dan race condition**: dua proses saling menunggu kunci (deadlock) atau hasil bergantung pada urutan waktu yang tidak pasti (race); dicegah dengan urutan penguncian konsisten, transaksi, dan kendala unik di DB (G.3).

## L.4 Katalog stack dan layanan (BARU 1.5.0)
*Dipindah dari `RESOURCES.md` BLOK D dan E saat pemilahan 1.5.0. Menu untuk proyek baru, bukan kewajiban; proyek berjalan memakai stack yang ada, dan mengganti stack inti butuh ACC (`AGENTS.md` 11). Pilihan dicatat di `ARCHITECTURE.md` sebagai ADR. Harga, kuota gratis, dan lisensi berubah: cek situs resmi. Layanan yang menyimpan data pengguna tunduk UU PDP (V).*

| Kebutuhan | Pilihan awal | Alternatif dan catatan |
|---|---|---|
| Bahasa dan runtime | TypeScript (Node/Bun) atau Python (FastAPI) | Laravel |
| Frontend | Next.js, Vite (React), Astro untuk situs konten | TanStack Start (rute dan data bertipe dari ujung ke ujung); Tailwind CSS + shadcn/ui; Turborepo bila monorepo |
| Aplikasi HP | Expo (React Native), Flutter | Satu kode untuk Android dan iOS. Cek dulu apakah PWA cukup (modul 50) |
| Coba aplikasi iPhone tanpa Mac | xtool (https://github.com/xtool-org/xtool, MIT) | Bangun dan pasang aplikasi SwiftPM dari Linux atau Windows (WSL). Butuh unduhan Xcode dan Apple ID; pakai Apple ID khusus uji. Dengan akun gratis aplikasi harus dipasang ulang tiap 7 hari (kata unggahan). Bukan jalur rilis App Store yang sudah terbukti (IG27-7) |
| Database | PostgreSQL (self-host, Supabase, Neon) | Turso dan Cloudflare D1 (SQLite), Convex, Firebase, MongoDB. Akses dari klien WAJIB RLS (I.7) |
| Autentikasi | Better Auth, Auth.js, Supabase Auth | Clerk |
| Background job | Trigger.dev, Inngest | Redis untuk cache dan antrean |
| Penyimpanan berkas | Cloudflare R2, AWS S3 | Privat secara bawaan (I.7 butir 20a) |
| Hosting | Vercel, Netlify, Railway, atau VPS + Docker Compose | Vercel Hobby hanya nonkomersial; GitHub Pages bukan untuk SaaS; serverless: pasang batas biaya (J.4). Panel VPS: lihat AI.4 |
| Pembayaran lokal | Midtrans, Xendit, DOKU, Mayar | Verifikasi webhook dan idempotensi (E.4, I.7) |
| Pembayaran internasional | Stripe, Polar, PayPal | Ketersediaan Stripe untuk entitas Indonesia: cek situs resmi |
| Email | Resend (transaksional), Loops (pemasaran), Mailketing (lokal) | Uji pengiriman OTP sebelum rilis |
| Domain dan DNS | Cloudflare, Namecheap, Spaceship | DNS di luar penyedia server (modul 50 C.2 butir 7) |
| Analitik | Plausible, PostHog | |
| Log dan galat | Sentry, GlitchTip (self-host), Axiom | Samarkan data pribadi sebelum dikirim |
| Uptime dan server | Uptime Kuma (https://github.com/louislam/uptime-kuma, MIT), Beszel (https://github.com/henrygd/beszel, MIT) | Dijalankan DI LUAR server yang dipantau (S). Beszel: pengganti ringan Prometheus + Grafana untuk CPU, RAM, disk, dan Docker. Hub (port 8090) hanya lewat HTTPS atau jaringan privat; lewat internet pakai mode WebSocket; port agent 45876 hanya dibuka untuk hub; token universal dimatikan sesudah server terdaftar (IG27-11) |
| Otomasi | n8n (https://github.com/n8n-io/n8n), Windmill | n8n berlisensi fair-code: cek sebelum dijual sebagai jasa |
| Chatbot dan layanan pelanggan | Flowise (https://github.com/FlowiseAI/Flowise), Chatwoot (https://github.com/chatwoot/chatwoot) | Chatwoot punya bagian berlisensi enterprise |
| Suara ke teks, model lokal | Whisper (https://github.com/openai/whisper), Ollama (https://ollama.com) | Data tidak keluar dari mesin; butuh RAM/GPU |
| Riset untuk agen | Exa, Perplexity | Berbayar per panggilan (`AGENTS.md` 17) |
| Tanya jawab dokumen (RAG) | Pencarian teks penuh PostgreSQL dulu (AI.4) | RAG-Anything (https://github.com/HKUDS/RAG-Anything, MIT) bila PDF berisi tabel, rumus, dan gambar; model bahasa, gambar, dan embedding disediakan sendiri, jadi ada biaya dan isi dokumen terkirim ke penyedianya (IG27-10) |
| Jadwal temu | Bangun sendiri: pilih tanggal dan jam, cegah jadwal ganda di database | Cal.diy (https://github.com/calcom/cal.diy, MIT) hanya untuk pemakaian pribadi, bukan produksi (saran pembuatnya sendiri); Cal.com berbayar, butuh ACC (IG27-15) |
| Sandbox kode agen | Daytona | |

---

