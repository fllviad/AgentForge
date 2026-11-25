<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK H — IDENTITY, AUTHENTICATION (ARGON2ID RFC 9106), SESSIONS & MULTI-TENANCY

## H.1 Authentication vs authorization
Authentication memvalidasi identitas subjek. Authorization memvalidasi hak akses subjek terhadap resource/operasi. Keduanya **MUST** diverifikasi di sisi server pada setiap interaksi terlindungi.

## H.2 Password and account security (NIST SP 800-63B & RFC 9106)
- DILARANG menyimpan plaintext password.
- Wajib menggunakan algoritma hashing khusus password berbasis memori: **Argon2id** (rekomendasi utama OWASP/RFC 9106) dengan parameter minimal m=65536 (64 MiB), t=3, p=4. Bila Argon2id tidak tersedia, gunakan **bcrypt** dengan cost factor minimal 12, atau **PBKDF2-HMAC-SHA256** (minimal 600.000 iterasi).
- DILARANG membuat algoritma kriptografi sendiri.
- Kebijakan password modern: prioritaskan panjang password (minimal 8–15 karakter), hindari aturan karakter kaku, hindari reset password periodik paksa tanpa indikasi kebocoran, dan periksa terhadap database credential bocor via k-anonymity API.
- **Koreksi ver.claude (NIST SP 800-63B-4, final Agustus 2025):** rentang "8–15" di atas kini dipertegas:
  - Password sebagai **satu-satunya** faktor login: **minimal 15 karakter (WAJIB)**.
  - Password yang dipakai **bersama MFA**: minimal 8 karakter.
  - Izinkan panjang minimal **64 karakter**, semua karakter ASCII cetak, spasi, dan Unicode; jangan memotong password diam-diam.
  - Wajib cek terhadap daftar password umum/bocor; DILARANG aturan komposisi ("wajib huruf besar + simbol"), pertanyaan keamanan, dan rotasi berkala tanpa bukti kebocoran.
  - Untuk akun admin/keuangan/HR: sediakan opsi MFA tahan phishing (passkey/FIDO2/WebAuthn).
- **Catatan parameter hashing (ver.claude):** parameter Argon2id m=64 MiB, t=3, p=4 di atas adalah opsi kedua RFC 9106 dan tetap benar. Bila server sempit memori, batas bawah OWASP Password Storage Cheat Sheet adalah m=19 MiB, t=2, p=1; jangan di bawah itu. **bcrypt hanya memproses 72 byte pertama** password: bila memakai bcrypt dan mengizinkan password panjang, tolak password >72 byte atau beralih ke Argon2id (jangan pre-hash tanpa encoding yang benar).
- Proteksi brute-force dengan rate limiting ketat, progressive delays, dan CAPTCHA manusia bila diperlukan.

## H.3 Sessions and tokens
- Untuk aplikasi web berbasis browser, prioritaskan server-side sessions dengan cookie bertanda `HttpOnly`, `Secure`, `SameSite=Lax` (atau `Strict`), serta rotasi session ID saat login.
- DILARANG menyimpan sensitive token di `localStorage` atau `sessionStorage` karena rentan dicuri lewat serangan XSS.
- Jika menggunakan JWT untuk mobile/API stateless: gunakan access token berumur pendek (5–15 menit) dan refresh token berumur panjang yang dapat dicabut (*revocable*). Verifikasi signature, issuer (`iss`), audience (`aud`), dan expiration (`exp`). Tolak algoritma `"none"`.
  - *Tambahan ver.claude:* tetapkan **allowlist algoritma di sisi server** (mis. hanya `EdDSA` atau `RS256`), jangan percaya nilai `alg` dari header token (mencegah serangan pertukaran RS256→HS256). Validasi `kid` terhadap daftar kunci yang dikenal, jangan dipakai sebagai path berkas/URL. Rotasi refresh token setiap dipakai dan deteksi pemakaian ulang (tanda token dicuri → cabut seluruh keluarga token).
- **Logout & pencabutan:** logout menghapus sesi di server, bukan hanya cookie di klien. Perubahan password/peran mencabut seluruh sesi aktif akun tersebut.
- Sediakan Multi-Factor Authentication (MFA) via TOTP atau FIDO2/WebAuthn Passkeys untuk akun dengan hak akses istimewa.

## H.4 Multi-tenancy & Tenant isolation
Pada sistem SaaS multi-tenant, isolasi tenant wajib dijamin di seluruh layer:
- Filter seluruh query database dengan `tenant_id` (manfaatkan PostgreSQL Row-Level Security / RLS untuk proteksi tingkat database).
- Isolasi file storage (prefix path per tenant), cache keys (`tenant:{id}:key`), dan background jobs.
- Wajib menyertakan automated test case yang menguji penolakan akses lintas-tenant (*cross-tenant leakage test*).

---

