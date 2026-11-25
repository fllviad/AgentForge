<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK J — NETWORKING, RESILIENCE, TIMEOUTS & ZERO TRUST

## J.1 Core concepts
TCP vs UDP, DNS (records, TTL, proteksi DNS Rebinding), HTTP/1.1, HTTP/2, HTTP/3 (QUIC), Reverse Proxy (Nginx, Caddy, Traefik, Cloudflare), Network Segmentation (VPC, private subnet tanpa public IP, public subnet load balancer, NAT Gateway).

## J.2 Resilience & Timeout engineering
- DILARANG melakukan network call tanpa menetapkan batas waktu (*timeout*). Setiap HTTP request, database query, atau gRPC call WAJIB memiliki connection timeout (maks 2–5s) dan read/write timeout (maks 10–30s).
- Terapkan bounded retries dengan Exponential Backoff dan Jitter untuk mencegah Thundering Herd Problem.
- Pasang Circuit Breaker untuk memutus sementara pemanggilan ke layanan eksternal yang sedang mengalami degradasi/down.

## J.3 Zero Trust & Egress filtering
- Jangan pernah menganggap jaringan internal otomatis tepercaya (*Never trust, always verify*).
- Terapkan Mutual TLS (mTLS) untuk komunikasi antar microservices kritis.
- Batasi egress traffic (outbound connection) hanya ke domain atau IP yang diizinkan untuk mencegah botnet C2 atau data exfiltration.

## J.4 Rate limit, kuota, throttling, DDoS, dan load balancer (BARU 24 Nov 2026)
*Dipindah dari `RESOURCES.md` BLOK C 5 dan digabung dengan unggahan (IG #39, #75).*
1. **Bedakan tiga hal**: rate limit = batas request per satuan waktu (mis. 60/menit, jawab 429); kuota = jatah total per periode (mis. 1.000 panggilan LLM/bulan per paket); throttling = memperlambat, bukan menolak.
2. **Algoritma** (B2-#81): fixed window (hitung per jendela waktu tetap; sederhana tetapi ada lonjakan di batas jendela), sliding window (jendela bergulir, lebih halus), token bucket (izinkan ledakan kecil, isi ulang konstan), leaky bucket (keluarkan request dengan laju tetap, kelebihan antre). Bisa dipasang di klien, API gateway, load balancer, atau backend; untuk banyak instance simpan penghitung di penyimpanan bersama (mis. Redis) per kunci (user/API key). Multi-tenant: bucket terpisah per tenant agar satu pelanggan rakus tidak mengganggu yang lain (fair sharing).
3. **Jebakan biaya serverless**: endpoint publik tanpa limit yang memanggil LLM atau layanan berbayar bisa menghabiskan tagihan dalam semalam. Pasang limit per akun + plafon biaya + alarm anggaran di penyedia.
4. **Pertahanan DDoS berlapis**: saring di edge (CDN/WAF membuang botnet sebelum origin), tantang trafik mencurigakan (Turnstile/CAPTCHA), bagi beban (load balancer ke beberapa node), dan origin tidak terekspos langsung (IP origin dirahasiakan, hanya menerima dari CDN).
5. **Load balancer**: membagi request ke beberapa server sehat (health check). Butuh aplikasi stateless atau sesi di penyimpanan bersama. Jangan dipasang sebelum satu server terbukti tidak cukup (AI.4).

---

