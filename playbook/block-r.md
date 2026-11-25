<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK R — DEPLOYMENT STRATEGIES & ZERO-DOWNTIME EXPAND/CONTRACT MIGRATION

## R.1 Deployment strategies
- **Rolling Deployment:** instance diperbarui bertahap; hemat resource, versi lama dan baru berjalan bersamaan sementara.
- **Blue-Green Deployment:** environment baru (Green) identik dengan yang berjalan (Blue); switch traffic instan via load balancer setelah lolos smoke test; rollback seketika dengan mengalihkan kembali traffic ke Blue.
- **Canary Release:** mengarahkan sebagian kecil traffic pengguna (misal 5%) ke versi baru untuk memantau error rate dan latency sebelum rilis penuh.

## R.2 Pre-deployment verification checklist
- [ ] Commit SHA lolos seluruh pipeline CI.
- [ ] Seluruh environment variables baru telah dikonfigurasi di production secret manager.
- [ ] Database migration telah diuji dry-run dan siap backward-compatible.
- [ ] Backup snapshot data produksi terbaru telah berhasil dibuat.
- [ ] Maintenance window disetujui Project Owner.
- [ ] Rencana rollback telah disiapkan dan dipahami.

## R.3 Checklist peluncuran situs, SEO, dan GEO (BARU 24 Nov 2026)
*Dipindah dari `RESOURCES.md` BLOK D (1, 1.1) dan BLOK B 3, digabung dengan unggahan (IG #5, #22, #34, #41, #44, #146, #164). Butir UI ada di D.7.3, butir keamanan di I.7. Alat SEO ada di katalog `RESOURCES.md` BLOK D.*

### R.3.1 Terindeks
1. `robots.txt` benar; `sitemap.xml` (dinamis bila konten berubah) dan dikirim ke Google Search Console; domain terverifikasi di Search Console.
2. Tidak ada `noindex` sisa staging di halaman publik; canonical di setiap rute; HTTPS dengan pengalihan dari HTTP.
3. URL pendek, deskriptif, ramah manusia; internal link antar halaman; breadcrumbs; broken link (404) diperiksa berkala.

### R.3.2 Isi halaman
4. Meta title unik di bawah 60 karakter; meta description 120 sampai 155 karakter; satu H1 per halaman; hierarki heading tanpa lompatan.
5. Alt text di gambar konten; gambar WebP/AVIF terkompresi (di atas 200 KB diperiksa); Open Graph 1200x630 per halaman.
6. Schema JSON-LD (Organization, LocalBusiness, Product, Article sesuai jenis situs). Uji dulu di Google Rich Results Test (tab Code, tempel JSON-LD, perbaiki error dan warning sampai bersih). Lolos tes TIDAK menjamin Google menampilkan hasil kaya.
7. Core Web Vitals: LCP di bawah 2,5 detik, CLS di bawah 0,1, INP di bawah 200 ms; tampilan mobile-friendly.

### R.3.3 Bisnis lokal dan GEO
8. Google Business Profile untuk bisnis lokal: lengkapi foto, jam buka, dan deskripsi; posting rutin; minta ulasan dengan QR; balas ulasan (B2-#64).
9. GEO (agar bisnis disebut oleh asisten AI): informasi bisnis konsisten di situs, profil bisnis, dan direktori; halaman yang menjawab pertanyaan pelanggan secara jelas; ulasan nyata; `llms.txt` ringkas bila ingin mudah dibaca agen AI. Uji dengan bertanya ke beberapa asisten AI dalam mode tanpa login.

### R.3.4 Operasional saat tayang
10. Formulir divalidasi dan dilindungi spam (Turnstile/hCaptcha); event konversi (kirim form, klik CTA) dilacak; analitik terpasang dan terbukti mengirim data.
11. Backup otomatis berjalan; halaman legal tersedia; kontak nyata.

### R.3.5 Lima prompt pra-rilis (#44)
1. **Audit**: "Audit situs [repo/URL] terhadap checklist peluncuran. Tiap butir: ada, sebagian, atau tidak ada. Urutkan yang hilang menurut dampaknya pada kepercayaan pengunjung pertama. Jangan perbaiki apa pun dulu."
2. **SEO**: judul unik di bawah 60 karakter, deskripsi 120 sampai 155, Open Graph dengan gambar, set favicon, `robots.txt`, `sitemap.xml`; daftar setiap berkas yang diubah.
3. **Halaman legal**: draf kebijakan privasi, syarat, dan banner cookie sesuai data yang dikumpulkan; daftar setiap klausul yang ditebak untuk ditinjau ahli hukum (lihat juga V untuk UU PDP).
4. **Mobile** pada lebar 390 px: perbaiki scroll horizontal, teks di bawah 16 px, target sentuh di bawah 44 px; CTA bawah lengket hanya di mobile; laporan per halaman.
5. **Tinjauan akhir**: 404, halaman terima kasih, state loading/error formulir, alt text, kompresi gambar, CTA di atas lipatan, analitik aktif, kontak nyata; lalu "apa yang masih akan kamu perbaiki bila ini situsmu".
Jalankan prompt audit lebih dulu. Semua tetap tunduk gerbang ACC dan bukti (`AGENTS.md`).

---

