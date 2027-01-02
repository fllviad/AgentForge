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
*Dipindah dari `RESOURCES.md` BLOK D (1, 1.1) dan BLOK B 3, digabung dengan unggahan (IG #5, #22, #34, #41, #44, #146, #164). Butir UI ada di D.7.3, butir keamanan di I.7. Alat SEO ada di R.3.7.*

### R.3.1 Terindeks
1. `robots.txt` benar; `sitemap.xml` (dinamis bila konten berubah) dan dikirim ke Google Search Console; domain terverifikasi di Search Console.
2. Tidak ada `noindex` sisa staging di halaman publik; canonical di setiap rute; HTTPS dengan pengalihan dari HTTP.
3. URL pendek, deskriptif, ramah manusia; internal link antar halaman; breadcrumbs; broken link (404) diperiksa berkala.

### R.3.2 Isi halaman
4. Meta title unik, sekitar 60 karakter; meta description sekitar 120 sampai 155 karakter (heuristik agar tidak terpotong; Google tidak menetapkan batas resmi, dicek 17 Des 2026); satu H1 per halaman; hierarki heading tanpa lompatan.
5. Alt text di gambar konten; gambar WebP/AVIF terkompresi (di atas 200 KB diperiksa); Open Graph 1200x630 per halaman.
6. Schema JSON-LD (Organization, LocalBusiness, Product, Article sesuai jenis situs). Uji dulu di Google Rich Results Test (tab Code, tempel JSON-LD, perbaiki error dan warning sampai bersih). Lolos tes TIDAK menjamin Google menampilkan hasil kaya.
7. Core Web Vitals: LCP di bawah 2,5 detik, CLS di bawah 0,1, INP di bawah 200 ms; tampilan mobile-friendly. Setelah tayang, pantau data lapangan (laporan Core Web Vitals di Search Console), bukan hanya uji lab.

### R.3.3 Bisnis lokal dan GEO
8. Google Business Profile untuk bisnis lokal: lengkapi foto, jam buka, dan deskripsi; posting rutin; minta ulasan dengan QR; balas ulasan (B2-#64).
9. GEO atau AEO (agar bisnis disebut oleh asisten AI; diperbarui 1.8.0, dicek ke panduan Google 29 Des 2026):
    - Informasi bisnis konsisten di situs, profil bisnis, dan direktori; ulasan nyata. Ulasan atau sebutan palsu dilarang (`AGENTS.md` 22B).
    - Halaman menjawab satu pertanyaan pelanggan, dengan jawabannya di kalimat pertama. Tulis pengalaman langsung, bukan rangkuman umum;
      harga dan perbandingan ditulis di halaman bila memang ada.
    - Tidak perlu untuk Google: `llms.txt`, schema khusus AI, atau memecah halaman menjadi potongan kecil. `llms.txt` hanya berguna untuk
      dokumentasi yang dibaca agen coding.
    - Uji sebulan sekali: tanyakan usaha sejenis ke beberapa asisten AI tanpa login, lalu catat siapa yang disebut. Lihat juga kunjungan
      dari asisten AI (mis. `chatgpt.com`) di analitik.

### R.3.4 Operasional saat tayang
10. Formulir divalidasi dan dilindungi spam (Turnstile/hCaptcha); event konversi (kirim form, klik CTA) dilacak; analitik terpasang dan terbukti mengirim data.
11. Backup otomatis berjalan; halaman legal tersedia; kontak nyata.

### R.3.5 Lima prompt pra-rilis (#44)
1. **Audit**: "Audit situs [repo/URL] terhadap checklist peluncuran. Tiap butir: ada, sebagian, atau tidak ada. Urutkan yang hilang menurut dampaknya pada kepercayaan pengunjung pertama. Jangan perbaiki apa pun dulu."
2. **SEO**: judul unik sekitar 60 karakter, deskripsi sekitar 120 sampai 155 (heuristik), Open Graph dengan gambar, set favicon, `robots.txt`, `sitemap.xml`; daftar setiap berkas yang diubah.
3. **Halaman legal**: draf kebijakan privasi, syarat, banner cookie sesuai data yang dikumpulkan, dan kebijakan pengembalian dana/pembatalan bila menjual produk atau langganan; daftar setiap klausul yang ditebak untuk ditinjau ahli hukum (lihat juga V untuk UU PDP).
4. **Mobile** pada lebar 390 px: perbaiki scroll horizontal, teks di bawah 16 px, target sentuh di bawah 44 px; CTA bawah lengket hanya di mobile; laporan per halaman.
5. **Tinjauan akhir**: 404, halaman terima kasih, state loading/error formulir, alt text, kompresi gambar, CTA di atas lipatan, analitik aktif, kontak nyata; lalu "apa yang masih akan kamu perbaiki bila ini situsmu".
Jalankan prompt audit lebih dulu. Semua tetap tunduk gerbang ACC dan bukti (`AGENTS.md`).


### R.3.6 Gerbang, kepemilikan, dan perpindahan (BARU 1.5.0, fakta dicek ke Google Search Central 17 Des 2026)
12. Gerbang: web publik tidak Go Live sebelum R.3.1-R.3.4 selesai (modul `sprint-dan-siklus-task.md` Hardening E).
13. Properti Search Console dimiliki akun BISNIS (pemilik aplikasi), developer ditambahkan sebagai pengguna; bukan
    akun pribadi developer yang bisa pergi. Verifikasi domain lewat DNS TXT dikerjakan User (blok "UNTUK USER").
14. Halaman publik terbaca tanpa JavaScript (SSR, SSG, atau prerender); halaman yang hanya dirender di browser
    berisiko tidak terindeks atau terindeks kosong.
15. Pindah domain atau struktur URL: redirect permanen sisi server (301/308) dari SETIAP URL lama ke URL baru, tanpa
    rantai redirect, dipertahankan minimal 1 tahun; pindah domain/subdomain juga lewat "Change of Address tool" di
    Search Console (tidak untuk HTTP ke HTTPS atau www). Panduan resmi: "How to move a site".
16. Multi-bahasa: `hreflang` di setiap versi halaman, menyebut dirinya sendiri dan semua versi lain, plus `x-default`.
17. Crawler AI di `robots.txt` adalah keputusan sadar User, dicatat di dokumen proyek. Token per tujuan (berubah;
    cek dokumentasi resmi penyedia sebelum menulis): pelatihan model (GPTBot, ClaudeBot, Google-Extended), mesin
    pencari AI (OAI-SearchBot, Claude-SearchBot, PerplexityBot), permintaan pengguna (ChatGPT-User, Claude-User).
    Memblokir crawler pencari AI menyembunyikan situs dari jawaban asisten itu (bertentangan dengan GEO R.3.3).
    `Google-Extended` tidak memengaruhi Google Search.
18. Jawaban AI di Google Search diatur di Search Console, Settings, "Search generative AI", bukan di `robots.txt`. Bawaannya ikut;
    mematikannya menghilangkan situs dari AI Overviews dan AI Mode. Cek saat Go Live, lalu pantau "Generative AI performance report"
    (dicek 29 Des 2026; nama menu bisa berubah).

**SEO adalah putaran, bukan sekali jalan (IG27-23)**: audit, riset kata yang dipakai orang, pilih yang dikerjakan duluan, buat konten dan beresi teknis, ukur, lalu audit lagi. Halaman menang karena menjawab pertanyaan, bukan karena kata kuncinya diulang.

### R.3.7 Alat SEO (BARU 1.5.0, dipindah dari `RESOURCES.md` BLOK D)
- Resmi Google: Search Console (https://search.google.com/search-console), Rich Results Test untuk JSON-LD (https://search.google.com/test/rich-results), PageSpeed Insights untuk Core Web Vitals (https://pagespeed.web.dev), Business Profile untuk bisnis lokal (https://business.google.com).
- Opsional, dipasang lewat ACC (`AGENTS.md` 14B): Claude SEO (https://github.com/AgriciDaniel/claude-seo, skill dan subagen audit SEO), OpenSEO (https://github.com/every-app/open-seo, MIT; datanya dari DataForSEO, berbayar per pemakaian).

## R.4 Dari ide sampai terjual (hanya produk komersial; BARU 1.7.0)
1. **Sebelum kode.** User bicara dengan beberapa calon pembeli; agent menyiapkan pertanyaan dan merangkum. Tentukan harga awal dan bentuk usaha (memengaruhi pilihan penyedia pembayaran). Keluaran satu halaman: lanjut, ubah, atau berhenti.
2. **Siap jual**, berurutan: server dan keamanan beres; staging terkunci; kewajiban pendaftaran PSE dicek ke sumber resmi; Kebijakan Privasi, Syarat Layanan, dan aturan refund final; kontak dan cara pengaduan; harga jelas; satu pembelian nyata sampai akses terbuka; aturan soal uang, hak akses, batas paket, dan nasib data disahkan User (tanggalnya di ADR, atau di `docs/ATURAN_BISNIS.md` bila dipakai; `/peta-bisnis` mengumpulkannya). Baru dibuka untuk pelanggan pertama.
3. **Pelanggan pertama.** Panduan mulai, catatan keluhan, alasan berhenti, satu metrik utama. Pelanggan masih sedikit = lihat pemakaian per akun, bukan persentase.
4. **Putuskan.** Sekitar 30 hari sesudah Go Live, metrik PRD bagian 9 dibandingkan dengan kenyataan. User memutuskan lanjut, ubah, atau hentikan.

Bagian ini bukan nasihat hukum. Kewajiban hukum dan pajak dicek ke sumber resmi atau ahli.

---

