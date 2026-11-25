<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK F — API ENGINEERING, SSE STREAMING & OWASP API TOP 10 2023

## F.1 API styles & Modern protocols
Pilih protokol sesuai beban kerja:
- **RESTful HTTP/JSON:** standar umum CRUD dan integrasi publik (OpenAPI v3.1).
- **Server-Sent Events (SSE):** protokol unidirectional standar untuk streaming data real-time dan token streaming pada antarmuka LLM/AI. Wajib digunakan dibanding polling untuk streaming teks AI.
- **GraphQL:** untuk client yang membutuhkan agregasi multi-resource fleksibel dalam satu round-trip.
- **gRPC / Protocol Buffers:** komunikasi berlatensi rendah antar internal services dengan binary payload dan strong typing.
- **WebSocket:** komunikasi bidirectional penuh (full-duplex) real-time (chat, multi-user canvas).
- **Webhooks & AsyncAPI:** notifikasi asinkron event-driven antar sistem pihak ketiga dengan dokumentasi AsyncAPI.

## F.2 API security (OWASP API Security Top 10 2023)
- Validasi otorisasi di tingkat objek (cegah BOLA/IDOR) dan fungsi (cegah BFLA).
- Batasi properti data yang diekspos/diubah (cegah BOPLA dan mass assignment).
- Terapkan rate limits dan resource quotas berbasis IP/User/API Key.
- **SSRF Defense:** batasi request keluar; blokir resolved IP internal (`127.0.0.1`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.169.254` cloud metadata, serta IPv6 `::1`), dan cegah DNS Rebinding.
  - *Tambahan ver.claude:* blokir juga `0.0.0.0/8`, `100.64.0.0/10` (CGNAT), seluruh `169.254.0.0/16`, IPv6 ULA `fc00::/7`, link-local `fe80::/10`, dan alamat IPv4-mapped `::ffff:0:0/96` (sering dipakai untuk mengakali filter IPv4).
  - Validasi dilakukan **setelah resolusi DNS** dan **diulang pada setiap redirect**; matikan auto-follow redirect di HTTP client atau validasi ulang tiap lompatan. Hubungkan socket ke IP yang sudah divalidasi (bukan resolve ulang) untuk menutup DNS rebinding.
  - Utamakan allowlist domain tujuan daripada blocklist IP bila daftar tujuan bisa diketahui.
- Validasi Webhooks Masuk: verifikasi signature payload (HMAC-SHA256) dan timestamp header (toleransi maks 5 menit) untuk mencegah Replay Attacks.
  - *Tambahan ver.claude:* bandingkan signature dengan fungsi waktu-konstan (`hmac.compare_digest`, `crypto.timingSafeEqual`), hitung HMAC atas **raw body** sebelum di-parse JSON, dan simpan ID event yang sudah diproses (idempotensi) karena provider pembayaran mengirim ulang webhook.

## F.3 Proteksi sisi peramban untuk API & web (BARU ver.claude)
v3.5 menyebut CSP dan SRI di Block D, tetapi belum mengatur CSRF, CORS, dan header keamanan secara eksplisit.
- **CSRF:** `SameSite=Lax` saja tidak cukup untuk semua kasus (mis. endpoint mutasi via GET, subdomain yang dikuasai pihak lain). Untuk aplikasi berbasis cookie: semua mutasi wajib POST/PUT/PATCH/DELETE, ditambah token CSRF (synchronizer token atau double-submit yang ditandatangani) atau verifikasi header `Origin`/`Sec-Fetch-Site`.
- **CORS:** DILARANG `Access-Control-Allow-Origin: *` bersama `Allow-Credentials: true`, dan DILARANG memantulkan header `Origin` apa adanya. Pakai allowlist origin persis. Perubahan CORS = risiko HIGH (`AGENTS.md` bagian 7).
- **Header keamanan minimum (produksi):** `Strict-Transport-Security` (max-age ≥ 1 tahun, setelah HTTPS stabil), `Content-Security-Policy` (nonce/hash, tanpa `unsafe-inline` untuk script), `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `frame-ancestors` di CSP (pengganti `X-Frame-Options`), dan `Permissions-Policy` yang mematikan fitur yang tidak dipakai.
- **Rate limit & ukuran:** batasi ukuran body, jumlah field multipart, kedalaman JSON, dan kompleksitas query GraphQL (depth/cost limit) untuk mencegah DoS murah.

---

