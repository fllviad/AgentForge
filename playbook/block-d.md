<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK D — UI/UX, FRONTEND, ACCESSIBILITY (WCAG 2.2 AA) & HEADLESS VERIFICATION

## D.1 Pengertian
Frontend engineering membangun antarmuka pengguna, interaksi, manajemen state, perutean, performa client-side, dan keamanan browser.

## D.2 Frontend architecture
Struktur modular per framework: Routes/Pages, Components (atomik/molekul), State Management (isolasi state lokal, server cache, dan global state), API Clients, Schemas/Types (Zod/TypeScript), Styles, dan Design Tokens.

## D.3 Aturan styling UI: Badges & Pills (aturan merek proyek)
Gaya badge, pill, dan indikator teks berwarna ditetapkan `DESIGN_SYSTEM.md` proyek, bukan kit. Contoh aturan merek yang dipakai sebagian proyek: tanpa warna latar sama sekali, hanya teks atau ikon yang diwarnai, border tipis bila `DESIGN_SYSTEM.md` menetapkannya. Bila `DESIGN_SYSTEM.md` proyek memuat aturan seperti itu, ia berlaku seketat aturan kit di proyek tersebut; bila tidak, ikuti token dan komponen yang ditetapkan `DESIGN_SYSTEM.md`.

*Catatan AgentForge 1.5.0:* aturan "tanpa background" dulu tertulis di `AGENTS.md` bagian 22 sebagai standar kit. Aturan itu berasal dari satu proyek, jadi dipindah ke `DESIGN_SYSTEM.md` proyek yang memakainya (modul `ui-desain-dan-visual.md` bagian 22).

*Aturan ikon (preferensi User):* emoji/emotikon DILARANG di UI, mockup, dan keluaran agent. Ikon hanya diambil dari library ikon yang ditetapkan `DESIGN_SYSTEM.md` (mis. Lucide, Heroicons, Material Symbols), dengan label teks atau `aria-label` untuk aksesibilitas.

## D.4 Protokol verifikasi visual headless (AgentForge Standard)
Dalam verifikasi visual atau pengambilan screenshot otomatis oleh AI Agent:
1. **Pembungkus Browser Terisolasi:** Setiap pemanggilan browser headless (Chrome) WAJIB menggunakan wrapper script dengan flag keamanan wajib: `--headless=new`, `--user-data-dir` unik sekali pakai (temporary profile), `--no-first-run`, `--no-default-browser-check`, `--disable-extensions`, dan `--disable-background-networking`.
2. **Isolasi Proses (PID Only):** DILARANG KERAS mematikan browser menggunakan nama proses (`taskkill /IM chrome.exe` atau `Stop-Process -Name chrome`) karena dapat mematikan browser pribadi milik User. Tutup browser HANYA berdasarkan PID spesifik proses yang dibuat sendiri.
3. **Pembersihan Resource Pihak Ketiga:** Halaman uji visual WAJIB dibersihkan dari tag analitik pihak ketiga (Google Analytics, Tag Manager, Facebook Pixel) untuk mencegah tercatatnya request palsu ke dashboard produksi.
4. **Mobile Viewport Accuracy:** Chrome headless memiliki lantai keras rendering jendela internal (`innerWidth` floor ~526px). Untuk menguji layout mobile secara akurat (320px, 360px, 414px), gunakan teknik wrapper iframe dengan lebar fixed di dalam halaman pembungkus besar.

## D.5 Accessibility (WCAG 2.2 Level AA)
- Semantic HTML tags (`<button>`, `<main>`, `<nav>`, `<input>`).
- Navigasi keyboard penuh dengan visible focus (`:focus-visible`).
- Kontras warna teks minimal 4.5:1 (teks normal) dan 3:1 (komponen antarmuka grafis).
- **ARIA Live Regions:** gunakan `aria-live="polite"` untuk konten asinkron (toast, status loading, hasil pencarian).
- Dukung `@media (prefers-reduced-motion: reduce)`.
- **Ukuran target sentuh (koreksi ver.claude):** syarat WCAG 2.2 **AA** adalah minimal **24x24 CSS px** (SC 2.5.8 Target Size Minimum). Angka **44x44** adalah level AAA (SC 2.5.5) dan dipakai sebagai **standar bawaan proyek** AgentForge karena lebih nyaman di HP. Tulis keduanya dengan label yang benar; jangan menyebut 44px sebagai syarat AA.
- **Kriteria baru WCAG 2.2 level A/AA yang sering terlewat:** Focus Not Obscured (2.4.11, elemen fokus tidak tertutup header sticky/cookie banner), Dragging Movements (2.5.7, setiap aksi seret punya alternatif klik), Consistent Help (3.2.6), Redundant Entry (3.3.7, jangan meminta data yang sama dua kali dalam satu alur), Accessible Authentication Minimum (3.3.8, login tidak boleh mewajibkan tes kognitif; izinkan tempel password dan password manager).

## D.6 Frontend security
- Validasi ulang seluruh data di sisi server.
- Hindari unsafe HTML rendering (`innerHTML`, `dangerouslySetInnerHTML`) tanpa sanitasi ketat (DOMPurify).
- Terapkan Content Security Policy (CSP) dengan nonces/hashes.
- Gunakan Subresource Integrity (SRI) untuk CDN eksternal.
- DILARANG menyimpan secrets, API private keys, atau database credentials di kode frontend atau client storage. Gunakan HttpOnly, Secure, SameSite cookies untuk session token.

## D.7 Kualitas UI praktis: anti-slop, checklist halaman, detail UX (BARU 24 Nov 2026)
*Dipindah dari `RESOURCES.md` (BLOK B 1.1, 1.2, 1.3, 3, 3.1) dan digabung dengan unggahan komunitas (IG #5, #13, #26, #33, #49, #60, #93, #101, #139, #157). Semua daftar di sini adalah alat EVALUASI, bukan larangan mutlak: gaya yang dipilih sadar dan dicatat alasannya di `DESIGN_SYSTEM.md` boleh dipakai. Referensi visual proyek tetap sumber kebenaran (`AGENTS.md` 20). Alat dan skill-nya ada di katalog `RESOURCES.md` BLOK B.*

### D.7.1 Tiga pilar anti-slop
1. **Antarmuka**: tidak ada elemen visual tanpa fungsi (gradasi ungu-biru di semua kartu, kaca buram berlebihan, glow).
2. **Kode**: tidak ada komentar yang menjelaskan hal sepele, duplikasi fungsi, atau abstraksi tanpa tujuan.
3. **Teks**: tanpa pembuka klise ("Di era digital yang serba cepat ini...", "Tentu, ini kodenya!"), tanpa pola "Bukan X, tapi Y", tanpa buzzword; lugas, spesifik, membumi.

### D.7.2 Tanda aplikasi terlihat "vibecoded" (daftar evaluasi gabungan)
Gabungan daftar 44 butir lama dan daftar unggahan (#33, #60, #93); butir yang sama digabung.
- **Warna**: gradasi ungu ke biru mencolok; judul berteks gradasi; hitam pekat + ungu neon; aksen neon menyilaukan; pastel pucat berkontras rendah; pelangi tanpa hierarki semantik; mode gelap berkontras rendah; putih polos #FFFFFF tanpa kedalaman; warna bawaan (#2563EB) tanpa keputusan.
- **Tipografi**: Inter (atau Geist) di semua elemen tanpa hierarki; satu font satu bobot; pasangan Space Grotesk + Instrument Serif tanpa alasan merek; em-dash berhamburan; teks berteriak (huruf besar semua).
- **Tata letak**: tiga kartu fitur identik berjejer; bento grid dipaksakan; jarak antar-seksi tidak konsisten atau rata 16/16/16; radius raksasa (atau radius 8 di semua tempat); kartu dengan border warna di sisi kiri; lencana kecil mengambang di atas judul; kotak terminal palsu sebagai hiasan hero; tiga paket harga dengan kartu tengah "Paling Populer".
- **Dekorasi dan gerak**: glassmorphism tebal atau liquid glass; bola gradasi buram di latar; pola titik-titik; noise/grain; drop shadow hitam tebal; cahaya mengikuti kursor; fade-in berlebihan saat scroll; hover zoom pada semua gambar; tombol memudar lambat saat hover; panah bergerak otomatis di CTA; ikon sparkle untuk semua fitur AI.
- **Komponen**: shadcn bawaan tanpa penyesuaian tema; ikon generik di setiap tombol; centang hijau seragam di semua daftar fitur; layar berkedip tanpa skeleton.
- **Isi dan kejujuran**: testimoni fiktif (pelanggaran kejujuran data, bukan sekadar gaya); kalimat pemasaran kosong; tidak ada demo produk nyata; emoji di judul atau label; footer generik tanpa kontak nyata; tidak ada halaman Syarat dan Ketentuan atau Kebijakan Privasi.
- **Empat keputusan yang sering dilewatkan (#49)**: gaya (editorial, brutal, soft, retro), warna, font, tata letak harus diputuskan sadar sebelum membangun, bukan diserahkan ke bawaan template.

### D.7.3 Checklist halaman web siap tayang (gabungan)
Gabungan "17 Website Fixes", "Checklist Vibe-Coded Site", dan "20 hal website real" (#5). Butir SEO murni ada di R.3; butir keamanan di I.7.
1. Kontras teks minimal 4.5:1 (teks normal); indikator fokus keyboard tidak dihapus tanpa pengganti `:focus-visible`.
2. Area sentuh minimal 44x44 px; tidak ada scroll horizontal di 320 sampai 414 px; diuji di perangkat nyata.
3. Skeleton loading untuk data asinkron; indikator loading di setiap aksi yang butuh waktu; tombol dinonaktifkan selama request (cegah klik ganda).
4. Status kosong yang jujur dan informatif ("Belum ada data" + langkah berikutnya), tidak ada data karangan.
5. Validasi formulir tepat di bawah field yang salah; halaman atau pesan konfirmasi setelah kirim berhasil.
6. `font-display: swap`; `text-wrap: balance` pada judul; `font-variant-numeric: tabular-nums` pada harga, metrik, dan timer.
7. Favicon (.ico + SVG) dan apple-touch-icon; halaman 404 kustom dengan jalan pulang.
8. Teks alt informatif pada gambar konten; gambar WebP/AVIF dengan `loading="lazy"` di bawah lipatan.
9. `rel="noopener noreferrer"` pada tautan `target="_blank"`.
10. CTA jelas di atas lipatan dan tetap mudah dijangkau di ponsel (sticky bila relevan).
11. Kontak nyata dan email resmi; Kebijakan Privasi dan Syarat Ketentuan; banner persetujuan cookie bila ada pelacak pihak ketiga.
12. Meta title/description unik dan gambar Open Graph per halaman (detail di R.3).

### D.7.4 Detail UX yang membuat aplikasi terasa halus
Skeleton sesuai bentuk konten; optimistic update dengan rollback bila server gagal; command menu (Ctrl/Cmd+K) dan petunjuk shortcut; undo toast menggantikan modal konfirmasi untuk aksi yang bisa diurungkan; stale-while-revalidate; prefetch rute saat hover; placeholder BlurHash; View Transitions API; sheet swipe-to-dismiss di ponsel; animasi yang bisa diinterupsi; predictive back gesture; hit target luas; safe area insets (notch, home bar); `autocomplete="one-time-code"` untuk OTP; angka tabular; judul seimbang; sudut kontinu (squircle); proteksi idempotensi pada formulir transaksi; submenu safe triangle. Contoh komponen "objek nyata" (#111): tombol hapus yang harus ditahan, struk yang tercetak setelah bayar; pakai hanya bila sesuai karakter produk.

### D.7.5 Animasi
1. Tata letak final dulu, animasi belakangan. Urutan aman: cari peluang animasi (baca-saja) dan buang animasi yang tidak perlu sebelum menambah animasi baru.
2. Jangan animasikan aksi keyboard, area yang sangat sering dipakai, atau data fungsional.
3. Pilih kurva dan durasi dengan alasan (masuk layar: ease-out; jangan sekadar fade 0,3 detik); animasi harus bisa diinterupsi; hormati `prefers-reduced-motion`.
4. Animasikan properti komposit (transform, opacity) agar tidak tersendat.

### D.7.6 Pola halaman (#101) dan istilah desain (#157)
- **Pola halaman umum**: landing (hero, bukti, fitur, harga, FAQ, CTA), dasbor (navigasi samping, kartu metrik, tabel), daftar-detail, formulir bertahap (wizard), pengaturan (navigasi kiri + panel), halaman kosong pertama kali (onboarding). Pilih pola dari kebutuhan alur di `APP_FLOW.md`.
- **Memilih font (B2-#105)**: tentukan suasana dulu (serif terasa tradisional/tepercaya, sans-serif bersih/modern), utamakan keterbacaan di layar kecil, pasangkan satu font display untuk judul dengan satu font netral untuk isi, dan uji di berbagai ukuran. Contoh aman berbahasa Indonesia: Plus Jakarta Sans.
- **Istilah desain**: kerning (jarak sepasang huruf), tracking (jarak huruf satu blok), leading (jarak baris), optical centre (pusat yang terlihat, bukan pusat matematis), tabular numbers (lebar digit sama), layout shift (lompatan tata letak saat memuat), optimistic update, easing, ease-out, touch target, origin-aware animation (animasi berasal dari pemicunya), OKLCH (ruang warna perseptual), widow dan orphan (baris yatim di akhir/awal kolom), safe area, stagger (jeda bertahap antar elemen), line length (45 sampai 75 karakter), affordance (petunjuk cara pakai), combobox, interruptible animation, progressive disclosure (tampilkan detail bertahap), shared element transition, tinted neutral (abu-abu bernuansa warna), skeleton screen, empty state.

---

