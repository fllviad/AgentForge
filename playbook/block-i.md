<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK I — CYBERSECURITY, OWASP TOP 10 2025, AEAD CRYPTO & WORKLOAD OIDC

## I.1 Security by design and by default
Keamanan dianalisis sejak awal SDLC. Setiap fitur mengevaluasi: data sensitif yang dikelola, batas kepercayaan, aktor potensial, abuse cases, failure behavior, dan audit logging.

## I.2 Threat modeling (STRIDE)
Evaluasi ancaman menggunakan STRIDE: Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege. Dokumentasikan mitigasi dan sisa risiko (*residual risk*) di `SECURITY.md` atau `THREAT_MODEL.md`.

## I.3 OWASP Top 10:2025 (Baseline Awareness)
Kategori resmi OWASP Top 10:2025:
- **A01:2025 Broken Access Control:** termasuk IDOR, isolasi tenant gagal, dan SSRF yang diserap ke kategori ini.
- **A02:2025 Security Misconfiguration:** default credentials, debugging aktif, header keamanan hilang.
- **A03:2025 Software Supply Chain Failures:** dependensi rentan, paket berbahaya, integritas CI/CD.
- **A04:2025 Cryptographic Failures:** cipher usang, transmisi plaintext, kebocoran key.
- **A05:2025 Injection:** SQL, NoSQL, OS Command, Template, LDAP injection.
- **A06:2025 Insecure Design:** arsitektur tanpa threat modeling, kekurangan kontrol bisnis.
- **A07:2025 Authentication Failures:** brute force, session fixation, credential stuffing.
- **A08:2025 Software or Data Integrity Failures:** deserialisasi tidak aman, update tanpa verifikasi signature.
- **A09:2025 Logging & Alerting Failures:** insiden tidak terdeteksi, ketiadaan audit trail.
- **A10:2025 Mishandling of Exceptional Conditions:** kebocoran stack trace, crash membuka akses.
*Catatan verifikasi:* Untuk verifikasi mendalam, gunakan standar **OWASP ASVS 5.0.0 (May 2025)**.

*Tambahan ver.claude:* untuk fitur LLM di dalam produk gunakan **OWASP Top 10 for LLM Applications 2025** (Block Y). Untuk agent yang bertindak (termasuk agent coding yang mengerjakan repositori ini) gunakan **OWASP Top 10 for Agentic Applications 2026** (Block AK). Ketiga daftar saling melengkapi, bukan saling menggantikan.

## I.4 File upload & Decompression bomb protection
- Validasi MIME type dan Magic Bytes (file signature) di server; jangan percaya ekstensi file client.
- Generate nama file acak (UUID); simpan di luar executable web root (gunakan object storage S3/GCS/R2).
- Proteksi **Decompression Bombs (Zip Bombs):** batasi rasio ekspansi dan batas ukuran total ekstraksi sebelum mengekstraksi file arsip.
- Sanitasi file SVG jika diizinkan; file SVG dapat mengandung tag `<script>` yang memicu Stored XSS.

## I.5 Secrets management & Workload identity (OIDC)
- DILARANG menyimpan secrets, API keys, password, token JWT, private keys, atau credentials database di source code, Git commit history, Dockerfile, docker image layers, file konfigurasi frontend, atau dokumentasi.
- Gunakan dedicated secret manager atau environment variable injection aman. File `.env` lokal wajib masuk `.gitignore`.
- **Workload Identity Federation (OIDC):** pada CI/CD runners (GitHub Actions, GitLab CI), utamakan otentikasi ke cloud provider menggunakan OpenID Connect (OIDC) ephemeral tokens, bukan menyimpan static long-lived credentials (AWS_ACCESS_KEY_ID / GCP JSON Key) di repository secrets.
- Bila secret terindikasi pernah terekspos: **segera revoke dan rotate credential tersebut**; menghapus commit Git tidak menjamin keamanan.
  - *Catatan selaras AgentForge:* yang mencabut/merotasi adalah User atau atas instruksi eksplisit User (`AGENTS.md` 19D). Agent menahan diri (Contain → Protect → Analyze → Report) lalu mengusulkan remediasi.
- **Pemindaian rahasia berlapis (BARU ver.claude):**
  1. *Sebelum commit:* git hook `pre-commit` memindai berkas yang di-stage (nama berkas terlarang + pola isi seperti private key, token GitHub `ghp_`/`github_pat_`, AWS `AKIA`, Slack `xox`, URL webhook, DSN berpassword). AgentForge menyediakan `tools/git-hooks/pre-commit` tanpa dependensi.
  2. *Sebelum push:* gerbang push butir 4 menjalankan pemindai yang sama atas diff `default...sprint`.
  3. *Di remote:* aktifkan secret scanning + push protection milik forge (GitHub/GitLab) bila tersedia.
  4. *Periodik:* pindai seluruh riwayat Git (mis. `gitleaks detect` atau `trufflehog git`) di Sprint Hardening; pemasangan alat pihak ketiga tunduk pada `AGENTS.md` 14B.
- **Rahasia di keluaran agent:** nilai rahasia tidak boleh muncul di prompt, log percakapan, atau memori agent, karena teks itu terkirim ke penyedia model. Jalur memutar (`cat .env`, `printenv`, `base64`, skrip yang mencetak variabel lingkungan) sama terlarangnya dengan membaca langsung (`AGENTS.md` 19C butir 8).

## I.6 Cryptography engineering & AEAD standards
- Gunakan library teruji dan aktif dipelihara (Libsodium, Web Crypto API, native runtime crypto). DILARANG menulis algoritma kriptografi sendiri.
- Gunakan CSPRNG untuk token acak, password reset key, session ID, dan IV/salt.
- **Enkripsi Simetris (Data at Rest):** wajib menggunakan Authenticated Encryption with Associated Data (**AEAD**), seperti **AES-256-GCM** atau **ChaCha20-Poly1305**. DILARANG menggunakan mode ECB atau mode CBC tanpa enkripsi otentikasi (HMAC) terpisah.
- **Enkripsi Asimetris & Signature:** gunakan Ed25519 (EdDSA) untuk signature, X25519 untuk key exchange, atau RSA minimal 3072-bit (disarankan 4096-bit).
- Kesiapan Post-Quantum Cryptography (PQC / NIST FIPS 203, 204, 205) untuk data bernilai tinggi dengan retensi jangka panjang.
- **Enkripsi Transit:** tegakkan TLS 1.3 (atau minimal TLS 1.2) dengan forward secrecy (ECDHE); nonaktifkan protokol usang (SSLv3, TLS 1.0, TLS 1.1).

## I.7 Checklist keamanan sebelum rilis (gabungan, BARU 24 Nov 2026)
*Dipindah dari `RESOURCES.md` BLOK C (2, 3, 3.1, 3.2, 4, 5, 6, 7) dan digabung dengan unggahan komunitas (IG #6, #14, #21, #28, #50, #80, #128, #129, #141, #149). Butir yang sama dari beberapa daftar digabung jadi satu. Alat pemindainya ada di I.11. Checklist ini melengkapi, tidak menggantikan, OWASP di I.3 dan F.2.*

### I.7.1 Rahasia dan konfigurasi
1. Kunci API dan secret hanya di server. Tidak ada secret di bundle frontend, termasuk lewat prefiks `NEXT_PUBLIC_` / `VITE_` (uji cepat: buka DevTools, cari `sk_`, `key`, `secret` di sumber halaman).
2. `.env` ada di `.gitignore` dan tidak pernah ter-commit; kode memakai NAMA variabel (`process.env.X`), bukan isinya.
3. Tidak ada kredensial hardcoded; riwayat Git dipindai untuk rahasia lama. Bot memindai setiap commit publik dalam hitungan menit; kunci yang pernah bocor (ter-commit, tertempel di chat agen, atau tersimpan di log sesi agen seperti `~/.claude/projects`) wajib di-revoke dan diganti oleh User. Menghapus chat atau commit TIDAK cukup. Agen tidak merotasi kunci sendiri.
4. Mode debug mati di produksi; source map tidak dipublikasikan; password bawaan diganti semua.
5. Error ke pengguna tidak membocorkan stack trace, query, atau path (pola kelas error terpusat seperti `HttpError(status, kode, pesan aman)` yang dipetakan satu handler; detail hanya ke log).

### I.7.2 Input dan output
6. Validasi tipe, panjang, dan format di server dengan skema whitelist (Zod/Pydantic); payload JSON divalidasi ketat.
7. Cegah mass assignment: jangan mengoper `request.body` utuh ke update DB; field seperti `role`, `balance`, `is_admin` tidak bisa diisi klien.
8. Query berparameter / ORM (anti SQL injection); output di-encode (anti XSS); CSP aktif.
9. Respons API disaring: tidak mengirim hash password, token internal, atau kolom sensitif.
10. Cegah SSRF pada pemanggilan URL eksternal dan path traversal pada nama berkas.
10a. Cegah eksekusi kode dari input (RCE, sejak 1.5.0): tidak ada `eval`/`exec`/`Function()` atau template yang dirakit dari input; perintah shell dipanggil dengan daftar argumen terpisah tanpa shell (`subprocess.run([...])`, `execFile`), bukan string gabungan; deserialisasi data tak tepercaya hanya format data (JSON), bukan `pickle`/`yaml.load` tanpa safe loader/serialisasi objek. Rujuk I.3 A05 dan A08.
10b. Fitur AI di produk: masukan pengguna dan dokumen tidak tepercaya diperlakukan sebagai data (prompt injection), dan alat/izin model dibatasi minimum dengan konfirmasi manusia untuk aksi berisiko. Aturannya di modul `fitur-ai-dalam-produk.md` 49 B.1-B.3 dan Y.1-Y.2; butir ini hanya pengingat di checklist.

### I.7.3 Autentikasi dan sesi
11. Status login diverifikasi di server pada semua rute privat; identitas diambil dari sesi/token server, BUKAN dari `userId` di body. Sebaiknya bawaan TERTUTUP: middleware autentikasi berlaku global dan rute publik dikecualikan satu per satu (didata di #27), sehingga rute baru tidak lupa dilindungi.
12. Password di-hash Argon2id (atau bcrypt); pesan gagal login netral (tidak membedakan email tidak ada vs password salah).
13. Cookie sesi `HttpOnly`, `Secure`, `SameSite=Lax/Strict`; logout mematikan sesi di server, bukan sekadar menghapus cookie.
14. Token reset password sekali pakai dan cepat kedaluwarsa.
14a. Tautan atau kode verifikasi email sekali pakai, kedaluwarsa, bisa dikirim ulang dengan batas laju; yang boleh dilakukan akun belum terverifikasi ditulis di APP_FLOW.
14b. Daftar, verifikasi, lupa sandi, dan hapus akun dicoba di staging sampai selesai dengan kotak masuk sungguhan.
15. Endpoint admin dilindungi faktor kedua atau pembatasan IP.
16. Login di bawah serangan bot (#6): rate limit per IP dan per akun, penundaan bertahap, CAPTCHA/Turnstile setelah beberapa gagal, kunci sementara, dan peringatan ke pemilik akun; jangan sampai penguncian bisa dipakai untuk mengunci akun orang lain secara massal.

### I.7.4 Otorisasi dan akses data
17. Setiap query data dibatasi kepemilikan (filter user/tenant) dan peran (RBAC) di server.
18. Uji IDOR: login sebagai A, ganti ID di URL/payload ke milik B; harus 403/404. Jadikan tes otomatis (tes negatif "Pengguna B membaca/mengubah data A").
19. Row Level Security aktif di SEMUA tabel yang diakses langsung dari klien (Supabase/Firebase), lengkap dengan policy "hanya baca data sendiri".
20. Database tidak terbuka ke internet; akun DB memakai hak minimum.
20a. Object storage (bucket S3/R2/GCS/Supabase Storage, sejak 1.5.0) privat secara bawaan: tidak ada izin baca/daftar publik kecuali folder aset publik yang disengaja; berkas pengguna diakses lewat server yang memeriksa otorisasi atau URL bertanda tangan berumur pendek; nama objek tidak bisa ditebak. Periksa dari luar: daftar isi bucket dan URL objek tanpa tanda tangan harus ditolak.

### I.7.5 Unggah berkas
21. Batasi MIME dan ukuran; nama berkas diacak ulang oleh server; konten dipindai; batas ukuran request juga di reverse proxy (`client_max_body_size`).

### I.7.6 API, web, dan pembayaran
22. Rate limit di API publik, login/registrasi, dan terpisah per pengguna untuk endpoint yang memanggil layanan berbayar (LLM, SMS, scraping).
23. CORS hanya domain resmi; CSRF pada form yang mengubah state; header keamanan lengkap: HSTS, CSP (termasuk `frame-ancestors` anti clickjacking), `X-Frame-Options`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`. Periksa dengan pemindai header URL live.
24. Webhook masuk diverifikasi tanda tangannya; status pembayaran dikonfirmasi langsung ke gateway, bukan dari browser.
25. Harga dan total dihitung server dari ID di database; webhook pembayaran mencocokkan nominal dan mata uang dengan tagihan.
26. Kunci idempotensi pada transaksi dan webhook untuk mencegah tagihan ganda akibat retry.
27. Semua endpoint publik didata beserta hak aksesnya.

### I.7.7 Operasional
28. Log bersih dari rahasia dan data pribadi; aksi sensitif (ubah peran, transfer saldo, ubah konfigurasi) tercatat di audit log.
29. Audit dependensi berkala (`npm audit`, `pip-audit`, Dependabot) dan pemindai dependensi di CI pada setiap PR.
30. Error tracking aktif sejak hari pertama (tahu ada checkout gagal jam 2 pagi tanpa menunggu laporan pengguna).
30a. Aplikasi yang mengirim email: SPF, DKIM, dan DMARC terpasang di domain pengirim, lalu kirim ke Gmail dan pastikan ketiganya PASS di "Show original" dan tidak masuk spam. DMARC boleh mulai `p=none`. DNS diubah User.
31. Backup diuji dengan restore drill (W).
32. WAF/CDN di depan origin bila terpapar publik.
33. Uji keamanan di staging yang setara produksi.

### I.7.8 Tabel evaluasi posisi keamanan proyek
| No | Bidang | Status (Ada / Sebagian / Belum) | Bukti fisik |
|---|---|---|---|
| 1 | Autentikasi dan sesi | | middleware sesi server |
| 2 | Otorisasi dan multi-tenancy | | filter kepemilikan di query |
| 3 | Rate limiting | | konfigurasi limiter login dan API |
| 4 | Validasi input (skema ketat) | | skema Zod/Pydantic per endpoint |
| 5 | Output encoding dan CSP | | header CSP, sanitasi output |
| 6 | HTTPS dan HSTS | | konfigurasi TLS, header HSTS |
| 7 | Manajemen dan rotasi secret | | isolasi `.env`, panduan rotasi |
| 8 | Hak minimum DB dan cloud | | role akun DB |
| 9 | Kunci idempotensi | | penanganan request ganda di pembayaran |
| 10 | Audit logging | | log transaksi dan aksi admin |
| 11 | Pemindaian dependensi | | hasil `npm audit` / `pip-audit` |
| 12 | Kebersihan error | | respons 500 tanpa stack trace |
| 13 | Object storage privat | | kebijakan bucket, uji akses tanpa tanda tangan ditolak |
| 14 | Fitur AI: prompt injection dan izin alat | | daftar alat model + konfirmasi manusia (modul 49) |

## I.8 Tujuh celah khas aplikasi buatan AI
1. Rahasia di bundle browser. Perbaikan: pindahkan panggilan pihak ketiga ke backend.
2. Otorisasi lemah di rute ubah/hapus (memercayai `userId` dari body). Perbaikan: identitas dari sesi server.
3. BaaS tanpa RLS. Perbaikan: RLS ketat di setiap tabel.
4. Mass assignment. Perbaikan: skema whitelist.
5. Harga dihitung di klien. Perbaikan: hitung di server dari harga resmi.
6. Tanpa rate limit (brute force, tagihan LLM membengkak). Perbaikan: limit per IP dan per akun.
7. Klaim "sudah aman" tanpa tes. Perbaikan: tes negatif B mengakses data A harus 403.

## I.9 Urutan uji keamanan dan prompt audit
1. **Audit statis baca-saja**: prompt audit + SAST (Semgrep) + skill audit baca-saja. Prompt audit pra-rilis: agen berperan sebagai Application Security Engineer, memeriksa login, otorisasi, kebocoran secret, injection, rate limit, dan dependensi; setiap temuan wajib berisi severity, berkas dan baris, cara eksploitasi, dan kode perbaikan.
2. **Threat modeling** bila arsitektur baru atau berubah (I.2): skill threat modeling baca-saja yang menelusuri bukti di kode boleh dipakai sebagai pembantu, hasilnya dicatat di `ARCHITECTURE.md`.
3. **TDD keamanan**: tulis tes negatif yang membuktikan celah (merah), perbaikan terkecil, tes hijau.
4. **Pemindaian otomatis**: dependensi, secret di riwayat Git, header HTTP URL live.
5. **Uji serang di sandbox**: alat pentest/bug bounty AI HANYA pada aplikasi milik sendiri atau berizin tertulis, di sandbox dengan data dummy, tanpa kredensial asli, ACC User per run (`AGENTS.md` 19B).
6. **Staging**: verifikasi reverse proxy, HTTPS, rate limit, header.

## I.10 Istilah keamanan ringkas
XSS (skrip disusupkan ke browser pengguna lain), SQL injection, CSRF (memanfaatkan sesi login korban), SSRF (memakai server untuk request ke jaringan internal), IDOR (akses objek orang lain dengan mengganti ID), CORS (aturan domain yang boleh mengakses API), CSP (header pembatas sumber skrip). Lapisan pertahanan organisasi (#149): antivirus (mengenali berkas jahat yang sudah dikenal), EDR (mengawasi perilaku di perangkat), SIEM (mengumpulkan log semua alat ke satu tempat), SOAR (otomasi respons: isolasi laptop, blokir IP, reset password), threat intelligence (info serangan baru), simulasi phishing, dan BAS (breach and attack simulation: uji pertahanan secara berkala). Untuk proyek kecil cukup tahu urutannya; yang wajib tetap I.7.

## I.11 Alat keamanan opsional (BARU 1.5.0)
*Dipindah dari `RESOURCES.md` BLOK C saat pemilahan 1.5.0. Yang WAJIB hanya yang ada di `ESSENTIAL_STACK.md` (daftar dan cara pasang di sana, mis. gitleaks untuk semua proyek). Sisanya pilihan: pemasangan mengikuti audit `AGENTS.md` 14B dan ACC User.*

| Alat | URL | Guna | Syarat |
|---|---|---|---|
| Trail of Bits Skills | https://github.com/trailofbits/skills | Skill audit kode dan threat modeling | Pilih skill yang perlu |
| Grim Prompter | https://github.com/jmanico/grim-prompter | Threat modeling baca-saja dengan bukti nomor baris (MIT) | Saat arsitektur berubah (I.2); hasil dicatat di `ARCHITECTURE.md` |
| CC Safety Net | https://github.com/kenryu42/cc-safety-net | Menahan perintah terminal destruktif | Tumpang tindih pagar kit; hook = ACC + uji urutan hook (modul 48) |
| Reticle | https://github.com/reticlehq/reticle | Menjalankan aplikasi lokal lalu melaporkan lulus/gagal | Kode belum diaudit |
| foxguard | `npx foxguard@<versi> .` | Pemindai keamanan Rust, 200+ aturan | Belum diverifikasi; versi dipatok |
| Codex Security CLI | https://github.com/openai/codex-security | Cari dan perbaiki celah, bisa di CI | Mengirim potongan kode ke OpenAI: layanan eksternal, ACC |
| Cybersecurity Skills (mukul975) | https://github.com/mukul975/Anthropic-Cybersecurity-Skills | 817 skill komunitas (Apache-2.0), BUKAN resmi Anthropic; sebagian teknik serang (IG27-9) | Ambil satu-dua yang defensif, jangan semua |
| Trivy (Aqua) | https://github.com/aquasecurity/trivy | Pindai image container, dependensi, konfigurasi, dan SBOM (Apache-2.0) | Rilisnya pernah disusupi (19 sampai 23 Mar 2026, GHSA-69fq-xp46-6x23: 0.69.4 sampai 0.69.6 dan hampir semua tag `trivy-action`). Patok versi di luar itu, GitHub Action dipatok ke SHA komit penuh (IG27-19) |
| CrowdSec | https://github.com/crowdsecurity/crowdsec | Blokir IP penyerang dan WAF di VPS (MIT); pilihan di atas fail2ban | Perubahan server = ACC; pastikan IP sendiri tidak ikut terblokir (IG27-15) |
| Wazuh | https://github.com/wazuh/wazuh | SIEM/XDR untuk banyak server | Terlalu berat untuk satu VPS aplikasi kecil (IG27-15) |
| securityheaders.com, DeploySafe | https://securityheaders.com, https://deploysafe.io | Cek header dan celah umum dari luar | Hanya situs sendiri; tidak menggantikan I.7 |
| Strix | https://github.com/usestrix/strix | Pentest AI aktif; wajib bersyarat sebelum deploy (`ESSENTIAL_STACK.md`) | [BAHAYA] lihat di bawah |
| Agentic Bug Hunter, Claude-BugHunter | https://github.com/awarexone/Agentic-Bug-Hunter, https://github.com/elementalsouls/Claude-BugHunter | Bug bounty/red team; pembanding saja | [BAHAYA] mode otomatis dan password spray; klaim `/scope` tidak terbukti; data bisa terkirim ke penyedia AI luar |
| ARTEX | https://github.com/BaaRai/ARTEX | Pentest AI di server sendiri, bukti bisa diputar ulang (AGPL-3.0, proyek baru Okt 2026) | [BAHAYA] lihat di bawah; bisa memakai Ollama lokal agar data tidak ke penyedia AI luar. Kode belum diaudit (IG27-22) |

**[BAHAYA] Alat serang aktif** (Strix, Agentic Bug Hunter, Claude-BugHunter, ARTEX): hanya di sandbox terisolasi dengan data dummy dan tanpa kredensial asli, hanya untuk aplikasi milik sendiri atau berizin tertulis, jaringan keluar dibatasi, ACC User per run (`AGENTS.md` 19B). Tidak pernah di lingkungan yang terhubung ke produksi. Menguji milik orang lain tanpa izin adalah tindak pidana.

Audit AI tidak menangkap semua celah logika; review manual dan tes negatif (I.9 butir 3) tetap wajib.

---

